import { useEffect, useState } from "react";
import { api, setToken, supabase, Komoditas, Peran, Status } from "./lib";
import { Aviso, Card, Icon } from "./ui";
import { useApp } from "./theme";
import Dashboard from "./pages/Dashboard";
import ImportPage from "./pages/ImportPage";
import Master from "./pages/Master";
import Eksplorasi from "./pages/Eksplorasi";
import Analisis from "./pages/Analisis";
import Statistik from "./pages/Statistik";
import DataStudio, { TAUTAN_STUDIO } from "./pages/DataStudio";
import Cuaca from "./pages/Cuaca";
import Prakiraan from "./pages/Prakiraan";
import Poc from "./pages/Poc";
import Evaluasi from "./pages/Evaluasi";
import Wilayah from "./pages/Wilayah";
import BigData from "./pages/BigData";

const MENU = [
  { g: "Utama", items: [
    { id: "dashboard", t: "Dashboard", s: "Ringkasan harga semua komoditas", i: "dash", a: false },
    { id: "impor", t: "Impor Data", s: "Tambahkan data harga dan cuaca terbaru", i: "upload", a: true },
    { id: "master", t: "Master Data", s: "Komoditas dan penamaannya", i: "box", a: true }] },
  { g: "Analisis", items: [
    { id: "analisis", t: "Temuan Q1–Q4", s: "Hasil analisis proyek", i: "trend", a: false },
    { id: "statistik", t: "Statistik & EDA", s: "Statistik deskriptif dan uji", i: "gauge", a: false },
    { id: "eksplorasi", t: "Eksplorasi", s: "Pola musim, lonjakan, dan volatilitas", i: "trend", a: false },
    { id: "cuaca", t: "Cuaca", s: "Hujan, suhu, dan hubungannya dengan harga", i: "cloud", a: false },
    { id: "poc", t: "Kalender POC", s: "Bulan terbaik promosi pupuk organik cair", i: "cal", a: false }] },
  { g: "Prakiraan", items: [
    { id: "prakiraan", t: "Prakiraan", s: "Perkiraan harga 4 dan 12 minggu ke depan", i: "chart", a: false },
    { id: "evaluasi", t: "Evaluasi", s: "Bandingkan model dan prakiraan dengan kenyataan", i: "gauge", a: true }] },
  { g: "Big Data", items: [{ id: "bigdata", t: "Big Data", s: "Jalankan dan lihat hasil MapReduce, Spark, dan MLlib", i: "box", a: false }] },
  { g: "Wilayah", items: [{ id: "wilayah", t: "Profil Wilayah", s: "Kapanewon Cangkringan dalam angka", i: "map", a: false }] },
];

