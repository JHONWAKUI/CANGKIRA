import { useEffect, useState } from "react";
import { api } from "./lib";
import { ReactNode } from "react";

const P: Record<string, string> = {
  dash: "M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8V11h-8v10zm0-18v6h8V3h-8z",
  upload: "M12 16V4m0 0L7 9m5-5l5 5M4 20h16",
  box: "M21 8l-9-5-9 5v8l9 5 9-5V8zM3 8l9 5 9-5M12 13v8",
  chart: "M4 19V5M4 19h16M8 15l4-4 3 3 5-6",
  gauge: "M12 14l4-5M3 18a9 9 0 1118 0",
  sun: "M12 4V2m0 20v-2M4 12H2m20 0h-2M6 6L4.6 4.6M19.4 19.4L18 18M6 18l-1.4 1.4M19.4 4.6L18 6M12 8a4 4 0 100 8 4 4 0 000-8z",
  moon: "M21 13A9 9 0 1111 3a7 7 0 0010 10z",
  menu: "M4 6h16M4 12h16M4 18h16",
  trash: "M4 7h16M10 11v6m4-6v6M6 7l1 13h10l1-13M9 7V4h6v3",
  eye: "M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zm10 3a3 3 0 100-6 3 3 0 000 6z",
  pdf: "M7 3h8l4 4v14H7V3zm8 0v4h4M10 13h6m-6 4h6",
  play: "M8 5v14l11-7L8 5z", x: "M6 6l12 12M18 6L6 18", check: "M5 13l4 4L19 7",
  cloud: "M7 18a4 4 0 010-8 5 5 0 019.6-1A4.5 4.5 0 0117 18H7z", leaf: "M5 19c0-9 5-14 15-14 0 10-5 15-14 15M5 19l7-7",
  map: "M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2zm0 0v14m6-12v14", cal: "M4 7h16v13H4V7zm0-3v3m16-3v3M8 3v4m8-4v4M4 11h16",
  coin: "M12 3a9 9 0 100 18 9 9 0 000-18zm0 5v8m-2.5-6h4a1.5 1.5 0 010 3h-3a1.5 1.5 0 000 3h4", trend: "M3 17l6-6 4 4 8-8m0 0h-5m5 0v5",
  edit: "M4 20h4L19 9l-4-4L4 16v4zm9-13l4 4", warn: "M12 4l10 17H2L12 4zm0 6v5m0 3v.01",
};
export const Icon = ({ n }: { n: string }) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={P[n] ?? P.dash} /></svg>
);

export const Card = ({ judul, aksi, children }: { judul?: string; aksi?: ReactNode; children: ReactNode }) => (
  <section className="card">
    {(judul || aksi) && <div className="row" style={{ justifyContent: "space-between", margin: "0 0 6px" }}><h2 style={{ margin: 0 }}>{judul}</h2><div className="row" style={{ margin: 0 }}>{aksi}</div></div>}
    {children}
  </section>
);
export const Aviso = ({ jenis = "", children }: { jenis?: "" | "err" | "ok"; children: ReactNode }) => <div className={"aviso " + jenis} role="status">{children}</div>;
export const Kpi = ({ label, nilai, ikon, warna, kelas = "" }: { label: string; nilai: string; ikon: string; warna: string; kelas?: string }) => (
  <div className="kpi" style={{ ["--k" as string]: warna }}><span className="ic"><Icon n={ikon} /></span><small>{label}</small><b className={kelas}>{nilai}</b></div>
);
export function Seg<T extends string | number>({ nilai, set, opsi, label }: { nilai: T; set: (v: T) => void; opsi: { v: T; t: string }[]; label: string }) {
  return <div className="seg" role="tablist" aria-label={label}>{opsi.map(o => <button key={String(o.v)} className={o.v === nilai ? "on" : ""} onClick={() => set(o.v)}>{o.t}</button>)}</div>;
}
export function Pilih<T extends string | number>({ nilai, set, opsi, label }: { nilai: T; set: (v: T) => void; opsi: { v: T; t: string }[]; label: string }) {
  return (
    <label className="f">{label}<select value={nilai} onChange={e => set((typeof nilai === "number" ? Number(e.target.value) : e.target.value) as T)}>
      {opsi.map(o => <option key={String(o.v)} value={o.v}>{o.t}</option>)}</select></label>
  );
}
export const Modal = ({ judul, tutup, children }: { judul: string; tutup: () => void; children: ReactNode }) => (
  <div className="overlay" onClick={tutup}><div className="modal" role="dialog" aria-modal="true" onClick={e => e.stopPropagation()}>
    <div className="row" style={{ justifyContent: "space-between", margin: 0 }}><h2>{judul}</h2><button className="icon-btn" aria-label="Tutup" onClick={tutup}><Icon n="x" /></button></div>{children}</div></div>
);
export const Kosong = ({ children }: { children: ReactNode }) => <p className="sub" style={{ textAlign: "center", padding: 20 }}>{children}</p>;
export const Memuat = () => <div className="skel" aria-label="Memuat" />;

export type Rg = { dari: string; sampai: string };
export const SEMUA: Rg = { dari: "", sampai: "" };
export const qRentang = (r: Rg) => new URLSearchParams({ ...(r.dari && { start: r.dari }), ...(r.sampai && { end: r.sampai }) }).toString();

export function Rentang({ nilai, set }: { nilai: Rg; set: (r: Rg) => void }) {
  const [batas, setBatas] = useState<Rg>(SEMUA);
  useEffect(() => { api<Rg>("/status").then(setBatas).catch(() => { /* tanpa batas */ }); }, []);
  const mulai = (hari: number) => batas.sampai ? new Date(Date.parse(batas.sampai) - hari * 864e5).toISOString().slice(0, 10) : "";
  const cepat = (hari: number) => set({ dari: mulai(hari), sampai: batas.sampai });
  const aktif = (hari: number) => batas.sampai && nilai.sampai === batas.sampai && nilai.dari === mulai(hari) ? "on" : "";
  const input = (k: keyof Rg, label: string) => (
    <label className="f">{label}<input type="date" key={nilai[k]} defaultValue={nilai[k]}
      min={k === "sampai" && nilai.dari ? nilai.dari : batas.dari} max={k === "dari" && nilai.sampai ? nilai.sampai : batas.sampai}
      onClick={e => { try { e.currentTarget.showPicker(); } catch { /* peramban lama */ } }}
      onChange={e => { const v = e.target.value; if (!v || (e.target.validity.valid)) set({ ...nilai, [k]: v }); }} /></label>);
  return (
    <div className="row">{input("dari", "Dari tanggal")}{input("sampai", "Sampai tanggal")}
      <div className="seg" role="group" aria-label="Rentang cepat">
        <button className={aktif(91)} disabled={!batas.sampai} onClick={() => cepat(91)}>3 bulan</button><button className={aktif(183)} disabled={!batas.sampai} onClick={() => cepat(183)}>6 bulan</button>
        <button className={aktif(365)} disabled={!batas.sampai} onClick={() => cepat(365)}>1 tahun</button><button className={!nilai.dari && !nilai.sampai ? "on" : ""} onClick={() => set(SEMUA)}>Semua</button>
      </div></div>);
}
