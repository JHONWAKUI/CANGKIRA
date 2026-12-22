"""Pembuat laporan PDF prakiraan untuk rapat kelompok tani (ReportLab + Matplotlib)."""
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

HIJAU = colors.HexColor("#14532D")


def rp(v):
    return "Rp" + f"{int(round(v)):,}".replace(",", ".")


def grafik(riwayat, hasil):
    fig, ax = plt.subplots(figsize=(7.2, 3.2), dpi=150)
    ax.plot([r["date"] for r in riwayat], [r["price"] for r in riwayat], color="#14532D", lw=1.8, label="Harga mingguan")
    x = [riwayat[-1]["date"]] + [h["date"] for h in hasil]
    ax.plot(x, [riwayat[-1]["price"]] + [h["yhat"] for h in hasil], "--", color="#D97706", lw=1.8, label="Prakiraan")
    ax.fill_between(x[1:], [h["low"] for h in hasil], [h["high"] for h in hasil], color="#D97706", alpha=.2, label="Rentang 80%")
    ax.set_xticks(ax.get_xticks()[::max(1, len(ax.get_xticks()) // 8)])
    ax.tick_params(labelsize=7)
    ax.yaxis.set_major_formatter(lambda v, _: f"{int(v / 1000)} rb")
    ax.legend(fontsize=7, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.autofmt_xdate()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


def buat_pdf(run, nama_komoditas, riwayat, hasil, evaluasi, poc):
    out = io.BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                            title=f"Prakiraan {nama_komoditas}", author="CANGKIRA")
    s = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=s["Title"], textColor=HIJAU, fontSize=20, alignment=0)
    h2 = ParagraphStyle("h2", parent=s["Heading2"], textColor=HIJAU, fontSize=13)
    n = s["BodyText"]
    awal, akhir = riwayat[-1]["price"], hasil[-1]["yhat"]
    ubah = (akhir / awal - 1) * 100
    arah = "cenderung stabil" if abs(ubah) < 5 else "cenderung naik" if ubah > 0 else "cenderung turun"
    el = [Paragraph("CANGKIRA · Laporan Prakiraan Harga", h1),
          Paragraph(f"<b>{nama_komoditas}</b> · horizon {run['horizon']} minggu · model {run['model']} · "
                    f"data sampai {run['data_until']} · dibuat {run.get('created_at', '')}", n), Spacer(1, 8),
          Paragraph("Ringkasan", h2),
          Paragraph(f"Harga mingguan terakhir {rp(awal)}. Pada minggu ke-{run['horizon']} harga diperkirakan {rp(akhir)} "
                    f"({ubah:+.1f}%), sehingga harga <b>{arah}</b>. Rata-rata galat uji mundur {run['mape']}% "
                    f"(pembanding Naive {run['naive_mape']}%). Gunakan rentang, bukan satu angka.", n),
          Spacer(1, 6), Image(grafik(riwayat, hasil), width=16.5 * cm, height=7.3 * cm), Paragraph("Tabel prakiraan", h2)]
    t = Table([["Minggu", "Perkiraan", "Bawah", "Atas"]] + [[h["date"], rp(h["yhat"]), rp(h["low"]), rp(h["high"])] for h in hasil],
              repeatRows=1, colWidths=[4 * cm, 4 * cm, 4 * cm, 4 * cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), HIJAU), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                           ("GRID", (0, 0), (-1, -1), .25, colors.HexColor("#9BB59F")), ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                           ("FONTSIZE", (0, 0), (-1, -1), 8.5)]))
    el += [t, Paragraph("Akurasi model (uji mundur 52 minggu)", h2)]
    nm = {"naive": "Naive", "ridge": "Ridge", "gbt": "GBT", "gabungan": "Gabungan", "musiman": "Musiman naive"}
    k = "4" if run["horizon"] <= 4 else "12"
    e = evaluasi["metrik"][k]
    t2 = Table([["Model", "MAPE %", "MAE", "RMSE"]] + [[nm[m], e[m]["mape"], rp(e[m]["mae"]), rp(e[m]["rmse"])] for m in nm],
               colWidths=[5 * cm, 3 * cm, 4 * cm, 4 * cm])
    t2.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), HIJAU), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                            ("GRID", (0, 0), (-1, -1), .25, colors.HexColor("#9BB59F")), ("FONTSIZE", (0, 0), (-1, -1), 8.5)]))
    el.append(t2)
    if poc:
        top = sorted(poc, key=lambda x: -x["score"])[:3]
        bl = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
        el += [Paragraph("Kalender promosi POC", h2),
               Paragraph("Bulan prioritas: " + ", ".join(f"{bl[x['month'] - 1]} (skor {x['score']})" for x in top) +
                         ". Skor adalah aturan penilaian dari indeks harga, lonjakan, dan musim hujan, bukan ramalan penjualan.", n)]
    el += [Spacer(1, 10), Paragraph("<i>Catatan: harga bersumber dari data pasar (tingkat pedagang eceran), bukan harga petani di desa. "
                                    "Prakiraan adalah perkiraan statistik dan bukan jaminan.</i>", n)]
    doc.build(el)
    return out.getvalue()
