import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, rp, Run, Titik, unduhPdf } from "../lib";
import { RunChart, sumbu, Tip } from "../charts";
import { Aviso, Card, Icon, Kosong, Modal, Pilih, Seg } from "../ui";
import { useApp } from "../theme";

type Ev = Pick<Run, "id" | "commodity" | "model" | "horizon" | "data_until" | "evaluation" | "created_at">;
type Ak = { run: number; komoditas: string; titik: number; mape: number };
type Rw = { id: number; commodity_id: string; commodity: string; model: string; horizon: number; mape: number; naive_mape: number; created_at: string };
const NM: Record<string, string> = { naive: "Naive", ridge: "Ridge", gbt: "GBT", gabungan: "Gabungan", musiman: "Musiman" };

export default function Evaluasi() {
  const { pal, toast, konfirmasi } = useApp();
  const [ev, setEv] = useState<Ev[]>([]); const [ak, setAk] = useState<Ak[]>([]); const [rw, setRw] = useState<Rw[]>([]);
  const [k, setK] = useState("4"); const [filt, setFilt] = useState("semua"); const [err, setErr] = useState("");
  const [det, setDet] = useState<{ run: Run; riw: Titik[] } | null>(null); const [banding, setBanding] = useState(false);
  const muat = () => { api<Ev[]>("/evaluation").then(setEv).catch(e => setErr(e.message)); api<Ak[]>("/accuracy").then(setAk); api<Rw[]>("/runs").then(setRw); };
  useEffect(muat, []);
  const lihat = async (r: Rw) => { const run = await api<Run>(`/runs/${r.id}`); const riw = (await api<Titik[]>(`/series?commodity=${r.commodity_id}&agg=weekly`)).slice(-52); setDet({ run, riw }); };
  const hapus = async (r: Rw) => {
    if (!(await konfirmasi({ judul: "Hapus prakiraan ini?", isi: `#${r.id} · ${r.commodity} · ${r.horizon} minggu · ${r.model}. Tindakan ini tidak dapat dibatalkan.`, ok: "Hapus", bahaya: true }))) return;
    await api(`/runs/${r.id}`, { method: "DELETE" }); toast("Prakiraan dihapus."); muat();
  };
  const rata = (m: string, f: "mape" | "mae" | "rmse") => ev.length ? ev.reduce((s, e) => s + e.evaluation.metrik[k][m][f], 0) / ev.length : 0;
  const grafik = Object.keys(NM).map(m => ({ model: NM[m], mape: +rata(m, "mape").toFixed(1) }));
  const real = new Set(ak.map(a => a.run));
  const tampil = rw.filter(r => filt === "semua" || (filt === "real" ? real.has(r.id) : !real.has(r.id)));
  return (
    <>
      {err && <Aviso jenis="err">{err}</Aviso>}
      <Card judul="Perbandingan model (uji mundur 52 minggu)" aksi={<><Seg label="Horizon" nilai={k} set={setK} opsi={[{ v: "4", t: "4 minggu" }, { v: "12", t: "12 minggu" }]} />
        <button className="btn ghost" disabled={!ev.length} onClick={() => setBanding(true)}><Icon n="gauge" />Bandingkan semua model</button></>}>
        {!ev.length ? <Aviso>Belum ada prakiraan. Buat dulu di halaman Prakiraan.</Aviso> : <>
          <ResponsiveContainer width="100%" height={240}><BarChart data={grafik} margin={{ left: -12, top: 10 }}>
            <defs>{pal.series.map((c, i) => <linearGradient key={i} id={`gb${i}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={c} /><stop offset="100%" stopColor={c} stopOpacity={.45} /></linearGradient>)}</defs>
            <CartesianGrid strokeDasharray="3 6" vertical={false} /><XAxis dataKey="model" {...sumbu(pal.axis)} /><YAxis {...sumbu(pal.axis)} unit="%" />
            <Tooltip content={<Tip fmt={(v: number) => v + "%"} />} cursor={{ fill: "transparent" }} />
            <Bar dataKey="mape" name="MAPE rata-rata" radius={[10, 10, 0, 0]} fill="url(#gb0)" label={{ position: "top", fontSize: 11, fill: pal.axis }} /></BarChart></ResponsiveContainer>
          <p className="sub">MAPE adalah rata-rata galat. Makin kecil makin baik.</p></>}
      </Card>
      <Card judul="Prakiraan vs aktual (realisasi)">
        {ak.length ? <div className="tabel"><table><thead><tr><th>Prakiraan</th><th>Komoditas</th><th>Titik aktual</th><th>MAPE %</th></tr></thead><tbody>{ak.map(a => <tr key={a.run}><td>#{a.run}</td><td>{a.komoditas}</td><td>{a.titik}</td><td>{a.mape}</td></tr>)}</tbody></table></div>
          : <Kosong>Belum ada data aktual setelah tanggal prakiraan. Impor data terbaru untuk mengisi tabel ini.</Kosong>}
      </Card>
      <Card judul="Prakiraan tersimpan" aksi={<Seg label="Filter" nilai={filt} set={setFilt} opsi={[{ v: "semua", t: "Semua" }, { v: "real", t: "Sudah terealisasi" }, { v: "tunggu", t: "Menunggu data" }]} />}>
        {!tampil.length ? <Kosong>Tidak ada prakiraan.</Kosong> : <div className="tabel"><table><thead><tr><th>#</th><th>Komoditas</th><th>Model</th><th>Horizon</th><th>MAPE</th><th>Naive</th><th>Dibuat</th><th /></tr></thead>
          <tbody>{tampil.map(r => <tr key={r.id}><td>{r.id}</td><td><b>{r.commodity}</b></td><td>{r.model}</td><td>{r.horizon} mg</td>
            <td><span className={"chip " + (r.mape < 10 ? "" : r.mape < 20 ? "warn" : "bad")}>{r.mape}%</span></td><td>{r.naive_mape}%</td><td>{r.created_at.slice(0, 16)}</td>
            <td className="acts"><button className="btn ghost sm" onClick={() => lihat(r)}><Icon n="eye" />Lihat</button><button className="btn danger sm" onClick={() => hapus(r)}><Icon n="trash" />Hapus</button></td></tr>)}</tbody></table></div>}
      </Card>
      {det && <Modal judul={`Prakiraan #${det.run.id} · ${det.run.commodity}`} tutup={() => setDet(null)}>
        <div className="row"><span className="chip">{det.run.horizon} minggu</span><span className="chip teal">{det.run.model}</span><span className="chip warn">MAPE {det.run.mape}%</span><span className="chip violet">Naive {det.run.naive_mape}%</span></div>
        <RunChart run={det.run} riw={det.riw} tinggi={280} />
        <div className="tabel" style={{ maxHeight: 220 }}><table><thead><tr><th>Minggu</th><th>Perkiraan</th><th>Bawah</th><th>Atas</th></tr></thead><tbody>{det.run.results.map(r => <tr key={r.step}><td>{r.date}</td><td><b>{rp(r.yhat)}</b></td><td>{rp(r.low)}</td><td>{rp(r.high)}</td></tr>)}</tbody></table></div>
        <div className="aksi"><button className="btn ghost" onClick={() => unduhPdf(det.run.id).catch(e => toast(e.message, "err"))}><Icon n="pdf" />Unduh PDF</button><button className="btn" onClick={() => setDet(null)}>Tutup</button></div></Modal>}
      {banding && <Modal judul={`Semua model · horizon ${k} minggu`} tutup={() => setBanding(false)}>
        <div className="tabel" style={{ marginTop: 10 }}><table><thead><tr><th>Komoditas</th>{Object.values(NM).map(n => <th key={n}>{n} MAPE %</th>)}</tr></thead>
          <tbody>{ev.map(e => { const v = Object.keys(NM).map(m => e.evaluation.metrik[k][m].mape); const min = Math.min(...v);
            return <tr key={e.id}><td>{e.commodity}</td>{v.map((x, i) => <td key={i} className={x === min ? "sig" : ""}>{x}</td>)}</tr>; })}
            <tr><td><b>Rata-rata</b></td>{Object.keys(NM).map(m => <td key={m}><b>{rata(m, "mape").toFixed(1)}</b></td>)}</tr>
            <tr><td>MAE rata-rata</td>{Object.keys(NM).map(m => <td key={m}>{rp(rata(m, "mae"))}</td>)}</tr><tr><td>RMSE rata-rata</td>{Object.keys(NM).map(m => <td key={m}>{rp(rata(m, "rmse"))}</td>)}</tr></tbody></table></div>
        <p className="sub">Sel kuning = model terbaik per komoditas.</p><div className="aksi"><button className="btn" onClick={() => setBanding(false)}>Tutup</button></div></Modal>}
    </>
  );
}
