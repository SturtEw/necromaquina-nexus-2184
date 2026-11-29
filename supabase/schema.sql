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
