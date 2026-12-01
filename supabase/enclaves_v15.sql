-- =============================================================================
-- Necromáquina 1.15.0 — Torre do Enclave em 6 níveis
--  * pedido de reforços aceita até 40 espaços (antes 30) e vagas de UAP ("ucap", 0..2)
--  * nova função nx_enclave_donate_uap: doa 1 UAP para o pedido de um aliado
--  * o resgate (nx_enclave_claim) já devolve qualquer chave pendente; UAPs chegam como "UAP:<id>"
-- Rodar uma vez no SQL Editor do Supabase (depois de enclaves.sql). Idempotente.
-- =============================================================================

create or replace function public.nx_enclave_post(p_kind text, p_text text, p_body jsonb default '{}'::jsonb)
returns bigint language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); m public.enclave_members; b public.bases; nb jsonb := '{}'::jsonb; mid bigint; cap int; ucap int;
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
    cap := greatest(0, least(40, coalesce((p_body->>'cap')::int, 10)));
    ucap := greatest(0, least(2, coalesce((p_body->>'ucap')::int, 0)));
    if cap = 0 and ucap = 0 then raise exception 'Sua Torre do Enclave já está cheia.'; end if;
    nb := jsonb_build_object('cap', cap, 'filled', 0, 'ucap', ucap, 'ufilled', 0, 'units', '{}'::jsonb, 'pending', '{}'::jsonb, 'donors', '{}'::jsonb, 'closed', false);
  elsif p_kind = 'challenge' then
    nb := jsonb_build_object('layout', p_body->'layout');
  end if;
  insert into public.enclave_msgs (enclave_id, owner, callsign, trophies, kind, text, body)
  values (m.enclave_id, me, coalesce(b.callsign, '?'), coalesce(b.trophies, 0), p_kind, left(trim(coalesce(p_text, '')), 160), nb) returning id into mid;
  delete from public.enclave_msgs where enclave_id = m.enclave_id and id < mid - 400;
  return mid;
end $$;

create or replace function public.nx_enclave_donate_uap(p_msg bigint, p_uid text)
returns json language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); m public.enclave_members; r public.enclave_msgs; b jsonb; mine int; k text;
begin
  if me is null then raise exception 'login'; end if;
  if p_uid not in ('PEM', 'FURY', 'LADDER', 'ADREN') then raise exception 'UAP inválido.'; end if;
  k := 'UAP:' || p_uid;
  select * into m from public.enclave_members where owner = me;
  select * into r from public.enclave_msgs where id = p_msg for update;
  if r.id is null or m.owner is null or r.enclave_id <> m.enclave_id then raise exception 'Pedido não encontrado.'; end if;
  if r.kind <> 'req' or r.owner = me then raise exception 'Você não pode doar para este pedido.'; end if;
  b := r.body;
  if coalesce((b->>'closed')::boolean, false) then raise exception 'Pedido encerrado.'; end if;
  if coalesce((b->>'ufilled')::int, 0) + 1 > coalesce((b->>'ucap')::int, 0) then raise exception 'Sem vaga de UAP na Torre deste aliado.'; end if;
  mine := coalesce((b->'donors'->>(me::text))::int, 0);
  if mine >= 8 then raise exception 'Limite de 8 doações por pedido.'; end if;
  b := jsonb_set(b, '{ufilled}', to_jsonb(coalesce((b->>'ufilled')::int, 0) + 1));
  b := jsonb_set(b, array['units', k], to_jsonb(coalesce((b->'units'->>k)::int, 0) + 1));
  b := jsonb_set(b, array['pending', k], to_jsonb(coalesce((b->'pending'->>k)::int, 0) + 1));
  b := jsonb_set(b, array['donors', me::text], to_jsonb(mine + 1));
  update public.enclave_msgs set body = b where id = p_msg;
  update public.enclave_members set donated = donated + 1 where owner = me;
  update public.enclave_members set received = received + 1 where owner = r.owner;
  return b;
end $$;

-- resgate: só fecha o pedido quando tropas E UAPs estiverem completos
create or replace function public.nx_enclave_claim()
returns json language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); r record; acc jsonb := '{}'::jsonb; k text; v jsonb;
begin
  if me is null then raise exception 'login'; end if;
  for r in select id, body from public.enclave_msgs where owner = me and kind = 'req' and body->'pending' <> '{}'::jsonb for update loop
    for k, v in select * from jsonb_each(r.body->'pending') loop
      acc := jsonb_set(acc, array[k], to_jsonb(coalesce((acc->>k)::int, 0) + (v::text)::int));
    end loop;
    update public.enclave_msgs set body = jsonb_set(body, '{pending}', '{}'::jsonb)
      || case when (body->>'filled')::int >= (body->>'cap')::int and coalesce((body->>'ufilled')::int, 0) >= coalesce((body->>'ucap')::int, 0)
              then '{"closed": true}'::jsonb else '{}'::jsonb end
    where id = r.id;
  end loop;
  return acc;
end $$;

grant execute on function public.nx_enclave_donate_uap(bigint, text) to authenticated;
