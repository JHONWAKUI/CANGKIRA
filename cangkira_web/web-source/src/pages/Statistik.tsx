import { useState } from "react";
import { useAnalisis } from "./Periode";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { BULAN, rp } from "../lib";
import { sumbu, Tip } from "../charts";
import { Aviso, Card, Memuat } from "../ui";
import { useApp } from "../theme";
import { A, Tabel } from "./Analisis";

const d = (v: number) => v.toFixed(3).replace(".", ",");
const p = (v: number) => d(v) + (v < .05 ? " ✓" : "");

export default function Statistik() {
  const { pal } = useApp();
  const { a, err, saring } = useAnalisis(); const [k, setK] = useState("");
  if (err) return <>{saring}<Aviso jenis="err">{err}</Aviso></>;
  if (!a) return <Memuat />;
  const pilih = a.eda.find(x => x.komoditas === k) ?? a.eda[0];
  const tahun = [...new Set(a.bulanan.map(b => String(b.bulan).slice(0, 4)))];
  const sel = (t: string, m: number) => {
    const v = a.bulanan.find(b => b.bulan === `${t}-${String(m + 1).padStart(2, "0")}`)?.[pilih.komoditas];
    return v == null ? "-" : (Number(v) / 1000).toFixed(1).replace(".", ",");
  };
  return (
    <>
      {saring}
      <Card judul="Statistik deskriptif">
        <Tabel kepala={["Komoditas", "Rata-rata", "Median", "Modus", "Simpangan baku", "Data kosong", "Outlier"]}
          baris={a.eda.map(x => [x.komoditas, rp(x.mean), rp(x.median), rp(x.modus), rp(x.std), x.kosong, x.outlier])} />
      </Card>
      <Card judul="Distribusi dan pivot">
        <label>Komoditas <select value={pilih.komoditas} onChange={e => setK(e.target.value)}>{a.eda.map(x => <option key={x.komoditas}>{x.komoditas}</option>)}</select></label>
        <ResponsiveContainer width="100%" height={240}><BarChart data={pilih.histogram} margin={{ left: -14, top: 12 }}>
          <XAxis dataKey="harga" {...sumbu(pal.axis)} /><YAxis {...sumbu(pal.axis)} /><Tooltip content={<Tip fmt={(v: number) => `${v} hari`} />} cursor={{ fill: "transparent" }} />
          <Bar dataKey="hari" fill={pal.brand} radius={[6, 6, 0, 0]} /></BarChart></ResponsiveContainer>
        <p className="sub">Rata-rata harga per bulan (ribu rupiah)</p>
        <Tabel kepala={["Tahun", ...BULAN]} baris={tahun.map(t => [t, ...BULAN.map((_, m) => sel(t, m))])} />
      </Card>
      <Card judul="Korelasi antar komoditas">
        <Tabel kepala={["Komoditas", ...a.korelasi.map(x => x.komoditas)]} baris={a.korelasi.map(x => [x.komoditas, ...x.nilai.map((v, i) =>
          <span key={i} style={{ background: `rgba(46,125,90,${Math.max(v, 0) * .6})`, padding: "2px 6px", borderRadius: 6 }}>{v.toFixed(2)}</span>)])} />
      </Card>
      <Card judul="Uji hipotesis: musim hujan vs kemarau">
        <Tabel kepala={["Komoditas", "p t-test (rata-rata)", "p chi-square (lonjakan)"]} baris={a.uji.map(x => [x.komoditas, p(x.t), p(x.chi)])} />
        <p className="sub">✓ berarti bermakna (p di bawah 0,05 setelah koreksi Holm).</p>
      </Card>
      <Card judul="Regresi: cuaca terhadap perubahan harga">
        <Tabel kepala={["Komoditas", "R² sederhana (hujan)", "p", "R² berganda (4 cuaca)", "p"]}
          baris={a.uji.map(x => [x.komoditas, d(x.r2_hujan), p(x.p_hujan), d(x.r2), p(x.p_f)])} />
        <p className="sub">R² mendekati 0 berarti cuaca hampir tidak menjelaskan perubahan harga.</p>
      </Card>
    </>
  );
}
