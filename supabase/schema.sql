-- =====================================================================
-- NECROMÁQUINA — Arena Online (multijogador assíncrono)
-- Rode este arquivo inteiro em: Supabase > SQL Editor > New query > Run
-- Requer: Authentication > Sign In / Providers > "Allow anonymous sign-ins" LIGADO
-- =====================================================================

-- Bases publicadas (uma por jogador; só posições e níveis, nada de dados pessoais)
create table if not exists public.bases (
  owner       uuid primary key default auth.uid() references auth.users on delete cascade,
  callsign    text not null check (char_length(callsign) between 1 and 16),
  core_level  int  not null check (core_level between 1 and 10),
  trophies    int  not null default 0 check (trophies between 0 and 100000),
  layout      jsonb not null check (pg_column_size(layout) < 32000),
  updated_at  timestamptz not null default now()
);
create index if not exists bases_match_idx on public.bases (core_level, updated_at desc);

-- Registro de ataques (o defensor vê quem atacou a base dele)
create table if not exists public.battles (
  id              bigint generated always as identity primary key,
  attacker        uuid not null default auth.uid() references auth.users on delete cascade,
  attacker_name   text not null check (char_length(attacker_name) between 1 and 16),
  defender        uuid not null references public.bases (owner) on delete cascade,
  stars           int  not null check (stars between 0 and 3),
  destruction     int  not null check (destruction between 0 and 100),
  trophies_delta  int  not null default 0 check (trophies_delta between -50 and 50),
  created_at      timestamptz not null default now()
);
create index if not exists battles_defender_idx on public.battles (defender, created_at desc);

-- updated_at automático
create or replace function public.touch_updated_at() returns trigger language plpgsql as $$
begin new.updated_at := now(); return new; end $$;
drop trigger if exists bases_touch on public.bases;
create trigger bases_touch before insert or update on public.bases for each row execute function public.touch_updated_at();

-- Segurança (RLS): cada jogador só escreve a própria base; qualquer jogador logado pode ler bases para atacar
alter table public.bases   enable row level security;
alter table public.battles enable row level security;

drop policy if exists "bases_select" on public.bases;
drop policy if exists "bases_insert" on public.bases;
drop policy if exists "bases_update" on public.bases;
create policy "bases_select" on public.bases for select to authenticated using (true);
create policy "bases_insert" on public.bases for insert to authenticated with check (owner = auth.uid());
create policy "bases_update" on public.bases for update to authenticated using (owner = auth.uid()) with check (owner = auth.uid());

drop policy if exists "battles_insert" on public.battles;
drop policy if exists "battles_select" on public.battles;
create policy "battles_insert" on public.battles for insert to authenticated with check (attacker = auth.uid() and defender <> auth.uid());
create policy "battles_select" on public.battles for select to authenticated using (attacker = auth.uid() or defender = auth.uid());

-- Limite simples anti-spam: no máximo 30 ataques por jogador por hora
create or replace function public.battles_rate_limit() returns trigger language plpgsql as $$
begin
  if (select count(*) from public.battles where attacker = auth.uid() and created_at > now() - interval '1 hour') >= 30 then
    raise exception 'Muitos ataques em pouco tempo. Aguarde um pouco.';
  end if;
  return new;
end $$;
drop trigger if exists battles_rl on public.battles;
create trigger battles_rl before insert on public.battles for each row execute function public.battles_rate_limit();

-- =====================================================================
-- v2 (1.4.0) — BATALHAR ONLINE ranqueado + ALERTA e ESPECTADOR AO VIVO
-- Pode rodar de novo sem problema (tudo é idempotente).
-- Troféus, escudo e trava de ataque ficam no servidor (o cliente não altera direto).
-- =====================================================================
alter table public.bases   add column if not exists shield_until       timestamptz not null default now();
alter table public.bases   add column if not exists last_seen          timestamptz not null default now();
alter table public.bases   add column if not exists under_attack_until timestamptz;
alter table public.battles add column if not exists status        text not null default 'done' check (status in ('live', 'done'));
alter table public.battles add column if not exists defender_name text;
alter table public.battles add column if not exists layout        jsonb;
alter table public.battles add column if not exists live          jsonb check (live is null or pg_column_size(live) < 16000);
alter table public.battles add column if not exists live_seq      int not null default 0;
alter table public.battles add column if not exists updated_at    timestamptz not null default now();
create index if not exists bases_rank_idx    on public.bases (trophies, shield_until);
create index if not exists battles_live_idx  on public.battles (defender, status, updated_at desc);

