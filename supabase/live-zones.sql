create table if not exists public.zone_checkins (
 user_id uuid primary key references auth.users(id) on delete cascade,
 zone text not null check (zone in ('Walking Street · Pattaya','Soi Buakhao · Pattaya','Bangla Road · Phuket','Barlar Sokağı · Alanya','Thonglor · Bangkok')),
 checked_at timestamptz not null default now()
);
alter table public.zone_checkins enable row level security;
create policy "own checkins" on public.zone_checkins for all to authenticated using (auth.uid()=user_id) with check (auth.uid()=user_id and checked_at between now()-interval '1 minute' and now()+interval '1 minute');
create or replace function public.zone_counts() returns table(zone text, participants bigint)
language sql security definer set search_path='' stable as $$
 select z.zone,count(*) from public.zone_checkins z where z.checked_at > now()-interval '2 hours' group by z.zone having count(*) >= 3
$$;
revoke all on function public.zone_counts() from public;
grant execute on function public.zone_counts() to authenticated;
