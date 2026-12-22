import { useEffect, useState } from "react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, Komoditas, rp, Titik } from "../lib";
import { Grad, rb, sumbu, Tip } from "../charts";
import { Aviso, Card, Kpi, Memuat, Pilih, Seg, Rentang, SEMUA, qRentang } from "../ui";
import { useApp } from "../theme";

type Ring = { id: string; name: string; last: number; last_date: string; avg: number; min: number; max: number; change4w: number | null; volatility: number; rainy_avg: number | null; dry_avg: number | null };

export default function Dashboard({ kom }: { kom: Komoditas[] }) {
  const { pal } = useApp();
  const [rg, setRg] = useState(SEMUA); const [musim, setMusim] = useState(""); const [cid, setCid] = useState(kom[0]?.id ?? ""); const [agg, setAgg] = useState("weekly");
  const [ring, setRing] = useState<Ring[]>([]); const [seri, setSeri] = useState<Titik[] | null>(null); const [err, setErr] = useState("");
  useEffect(() => { const p = new URLSearchParams(qRentang(rg)); setErr(""); if (musim) p.set("musim", musim); api<Ring[]>("/summary?" + p).then(setRing).catch(e => setErr(e.message)); }, [rg, musim]);
  useEffect(() => { setSeri(null); if (cid) api<Titik[]>(`/series?commodity=${cid}&agg=${agg}&${qRentang(rg)}`).then(setSeri).catch(e => setErr(e.message)); }, [cid, agg, rg]);
  const p = ring.find(r => r.id === cid) ?? ring[0];
  const ch = p?.change4w ?? 0;
  return (
    <>
      <Card>
        <Rentang nilai={rg} set={setRg} />
        <div className="row">
          <Seg label="Agregasi" nilai={agg} set={setAgg} opsi={[{ v: "daily", t: "Harian" }, { v: "weekly", t: "Mingguan" }, { v: "monthly", t: "Bulanan" }]} />
          <Pilih label="Komoditas" nilai={cid} set={setCid} opsi={kom.map(k => ({ v: k.id, t: k.name }))} />
          <Pilih label="Musim" nilai={musim} set={setMusim} opsi={[{ v: "", t: "Semua musim" }, { v: "Hujan", t: "Hujan" }, { v: "Kemarau", t: "Kemarau" }]} />
        </div>
      </Card>
      {err && <Aviso jenis="err">{err}</Aviso>}
      {p && <div className="kpis">
        <Kpi label={`Harga terakhir · ${p.last_date}`} nilai={rp(p.last)} ikon="coin" warna={pal.brand} />
        <Kpi label="Rata-rata (sesuai filter)" nilai={rp(p.avg)} ikon="chart" warna={pal.teal} />
        <Kpi label="Perubahan 4 minggu" nilai={p.change4w == null ? "-" : `${ch > 0 ? "▲ +" : ch < 0 ? "▼ " : ""}${ch}%`} ikon="trend" warna={ch > 0 ? pal.coral : pal.accent} kelas={ch > 0 ? "naik" : ch < 0 ? "turun" : ""} />
        <Kpi label="Terendah - tertinggi" nilai={`${rb(p.min)} - ${rb(p.max)}`} ikon="gauge" warna={pal.violet} />
      </div>}
      <Card judul={`Tren harga ${kom.find(k => k.id === cid)?.name ?? ""}`}>
        {!seri ? <Memuat /> : <ResponsiveContainer width="100%" height={320}>
          <AreaChart data={seri} margin={{ left: -8, right: 8, top: 8 }}><defs><Grad id="gT" warna={pal.brand} /></defs>
            <CartesianGrid strokeDasharray="3 6" vertical={false} /><XAxis dataKey="date" minTickGap={50} {...sumbu(pal.axis)} />
            <YAxis {...sumbu(pal.axis)} tickFormatter={rb} domain={["auto", "auto"]} width={48} /><Tooltip content={<Tip />} />
            <Area dataKey="price" name="Harga" stroke={pal.brand} strokeWidth={2.5} fill="url(#gT)" dot={false} activeDot={{ r: 5 }} />
          </AreaChart></ResponsiveContainer>}
      </Card>
      <Card judul="Ringkasan semua komoditas">
        <div className="tabel"><table><thead><tr><th>Komoditas</th><th>Terakhir</th><th>Rata-rata</th><th>4 minggu</th><th>Volatilitas</th><th>Hujan</th><th>Kemarau</th></tr></thead>
          <tbody>{ring.map(r => <tr key={r.id} style={{ cursor: "pointer" }} onClick={() => setCid(r.id)}><td><b>{r.name}</b></td><td>{rp(r.last)}</td><td>{rp(r.avg)}</td>
            <td><span className={"chip " + ((r.change4w ?? 0) > 0 ? "bad" : "")}>{r.change4w ?? "-"}%</span></td><td>{r.volatility}</td><td>{rp(r.rainy_avg)}</td><td>{rp(r.dry_avg)}</td></tr>)}</tbody></table></div>
      </Card>
    </>
  );
}
