import { createClient } from "@supabase/supabase-js";

export const ENGINE: string = import.meta.env.VITE_ENGINE_URL || "";
const URL_SB = import.meta.env.VITE_SUPABASE_URL as string | undefined;
const KEY_SB = import.meta.env.VITE_SUPABASE_ANON_KEY as string | undefined;
export const supabase = URL_SB && KEY_SB ? createClient(URL_SB, KEY_SB) : null;

let token = "";
export const setToken = (t: string) => { token = t; };

export async function api<T>(path: string, opt: RequestInit = {}): Promise<T> {
  const h = new Headers(opt.headers);
  if (token) h.set("Authorization", "Bearer " + token);
  const r = await fetch(ENGINE + "/api" + path, { ...opt, headers: h });
  if (!r.ok) {
    if (r.status === 401 && sessionStorage.getItem("cangkira-token")) { sessionStorage.removeItem("cangkira-token"); location.reload(); }
    const j = await r.json().catch(() => ({}));
    throw new Error(j.detail || `Galat ${r.status}`);
  }
  return r.json() as Promise<T>;
}

export async function unduhPdf(rid: number) {
  const h = new Headers();
  if (token) h.set("Authorization", "Bearer " + token);
  const r = await fetch(`${ENGINE}/api/report/${rid}`, { headers: h });
  if (!r.ok) throw new Error("PDF gagal dibuat.");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(await r.blob());
  a.download = `prakiraan_${rid}.pdf`;
  a.click();
}

export const rp = (v?: number | null) => (v == null ? "-" : "Rp" + Math.round(v).toLocaleString("id-ID"));
export const BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];
export const WARNA = ["#47705c", "#5f9a72", "#d6a865", "#c9776f", "#9389bd", "#6aa6a4"];

export type Komoditas = { id: string; name: string; group_name: string };
export type Status = { sampai: string; dari: string; n: number; umur_hari: number | null; usang: boolean };
export type Titik = { date: string; price: number };
export type Hasil = { step: number; date: string; yhat: number; low: number; high: number };
export type Metrik = Record<string, { mape: number; mae: number; rmse: number }>;
export type Run = {
  id: number; commodity_id: string; commodity: string; model: string; horizon: number; data_until: string;
  mape: number; mae: number; rmse: number; naive_mape: number; created_at: string;
  evaluation: { metrik: Record<string, Metrik>; titik_uji: number }; results: Hasil[];
};
export type Peran = { id: string; email: string; role: "admin" | "pengurus" };
