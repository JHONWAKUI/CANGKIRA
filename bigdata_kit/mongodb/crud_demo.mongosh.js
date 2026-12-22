// Praktikum minggu 10: operasi CRUD di mongosh.  Jalankan:  mongosh cangkira crud_demo.mongosh.js
db = db.getSiblingDB("cangkira_latihan");
db.dropDatabase();
// CREATE
db.harga.insertOne({ commodity_id: "Cabai_Rawit_Merah", date: "2026-10-30", price_rp: 63750 });
db.harga.insertMany([
  { commodity_id: "Cabai_Rawit_Merah", date: "2026-10-29", price_rp: 64000 },
  { commodity_id: "Bawang_Merah", date: "2026-10-30", price_rp: 37500 },
  { commodity_id: "Bawang_Merah", date: "2026-10-29", price_rp: 37500 },
]);
// READ: filter + projection + sort + limit
printjson(db.harga.find({ commodity_id: "Cabai_Rawit_Merah", price_rp: { $gt: 63000 } }, { _id: 0, date: 1, price_rp: 1 }).sort({ date: -1 }).toArray());
print("Jumlah dokumen:", db.harga.countDocuments({}));
// UPDATE
db.harga.updateOne({ commodity_id: "Bawang_Merah", date: "2026-10-30" }, { $set: { price_rp: 38000, dikoreksi: true } });
db.harga.updateMany({ commodity_id: "Bawang_Merah" }, { $set: { satuan: "Rp/kg" } });
// AGREGASI
printjson(db.harga.aggregate([{ $group: { _id: "$commodity_id", rata2: { $avg: "$price_rp" }, n: { $sum: 1 } } }]).toArray());
// DELETE
db.harga.deleteOne({ commodity_id: "Cabai_Rawit_Merah", date: "2026-10-29" });
db.harga.deleteMany({ commodity_id: "Bawang_Merah" });
print("Sisa dokumen:", db.harga.countDocuments({}));
