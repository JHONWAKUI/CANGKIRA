import { Card } from "../ui";

// VITE_DATASTUDIO_URL: alamat sematan (File > Embed report) atau alamat biasa laporan.
const ISI = String(import.meta.env.VITE_DATASTUDIO_URL ?? "");
const SAH = /^https:\/\/(lookerstudio|datastudio)\.google\.com\//.test(ISI);
// Pintasan menuju laporan; bila belum diisi, menuju beranda Data Studio.
export const TAUTAN_STUDIO = SAH ? ISI.replace("/embed/", "/") : "https://datastudio.google.com/";

// Di Dashboard hanya laporan tersemat; pintasan ada di sidebar.
export default function DataStudio() {
  if (!SAH || !ISI.includes("/embed/")) return null;
  return (
    <Card judul="Laporan Data Studio">
      <iframe title="Laporan Data Studio" src={ISI} loading="lazy" allowFullScreen
        sandbox="allow-scripts allow-same-origin allow-popups allow-popups-to-escape-sandbox allow-storage-access-by-user-activation"
        style={{ width: "100%", aspectRatio: "16 / 9", minHeight: 320, border: 0, borderRadius: 12 }} />
    </Card>
  );
}
