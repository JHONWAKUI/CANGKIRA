import { DragEvent, useEffect, useRef, useState } from "react";
import { api } from "../lib";
import { Aviso, Card, Icon, Kosong, Modal } from "../ui";
import { useApp } from "../theme";

type Rw = { id: number; filename: string; total_rows: number; price_rows: number; missing_price: number; date_from: string; date_to: string; note: string; imported_by: string; imported_at: string };
type Lap = { baris: number; baris_harga: number; harga_kosong: number; dari: string; sampai: string; komoditas: string[]; dikali_1000: boolean };
type St = { sampai: string; dari: string; n: number };

export default function ImportPage({ onSelesai }: { onSelesai: () => void }) {
  const { toast, konfirmasi } = useApp();
  const ref = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null); const [over, setOver] = useState(false);
  const [lap, setLap] = useState<Lap | null>(null); const [err, setErr] = useState(""); const [sibuk, setSibuk] = useState(false);
  const [rw, setRw] = useState<Rw[]>([]); const [st, setSt] = useState<St | null>(null); const [lihat, setLihat] = useState<Rw | null>(null);
  const muat = () => { api<Rw[]>("/imports").then(setRw).catch(e => setErr(e.message)); api<St>("/status").then(setSt); };
  useEffect(muat, []);
  const pilih = (f?: File | null) => { setErr(""); setLap(null); if (f && !/\.(xlsx|csv)$/i.test(f.name)) { setErr("Format harus .xlsx atau .csv."); return; } setFile(f ?? null); };
  const jatuh = (e: DragEvent) => { e.preventDefault(); setOver(false); pilih(e.dataTransfer.files[0]); };
  const unggah = async () => {
    if (!file) return;
    if (!(await konfirmasi({ judul: "Unggah berkas ini?", isi: `${file.name} (${(file.size / 1024).toFixed(0)} KB). Harga pada tanggal yang sama akan diperbarui, bukan digandakan.`, ok: "Ya, unggah" }))) return;
    setSibuk(true); setErr(""); setLap(null);
    try {
      const f = new FormData(); f.append("file", file);
      const r = await api<{ laporan: Lap }>("/import", { method: "POST", body: f });
      setLap(r.laporan); setFile(null); if (ref.current) ref.current.value = ""; muat(); onSelesai(); toast("Data berhasil diimpor.");
    } catch (e) { setErr((e as Error).message); toast("Impor ditolak.", "err"); }
    setSibuk(false);
  };
  return (
    <>
      <Card judul="Data saat ini">
        {st && <p style={{ margin: 0 }}><b>{st.n.toLocaleString("id-ID")}</b> harga tersimpan · <span className="chip">{st.dari} → {st.sampai}</span></p>}
        <p className="sub" style={{ marginTop: 8 }}>Wajib ada kolom <code>Tanggal</code> (tidak boleh ganda) dan <code>Harga_&lt;komoditas&gt;</code>. Ikuti format template.</p>
        <a className="btn" href="/template_data_harga.xlsx" download>Unduh template Excel</a>
      </Card>
      <Card judul="1. Pilih berkas">
        <div className={"drop" + (over ? " over" : "") + (file ? " has" : "")} onClick={() => ref.current?.click()} onDragOver={e => { e.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)} onDrop={jatuh} role="button" tabIndex={0} onKeyDown={e => e.key === "Enter" && ref.current?.click()}>
          <Icon n="upload" />
          {file ? <p style={{ margin: "8px 0 0" }}><b>{file.name}</b><br /><span className="sub">{(file.size / 1024).toFixed(0)} KB · siap diunggah</span></p>
            : <p style={{ margin: "8px 0 0" }}><b>Seret berkas ke sini</b> atau klik untuk memilih<br /><span className="sub">Excel (.xlsx) atau CSV, maks. 5 MB</span></p>}
          <input ref={ref} type="file" accept=".xlsx,.csv" hidden aria-label="Pilih berkas" onChange={e => pilih(e.target.files?.[0])} />
        </div>
      </Card>
      <Card judul="2. Unggah" aksi={<>
        <button className="btn ghost" disabled={!file || sibuk} onClick={() => { setFile(null); setErr(""); if (ref.current) ref.current.value = ""; }}>Kosongkan</button>
        <button className="btn" disabled={!file || sibuk} onClick={unggah}><Icon n="upload" />{sibuk ? "Mengunggah..." : "Unggah berkas"}</button></>}>
        {err && <Aviso jenis="err">{err}</Aviso>}
        {lap && <Aviso jenis="ok">Berhasil: {lap.baris} baris ({lap.dari} s.d. {lap.sampai}), {lap.baris_harga} harga tersimpan, {lap.harga_kosong} sel kosong. Komoditas: {lap.komoditas.join(", ")}.{lap.dikali_1000 ? " Harga dikali 1.000." : ""} Buat prakiraan baru di halaman Prakiraan.</Aviso>}
        {!err && !lap && <p className="sub" style={{ margin: 0 }}>{file ? "Klik Unggah berkas. Anda akan diminta konfirmasi." : "Pilih berkas lebih dulu."}</p>}
      </Card>
      <Card judul="Riwayat impor">
        {!rw.length ? <Kosong>Belum ada impor.</Kosong> : <div className="tabel"><table><thead><tr><th>Waktu</th><th>Berkas</th><th>Periode</th><th>Harga</th><th>Kosong</th><th /></tr></thead>
          <tbody>{rw.map(r => <tr key={r.id}><td>{r.imported_at.slice(0, 16)}</td><td>{r.filename}</td><td>{r.date_from} → {r.date_to}</td><td>{r.price_rows}</td><td>{r.missing_price}</td>
            <td className="acts"><button className="btn ghost sm" onClick={() => setLihat(r)}><Icon n="eye" />Lihat</button></td></tr>)}</tbody></table></div>}
      </Card>
      {lihat && <Modal judul="Detail impor" tutup={() => setLihat(null)}>
        <div className="tabel" style={{ marginTop: 10 }}><table><tbody>
          {([["Berkas", lihat.filename], ["Diimpor oleh", lihat.imported_by], ["Waktu", lihat.imported_at], ["Periode data", `${lihat.date_from} → ${lihat.date_to}`], ["Jumlah baris", lihat.total_rows], ["Harga tersimpan", lihat.price_rows], ["Sel harga kosong", lihat.missing_price], ["Catatan", lihat.note || "-"]] as [string, string | number][]).map(([k, v]) => <tr key={k}><td>{k}</td><td style={{ textAlign: "left" }}><b>{v}</b></td></tr>)}</tbody></table></div>
        <div className="aksi"><button className="btn ghost" onClick={() => setLihat(null)}>Tutup</button></div></Modal>}
    </>
  );
}
