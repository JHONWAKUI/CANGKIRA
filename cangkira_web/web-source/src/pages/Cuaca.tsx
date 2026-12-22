import { useEffect, useState } from "react";
import { Bar, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../lib";
import { Grad, sumbu, Tip } from "../charts";
import { Aviso, Card, Kpi, Memuat, Rentang, SEMUA, qRentang } from "../ui";
import { useApp } from "../theme";

type Lag = Record<string, { r: number; p: number } | string>;
type W = { bulanan: { month: string; rain_mm: number; temp_c: number; humidity_pct: number }[]; lag: Lag[]; jumlah_signifikan: number; total_uji: number; catatan: string };

export default function Cuaca() {
  const { pal } = useApp();
  const [w, setW] = useState<W | null>(null); const [err, setErr] = useState("");
  const [rg, setRg] = useState(SEMUA);
  useEffect(() => { setW(null); setErr(""); api<W>("/weather?" + qRentang(rg)).then(setW).catch(e => setErr(e.message)); }, [rg]);
  const filter = <Card><Rentang nilai={rg} set={setRg} /></Card>;
  if (err) return <>{filter}<Aviso jenis="err">{err}</Aviso></>;
  if (!w) return <>{filter}<Memuat /></>;
  const tot = w.bulanan.reduce((s, b) => s + b.rain_mm, 0);
  const warna = (r: number) => `color-mix(in srgb, ${r > 0 ? pal.coral : pal.teal} ${Math.min(Math.abs(r) * 260, 60)}%, transparent)`;
  return (
    <>
      {filter}
      <div className="kpis">
        <Kpi label="Rata-rata hujan per bulan" nilai={`${Math.round(tot / w.bulanan.length)} mm`} ikon="cloud" warna={pal.teal} />
        <Kpi label="Rata-rata suhu" nilai={`${(w.bulanan.reduce((s, b) => s + b.temp_c, 0) / w.bulanan.length).toFixed(1)} °C`} ikon="sun" warna={pal.accent} />
        <Kpi label="Korelasi bermakna (Holm)" nilai={`${w.jumlah_signifikan} dari ${w.total_uji}`} ikon="gauge" warna={pal.violet} /></div>
      <Card judul="Curah hujan dan suhu bulanan">
        <ResponsiveContainer width="100%" height={310}><ComposedChart data={w.bulanan} margin={{ left: -10, right: -6 }}><defs><Grad id="gh" warna={pal.teal} a={.95} /></defs>
          <CartesianGrid strokeDasharray="3 6" vertical={false} /><XAxis dataKey="month" minTickGap={30} {...sumbu(pal.axis)} /><YAxis yAxisId="a" {...sumbu(pal.axis)} /><YAxis yAxisId="b" orientation="right" domain={["auto", "auto"]} {...sumbu(pal.axis)} />
          <Tooltip content={<Tip fmt={(v: number) => v.toFixed(1)} />} cursor={{ fill: "transparent" }} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
          <Bar yAxisId="a" dataKey="rain_mm" name="Hujan (mm)" fill="url(#gh)" radius={[6, 6, 0, 0]} /><Line yAxisId="b" dataKey="temp_c" name="Suhu (°C)" stroke={pal.coral} strokeWidth={2.5} dot={false} activeDot={{ r: 5 }} /></ComposedChart></ResponsiveContainer></Card>
      <Card judul="Korelasi lag: hujan mingguan vs perubahan harga mingguan">
        <p className="sub">Cuaca tidak dipakai dalam prakiraan.</p>
        <div className="tabel"><table><thead><tr><th>Komoditas</th>{[0, 1, 2, 3, 4].map(l => <th key={l}>lag {l}</th>)}</tr></thead>
          <tbody>{w.lag.map(b => <tr key={String(b.komoditas)}><td>{String(b.komoditas)}</td>{[0, 1, 2, 3, 4].map(l => { const c = b[`lag${l}`] as { r: number | null; p: number | null };
            if (c.r == null || c.p == null) return <td key={l} title="Data tidak bervariasi">-</td>;
            return <td key={l} style={{ background: warna(c.r), fontWeight: c.p < .05 ? 800 : 400, outline: c.p < .05 ? `2px solid ${pal.accent}` : "none", outlineOffset: -2 }} title={`p=${c.p}`}>{c.r}</td>; })}</tr>)}</tbody></table></div>
        <p className="sub" style={{ marginTop: 8 }}>Merah = positif, hijau-biru = negatif. Kotak kuning: hubungan yang bermakna.</p></Card>
    </>
  );
}
