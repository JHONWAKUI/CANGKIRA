import { useCallback, useEffect, useState } from "react";
import { api, Komoditas, rp, Run, Titik, unduhPdf } from "../lib";
import { RunChart } from "../charts";
import { Aviso, Card, Icon, Kpi, Pilih, Seg } from "../ui";
import { useApp } from "../theme";

type RunRing = { id: number; model: string; horizon: number };
const MODEL = [{ v: "gabungan", t: "Gabungan (disarankan)" }, { v: "naive", t: "Naive" }, { v: "ridge", t: "Ridge" }, { v: "gbt", t: "GBT" }];

export default function Prakiraan({ kom, admin }: { kom: Komoditas[]; admin: boolean }) {
  const { pal, toast, konfirmasi } = useApp();
  const [cid, setCid] = useState(kom[0]?.id ?? ""); const [hz, setHz] = useState(12); const [model, setModel] = useState("gabungan");
  const [run, setRun] = useState<Run | null>(null); const [riw, setRiw] = useState<Titik[]>([]);
  const [tgl, setTgl] = useState(""); const [batas, setBatas] = useState({ dari: "", sampai: "" });
  useEffect(() => { api<typeof batas>("/status").then(setBatas).catch(() => { /* tanpa batas */ }); }, []);
  // model butuh minimal 110 minggu data
  const awalTgl = batas.dari ? new Date(Date.parse(batas.dari) + 111 * 7 * 864e5).toISOString().slice(0, 10) : "";
  const [msg, setMsg] = useState(""); const [err, setErr] = useState(""); const [sibuk, setSibuk] = useState(false);
  const muat = useCallback(async () => {
    setErr(""); setRun(null);
    try {
      const cocok = (await api<RunRing[]>(`/runs?commodity=${cid}${tgl ? `&sampai=${tgl}` : ""}`)).find(r => r.horizon === hz && r.model === model);
      if (cocok) setRun(await api<Run>(`/runs/${cocok.id}`));
      setRiw((await api<Titik[]>(`/series?commodity=${cid}&agg=weekly${tgl ? `&end=${tgl}` : ""}`)).slice(-52));
    } catch (e) { setErr((e as Error).message); }
  }, [cid, hz, model, tgl]);
  useEffect(() => { muat(); }, [muat]);
  const buat = async (semua: boolean) => {
    if (!(await konfirmasi({ judul: semua ? "Latih semua komoditas?" : "Buat prakiraan baru?", isi: `Pelatihan memakan waktu ±15 detik per komoditas${semua ? " (6 komoditas ±90 detik)" : ""}. Hasil lama dengan pengaturan sama tetap tersimpan di Evaluasi.`, ok: "Mulai" }))) return;
    setSibuk(true); setErr(""); setMsg("Melatih model, mohon tunggu...");
    try {
      const { job } = await api<{ job: string }>("/forecast/start", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ commodity_ids: semua ? undefined : [cid], model, horizon: hz, sampai: tgl || undefined }) });
      for (;;) {
        await new Promise(r => setTimeout(r, 2000));
        const j = await api<{ status: string; message: string }>(`/forecast/job/${job}`); setMsg(j.message);
        if (j.status === "gagal") throw new Error(j.message);
        if (j.status === "selesai") break;
      }
      setMsg(""); await muat(); toast("Prakiraan selesai.");
    } catch (e) { setErr((e as Error).message); setMsg(""); }
    setSibuk(false);
  };
  let ringkas = ""; let u = 0;
  if (run && riw.length) {
    const awal = riw[riw.length - 1].price, akhir = run.results[run.results.length - 1].yhat; u = (akhir / awal - 1) * 100;
    ringkas = `${run.commodity} ${Math.abs(u) < 5 ? "cenderung stabil" : u > 0 ? "cenderung naik" : "cenderung turun"} (${u > 0 ? "+" : ""}${u.toFixed(1)}% dalam ${run.horizon} minggu), keyakinan ${run.mape < 8 ? "tinggi" : run.mape < 15 ? "sedang" : "rendah"}.`;
  }
  return (
    <>
      <Card judul="Pengaturan prakiraan">
        <div className="row">
          <Seg label="Horizon" nilai={hz} set={setHz} opsi={[{ v: 4, t: "4 minggu" }, { v: 12, t: "12 minggu" }]} />
          <Pilih label="Komoditas" nilai={cid} set={setCid} opsi={kom.map(k => ({ v: k.id, t: k.name }))} />
          <Pilih label="Model" nilai={model} set={setModel} opsi={MODEL} />
          <label className="f">Data sampai tanggal<input type="date" min={awalTgl} max={batas.sampai} defaultValue={tgl} disabled={sibuk}
            onClick={e => { try { e.currentTarget.showPicker(); } catch { /* peramban lama */ } }}
            onChange={e => { if (!e.target.value || e.target.validity.valid) setTgl(e.target.value); }} /></label>
          <span style={{ flex: 1 }} />
          {admin && <button className="btn ghost" disabled={sibuk} onClick={() => buat(true)}>Prakiraan semua komoditas</button>}
          {admin && <button className="btn" disabled={sibuk} onClick={() => buat(false)}><Icon n="play" />{sibuk ? "Memproses..." : "Terapkan"}</button>}
          {run && <button className="btn ghost" onClick={() => unduhPdf(run.id).catch(e => toast(e.message, "err"))}><Icon n="pdf" />Unduh PDF</button>}
        </div>
        {msg && <Aviso>{msg}</Aviso>}{err && <Aviso jenis="err">{err}</Aviso>}
        {!run && !err && !msg && <Aviso>Belum ada prakiraan untuk kombinasi ini.{admin ? " Klik Terapkan." : " Minta Admin data membuatnya."}</Aviso>}
      </Card>
      {run && <>
        <Card><h3 style={{ margin: "0 0 12px" }}>{ringkas}</h3>
          <div className="kpis" style={{ margin: 0 }}>
            <Kpi label="Data sampai" nilai={run.data_until} ikon="cal" warna={pal.teal} />
            <Kpi label={`Galat uji ${run.horizon} minggu (MAPE)`} nilai={`${run.mape}%`} ikon="gauge" warna={pal.coral} />
            <Kpi label="Pembanding Naive" nilai={`${run.naive_mape}%`} ikon="chart" warna={pal.violet} />
            <Kpi label="Perubahan prakiraan" nilai={`${u > 0 ? "+" : ""}${u.toFixed(1)}%`} ikon="trend" warna={u > 0 ? pal.coral : pal.brand} kelas={u > 0 ? "naik" : "turun"} /></div></Card>
      </>}
      <Card judul="Grafik prakiraan"><RunChart run={run} riw={riw} />
        <p className="sub">Area oranye adalah rentang perkiraan (80%). Harga eceran pasar, bukan harga petani.</p></Card>
      {run && <Card judul="Tabel prakiraan"><div className="tabel"><table><thead><tr><th>Minggu</th><th>Perkiraan</th><th>Bawah</th><th>Atas</th></tr></thead>
        <tbody>{run.results.map(r => <tr key={r.step}><td>{r.date}</td><td><b>{rp(r.yhat)}</b></td><td>{rp(r.low)}</td><td>{rp(r.high)}</td></tr>)}</tbody></table></div></Card>}
    </>
  );
}
