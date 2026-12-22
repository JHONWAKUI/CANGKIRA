import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, PolarAngleAxis, PolarGrid, Radar, RadarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, BULAN } from "../lib";
import { sumbu, Tip } from "../charts";
import { Aviso, Card, Kpi, Memuat } from "../ui";
import { useApp } from "../theme";

type P = { month: number; score: number; price_rank: number; spike_rank: number; rain_rank: number; reason: string };
const BL = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split(" ");

export default function Poc() {
  const { pal } = useApp();
  const [p, setP] = useState<P[] | null>(null); const [err, setErr] = useState("");
  useEffect(() => { api<P[]>("/poc").then(setP).catch(e => setErr(e.message)); }, []);
  if (err) return <Aviso jenis="err">{err}</Aviso>;
  if (!p) return <Memuat />;
  const urut = [...p].sort((a, b) => b.score - a.score); const top = urut.slice(0, 3).map(x => x.month); const t1 = urut[0];
  const radar = [{ f: "Indeks harga", v: t1.price_rank }, { f: "Lonjakan", v: t1.spike_rank }, { f: "Musim hujan", v: t1.rain_rank }];
  return (
    <>
      <div className="kpis">
        {urut.slice(0, 3).map((x, i) => <Kpi key={x.month} label={`Prioritas ${i + 1}`} nilai={BL[x.month - 1]} ikon="cal" warna={[pal.coral, pal.accent, pal.teal][i]} />)}
      </div>
      <div className="grid2">
        <Card judul="Skor promosi POC per bulan">
          <ResponsiveContainer width="100%" height={290}><BarChart data={p.map(x => ({ ...x, bulan: BULAN[x.month - 1] }))} margin={{ left: -14 }}>
            <defs><linearGradient id="gtop" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={pal.coral} /><stop offset="100%" stopColor={pal.accent} stopOpacity={.7} /></linearGradient>
              <linearGradient id="gbiasa" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={pal.brand} stopOpacity={.7} /><stop offset="100%" stopColor={pal.brand} stopOpacity={.2} /></linearGradient></defs>
            <CartesianGrid strokeDasharray="3 6" vertical={false} /><XAxis dataKey="bulan" {...sumbu(pal.axis)} /><YAxis domain={[0, 1]} {...sumbu(pal.axis)} />
            <Tooltip content={<Tip fmt={(v: number) => v.toFixed(3)} />} cursor={{ fill: "transparent" }} />
            <Bar dataKey="score" name="Skor" radius={[8, 8, 0, 0]}>{p.map(x => <Cell key={x.month} fill={top.includes(x.month) ? "url(#gtop)" : "url(#gbiasa)"} />)}</Bar></BarChart></ResponsiveContainer></Card>
        <Card judul={`Faktor ${BL[t1.month - 1]}`}>
          <ResponsiveContainer width="100%" height={290}><RadarChart data={radar}><PolarGrid stroke={pal.grid} /><PolarAngleAxis dataKey="f" tick={{ fill: pal.axis, fontSize: 12 }} />
            <Radar dataKey="v" name="Peringkat" stroke={pal.coral} fill={pal.coral} fillOpacity={.3} strokeWidth={2} /><Tooltip content={<Tip fmt={(v: number) => v.toFixed(2)} />} /></RadarChart></ResponsiveContainer></Card>
      </div>
      <Card judul="Alasan tiap bulan"><p className="sub">Dinilai dari harga, lonjakan, dan musim hujan. Bukan ramalan penjualan.</p>
        <div className="tabel"><table><thead><tr><th>Bulan</th><th>Skor</th><th>Harga</th><th>Lonjakan</th><th>Hujan</th><th style={{ textAlign: "left" }}>Alasan</th></tr></thead>
          <tbody>{urut.map(x => <tr key={x.month}><td><b>{BL[x.month - 1]}</b> {top.includes(x.month) && <span className="chip bad">Prioritas</span>}</td><td><b>{x.score}</b></td><td>{x.price_rank}</td><td>{x.spike_rank}</td><td>{x.rain_rank}</td><td style={{ textAlign: "left", whiteSpace: "normal" }}>{x.reason}</td></tr>)}</tbody></table></div></Card>
    </>
  );
}
