// Skema koleksi MongoDB CANGKIRA (minggu 9-10). Jalankan:  mongosh cangkira skema_koleksi.js
// Alasan memilih MongoDB (model dokumen): data prakiraan/hasil model berbentuk dokumen bersarang yang fleksibel
// (daftar 12 minggu + rentang), tanpa join rumit; skema bisa berubah saat model diganti. Menurut teorema CAP,
// MongoDB (replica set) condong ke CP: konsistensi dijaga, ketersediaan dapat turun saat partisi jaringan.
db = db.getSiblingDB("cangkira");

const koleksi = ["prices", "weather", "forecasts", "model_runs", "poc_scores", "users"];
koleksi.forEach(k => { if (!db.getCollectionNames().includes(k)) db.createCollection(k); });

// prices: satu dokumen per komoditas per hari. Harga null = tidak ada harga (tidak diinterpolasi).
db.prices.createIndex({ commodity_id: 1, date: 1 }, { unique: true });
// weather: satu dokumen per hari
db.weather.createIndex({ date: 1 }, { unique: true });
// forecasts: hasil ramalan; satu dokumen per (run_id, komoditas, horizon_minggu)
db.forecasts.createIndex({ run_id: 1, commodity_id: 1, target_date: 1 }, { unique: true });
// model_runs: satu dokumen per kali pelatihan
db.model_runs.createIndex({ created_at: -1 });
// poc_scores: skor kalender POC per bulan per run
db.poc_scores.createIndex({ run_id: 1, month: 1 }, { unique: true });
// users: peran 'admin' atau 'pengurus'; kata sandi disimpan sebagai hash
db.users.createIndex({ username: 1 }, { unique: true });

// Contoh dokumen
// prices      : { commodity_id:"Cabai_Rawit_Merah", date:"2026-10-30", price_rp:63750 }
// forecasts   : { run_id:"run-2026-12-21", commodity_id:"...", target_date:"2026-11-08", yhat:63761, low:56678, high:77256 }
// model_runs  : { run_id:"...", created_at:ISODate(), data_until:"2026-10-30", mape4:{...}, mape12:{...}, engine:"spark-mllib" }
// poc_scores  : { run_id:"...", month:12, score:0.859 }
// users       : { username:"admin", role:"admin", password_hash:"<bcrypt>" }
print("Koleksi dan indeks siap:", db.getCollectionNames());
