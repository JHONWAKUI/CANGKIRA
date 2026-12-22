
create schema if not exists laporan;
create or replace view laporan.harga as
select p.date::date as tanggal, c.name as komoditas, p.price_rp as harga_rp,
       w.season as musim, w.temp_c as suhu_c, w.humidity_pct as kelembapan, w.rain_mm as hujan_mm
from public.prices p
join public.commodities c on c.id = p.commodity_id
left join public.weather_daily w on w.date::date = p.date::date;
create role data_studio login password 'GANTI_KATA_SANDI_PANJANG';
grant usage on schema laporan to data_studio;
grant select on laporan.harga to data_studio;