function Masuk({ lokal, selesai }: { lokal: boolean; selesai: (token: string) => Promise<void> }) {
  const [email, setEmail] = useState(""); const [sandi, setSandi] = useState(""); const [err, setErr] = useState("");
  const [sibuk, setSibuk] = useState(false);
  const kirim = async (e: React.FormEvent) => {
    e.preventDefault(); setErr(""); setSibuk(true);
    try {
      if (lokal) {
        const r = await api<{ token: string }>("/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password: sandi }) });
        await selesai(r.token);
      } else {
        const { data, error } = await supabase!.auth.signInWithPassword({ email, password: sandi });
        if (error) throw new Error("Email atau kata sandi salah.");
        await selesai(data.session.access_token);
      }
    } catch (x) { setErr((x as Error).message); }
    setSibuk(false);
  };
  return (
    <div className="login">
      <div className="login-merek">
        <div className="login-logo"><img src="/ikon.svg" width="112" height="112" alt="" /><div><h1>CANGKIRA</h1><span>Sistem prakiraan harga cabai dan bawang</span></div></div>
        <p>Perkiraan harga yang terukur untuk keputusan tani yang lebih tepat.</p>
      </div>
      <div className="login-isi"><form onSubmit={kirim}>
        <h2>Selamat datang</h2><p>Masuk untuk melihat prakiraan harga</p>
        <label>Email<input type="email" autoComplete="username" value={email} onChange={e => setEmail(e.target.value)} required /></label>
        <label>Kata sandi<input type="password" autoComplete="current-password" value={sandi} onChange={e => setSandi(e.target.value)} required /></label>
        {err && <Aviso jenis="err">{err}</Aviso>}
        <button disabled={sibuk}>{sibuk ? "Memeriksa..." : "Masuk"}</button>
      </form></div>
    </div>
  );
}

export default function App() {
  const { dark, toggle, konfirmasi } = useApp();
  const [lokal, setLokal] = useState(false);
  const [siap, setSiap] = useState(false); const [wajib, setWajib] = useState(false); const [masuk, setMasuk] = useState(false);
  const [saya, setSaya] = useState<Peran | null>(null); const [tab, setTab] = useState("dashboard"); const [buka, setBuka] = useState(false);
  const [kom, setKom] = useState<Komoditas[]>([]); const [st, setSt] = useState<Status | null>(null); const [err, setErr] = useState("");

  const muatKom = async () => setKom(await api<Komoditas[]>("/commodities"));
  const muat = async () => {
    try { setSaya(await api<Peran>("/me")); await muatKom(); setSt(await api<Status>("/status")); setMasuk(true); }
    catch (e) { setErr((e as Error).message); }
  };
  useEffect(() => {
    (async () => {
      try {
        const h = await api<{ login: boolean; mode: string }>("/health"); setWajib(h.login); setLokal(h.mode === "lokal");
        if (!h.login) await muat();
        else if (h.mode === "lokal") { const t = sessionStorage.getItem("cangkira-token"); if (t) { setToken(t); await muat(); } }
        else if (supabase) { const { data } = await supabase.auth.getSession(); if (data.session) { setToken(data.session.access_token); await muat(); } }
        else setErr("Mode login aktif, tetapi VITE_SUPABASE_URL dan VITE_SUPABASE_ANON_KEY belum diisi.");
      } catch { setErr("Engine tidak dapat dihubungi. Pastikan engine berjalan."); }
      setSiap(true);
    })();
    supabase?.auth.onAuthStateChange((_e, s) => { if (s) setToken(s.access_token); });
  }, []);

  if (!siap) return <div className="masuk"><div className="skel" /></div>;
  const keluar = async () => {
    if (!(await konfirmasi({ judul: "Keluar dari CANGKIRA?", isi: "Anda perlu masuk lagi untuk membuka data.", ok: "Keluar" }))) return;
    if (lokal) await api("/logout", { method: "POST" }).catch(() => { /* sesi sudah habis */ }); else await supabase?.auth.signOut();
    sessionStorage.removeItem("cangkira-token"); location.reload();
  };
  if (wajib && !masuk && (lokal || supabase)) return <Masuk lokal={lokal} selesai={async t => { setToken(t); if (lokal) sessionStorage.setItem("cangkira-token", t); await muat(); }} />;
  if (!masuk) return <div className="masuk"><Aviso jenis="err">{err || "Tidak bisa masuk."}</Aviso></div>;

  const admin = saya?.role === "admin";
  const semua = MENU.flatMap(g => g.items); const cur = semua.find(x => x.id === tab) ?? semua[0];
  const pilih = (id: string) => { setTab(id); setBuka(false); window.scrollTo(0, 0); };
  return (
    <div className="shell">
      <aside className={"side" + (buka ? " buka" : "")}>
        <div className="brand"><img src="/ikon.svg" width="34" height="34" alt="" /><b>CANG<i>KIRA</i></b></div>
        {MENU.map(g => { const it = g.items.filter(x => admin || !x.a); return it.length ? (
          <div key={g.g}><div className="grp">{g.g}</div>{it.map(x => <button key={x.id} className={"nav" + (tab === x.id ? " on" : "")} onClick={() => pilih(x.id)}><Icon n={x.i} />{x.t}</button>)}</div>) : null; })}
        <button className="nav" onClick={() => window.open(TAUTAN_STUDIO, "_blank", "noopener")}><Icon n="trend" />Data Studio ↗</button>
        <div className="spacer" />
        <div className="who">{saya?.email}<br /><span className="chip warn" style={{ marginTop: 4 }}>{admin ? "Admin data" : "Pengurus"}</span></div>
        {wajib && <button className="nav" onClick={keluar}><Icon n="x" />Keluar</button>}
      </aside>
      <div className="main" onClick={() => buka && setBuka(false)}>
        <header className="top">
          <button className="icon-btn burger" aria-label="Menu" onClick={e => { e.stopPropagation(); setBuka(true); }}><Icon n="menu" /></button>
          <div><h1>{cur.t}</h1></div><span className="sp" />
          <button className="icon-btn" aria-label={dark ? "Mode terang" : "Mode gelap"} title={dark ? "Mode terang" : "Mode gelap"} onClick={toggle}><Icon n={dark ? "sun" : "moon"} /></button>
        </header>
        <div className="page" key={tab}>
          {st?.usang && <Aviso>Data harga terakhir {st.sampai}. Tambahkan data terbaru sebelum dipakai mengambil keputusan.</Aviso>}
          {tab === "dashboard" && <><Dashboard kom={kom} /><DataStudio /></>}
          {tab === "impor" && <ImportPage onSelesai={async () => setSt(await api<Status>("/status"))} />}
          {tab === "master" && <Master kom={kom} onUbah={muatKom} />}
          {tab === "analisis" && <Analisis />}
          {tab === "statistik" && <Statistik />}
          {tab === "eksplorasi" && <Eksplorasi />}
          {tab === "cuaca" && <Cuaca />}
          {tab === "poc" && <Poc />}
          {tab === "prakiraan" && <Prakiraan kom={kom} admin={admin} />}
          {tab === "evaluasi" && <Evaluasi />}
          {tab === "wilayah" && <Wilayah />}
          {tab === "bigdata" && <BigData admin={admin} />}
        </div>
      </div>
    </div>
  );
}