-- o cliente não escreve mais troféus/escudo direto: só pelas funções abaixo
revoke update (trophies, shield_until, under_attack_until) on public.bases from authenticated;
-- o atacante só atualiza o quadro ao vivo da própria batalha em andamento
drop policy if exists "battles_update_live" on public.battles;
create policy "battles_update_live" on public.battles for update to authenticated using (attacker = auth.uid() and status = 'live') with check (attacker = auth.uid() and status = 'live');
revoke update on public.battles from authenticated;
grant update (live, live_seq, updated_at) on public.battles to authenticated;

-- publica a base (layout) preservando troféus; o escudo comprado no jogo sobe até 7 dias
create or replace function public.nx_publish(p_callsign text, p_core int, p_layout jsonb, p_shield timestamptz, p_trophies int)
returns json language plpgsql security definer set search_path = public as $$
declare r public.bases;
begin
  if auth.uid() is null then raise exception 'login'; end if;
  insert into public.bases (owner, callsign, core_level, trophies, layout, shield_until, last_seen)
  values (auth.uid(), left(p_callsign, 16), greatest(1, least(10, p_core)), greatest(0, least(coalesce(p_trophies, 0), 400)), p_layout,
          least(coalesce(p_shield, now()), now() + interval '7 days'), now())
  on conflict (owner) do update set callsign = excluded.callsign, core_level = excluded.core_level, layout = excluded.layout, last_seen = now(),
          shield_until = greatest(public.bases.shield_until, least(coalesce(p_shield, now()), now() + interval '7 days'))
  returning * into r;
  return json_build_object('trophies', r.trophies, 'shield_until', r.shield_until);
end $$;

-- presença (a cada ~6 s): marca online e devolve um ataque AO VIVO contra a minha base, se houver
create or replace function public.nx_presence()
returns json language plpgsql security definer set search_path = public as $$
declare b record; me public.bases;
begin
  update public.bases set last_seen = now() where owner = auth.uid() returning * into me;
  select id, attacker_name, created_at into b from public.battles
   where defender = auth.uid() and status = 'live' and updated_at > now() - interval '20 seconds' order by id desc limit 1;
  return json_build_object('trophies', me.trophies, 'shield_until', me.shield_until,
    'live', case when b.id is null then null else json_build_object('id', b.id, 'attacker_name', b.attacker_name, 'created_at', b.created_at) end);
end $$;

-- busca: ±p_range troféus, sem escudo, sem ataque em andamento; p_skip = alvos já pulados
create or replace function public.nx_find_opponent(p_range int default 150, p_skip uuid[] default '{}')
returns json language plpgsql security definer set search_path = public as $$
declare me public.bases; o public.bases;
begin
  select * into me from public.bases where owner = auth.uid();
  if me.owner is null then raise exception 'Publique sua base antes de batalhar.'; end if;
  select * into o from public.bases
   where owner <> auth.uid() and not (owner = any(coalesce(p_skip, '{}')))
     and shield_until <= now() and (under_attack_until is null or under_attack_until < now())
     and abs(trophies - me.trophies) <= greatest(50, least(p_range, 1000))
   order by random() limit 1;
  if o.owner is null then return null; end if;
  return json_build_object('owner', o.owner, 'callsign', o.callsign, 'core_level', o.core_level, 'trophies', o.trophies, 'layout', o.layout,
                           'online', o.last_seen > now() - interval '30 seconds');
end $$;

