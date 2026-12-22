import { useCallback, useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import awal from "../bigdata.json";
import { rb, sumbu, Tip } from "../charts";
import { api, rp } from "../lib";
import { Card } from "../ui";
import { useApp } from "../theme";


type Tugas = { id: string; nama: string; ket: string; kurang: string; status?: string; detik?: number };
type Info = { pesan: string; hasil: typeof awal | null; tugas: Tugas[] };

export default function BigData({ admin }: { admin: boolean }) {
  const { pal, toast } = useApp();
  const [info, setInfo] = useState<Info | null>(null); const [pilih, setPilih] = useState(""); const [log, setLog] = useState("");
  const muat = useCallback(() => api<Info>("/bigdata").then(setInfo).catch(e => toast(e.message, "err")), [toast]);
  useEffect(() => { muat(); }, [muat]);
  const sibuk = !!info?.tugas.some(t => t.status === "berjalan");
  const lihat = useCallback((id: string) => api<{ log: string }>(`/bigdata/${id}/log`).then(r => setLog(r.log)).catch(() => setLog("")), []);
  useEffect(() => {
    if (!sibuk) { if (pilih) lihat(pilih); return; }
    const t = setInterval(() => { muat(); if (pilih) lihat(pilih); }, 2000);
    return () => clearInterval(t);
  }, [sibuk, pilih, muat, lihat]);
  const jalankan = async (id: string) => {
    try { await api(`/bigdata/${id}`, { method: "POST" }); setPilih(id); setLog(""); await muat(); }
    catch (e) { toast((e as Error).message, "err"); }
  };
  const d = info?.hasil ?? awal;
  const kom = d.sql.map(x => x.komoditas);
  return (
    <>
      {admin && info && !info.pesan && <Card judul="Jalankan proses">
        <div className="tabel tumpuk"><table><thead><tr><th>Proses</th><th>Keterangan</th><th>Status</th><th /></tr></thead>
          <tbody>{info.tugas.map(t => <tr key={t.id}><td><b>{t.nama}</b></td><td>{t.kurang || t.ket}</td>
            <td>{t.status ? <span className={"chip " + (t.status === "gagal" ? "bad" : t.status === "berjalan" ? "warn" : "")}>{t.status}{t.detik ? ` · ${t.detik} dtk` : ""}</span> : "-"}</td>
            <td className="acts"><button className="btn sm" disabled={sibuk || !!t.kurang} onClick={() => jalankan(t.id)}>Jalankan</button> <button className="btn ghost sm" onClick={() => setPilih(t.id)}>Log</button></td></tr>)}</tbody></table></div>
        {pilih && <pre className="log">{log || "Menunggu keluaran..."}</pre>}
      </Card>}
      <Card judul="MapReduce: rata-rata harga bulanan">
        <ResponsiveContainer width="100%" height={310}><LineChart data={d.mapreduce} margin={{ left: -8 }}><CartesianGrid strokeDasharray="3 6" vertical={false} />
          <XAxis dataKey="bulan" minTickGap={30} {...sumbu(pal.axis)} /><YAxis {...sumbu(pal.axis)} tickFormatter={rb} /><Tooltip content={<Tip />} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
          {kom.map((k, i) => <Line key={k} dataKey={k} stroke={pal.series[i % 6]} strokeWidth={2} dot={false} />)}</LineChart></ResponsiveContainer>
      </Card>
      <Card judul="Spark SQL: ringkasan per komoditas">
        <div className="tabel"><table><thead><tr><th>Komoditas</th><th>Hari</th><th>Rata-rata</th><th>Terendah</th><th>Tertinggi</th></tr></thead>
          <tbody>{d.sql.map(x => <tr key={x.komoditas}><td>{x.komoditas}</td><td>{x.hari}</td><td>{rp(x.rata)}</td><td>{rp(x.min)}</td><td>{rp(x.maks)}</td></tr>)}</tbody></table></div>
      </Card>
      <Card judul="Spark MLlib: galat model (MAPE %)"><p className="sub">Diuji pada 4 titik saja.</p>
        <ResponsiveContainer width="100%" height={270}><BarChart data={d.model} margin={{ left: -16 }}><CartesianGrid strokeDasharray="3 6" vertical={false} />
          <XAxis dataKey="model" {...sumbu(pal.axis)} /><YAxis {...sumbu(pal.axis)} /><Tooltip content={<Tip fmt={(v: number) => v + "%"} />} cursor={{ fill: "transparent" }} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
          <Bar dataKey="4_minggu" name="4 minggu" fill={pal.brand} radius={[6, 6, 0, 0]} /><Bar dataKey="12_minggu" name="12 minggu" fill={pal.accent} radius={[6, 6, 0, 0]} /></BarChart></ResponsiveContainer>
      </Card>
      <Card judul="Pipeline end-to-end: prakiraan Spark">
        <div className="tabel"><table><thead><tr><th>Komoditas</th><th>Tanggal</th><th>Prakiraan</th></tr></thead>
          <tbody>{d.ramal.map(x => <tr key={x.komoditas + x.tanggal}><td>{x.komoditas}</td><td>{x.tanggal}</td><td>{rp(x.yhat)}</td></tr>)}</tbody></table></div>
      </Card>
    </>
  );
}
