import { useEffect, useState } from "react";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, BULAN } from "../lib";
import { Grad, rb, sumbu, Tip } from "../charts";
import { Aviso, Card, Memuat, Rentang, SEMUA, qRentang } from "../ui";
import { useApp } from "../theme";

type Baris = Record<string, number>;
type Ring = { name: string; volatility: number; rainy_avg: number | null; dry_avg: number | null };

export default function Eksplorasi() {
  const { pal } = useApp();
  const [e, setE] = useState<{ pola_bulanan: Baris[]; lonjakan: Baris[]; catatan: string } | null>(null); const [r, setR] = useState<Ring[]>([]); const [err, setErr] = useState("");
  const [rg, setRg] = useState(SEMUA);
  useEffect(() => { setE(null); setErr(""); const q = qRentang(rg); api<typeof e>("/explore?" + q).then(setE).catch(x => setErr(x.message)); api<Ring[]>("/summary?" + q).then(setR).catch(() => setR([])); }, [rg]);
  const filter = <Card><Rentang nilai={rg} set={setRg} /></Card>;
  if (err) return <>{filter}<Aviso jenis="err">{err}</Aviso></>;
  if (!e) return <>{filter}<Memuat /></>;
  const nama = Object.keys(e.pola_bulanan[0]).filter(k => k !== "month");
  const pola = e.pola_bulanan.map(b => ({ ...b, bulan: BULAN[b.month - 1] })); const lon = e.lonjakan.map(b => ({ ...b, bulan: BULAN[b.month - 1] }));
  const maxV = Math.max(...r.map(x => x.volatility));
  return (
    <>
      {filter}
      <Card judul="Pola bulanan (indeks harga)"><p className="sub">Indeks 100 = rata-rata tahun itu.</p>
        <ResponsiveContainer width="100%" height={310}><AreaChart data={pola} margin={{ left: -10 }}>
          <defs>{nama.map((n, i) => <Grad key={n} id={`gp${i}`} warna={pal.series[i % 6]} a={.18} />)}</defs>
          <CartesianGrid strokeDasharray="3 6" vertical={false} /><XAxis dataKey="bulan" {...sumbu(pal.axis)} /><YAxis {...sumbu(pal.axis)} domain={["auto", "auto"]} /><Tooltip content={<Tip fmt={(v: number) => v.toFixed(1)} />} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
          {nama.map((n, i) => <Area key={n} dataKey={n} stroke={pal.series[i % 6]} strokeWidth={2.4} fill={`url(#gp${i})`} dot={false} activeDot={{ r: 5 }} />)}</AreaChart></ResponsiveContainer></Card>
      <Card judul="Kalender lonjakan harga"><p className="sub">Peluang terjadi kenaikan harga yang tajam.</p>
        <ResponsiveContainer width="100%" height={290}><BarChart data={lon} margin={{ left: -10 }}><CartesianGrid strokeDasharray="3 6" vertical={false} /><XAxis dataKey="bulan" {...sumbu(pal.axis)} /><YAxis {...sumbu(pal.axis)} tickFormatter={v => Math.round(v * 100) + "%"} />
          <Tooltip content={<Tip fmt={(v: number) => Math.round(v * 100) + "%"} />} cursor={{ fill: "transparent" }} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
          {nama.map((n, i) => <Bar key={n} dataKey={n} fill={pal.series[i % 6]} radius={[5, 5, 0, 0]} />)}</BarChart></ResponsiveContainer></Card>
      <div className="grid2">
        <Card judul="Hujan vs kemarau (rata-rata harga)"><ResponsiveContainer width="100%" height={290}><BarChart data={r} margin={{ left: -6 }}><CartesianGrid strokeDasharray="3 6" vertical={false} />
          <XAxis dataKey="name" {...sumbu(pal.axis)} interval={0} tickFormatter={(v: string) => v.split(" ").slice(-1)[0]} /><YAxis {...sumbu(pal.axis)} tickFormatter={rb} /><Tooltip content={<Tip />} cursor={{ fill: "transparent" }} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
          <Bar dataKey="rainy_avg" name="Hujan" fill={pal.teal} radius={[6, 6, 0, 0]} /><Bar dataKey="dry_avg" name="Kemarau" fill={pal.accent} radius={[6, 6, 0, 0]} /></BarChart></ResponsiveContainer></Card>
        <Card judul="Volatilitas"><p className="sub">Makin tinggi, harga makin naik-turun.</p>
          {[...r].sort((a, b) => b.volatility - a.volatility).map((x, i) => <div key={x.name} style={{ marginBottom: 11 }}><div className="row" style={{ justifyContent: "space-between", margin: "0 0 3px" }}><span>{x.name}</span><b>{x.volatility}</b></div>
            <div className="bar"><i style={{ width: `${(x.volatility / maxV) * 100}%`, background: pal.series[i % 6] }} /></div></div>)}</Card>
      </div>
    </>
  );
}
