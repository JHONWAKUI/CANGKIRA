-- CANGKIRA · skema Supabase (PostgreSQL). Jalankan SEKALI di Supabase > SQL Editor > New query > Run.
-- Aman dijalankan ulang (memakai IF NOT EXISTS).

create table if not exists public.commodities (
  id text primary key, name text not null, group_name text not null);

create table if not exists public.prices (
  commodity_id text not null references public.commodities(id) on delete cascade,
  date date not null,
  price_rp integer check (price_rp is null or price_rp > 0),
  primary key (commodity_id, date));                       -- indeks unik commodity_id + date

create table if not exists public.weather_daily (
  date date primary key, season text,
  temp_c numeric, humidity_pct numeric check (humidity_pct is null or humidity_pct between 0 and 100),
  soil_moisture numeric, rain_mm numeric check (rain_mm is null or rain_mm >= 0));

create table if not exists public.import_history (
  id bigint generated always as identity primary key,
  filename text, total_rows integer, price_rows integer, missing_price integer,
  date_from date, date_to date, note text, imported_by text,
  imported_at timestamptz not null default now());

create table if not exists public.forecast_runs (
  id bigint generated always as identity primary key,
  commodity_id text not null references public.commodities(id) on delete cascade,
  model text not null, horizon integer not null check (horizon in (4, 12)), data_until date,
  mape numeric, mae numeric, rmse numeric, naive_mape numeric, evaluation text,
  created_by text, created_at timestamptz not null default now());

create table if not exists public.forecast_results (
  run_id bigint not null references public.forecast_runs(id) on delete cascade,
  step integer not null, date date not null,
  yhat integer not null, low integer not null, high integer not null,
  primary key (run_id, step), check (low <= yhat and yhat <= high));

create table if not exists public.forecast_jobs (
  id text primary key, status text not null, message text, run_ids text,
  created_at timestamptz not null default now());

create table if not exists public.poc_scores (
  month integer primary key check (month between 1 and 12), score numeric not null,
  price_rank numeric, spike_rank numeric, rain_rank numeric, reason text);

create table if not exists public.region_data (
  data_type text, region text, value numeric, unit text, note text, source_id text, data_status text);
create table if not exists public.harvest_data (
  commodity text, metric text, unit text, year integer, value numeric, source_id text, data_status text);
create table if not exists public.weather_monthly (
  date date primary key, year integer, month integer, rainy_days integer, rainfall_mm numeric, source_id text);

-- Peran pengguna: admin (impor, latih model) atau pengurus (hanya melihat).
create table if not exists public.profiles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  email text, role text not null default 'pengurus' check (role in ('admin', 'pengurus')));

-- Setiap akun baru otomatis menjadi "pengurus".
create or replace function public.buat_profil() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (user_id, email) values (new.id, new.email) on conflict do nothing;
  return new;
end $$;
drop trigger if exists saat_pengguna_baru on auth.users;
create trigger saat_pengguna_baru after insert on auth.users for each row execute function public.buat_profil();

-- Row Level Security: pengguna login boleh MEMBACA data; penulisan hanya lewat engine (koneksi server).
do $$
declare t text;
begin
  foreach t in array array['commodities','prices','weather_daily','import_history','forecast_runs','forecast_results',
                           'forecast_jobs','poc_scores','region_data','harvest_data','weather_monthly'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('drop policy if exists baca_login on public.%I', t);
    execute format('create policy baca_login on public.%I for select to authenticated using (true)', t);
  end loop;
end $$;
alter table public.profiles enable row level security;
drop policy if exists profil_sendiri on public.profiles;
create policy profil_sendiri on public.profiles for select to authenticated using (user_id = auth.uid());

-- Setelah membuat akun di Authentication > Users, jadikan satu akun Admin data dengan:
--   update public.profiles set role = 'admin' where email = 'email-anda@contoh.com';