-- início: trava a base do defensor por 4 min e abre a batalha AO VIVO
create or replace function public.nx_start_battle(p_defender uuid, p_name text)
returns json language plpgsql security definer set search_path = public as $$
declare o public.bases; bid bigint;
begin
  if auth.uid() is null or p_defender = auth.uid() then raise exception 'alvo inválido'; end if;
  if (select count(*) from public.battles where attacker = auth.uid() and created_at > now() - interval '1 hour') >= 30 then raise exception 'Muitos ataques em pouco tempo. Aguarde um pouco.'; end if;
  select * into o from public.bases where owner = p_defender for update;
  if o.owner is null or o.shield_until > now() or (o.under_attack_until is not null and o.under_attack_until > now()) then raise exception 'Alvo indisponível (escudo ou já sob ataque).'; end if;
  update public.bases set under_attack_until = now() + interval '4 minutes' where owner = p_defender;
  update public.bases set shield_until = least(shield_until, now()) where owner = auth.uid();   -- atacar derruba o próprio escudo
  insert into public.battles (attacker, attacker_name, defender, defender_name, stars, destruction, trophies_delta, status, layout)
  values (auth.uid(), left(p_name, 16), p_defender, o.callsign, 0, 0, 0, 'live', o.layout) returning id into bid;
  return json_build_object('id', bid, 'online', o.last_seen > now() - interval '30 seconds');
end $$;

-- fim: troféus calculados no servidor + escudo do defensor
create or replace function public.nx_finish_battle(p_id bigint, p_stars int, p_destruction int)
returns json language plpgsql security definer set search_path = public as $$
declare bt public.battles; a public.bases; d public.bases; delta int; dd int;
begin
  select * into bt from public.battles where id = p_id and attacker = auth.uid() and status = 'live' for update;
  if bt.id is null then raise exception 'batalha não encontrada'; end if;
  select * into a from public.bases where owner = bt.attacker;
  select * into d from public.bases where owner = bt.defender;
  p_stars := greatest(0, least(3, p_stars)); p_destruction := greatest(0, least(100, p_destruction));
  if p_stars > 0 then delta := least(40, greatest(6, 8 * p_stars + (d.trophies - a.trophies) / 15));
  else delta := -least(20, greatest(6, 10 + (a.trophies - d.trophies) / 20)); end if;
  dd := case when p_stars > 0 then -least(delta, d.trophies) else least(12, -delta) end;
  update public.bases set trophies = greatest(0, trophies + delta) where owner = bt.attacker;
  update public.bases set trophies = greatest(0, trophies + dd), under_attack_until = null,
         shield_until = case when p_stars = 3 or p_destruction >= 90 then now() + interval '8 hours'
                             when p_stars >= 1 then now() + interval '4 hours' else shield_until end
   where owner = bt.defender;
  update public.battles set status = 'done', stars = p_stars, destruction = p_destruction, trophies_delta = greatest(-50, least(50, delta)), updated_at = now() where id = p_id;
  return json_build_object('delta', delta, 'trophies', greatest(0, a.trophies + delta), 'defender_delta', dd);
end $$;

-- batalhas abandonadas (app fechado no meio): fecham sozinhas na próxima busca
create or replace function public.nx_gc() returns void language sql security definer set search_path = public as $$
  update public.battles set status = 'done' where status = 'live' and updated_at < now() - interval '2 minutes';
$$;

grant execute on function public.nx_publish(text, int, jsonb, timestamptz, int), public.nx_presence(), public.nx_find_opponent(int, uuid[]),
  public.nx_start_battle(uuid, text), public.nx_finish_battle(bigint, int, int), public.nx_gc() to authenticated;

