import { useEffect, useState } from "react";
import { api } from "../lib";
import { Card } from "../ui";
import type { A } from "./Analisis";

let simpan = { dari: "", sampai: "" }; // pilihan yang sama dipakai halaman Temuan dan Statistik
const mundur = (akhir: string, tahun: number) => {
  const t = new Date(akhir + "T00:00:00Z"); t.setUTCFullYear(t.getUTCFullYear() - tahun); t.setUTCDate(t.getUTCDate() + 1);
  return t.toISOString().slice(0, 10);
};

export function useAnalisis() {
  const [a, setA] = useState<A | null>(null); const [err, setErr] = useState(""); const [r, setR] = useState(simpan);
  const [akhir, setAkhir] = useState("");
  useEffect(() => {
    simpan = r; let batal = false; setErr("");
    const q = new URLSearchParams(); if (r.dari) q.set("start", r.dari); if (r.sampai) q.set("end", r.sampai);
    api<A>("/analisis" + (q.toString() ? "?" + q : "")).then(x => { if (batal) return; setA(x); if (!r.sampai) setAkhir(x.audit.sampai); })
      .catch(e => { if (!batal) setErr(e.message); });
    return () => { batal = true; };
  }, [r]);
  const ujung = akhir || a?.audit.sampai || "";
  const saring = (
    <Card judul="Periode analisis">
      <div style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "end" }}>
        <label>Dari<br /><input type="date" value={r.dari} onChange={e => setR({ ...r, dari: e.target.value })} /></label>
        <label>Sampai<br /><input type="date" value={r.sampai} onChange={e => setR({ ...r, sampai: e.target.value })} /></label>
        {[1, 2].map(n => <button key={n} className="btn sm" disabled={!ujung} onClick={() => setR({ dari: mundur(ujung, n), sampai: ujung })}>{n} tahun terakhir</button>)}
        <button className="btn sm" onClick={() => setR({ dari: "", sampai: "" })}>Semua data</button>
      </div>
      {(r.dari || r.sampai) && a && !err && <p className="sub">Menampilkan {a.audit.dari} sampai {a.audit.sampai}. Hasilnya bisa berbeda dari laporan, yang memakai seluruh data.</p>}
    </Card>
  );
  return { a, err, saring };
}
