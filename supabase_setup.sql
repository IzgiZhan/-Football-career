-- Выполнить один раз: Supabase → SQL Editor
create table if not exists public.saves (
  user_id uuid not null references auth.users(id) on delete cascade,
  slot int not null,
  info text,
  data text,
  ts bigint,
  primary key (user_id, slot)
);
alter table public.saves enable row level security;
drop policy if exists "own saves" on public.saves;
create policy "own saves" on public.saves for all to authenticated
  using (auth.uid() = user_id) with check (auth.uid() = user_id);
