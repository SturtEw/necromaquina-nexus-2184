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
declare me uuid := auth.uid(); m public.enclave_members; b public.bases; body jsonb := '{}'::jsonb; mid bigint; cap int;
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
    update public.enclave_msgs set body = body || '{"closed": true}'::jsonb where owner = me and kind = 'req' and not coalesce((body->>'closed')::boolean, false);
    cap := greatest(10, least(30, coalesce((p_body->>'cap')::int, 10)));
    body := jsonb_build_object('cap', cap, 'filled', 0, 'units', '{}'::jsonb, 'pending', '{}'::jsonb, 'donors', '{}'::jsonb, 'closed', false);
  elsif p_kind = 'challenge' then
    body := jsonb_build_object('layout', p_body->'layout');
  end if;
  insert into public.enclave_msgs (enclave_id, owner, callsign, trophies, kind, text, body)
  values (m.enclave_id, me, coalesce(b.callsign, '?'), coalesce(b.trophies, 0), p_kind, left(trim(coalesce(p_text, '')), 160), body) returning id into mid;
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
