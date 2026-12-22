import { Card } from "../ui";

// VITE_POWERBI_URL: tautan "Publish to web" atau sematan (reportEmbed) dari Power BI.
const ISI = String(import.meta.env.VITE_POWERBI_URL ?? "");
const SAH = /^https:\/\/app\.powerbi\.com\/(view|reportEmbed)\?/.test(ISI);
// Pintasan menuju laporan; bila belum diisi, menuju beranda Power BI.
export const TAUTAN_POWERBI = SAH ? ISI : "https://app.powerbi.com/";

// Di Dashboard hanya laporan tersemat; pintasan ada di sidebar.
export default function PowerBI() {
  if (!SAH) return null;
  return (
    <Card judul="Laporan Power BI">
      <iframe title="Laporan Power BI" src={ISI} loading="lazy" allowFullScreen
        sandbox="allow-scripts allow-same-origin allow-popups allow-popups-to-escape-sandbox allow-storage-access-by-user-activation"
        style={{ width: "100%", aspectRatio: "16 / 9", minHeight: 320, border: 0, borderRadius: 12 }} />
    </Card>
  );
}
