import { useAnalisis } from "./Periode";
import type { ReactNode } from "react";
import { BULAN, rp } from "../lib";
import { Aviso, Card, Memuat } from "../ui";

type Uji = { total: number; nyata: number; teratas: { komoditas: string; cuaca: string; lag: number; rho: number; p_holm: number }[] };
export type A = {
  audit: { hari: number; berharga: number; kosong: number; dari: string; sampai: string }; insight: string[];
  q1: { komoditas: string; rata: number; min: number; maks: number; volatilitas: number; indeks: number }[]; q1_uji: Uji; q2: Uji;
  q3: { komoditas: string; hujan: number; kemarau: number; rank_biserial: number; p_holm: number; p_kw_holm: number }[];
  q4: { bulan: string; baseline: number; harga: number; lonjakan: number }[];
  lonjakan: { komoditas: string; p90: number[] }[]; bulanan: Record<string, string | number | null>[];
  eda: { komoditas: string; mean: number; median: number; modus: number; std: number; kosong: number; outlier: number; histogram: { harga: string; hari: number }[] }[];
  uji: { komoditas: string; t: number; chi: number; r2_hujan: number; p_hujan: number; r2: number; p_f: number }[];
  korelasi: { komoditas: string; nilai: number[] }[];
};
const CUACA: Record<string, string> = { temp_c: "Suhu", humidity_pct: "Kelembapan", soil_moisture: "Kelembapan tanah", rain_mm: "Curah hujan" };
const d = (v: number, n = 3) => v.toFixed(n).replace(".", ",");

const Tabel = ({ kepala, baris }: { kepala: string[]; baris: ReactNode[][] }) => (
  <div className="tabel"><table><thead><tr>{kepala.map(k => <th key={k}>{k}</th>)}</tr></thead>
    <tbody>{baris.map((b, i) => <tr key={i}>{b.map((c, j) => <td key={j}>{c}</td>)}</tr>)}</tbody></table></div>);

export { Tabel };
const Korelasi = ({ u }: { u: Uji }) => (<>
  <p className="sub">{u.nyata} dari {u.total} uji bermakna (Spearman, koreksi Holm). Lima hubungan terkuat:</p>
  <Tabel kepala={["Komoditas", "Cuaca", "Jeda (minggu)", "Korelasi", "p Holm"]}
    baris={u.teratas.map(x => [x.komoditas, CUACA[x.cuaca], x.lag, d(x.rho), d(x.p_holm)])} /></>);

function infografis(a: A) {
  const c = document.createElement("canvas"); c.width = 1080; c.height = 1350;
  const g = c.getContext("2d")!, f = (n: number, t = 400) => { g.font = `${t} ${n}px "Plus Jakarta Sans", sans-serif`; };
  const kotak = (x: number, y: number, w: number, h: number, warna: string) => { g.fillStyle = warna; g.fillRect(x, y, w, h); };
  kotak(0, 0, 1080, 1350, "#fafaf8"); kotak(0, 0, 1080, 230, "#0e2e21");
  g.fillStyle = "#f6f1e2"; f(64, 800); g.fillText("CANGKIRA", 70, 110); f(30); g.fillText("Kapan promosi pupuk organik cair di Cangkringan?", 70, 170);
  let y = 300;
  a.insight.forEach((t, i) => {
    kotak(70, y - 30, 10, 40, "#d6a23e"); g.fillStyle = "#17211d"; f(30, i === 3 ? 700 : 400);
    let baris = "";
    t.split(" ").forEach(k => { if (g.measureText(baris + k).width > 880) { g.fillText(baris, 105, y); y += 42; baris = ""; } baris += k + " "; });
    g.fillText(baris, 105, y); y += 80;
  });
  g.fillStyle = "#17211d"; f(34, 700); g.fillText("Skor promosi per bulan", 70, 760);
  const maks = [...a.q4].sort((p, q) => q.baseline - p.baseline).slice(0, 3).map(x => x.bulan);
  a.q4.forEach((x, i) => {
    const t = x.baseline * 380, kiri = 70 + i * 79;
    kotak(kiri, 1200 - t, 56, t, maks.includes(x.bulan) ? "#d6a23e" : "#1f5c45");
    g.fillStyle = "#17211d"; f(22); g.fillText(x.bulan.slice(0, 3), kiri + 8, 1235);
  });
  g.fillStyle = "#6b746f"; f(22); g.fillText(`Data ${a.audit.dari} sampai ${a.audit.sampai}. Harga eceran. Bukan ramalan penjualan.`, 70, 1310);
  const el = document.createElement("a"); el.href = c.toDataURL("image/png"); el.download = "infografis_cangkira.png"; el.click();
}

