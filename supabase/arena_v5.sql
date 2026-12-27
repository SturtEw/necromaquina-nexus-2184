-- =====================================================================
-- v5 (1.18.6) — BASES-FANTASMA (bots) + busca por nível do Núcleo e patente
-- Pode rodar de novo sem problema (tudo é idempotente). Depois rode supabase/bots.sql (as bases).
-- • A busca só acha jogador real com Núcleo ±1 do seu e troféus na faixa (patente).
-- • Sem ninguém na faixa (a partir de ±300 🏆), entra uma base-fantasma do MESMO nível do Núcleo.
-- • Bot vale poucos troféus: vitória +4/+6/+8 (1/2/3★), derrota −3. Sem escudo, trava ou alerta.
-- =====================================================================
create table if not exists public.bot_bases (
  id          uuid primary key default gen_random_uuid(),
  callsign    text not null check (char_length(callsign) between 1 and 16),
  core_level  int  not null check (core_level between 1 and 10),
  layout      jsonb not null check (pg_column_size(layout) < 32000)
);
create index if not exists bot_bases_lvl_idx on public.bot_bases (core_level);
alter table public.bot_bases enable row level security;          -- sem políticas: o cliente só vê bots pelas funções
revoke all on public.bot_bases from anon, authenticated;

alter table public.battles add column if not exists bot uuid references public.bot_bases (id) on delete set null;
alter table public.battles alter column defender drop not null;

create or replace function public.nx_find_opponent(p_range int default 150, p_skip uuid[] default '{}')
returns json language plpgsql security definer set search_path = public as $$
declare me public.bases; o public.bases; bt public.bot_bases; rng int := greatest(50, least(coalesce(p_range, 150), 1000));
begin
  select * into me from public.bases where owner = auth.uid();
  if me.owner is null then raise exception 'Publique sua base antes de batalhar.'; end if;
  select * into o from public.bases
   where owner <> auth.uid() and not (owner = any(coalesce(p_skip, '{}')))
     and shield_until <= now() and (under_attack_until is null or under_attack_until < now())
     and abs(core_level - me.core_level) <= 1
     and abs(trophies - me.trophies) <= rng
   order by random() limit 1;
  if o.owner is not null then
    return json_build_object('owner', o.owner, 'callsign', o.callsign, 'core_level', o.core_level, 'trophies', o.trophies, 'layout', o.layout,
                             'online', o.last_seen > now() - interval '30 seconds', 'bot', false);
  end if;
  if rng < 300 then return null; end if;                          -- ainda vale ampliar a faixa atrás de gente
  select * into bt from public.bot_bases where core_level = me.core_level and not (id = any(coalesce(p_skip, '{}'))) order by random() limit 1;
  if bt.id is null then select * into bt from public.bot_bases where core_level = me.core_level order by random() limit 1; end if;
  if bt.id is null then return null; end if;
  return json_build_object('owner', bt.id, 'callsign', bt.callsign, 'core_level', bt.core_level,
                           'trophies', greatest(0, me.trophies + (floor(random() * 41) - 20)::int), 'layout', bt.layout, 'online', false, 'bot', true);
end $$;

create or replace function public.nx_start_battle(p_defender uuid, p_name text)
returns json language plpgsql security definer set search_path = public as $$
declare o public.bases; bt public.bot_bases; bid bigint;
begin
  if auth.uid() is null or p_defender = auth.uid() then raise exception 'alvo inválido'; end if;
  if (select count(*) from public.battles where attacker = auth.uid() and created_at > now() - interval '1 hour') >= 30 then raise exception 'Muitos ataques em pouco tempo. Aguarde um pouco.'; end if;
  select * into bt from public.bot_bases where id = p_defender;
  if bt.id is not null then                                      -- base-fantasma: sem trava nem alerta
    update public.bases set shield_until = least(shield_until, now()) where owner = auth.uid();
    insert into public.battles (attacker, attacker_name, defender, bot, defender_name, stars, destruction, trophies_delta, status, layout)
    values (auth.uid(), left(p_name, 16), null, bt.id, bt.callsign, 0, 0, 0, 'live', bt.layout) returning id into bid;
    return json_build_object('id', bid, 'online', false, 'bot', true);
  end if;
  select * into o from public.bases where owner = p_defender for update;
  if o.owner is null or o.shield_until > now() or (o.under_attack_until is not null and o.under_attack_until > now()) then raise exception 'Alvo indisponível (escudo ou já sob ataque).'; end if;
  update public.bases set under_attack_until = now() + interval '4 minutes' where owner = p_defender;
  update public.bases set shield_until = least(shield_until, now()) where owner = auth.uid();   -- atacar derruba o próprio escudo
  insert into public.battles (attacker, attacker_name, defender, defender_name, stars, destruction, trophies_delta, status, layout)
  values (auth.uid(), left(p_name, 16), p_defender, o.callsign, 0, 0, 0, 'live', o.layout) returning id into bid;
  return json_build_object('id', bid, 'online', o.last_seen > now() - interval '30 seconds', 'bot', false);
end $$;

create or replace function public.nx_finish_battle(p_id bigint, p_stars int, p_destruction int)
returns json language plpgsql security definer set search_path = public as $$
declare bt public.battles; a public.bases; d public.bases; delta int; dd int;
begin
  select * into bt from public.battles where id = p_id and attacker = auth.uid() and status = 'live' for update;
  if bt.id is null then raise exception 'batalha não encontrada'; end if;
  select * into a from public.bases where owner = bt.attacker;
  p_stars := greatest(0, least(3, p_stars)); p_destruction := greatest(0, least(100, p_destruction));
  if bt.bot is not null or bt.defender is null then              -- base-fantasma: poucos troféus, ninguém perde nada
    delta := case when p_stars > 0 then 2 + 2 * p_stars else -3 end;
    update public.bases set trophies = greatest(0, trophies + delta) where owner = bt.attacker;
    update public.battles set status = 'done', stars = p_stars, destruction = p_destruction, trophies_delta = delta, updated_at = now() where id = p_id;
    return json_build_object('delta', delta, 'trophies', greatest(0, a.trophies + delta), 'defender_delta', 0, 'bot', true);
  end if;
  select * into d from public.bases where owner = bt.defender;
  if p_stars > 0 then delta := least(40, greatest(6, 8 * p_stars + (d.trophies - a.trophies) / 15));
  else delta := -least(20, greatest(6, 10 + (a.trophies - d.trophies) / 20)); end if;
  dd := case when p_stars > 0 then -least(delta, d.trophies) else least(12, -delta) end;
  update public.bases set trophies = greatest(0, trophies + delta) where owner = bt.attacker;
  update public.bases set trophies = greatest(0, trophies + dd), under_attack_until = null,
         shield_until = case when p_stars = 3 or p_destruction >= 90 then now() + interval '8 hours'
                             when p_stars >= 1 then now() + interval '4 hours' else shield_until end
   where owner = bt.defender;
  update public.battles set status = 'done', stars = p_stars, destruction = p_destruction, trophies_delta = greatest(-50, least(50, delta)), updated_at = now() where id = p_id;
  return json_build_object('delta', delta, 'trophies', greatest(0, a.trophies + delta), 'defender_delta', dd, 'bot', false);
end $$;

grant execute on function public.nx_find_opponent(int, uuid[]), public.nx_start_battle(uuid, text), public.nx_finish_battle(bigint, int, int) to authenticated;
