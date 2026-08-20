-- ============================================================
-- Travel Company Website — Supabase Schema
-- Run this in Supabase SQL Editor (Project > SQL Editor > New query)
-- ============================================================

-- pgcrypto gives us gen_random_uuid() — enabled by default on Supabase,
-- this line is just a safety net.
create extension if not exists pgcrypto;

-- Generic "updated_at" auto-update trigger, reused by every table below.
create or replace function set_updated_at()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;

-- ------------------------------------------------------------
-- 1) UPCOMING_TRIPS  ("next trip" table)
-- ------------------------------------------------------------
create table upcoming_trips (
  id                 uuid primary key default gen_random_uuid(),
  destination_name   text not null,
  description        text,                          -- 1-2 line teaser
  registration_status text not null default 'open'
                       check (registration_status in ('open', 'closed')),
  category           text not null,                 -- 'adventure' | 'worship' | 'explore' | ... (admin free-types, no fixed list)
  trip_timing        text not null default 'later'
                       check (trip_timing in ('next', 'later')),
  thumbnail_url       text,                          -- shown on the frontend card
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now()
);

create trigger trg_upcoming_trips_updated_at
before update on upcoming_trips
for each row execute function set_updated_at();

create index idx_upcoming_trips_timing on upcoming_trips (trip_timing);
create index idx_upcoming_trips_category on upcoming_trips (category);
create index idx_upcoming_trips_status on upcoming_trips (registration_status);

-- ------------------------------------------------------------
-- 2) PREVIOUS_TRIPS
-- ------------------------------------------------------------
create table previous_trips (
  id                uuid primary key default gen_random_uuid(),
  destination_name  text not null,
  trip_date         date,
  summary           text,                            -- experience summary
  gallery_drive_link text,                            -- Google Drive FOLDER link admin pastes
  gallery_images    jsonb not null default '[]'::jsonb, -- cached list of {id,name,url,thumbnail_url} fetched from Drive
  gallery_synced_at timestamptz,                       -- last time we pulled images from Drive
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now()
);

create trigger trg_previous_trips_updated_at
before update on previous_trips
for each row execute function set_updated_at();

-- ------------------------------------------------------------
-- 3) BOOK_SEAT_REQUESTS  ("Book Seat" button)
-- ------------------------------------------------------------
create table book_seat_requests (
  id          uuid primary key default gen_random_uuid(),
  trip_id     uuid references upcoming_trips(id) on delete set null,
  name        text not null,
  address     text,
  email       text not null,
  phone       text not null,
  created_at  timestamptz not null default now()
);

create index idx_book_seat_trip_id on book_seat_requests (trip_id);

-- ------------------------------------------------------------
-- 4) NOTIFY_ME_REQUESTS  ("Trip Later - Notify Me" button)
-- ------------------------------------------------------------
create table notify_me_requests (
  id          uuid primary key default gen_random_uuid(),
  trip_id     uuid references upcoming_trips(id) on delete set null,
  name        text not null,
  address     text,
  email       text not null,
  phone       text not null,
  created_at  timestamptz not null default now()
);

create index idx_notify_me_trip_id on notify_me_requests (trip_id);

-- ------------------------------------------------------------
-- 5) EXPLORE_DESTINATIONS  (blog-style destination pages)
-- ------------------------------------------------------------
create table explore_destinations (
  id                 uuid primary key default gen_random_uuid(),
  destination_name   text not null,
  detail_description text,                            -- long-form blog content
  gallery_drive_link text,
  gallery_images     jsonb not null default '[]'::jsonb,
  gallery_synced_at  timestamptz,
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now()
);

create trigger trg_explore_destinations_updated_at
before update on explore_destinations
for each row execute function set_updated_at();

-- ------------------------------------------------------------
-- Row Level Security
-- ------------------------------------------------------------
-- Your FastAPI backend will use the Supabase SERVICE ROLE key, which
-- bypasses RLS entirely — so the backend can always read/write.
-- We still turn RLS on and add read-only public policies so that if you
-- ever call Supabase directly from the frontend (anon key), the public
-- can only READ trips/previous trips/explore content, never write.
-- The two "request" tables (book_seat / notify_me) are NOT given a public
-- policy — inserts to those should only happen through your API, so you
-- can validate/rate-limit/email-notify server side.

alter table upcoming_trips enable row level security;
alter table previous_trips enable row level security;
alter table explore_destinations enable row level security;
alter table book_seat_requests enable row level security;
alter table notify_me_requests enable row level security;

create policy "Public can read upcoming trips"
  on upcoming_trips for select using (true);

create policy "Public can read previous trips"
  on previous_trips for select using (true);

create policy "Public can read explore destinations"
  on explore_destinations for select using (true);

-- No policies added for book_seat_requests / notify_me_requests
-- => only the service-role key (your FastAPI backend) can touch them.
