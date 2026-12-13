-- Private drawing PDFs for the hosted site. Run after setup.sql: SQL Editor -> New query -> paste all -> Run.
--
-- The PDFs live in a PRIVATE storage bucket that only the accounts existing when this runs can read. An account made
-- later gets nothing until this is run again. Keep sign-ups off too: Authentication -> Sign In / Providers ->
-- "Allow new users to sign up". Safe to run again.

create table if not exists public.packet_access (
  user_id  uuid primary key references auth.users (id) on delete cascade,
  uploader boolean not null default false,          -- may add or replace PDFs (turned on by hand while uploading)
  added    timestamptz not null default now()
);
-- Not reachable from a browser; only the two functions below read it.
alter table public.packet_access enable row level security;
revoke all on public.packet_access from anon, authenticated;

create or replace function public.can_see_packets()
returns boolean
language sql stable security definer
set search_path = ''
as $$ select exists (select 1 from public.packet_access where user_id = (select auth.uid())) $$;

create or replace function public.can_upload_packets()
returns boolean
language sql stable security definer
set search_path = ''
as $$ select exists (select 1 from public.packet_access where user_id = (select auth.uid()) and uploader) $$;

revoke all on function public.can_see_packets() from public, anon;
revoke all on function public.can_upload_packets() from public, anon;
grant execute on function public.can_see_packets() to authenticated;
grant execute on function public.can_upload_packets() to authenticated;

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
  values ('packets', 'packets', false, 20971520, array['application/pdf'])
  on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists "Team reads packets" on storage.objects;
create policy "Team reads packets" on storage.objects
  for select to authenticated
  using (bucket_id = 'packets' and (select public.can_see_packets()));

drop policy if exists "Uploader adds packets" on storage.objects;
create policy "Uploader adds packets" on storage.objects
  for insert to authenticated
  with check (bucket_id = 'packets' and (select public.can_upload_packets()));

drop policy if exists "Uploader replaces packets" on storage.objects;
create policy "Uploader replaces packets" on storage.objects
  for update to authenticated
  using (bucket_id = 'packets' and (select public.can_upload_packets()))
  with check (bucket_id = 'packets' and (select public.can_upload_packets()));

insert into public.packet_access (user_id) select id from auth.users on conflict (user_id) do nothing;

select count(*) as accounts_with_access from public.packet_access;
