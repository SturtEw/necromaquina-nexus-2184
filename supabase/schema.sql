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

-- =====================================================================
-- v4 (1.7.0) • ENCLAVES (clãs): fundar/entrar, chat, pedidos e doações de tropas, desafios amistosos
-- Tabelas fechadas: tudo passa pelas funções nx_enclave_* (security definer).
-- =====================================================================
create table if not exists public.enclaves (
  id            bigint generated always as identity primary key,
  name          text not null check (char_length(name) between 3 and 24),
  tag           text not null check (char_length(tag) between 2 and 5),
  emblem        text not null default '⚙️' check (char_length(emblem) between 1 and 8),
  min_trophies  int  not null default 0 check (min_trophies between 0 and 5000),
  leader        uuid references public.bases (owner) on delete set null on update cascade,
  created_at    timestamptz not null default now()
);
create unique index if not exists enclaves_name_uq on public.enclaves (lower(name));

create table if not exists public.enclave_members (
  owner       uuid primary key references public.bases (owner) on delete cascade on update cascade,
  enclave_id  bigint not null references public.enclaves (id) on delete cascade,
  role        text not null default 'member' check (role in ('leader', 'member')),
  donated     int  not null default 0,
  received    int  not null default 0,
  joined_at   timestamptz not null default now()
);
create index if not exists enclave_members_enc_idx on public.enclave_members (enclave_id);

create table if not exists public.enclave_msgs (
  id          bigint generated always as identity primary key,
  enclave_id  bigint not null references public.enclaves (id) on delete cascade,
  owner       uuid references public.bases (owner) on delete set null on update cascade,
  callsign    text not null default '',
  trophies    int  not null default 0,
  kind        text not null check (kind in ('text', 'req', 'challenge', 'system')),
  text        text not null default '' check (char_length(text) <= 160),
  body        jsonb not null default '{}'::jsonb check (pg_column_size(body) < 40000),
  created_at  timestamptz not null default now()
);
create index if not exists enclave_msgs_feed_idx on public.enclave_msgs (enclave_id, id desc);

alter table public.enclaves        enable row level security;
alter table public.enclave_members enable row level security;
alter table public.enclave_msgs    enable row level security;
revoke all on public.enclaves, public.enclave_members, public.enclave_msgs from anon, authenticated;

-- espaço de alojamento de cada tropa (o servidor não confia no cliente)
create or replace function public.nx_troop_space(p_tid text) returns int language sql immutable as $$
  select case p_tid when 'SCOUT' then 1 when 'SNIPER' then 2 when 'LEECH' then 1 when 'BREACHER' then 2 when 'MECH' then 5
                    when 'CASTER' then 4 when 'VTOL' then 6 when 'HEALER' then 8 when 'JUGGERNAUT' then 12 else null end $$;

create or replace function public.nx_enclave_sys(p_enc bigint, p_text text) returns void language sql security definer set search_path = public as $$
  insert into public.enclave_msgs (enclave_id, kind, text) values (p_enc, 'system', left(p_text, 160)) $$;

-- meu enclave + membros (null se não tenho)
create or replace function public.nx_enclave_mine()
returns json language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); e public.enclaves; r json;
begin
  if me is null then raise exception 'login'; end if;
  select en.* into e from public.enclave_members m join public.enclaves en on en.id = m.enclave_id where m.owner = me;
  if e.id is null then return null; end if;
  select json_build_object(
    'id', e.id, 'name', e.name, 'tag', e.tag, 'emblem', e.emblem, 'min_trophies', e.min_trophies,
    'me', me, 'leader', e.leader,
    'members', coalesce((select json_agg(json_build_object('owner', m.owner, 'callsign', b.callsign, 'trophies', b.trophies, 'core', b.core_level,
                          'role', m.role, 'donated', m.donated, 'received', m.received, 'online', coalesce(b.last_seen > now() - interval '40 seconds', false))
                          order by b.trophies desc)
                         from public.enclave_members m join public.bases b on b.owner = m.owner where m.enclave_id = e.id), '[]'::json)
  ) into r;
  return r;
end $$;

-- lista / busca de enclaves
create or replace function public.nx_enclave_list(p_q text default '')
returns json language sql security definer set search_path = public as $$
  select coalesce(json_agg(x order by x.score desc), '[]'::json) from (
    select e.id, e.name, e.tag, e.emblem, e.min_trophies, count(m.owner)::int as members, coalesce(sum(b.trophies), 0)::int as score
    from public.enclaves e left join public.enclave_members m on m.enclave_id = e.id left join public.bases b on b.owner = m.owner
    where coalesce(p_q, '') = '' or e.name ilike '%' || p_q || '%' or e.tag ilike '%' || p_q || '%'
    group by e.id order by score desc limit 40
  ) x $$;

-- membros de qualquer enclave (para inspecionar antes de entrar)
create or replace function public.nx_enclave_members(p_id bigint)
returns json language sql security definer set search_path = public as $$
  select coalesce(json_agg(json_build_object('callsign', b.callsign, 'trophies', b.trophies, 'core', b.core_level, 'role', m.role) order by b.trophies desc), '[]'::json)
  from public.enclave_members m join public.bases b on b.owner = m.owner where m.enclave_id = p_id $$;

