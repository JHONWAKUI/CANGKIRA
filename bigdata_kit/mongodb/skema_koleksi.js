
db = db.getSiblingDB("cangkira");

const koleksi = ["prices", "weather", "forecasts", "model_runs", "poc_scores", "users"];
koleksi.forEach(k => { if (!db.getCollectionNames().includes(k)) db.createCollection(k); });

db.prices.createIndex({ commodity_id: 1, date: 1 }, { unique: true });

db.weather.createIndex({ date: 1 }, { unique: true });

db.forecasts.createIndex({ run_id: 1, commodity_id: 1, target_date: 1 }, { unique: true });

db.model_runs.createIndex({ created_at: -1 });

db.poc_scores.createIndex({ run_id: 1, month: 1 }, { unique: true });

db.users.createIndex({ username: 1 }, { unique: true });


print("Koleksi dan indeks siap:", db.getCollectionNames());
