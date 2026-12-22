import { Area, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { rp, Run, Titik } from "./lib";
import { useApp } from "./theme";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export function Tip({ active, payload, label, fmt }: any) {
  if (!active || !payload?.length) return null;
  return (
    <div className="tip"><b>{label}</b>
      {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
      {payload.filter((p: any) => p.value != null && p.name !== "Rentang 80%").map((p: any, i: number) => (
        <div key={i}><i style={{ background: p.color || p.fill || p.stroke }} />{p.name}: <b style={{ display: "inline" }}>{(fmt ?? rp)(p.value)}</b></div>))}
    </div>
  );
}
export const sumbu = (axis: string) => ({ stroke: axis, fontSize: 11, tickLine: false, axisLine: false });
export const Grad = ({ id, warna, a = .35 }: { id: string; warna: string; a?: number }) => (
  <linearGradient id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={warna} stopOpacity={a} /><stop offset="100%" stopColor={warna} stopOpacity={0} /></linearGradient>
);
export const rb = (v: number) => `${Math.round(v / 1000)}rb`;

export function RunChart({ run, riw, tinggi = 340 }: { run: Run | null; riw: Titik[]; tinggi?: number }) {
  const { pal } = useApp();
  const last = riw[riw.length - 1];
  const data = !run ? riw.map(x => ({ date: x.date, aktual: x.price })) : [
    ...riw.map((x, i) => i === riw.length - 1 ? { date: x.date, aktual: x.price, yhat: x.price, band: [x.price, x.price] } : { date: x.date, aktual: x.price }),
    ...run.results.map(r => ({ date: r.date, yhat: r.yhat, band: [r.low, r.high] }))];
  return (
    <ResponsiveContainer width="100%" height={tinggi}>
      <ComposedChart data={data} margin={{ left: -8, right: 8, top: 8 }}>
        <defs><Grad id="gAk" warna={pal.brand} /><Grad id="gBand" warna={pal.accent} a={.4} /></defs>
        <CartesianGrid strokeDasharray="3 6" vertical={false} />
        <XAxis dataKey="date" minTickGap={46} {...sumbu(pal.axis)} />
        <YAxis {...sumbu(pal.axis)} tickFormatter={rb} domain={["auto", "auto"]} width={48} />
        <Tooltip content={<Tip />} /><Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
        <Area dataKey="band" name="Rentang 80%" stroke="none" fill="url(#gBand)" />
        <Area dataKey="aktual" name="Harga mingguan" stroke={pal.brand} strokeWidth={2.5} fill="url(#gAk)" dot={false} activeDot={{ r: 5 }} />
        <Line dataKey="yhat" name="Prakiraan" stroke={pal.accent} strokeWidth={2.5} strokeDasharray="7 5" dot={false} activeDot={{ r: 5 }} />
        {last && null}
      </ComposedChart>
    </ResponsiveContainer>
  );
}