create or replace function public.nx_enclave_leave()
returns void language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); m public.enclave_members; nxt uuid; nm text;
begin
  if me is null then raise exception 'login'; end if;
  select * into m from public.enclave_members where owner = me; if m.owner is null then return; end if;
  select callsign into nm from public.bases where owner = me;
  delete from public.enclave_members where owner = me;
  if not exists (select 1 from public.enclave_members where enclave_id = m.enclave_id) then
    delete from public.enclaves where id = m.enclave_id; return;
  end if;
  if m.role = 'leader' then
    select owner into nxt from public.enclave_members where enclave_id = m.enclave_id order by joined_at limit 1;
    update public.enclave_members set role = 'leader' where owner = nxt;
    update public.enclaves set leader = nxt where id = m.enclave_id;
  end if;
  perform public.nx_enclave_sys(m.enclave_id, coalesce(nm, 'Um comandante') || ' deixou o Enclave.');
end $$;

create or replace function public.nx_enclave_create(p_name text, p_tag text, p_emblem text, p_min int)
returns json language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); b public.bases; eid bigint;
begin
  if me is null then raise exception 'login'; end if;
  select * into b from public.bases where owner = me;
  if b.owner is null then raise exception 'Publique sua base antes de fundar um Enclave.'; end if;
  if b.core_level < 4 then raise exception 'Requer Núcleo Nv. 4 (Torre de Transmissão reconstruída).'; end if;
  if exists (select 1 from public.enclaves where lower(name) = lower(trim(p_name))) then raise exception 'Já existe um Enclave com esse nome.'; end if;
  perform public.nx_enclave_leave();
  insert into public.enclaves (name, tag, emblem, min_trophies, leader)
  values (trim(p_name), upper(trim(p_tag)), coalesce(nullif(trim(p_emblem), ''), '⚙️'), greatest(0, least(5000, coalesce(p_min, 0))), me) returning id into eid;
  insert into public.enclave_members (owner, enclave_id, role) values (me, eid, 'leader');
  perform public.nx_enclave_sys(eid, b.callsign || ' fundou o Enclave. A Torre de Transmissão está no ar!');
  return public.nx_enclave_mine();
end $$;

create or replace function public.nx_enclave_join(p_id bigint)
returns json language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); b public.bases; e public.enclaves; n int;
begin
  if me is null then raise exception 'login'; end if;
  select * into b from public.bases where owner = me;
  if b.owner is null then raise exception 'Publique sua base antes de entrar num Enclave.'; end if;
  if b.core_level < 4 then raise exception 'Requer Núcleo Nv. 4 (Torre de Transmissão reconstruída).'; end if;
  select * into e from public.enclaves where id = p_id for update;
  if e.id is null then raise exception 'Enclave não encontrado.'; end if;
  if exists (select 1 from public.enclave_members where owner = me and enclave_id = p_id) then return public.nx_enclave_mine(); end if;
  if b.trophies < e.min_trophies then raise exception 'Este Enclave exige % troféus.', e.min_trophies; end if;
  select count(*) into n from public.enclave_members where enclave_id = p_id;
  if n >= 30 then raise exception 'Enclave lotado (30/30).'; end if;
  perform public.nx_enclave_leave();
  insert into public.enclave_members (owner, enclave_id) values (me, p_id);
  perform public.nx_enclave_sys(p_id, b.callsign || ' entrou no Enclave.');
  return public.nx_enclave_mine();
end $$;

-- mensagens: texto, pedido de tropas (req) e desafio de layout (challenge)
create or replace function public.nx_enclave_post(p_kind text, p_text text, p_body jsonb default '{}'::jsonb)
returns bigint language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); m public.enclave_members; b public.bases; nb jsonb := '{}'::jsonb; mid bigint; cap int;
begin
  if me is null then raise exception 'login'; end if;
  select * into m from public.enclave_members where owner = me;
  if m.owner is null then raise exception 'Você não está em um Enclave.'; end if;
  if p_kind not in ('text', 'req', 'challenge') then raise exception 'tipo inválido'; end if;
  if exists (select 1 from public.enclave_msgs where owner = me and created_at > now() - interval '1 second') then raise exception 'Calma, comandante: aguarde um instante.'; end if;
  select * into b from public.bases where owner = me;
  if p_kind = 'text' and char_length(trim(coalesce(p_text, ''))) = 0 then raise exception 'Mensagem vazia.'; end if;
  if p_kind = 'req' then
    if exists (select 1 from public.enclave_msgs where owner = me and kind = 'req' and created_at > now() - interval '30 seconds') then raise exception 'Aguarde 30 s entre pedidos de reforço.'; end if;
    update public.enclave_msgs m2 set body = m2.body || '{"closed": true}'::jsonb where owner = me and kind = 'req' and not coalesce((body->>'closed')::boolean, false);
    cap := greatest(10, least(30, coalesce((p_body->>'cap')::int, 10)));
    nb := jsonb_build_object('cap', cap, 'filled', 0, 'units', '{}'::jsonb, 'pending', '{}'::jsonb, 'donors', '{}'::jsonb, 'closed', false);
  elsif p_kind = 'challenge' then
    nb := jsonb_build_object('layout', p_body->'layout');
  end if;
  insert into public.enclave_msgs (enclave_id, owner, callsign, trophies, kind, text, body)
  values (m.enclave_id, me, coalesce(b.callsign, '?'), coalesce(b.trophies, 0), p_kind, left(trim(coalesce(p_text, '')), 160), nb) returning id into mid;
  delete from public.enclave_msgs where enclave_id = m.enclave_id and id < mid - 400;
  return mid;
