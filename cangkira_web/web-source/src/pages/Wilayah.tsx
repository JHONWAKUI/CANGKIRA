import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../lib";
import { sumbu, Tip } from "../charts";
import { Aviso, Card, Kpi, Memuat } from "../ui";
import { useApp } from "../theme";

type W = { sumber: { nama: string; periode: string; url: string }[]; profil: { data_type: string; region: string; value: number; unit: string; note: string }[]; panen: { commodity: string; metric: string; unit: string; year: number; value: number | null }[]; hujan_bulanan: { date: string; rainy_days: number; rainfall_mm: number }[] };
const LAHAN: Record<string, string> = { "paddy field": "Sawah", "dry land": "Lahan kering", "wet land": "Lahan basah", forest: "Hutan", "public facilities": "Fasilitas umum", "other/barren/sand": "Lainnya/tanah kosong/pasir" };
const f1 = (v: number) => v.toLocaleString("id-ID");

export default function Wilayah() {
  const { pal } = useApp();
  const [w, setW] = useState<W | null>(null); const [err, setErr] = useState("");
  useEffect(() => { api<W>("/region").then(setW).catch(e => setErr(e.message)); }, []);
  if (err) return <Aviso jenis="err">{err}</Aviso>;
  if (!w) return <Memuat />;
  const luas = w.profil.find(p => p.data_type === "area"); const desa = w.profil.filter(p => p.data_type === "village_area");
  const lahan = w.profil.filter(p => p.data_type === "land_use").map(p => ({ name: LAHAN[p.note] ?? p.note, value: p.value }));
  const metrik = (m: string) => { const k = [...new Set(w.panen.filter(p => p.metric === m).map(p => p.commodity))]; const th = [...new Set(w.panen.map(p => p.year))].sort();
    return { k, data: th.map(y => Object.fromEntries([["tahun", y], ...k.map(c => [c, w.panen.find(p => p.metric === m && p.commodity === c && p.year === y)?.value ?? null])])) }; };
  const lp = metrik("harvested_area"), pr = metrik("production");
  const garis = (m: ReturnType<typeof metrik>) => <ResponsiveContainer width="100%" height={270}><LineChart data={m.data} margin={{ left: -6 }}><CartesianGrid strokeDasharray="3 6" vertical={false} /><XAxis dataKey="tahun" {...sumbu(pal.axis)} /><YAxis {...sumbu(pal.axis)} />
    <Tooltip content={<Tip fmt={f1} />} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />{m.k.map((c, i) => <Line key={c} dataKey={c} stroke={pal.series[i % 6]} connectNulls strokeWidth={2.5} dot={{ r: 3 }} activeDot={{ r: 6 }} />)}</LineChart></ResponsiveContainer>;
  const cabai = w.panen.filter(p => p.metric === "harvested_area" && p.commodity.startsWith("Cabai"));
  const jenis = new Set(cabai.map(p => p.commodity)).size;
  const total = [...new Set(cabai.map(p => p.year))].sort().map(y => ({ y, n: cabai.filter(p => p.year === y && p.value != null) }))
    .filter(x => x.n.length === jenis).map(x => ({ tahun: x.y, ha: x.n.reduce((s, p) => s + (p.value ?? 0), 0) }));
  const awal = total[0], akhir = total[total.length - 1];
  return (
    <>
      <div className="kpis">
        <Kpi label="Luas wilayah" nilai={luas ? `${luas.value} km²` : "-"} ikon="map" warna={pal.brand} />
        <Kpi label="Jumlah desa" nilai={String(w.profil.find(p => p.data_type === "village_count")?.value ?? "-")} ikon="box" warna={pal.accent} />
        <Kpi label="Curah hujan resmi 2023" nilai={`${f1(Math.round(w.hujan_bulanan.reduce((s, h) => s + h.rainfall_mm, 0)))} mm`} ikon="cloud" warna={pal.teal} /></div>
      {akhir && <Card judul="Kaitan dengan POC">
        <p>Luas panen cabai {akhir.tahun}: <b>{f1(akhir.ha)} ha</b>{awal !== akhir && <> ({akhir.ha < awal.ha ? "turun" : "naik"} {Math.abs(Math.round((akhir.ha / awal.ha - 1) * 100))}% dari {f1(awal.ha)} ha pada {awal.tahun})</>}. Luas ini gambaran lahan calon pemakai POC, bukan perkiraan kebutuhan pupuk.</p>
        <p className="sub">Luas panen bawang tidak tercatat pada data wilayah ini.</p>
      </Card>}
      <div className="grid2">
        <Card judul="Luas per desa (km²)"><ResponsiveContainer width="100%" height={280}><BarChart data={desa} margin={{ left: -10 }}><CartesianGrid strokeDasharray="3 6" vertical={false} /><XAxis dataKey="region" {...sumbu(pal.axis)} interval={0} fontSize={10} /><YAxis {...sumbu(pal.axis)} />
          <Tooltip content={<Tip fmt={f1} />} cursor={{ fill: "transparent" }} /><Bar dataKey="value" name="km²" radius={[8, 8, 0, 0]}>{desa.map((_, i) => <Cell key={i} fill={pal.series[i % 6]} />)}</Bar></BarChart></ResponsiveContainer></Card>
        <Card judul="Penggunaan lahan (ha)"><ResponsiveContainer width="100%" height={280}><PieChart><Pie data={lahan} dataKey="value" nameKey="name" innerRadius={55} outerRadius={95} paddingAngle={3} stroke="none">{lahan.map((_, i) => <Cell key={i} fill={pal.series[i % 6]} />)}</Pie>
          <Tooltip content={<Tip fmt={f1} />} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} /></PieChart></ResponsiveContainer></Card></div>
      <Card judul="Luas panen (ha)">{garis(lp)}</Card>
      <Card judul="Produksi (kuintal)">{garis(pr)}<p className="sub">Data tingkat kecamatan. Tahun kosong berarti tidak dilaporkan.</p></Card>
      <Card judul="Hujan bulanan resmi 2023"><ResponsiveContainer width="100%" height={260}><BarChart data={w.hujan_bulanan} margin={{ left: -10 }}><CartesianGrid strokeDasharray="3 6" vertical={false} /><XAxis dataKey="date" {...sumbu(pal.axis)} tickFormatter={(v: string) => v.slice(5, 7)} /><YAxis {...sumbu(pal.axis)} />
        <Tooltip content={<Tip fmt={f1} />} cursor={{ fill: "transparent" }} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} /><Bar dataKey="rainfall_mm" name="Curah hujan (mm)" fill={pal.teal} radius={[6, 6, 0, 0]} /><Bar dataKey="rainy_days" name="Hari hujan" fill={pal.accent} radius={[6, 6, 0, 0]} /></BarChart></ResponsiveContainer></Card>
      <Card judul="Sumber data">
        <ul>{w.sumber.map(x => <li key={x.url}><a href={x.url} target="_blank" rel="noreferrer">{x.nama}</a>{x.periode !== "profile" && ` (data ${x.periode})`}</li>)}</ul>
      </Card>
    </>
  );
}
