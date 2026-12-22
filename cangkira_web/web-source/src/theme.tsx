import { createContext, ReactNode, useCallback, useContext, useEffect, useRef, useState } from "react";

export type Pal = { series: string[]; grid: string; axis: string; brand: string; accent: string; teal: string; coral: string; violet: string; surface: string };
const TERANG: Pal = { series: ["#5a8a72", "#d6a865", "#6aa6a4", "#cf8a76", "#9389bd", "#7d9cc0"], grid: "#e5e1d6", axis: "#6b7a70", brand: "#5a8a72", accent: "#d6a865", teal: "#6aa6a4", coral: "#cf8a76", violet: "#9389bd", surface: "#fff" };
const GELAP: Pal = { series: ["#86bda2", "#d9bb84", "#85bcb7", "#d69e8d", "#aca3cc", "#93b0d0"], grid: "#24372c", axis: "#8fa597", brand: "#86bda2", accent: "#d9bb84", teal: "#85bcb7", coral: "#d69e8d", violet: "#aca3cc", surface: "#121e17" };

type Konfirm = { judul: string; isi: string; ok: string; bahaya?: boolean };
type Ctx = { dark: boolean; toggle: () => void; pal: Pal; toast: (m: string, jenis?: "" | "err") => void; konfirmasi: (k: Konfirm) => Promise<boolean> };
const C = createContext<Ctx>(null as unknown as Ctx);
export const useApp = () => useContext(C);

export function Provider({ children }: { children: ReactNode }) {
  const [dark, setDark] = useState(document.documentElement.dataset.theme === "dark");
  const [toasts, setToasts] = useState<{ id: number; m: string; j: string }[]>([]);
  const [kf, setKf] = useState<(Konfirm & { selesai: (v: boolean) => void }) | null>(null);
  const n = useRef(0);
  useEffect(() => { document.documentElement.dataset.theme = dark ? "dark" : "light"; try { localStorage.setItem("cangkira-tema", dark ? "dark" : "light"); } catch { /* abaikan */ } }, [dark]);
  const toast = useCallback((m: string, j: "" | "err" = "") => { const id = ++n.current; setToasts(t => [...t, { id, m, j }]); setTimeout(() => setToasts(t => t.filter(x => x.id !== id)), 4000); }, []);
  const konfirmasi = useCallback((k: Konfirm) => new Promise<boolean>(res => setKf({ ...k, selesai: v => { setKf(null); res(v); } })), []);
  return (
    <C.Provider value={{ dark, toggle: () => setDark(d => !d), pal: dark ? GELAP : TERANG, toast, konfirmasi }}>
      {children}
      <div className="toasts" aria-live="polite">{toasts.map(t => <div key={t.id} className={"toast " + t.j}>{t.m}</div>)}</div>
      {kf && <div className="overlay" onClick={() => kf.selesai(false)}><div className="modal kecil" role="alertdialog" aria-modal="true" onClick={e => e.stopPropagation()}>
        <h2>{kf.judul}</h2><p className="sub">{kf.isi}</p>
        <div className="aksi"><button className="btn ghost" onClick={() => kf.selesai(false)}>Batal</button>
          <button className={"btn " + (kf.bahaya ? "solid-danger" : "")} autoFocus onClick={() => kf.selesai(true)}>{kf.ok}</button></div></div></div>}
    </C.Provider>
  );
}