-- =====================================================================
-- v3 (1.6.0) — ☁️ CONTA DA RESISTÊNCIA: salvamento na nuvem + Código de Sincronização
-- =====================================================================
create extension if not exists pgcrypto;
create table if not exists public.saves (
  owner       uuid primary key references auth.users (id) on delete cascade default auth.uid(),
  data        jsonb not null check (pg_column_size(data) < 600000),
  core_level  int,
  trophies    int,
  rev         int not null default 0,
  device      text,
  updated_at  timestamptz not null default now()
);
alter table public.saves enable row level security;
drop policy if exists "saves_own_select" on public.saves;
drop policy if exists "saves_own_insert" on public.saves;
drop policy if exists "saves_own_update" on public.saves;
create policy "saves_own_select" on public.saves for select to authenticated using (owner = auth.uid());
create policy "saves_own_insert" on public.saves for insert to authenticated with check (owner = auth.uid());
create policy "saves_own_update" on public.saves for update to authenticated using (owner = auth.uid()) with check (owner = auth.uid());
grant select, insert, update on public.saves to authenticated;

-- códigos de recuperação: só o hash fica no banco
create table if not exists public.recovery (
  code_hash  text primary key,
  owner      uuid not null references auth.users (id) on delete cascade,
  created_at timestamptz not null default now()
);
alter table public.recovery enable row level security;   -- sem políticas: acesso só pelas funções abaixo

create or replace function public.nx_recovery_create()
returns text language plpgsql security definer set search_path = public, extensions as $$
declare alphabet text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; raw bytea := gen_random_bytes(16); code text := 'KRM'; i int;
begin
  if auth.uid() is null then raise exception 'login'; end if;
  for i in 0..15 loop
    if i % 4 = 0 then code := code || '-'; end if;
    code := code || substr(alphabet, (get_byte(raw, i) % 32) + 1, 1);
  end loop;
  delete from public.recovery where owner = auth.uid();
  insert into public.recovery (code_hash, owner) values (encode(digest(code, 'sha256'), 'hex'), auth.uid());
  return code;
end $$;

-- trocar o dono de uma base (recuperação de conta) leva junto o histórico de defesas
alter table public.battles drop constraint if exists battles_defender_fkey;
alter table public.battles add constraint battles_defender_fkey foreign key (defender) references public.bases (owner) on delete cascade on update cascade;

-- usa o código: a conta antiga (vila, base ranqueada, histórico) passa para a sessão deste aparelho
create or replace function public.nx_recovery_claim(p_code text)
returns json language plpgsql security definer set search_path = public, extensions as $$
declare old uuid; me uuid := auth.uid(); s public.saves;
begin
  if me is null then raise exception 'login'; end if;
  select owner into old from public.recovery where code_hash = encode(digest(upper(trim(p_code)), 'sha256'), 'hex');
  if old is null then raise exception 'Código não encontrado.'; end if;
  if old <> me then
    delete from public.saves where owner = me;
    delete from public.bases where owner = me;
    update public.saves   set owner = me where owner = old;
    update public.bases   set owner = me where owner = old;      -- battles.defender acompanha (on update cascade)
    update public.battles set attacker = me where attacker = old;
    update public.recovery set owner = me where owner = old;
  end if;
  select * into s from public.saves where owner = me;
  return json_build_object('data', s.data, 'rev', s.rev, 'updated_at', s.updated_at);
end $$;
grant execute on function public.nx_recovery_create(), public.nx_recovery_claim(text) to authenticated;

-- =====================================================================
-- Endurecimento (1.6.0): bases e batalhas só mudam pelas funções nx_*;
-- o atacante atualiza apenas o quadro ao vivo; códigos de recuperação nunca são lidos direto.
-- =====================================================================
revoke insert, update, delete on public.bases    from anon, authenticated;
revoke insert, update, delete on public.battles  from anon, authenticated;
grant  update (live, live_seq, updated_at) on public.battles to authenticated;
revoke all on public.recovery from anon, authenticated;
revoke all on public.saves    from anon;

-- Projetos novos do Supabase não concedem privilégios automáticos às tabelas:
-- leitura explícita (as políticas RLS acima continuam limitando o que cada um vê).
grant usage on schema public to anon, authenticated;
grant select on public.bases   to authenticated;
grant select on public.battles to authenticated;
