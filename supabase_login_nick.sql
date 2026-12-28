-- Вход по нику. Выполнить один раз: Supabase -> SQL Editor -> New query -> Run
-- Возвращает почту только тогда, когда пароль верный.
create extension if not exists pgcrypto with schema extensions;

create or replace function public.login_email(p_nick text, p_pass text)
returns text
language plpgsql
security definer
set search_path = ''
as $$
declare
  found_email text;
begin
  if coalesce(p_nick, '') = '' or coalesce(p_pass, '') = '' then
    return null;
  end if;
  perform pg_sleep(0.3); -- замедляет подбор пароля
  select u.email into found_email
  from auth.users u
  where (lower(u.raw_user_meta_data ->> 'nick') = lower(trim(p_nick))
         or lower(split_part(u.email, '@', 1)) = lower(trim(p_nick)))
    and u.encrypted_password = extensions.crypt(p_pass, u.encrypted_password)
  order by u.created_at
  limit 1;
  return found_email;
end;
$$;

revoke all on function public.login_email(text, text) from public;
grant execute on function public.login_email(text, text) to anon, authenticated;
notify pgrst, 'reload schema';