export default function Analisis() {
  const { a, err, saring } = useAnalisis();
  if (err) return <>{saring}<Aviso jenis="err">{err}</Aviso></>;
  if (!a) return <Memuat />;
  const unduh = () => {
    const k = Object.keys(a.bulanan[0]);
    const csv = [k.join(","), ...a.bulanan.map(b => k.map(x => b[x] ?? "").join(","))].join("\n");
    const el = document.createElement("a"); el.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    el.download = "harga_bulanan.csv"; el.click(); URL.revokeObjectURL(el.href);
  };
  return (
    <>
      {saring}
      <Card judul="Temuan utama">
        <ul>{a.insight.map(t => <li key={t}>{t}</li>)}</ul>
        <p className="sub">Data {a.audit.dari} sampai {a.audit.sampai}: {a.audit.hari} hari, {a.audit.berharga} hari berharga, {a.audit.kosong} kosong.</p>
        <button className="btn sm" onClick={unduh}>Unduh CSV bulanan</button>{" "}
        <button className="btn sm" onClick={() => infografis(a)}>Unduh infografis</button>
      </Card>
      <Card judul="Q1. Tren dan fluktuasi harga">
        <Tabel kepala={["Komoditas", "Rata-rata", "Terendah", "Tertinggi", "Volatilitas", "Indeks akhir"]}
          baris={a.q1.map(x => [x.komoditas, rp(x.rata), rp(x.min), rp(x.maks), d(x.volatilitas), d(x.indeks, 1)])} />
        <Korelasi u={a.q1_uji} />
      </Card>
      <Card judul="Q2. Cuaca dan jeda waktu"><Korelasi u={a.q2} /></Card>
      <Card judul="Q3. Musim dan kuartal">
        <Tabel kepala={["Komoditas", "Hujan", "Kemarau", "Ukuran efek", "p musim", "p kuartal"]}
          baris={a.q3.map(x => [x.komoditas, rp(x.hujan), rp(x.kemarau), d(x.rank_biserial, 2),
            <b key="m">{d(x.p_holm)}{x.p_holm < .05 ? " ✓" : ""}</b>, <b key="k">{d(x.p_kw_holm)}{x.p_kw_holm < .05 ? " ✓" : ""}</b>])} />
      </Card>
      <Card judul="Q3. Kalender lonjakan harga (%)">
        <Tabel kepala={["Komoditas", ...BULAN]} baris={a.lonjakan.map(x => [x.komoditas, ...x.p90.map((v, i) =>
          <span key={i} style={{ background: `rgba(224,120,80,${Math.min(v * 2.2, .85)})`, padding: "2px 6px", borderRadius: 6 }}>{Math.round(v * 100)}</span>)])} />
      </Card>
      <Card judul="Q4. Skor promosi POC (uji sensitivitas)">
        <Tabel kepala={["Bulan", "Bobot sama", "Fokus harga", "Fokus lonjakan"]}
          baris={[...a.q4].sort((x, y) => y.baseline - x.baseline).map(x => [x.bulan, d(x.baseline), d(x.harga), d(x.lonjakan)])} />
      </Card>
    </>
  );
}