end $$;

-- feed do meu enclave (mensagens depois de p_after; pedidos abertos sempre voltam atualizados)
create or replace function public.nx_enclave_feed(p_after bigint default 0)
returns json language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); eid bigint;
begin
  if me is null then raise exception 'login'; end if;
  select enclave_id into eid from public.enclave_members where owner = me;
  if eid is null then return json_build_object('enclave', null, 'msgs', '[]'::json); end if;
  return json_build_object('enclave', eid, 'me', me, 'msgs', coalesce((
    select json_agg(x order by x.id) from (
      select id, owner, callsign, trophies, kind, text, case when kind = 'challenge' and id <= p_after then '{}'::jsonb else body end as body, created_at
      from public.enclave_msgs
      where enclave_id = eid and (id > p_after or (kind = 'req' and not coalesce((body->>'closed')::boolean, false) and created_at > now() - interval '1 day'))
      order by id desc limit 60) x), '[]'::json));
end $$;

-- doar 1 tropa para um pedido aberto de outro membro
create or replace function public.nx_enclave_donate(p_msg bigint, p_tid text)
returns json language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); m public.enclave_members; r public.enclave_msgs; sp int; b jsonb; mine int;
begin
  if me is null then raise exception 'login'; end if;
  sp := public.nx_troop_space(p_tid); if sp is null then raise exception 'Tropa inválida.'; end if;
  select * into m from public.enclave_members where owner = me;
  select * into r from public.enclave_msgs where id = p_msg for update;
  if r.id is null or m.owner is null or r.enclave_id <> m.enclave_id then raise exception 'Pedido não encontrado.'; end if;
  if r.kind <> 'req' or r.owner = me then raise exception 'Você não pode doar para este pedido.'; end if;
  b := r.body;
  if coalesce((b->>'closed')::boolean, false) then raise exception 'Pedido encerrado.'; end if;
  if (b->>'filled')::int + sp > (b->>'cap')::int then raise exception 'Sem espaço na Torre do Enclave deste aliado.'; end if;
  mine := coalesce((b->'donors'->>(me::text))::int, 0);
  if mine >= 8 then raise exception 'Limite de 8 doações por pedido.'; end if;
  b := jsonb_set(b, '{filled}', to_jsonb((b->>'filled')::int + sp));
  b := jsonb_set(b, array['units', p_tid], to_jsonb(coalesce((b->'units'->>p_tid)::int, 0) + 1));
  b := jsonb_set(b, array['pending', p_tid], to_jsonb(coalesce((b->'pending'->>p_tid)::int, 0) + 1));
  b := jsonb_set(b, array['donors', me::text], to_jsonb(mine + 1));
  if (b->>'filled')::int >= (b->>'cap')::int then b := b || '{"full": true}'::jsonb; end if;
  update public.enclave_msgs set body = b where id = p_msg;
  update public.enclave_members set donated = donated + 1 where owner = me;
  update public.enclave_members set received = received + 1 where owner = r.owner;
  return b;
end $$;

-- recebe as tropas doadas que ainda não chegaram à minha Torre
create or replace function public.nx_enclave_claim()
returns json language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); r record; acc jsonb := '{}'::jsonb; k text; v jsonb;
begin
  if me is null then raise exception 'login'; end if;
  for r in select id, body from public.enclave_msgs where owner = me and kind = 'req' and body->'pending' <> '{}'::jsonb for update loop
    for k, v in select * from jsonb_each(r.body->'pending') loop
      acc := jsonb_set(acc, array[k], to_jsonb(coalesce((acc->>k)::int, 0) + (v::text)::int));
    end loop;
    update public.enclave_msgs set body = jsonb_set(body, '{pending}', '{}'::jsonb) || case when (body->>'filled')::int >= (body->>'cap')::int then '{"closed": true}'::jsonb else '{}'::jsonb end where id = r.id;
  end loop;
  return acc;
end $$;

-- recuperação de conta também leva o Enclave (as FKs com on update cascade cuidam de membros e mensagens)
grant execute on function public.nx_enclave_mine(), public.nx_enclave_list(text), public.nx_enclave_members(bigint), public.nx_enclave_leave(),
  public.nx_enclave_create(text, text, text, int), public.nx_enclave_join(bigint), public.nx_enclave_post(text, text, jsonb),
  public.nx_enclave_feed(bigint), public.nx_enclave_donate(bigint, text), public.nx_enclave_claim() to authenticated;
revoke execute on function public.nx_enclave_sys(bigint, text) from public, anon, authenticated;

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
