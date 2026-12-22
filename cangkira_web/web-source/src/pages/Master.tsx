import { useState } from "react";
import { api, Komoditas } from "../lib";
import { Card, Icon, Kosong, Modal } from "../ui";
import { useApp } from "../theme";

export default function Master({ kom, onUbah }: { kom: Komoditas[]; onUbah: () => Promise<void> }) {
  const { toast } = useApp();
  const [ed, setEd] = useState<Komoditas | null>(null); const [nama, setNama] = useState(""); const [grp, setGrp] = useState("Cabai"); const [cari, setCari] = useState("");
  const buka = (k: Komoditas) => { setEd(k); setNama(k.name); setGrp(k.group_name); };
  const simpan = async () => {
    try { await api(`/commodities/${ed!.id}`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name: nama, group_name: grp }) }); await onUbah(); setEd(null); toast("Master data tersimpan."); }
    catch (e) { toast((e as Error).message, "err"); }
  };
  const tampil = kom.filter(k => k.name.toLowerCase().includes(cari.toLowerCase()));
  return (
    <>
      <Card judul="Master komoditas" aksi={<input placeholder="Cari komoditas..." value={cari} onChange={e => setCari(e.target.value)} aria-label="Cari" />}>
        {!tampil.length ? <Kosong>Tidak ada komoditas.</Kosong> : <div className="tabel tumpuk"><table><thead><tr><th>ID</th><th>Nama tampilan</th><th>Kelompok</th><th /></tr></thead>
          <tbody>{tampil.map(k => <tr key={k.id}><td><code>{k.id}</code></td><td><b>{k.name}</b></td><td><span className={"chip " + (k.group_name === "Cabai" ? "bad" : "violet")}>{k.group_name}</span></td>
            <td className="acts"><button className="btn ghost sm" onClick={() => buka(k)}><Icon n="edit" />Ubah</button></td></tr>)}</tbody></table></div>}
      </Card>
      {ed && <Modal judul="Ubah komoditas" tutup={() => setEd(null)}>
        <div className="row" style={{ flexDirection: "column", alignItems: "stretch" }}>
          <label className="f">Nama tampilan<input value={nama} onChange={e => setNama(e.target.value)} /></label>
          <label className="f">Kelompok<select value={grp} onChange={e => setGrp(e.target.value)}><option>Cabai</option><option>Bawang</option></select></label></div>
        <div className="aksi"><button className="btn ghost" onClick={() => setEd(null)}>Batal</button><button className="btn" disabled={!nama.trim()} onClick={simpan}>Simpan</button></div></Modal>}
    </>
  );
}
