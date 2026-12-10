-- Engineering CAD: online accounts on Supabase.
-- Run this once: Supabase dashboard -> SQL Editor -> New query -> paste all of it -> Run.
-- It is safe to run again (it replaces the functions and keeps saved progress).
--
-- Sign-up, sign-in and passwords are Supabase Auth. This adds one table with each account's progress and two
-- functions. Row Level Security means a signed-in person can read only their own row; nobody can read or write
-- anyone else's, and visitors who aren't signed in can't touch the table at all.

create table if not exists public.progress (
  user_id uuid primary key references auth.users (id) on delete cascade,
  rev     integer not null default 0,
  data    jsonb   not null default '{}'::jsonb,
  updated bigint  not null default 0          -- milliseconds since 1970, like server.py
);

alter table public.progress enable row level security;

drop policy if exists "Read own progress" on public.progress;
create policy "Read own progress" on public.progress
  for select to authenticated
  using ((select auth.uid()) = user_id);
-- No insert/update/delete policies: every write goes through save_progress below, which checks the revision.

revoke all on public.progress from anon;
revoke insert, update, delete on public.progress from authenticated;
grant select on public.progress to authenticated;

-- Save this person's progress. p_base is the revision the browser last saw: if another device saved since,
-- nothing is written and the newer copy comes back ({"error": "conflict", ...}) for the browser to merge.
create or replace function public.save_progress(p_base integer, p_data jsonb, p_force boolean default false)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $$
declare
  uid   uuid := auth.uid();
  cur   public.progress;
  clean jsonb;
  ms    bigint := (extract(epoch from clock_timestamp()) * 1000)::bigint;
begin
  if uid is null then
    raise exception 'Not signed in.' using errcode = '28000';
  end if;
  if p_data is null or jsonb_typeof(p_data) <> 'object' then
    raise exception 'Progress must be an object.' using errcode = '22023';
  end if;
  if octet_length(p_data::text) > 8000000 then
    raise exception 'Progress is too large to save (over 8 MB).' using errcode = '54000';
  end if;
  -- Keep only the site's own entries (ecad-* and ecad:* text values), like server.py does.
  select coalesce(jsonb_object_agg(e.key, e.value), '{}'::jsonb) into clean
    from jsonb_each(p_data) as e
   where (left(e.key, 5) = 'ecad-' or left(e.key, 5) = 'ecad:')
     and length(e.key) < 200
     and jsonb_typeof(e.value) = 'string';

  insert into public.progress (user_id) values (uid) on conflict (user_id) do nothing;
  select * into cur from public.progress where user_id = uid for update;

  if not coalesce(p_force, false) and p_base is distinct from cur.rev then
    return jsonb_build_object('error', 'conflict', 'rev', cur.rev, 'data', cur.data, 'updated', cur.updated);
  end if;

  update public.progress set rev = cur.rev + 1, data = clean, updated = ms where user_id = uid;
  return jsonb_build_object('rev', cur.rev + 1, 'updated', ms);
end;
$$;

-- Delete the signed-in account and (through the foreign key) its progress.
create or replace function public.delete_my_account()
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  if auth.uid() is null then
    raise exception 'Not signed in.' using errcode = '28000';
  end if;
  delete from auth.users where id = auth.uid();
end;
$$;

revoke all on function public.save_progress(integer, jsonb, boolean) from public, anon;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.save_progress(integer, jsonb, boolean) to authenticated;
grant execute on function public.delete_my_account() to authenticated;
