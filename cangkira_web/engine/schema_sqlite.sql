-- Skema mode lokal (SQLite). Versi Supabase/PostgreSQL ada di ../supabase/00_ALL_IN_ONE.sql
CREATE TABLE IF NOT EXISTS commodities (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, group_name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS prices (
  commodity_id TEXT NOT NULL REFERENCES commodities(id),
  date TEXT NOT NULL, price_rp INTEGER CHECK (price_rp IS NULL OR price_rp > 0),
  PRIMARY KEY (commodity_id, date));
CREATE TABLE IF NOT EXISTS weather_daily (
  date TEXT PRIMARY KEY, season TEXT, temp_c REAL, humidity_pct REAL CHECK (humidity_pct IS NULL OR humidity_pct BETWEEN 0 AND 100),
  soil_moisture REAL, rain_mm REAL CHECK (rain_mm IS NULL OR rain_mm >= 0));
CREATE TABLE IF NOT EXISTS import_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT, total_rows INTEGER, price_rows INTEGER,
  missing_price INTEGER, date_from TEXT, date_to TEXT, note TEXT, imported_by TEXT,
  imported_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS forecast_runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT, commodity_id TEXT NOT NULL REFERENCES commodities(id),
  model TEXT NOT NULL, horizon INTEGER NOT NULL, data_until TEXT, mape REAL, mae REAL, rmse REAL,
  naive_mape REAL, evaluation TEXT, created_by TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS forecast_results (
  run_id INTEGER NOT NULL REFERENCES forecast_runs(id) ON DELETE CASCADE,
  step INTEGER NOT NULL, date TEXT NOT NULL, yhat INTEGER NOT NULL, low INTEGER NOT NULL, high INTEGER NOT NULL,
  PRIMARY KEY (run_id, step), CHECK (low <= yhat AND yhat <= high));
CREATE TABLE IF NOT EXISTS forecast_jobs (
  id TEXT PRIMARY KEY, status TEXT NOT NULL, message TEXT, run_ids TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS poc_scores (
  month INTEGER PRIMARY KEY, score REAL NOT NULL, price_rank REAL, spike_rank REAL, rain_rank REAL, reason TEXT);
CREATE TABLE IF NOT EXISTS region_data (
  data_type TEXT, region TEXT, value REAL, unit TEXT, note TEXT, source_id TEXT, data_status TEXT);
CREATE TABLE IF NOT EXISTS harvest_data (
  commodity TEXT, metric TEXT, unit TEXT, year INTEGER, value REAL, source_id TEXT, data_status TEXT);
CREATE TABLE IF NOT EXISTS weather_monthly (
  date TEXT PRIMARY KEY, year INTEGER, month INTEGER, rainy_days INTEGER, rainfall_mm REAL, source_id TEXT);
CREATE TABLE IF NOT EXISTS profiles (
  user_id TEXT PRIMARY KEY, email TEXT, role TEXT NOT NULL DEFAULT 'pengurus' CHECK (role IN ('admin','pengurus')));
