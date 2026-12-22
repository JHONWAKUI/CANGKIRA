"""Membuat ulang powerbi/CANGKIRA.pbip (data awal tertanam). Jalankan: python scripts/buat_pbip.py"""
import base64, json, os, sys, zlib
from pathlib import Path
AKAR = Path(__file__).resolve().parents[1]
os.environ["DATABASE_URL"] = "sqlite:////tmp/pbip_seed.db"
sys.path.insert(0, str(AKAR / "engine"))
import db, main
db.init_db(); main.muat_seed()
rows = [list(r.values()) for r in db.q("""select p.date, c.name, p.price_rp, w.season, w.temp_c, w.humidity_pct, w.rain_mm
  from prices p join commodities c on c.id=p.commodity_id left join weather_daily w on w.date=p.date order by p.date, c.name""")]
for r in rows: r[0] = str(r[0])[:10]
z = zlib.compressobj(9, zlib.DEFLATED, -15)
b64 = base64.b64encode(z.compress(json.dumps(rows, separators=(",", ":")).encode()) + z.flush()).decode()

OUT = AKAR / "powerbi"; R = OUT / "CANGKIRA.Report"; M = OUT / "CANGKIRA.SemanticModel"
S = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
def tulis(p, o):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, indent=2, ensure_ascii=False), encoding="utf-8")

kol = [("tanggal","dateTime","type date"),("komoditas","string","type text"),("harga_rp","int64","Int64.Type"),("musim","string","type text"),
       ("suhu_c","double","type number"),("kelembapan","double","type number"),("hujan_mm","double","type number")]
m = ["let", "  Nama = {%s}," % ", ".join(f'"{k[0]}"' for k in kol),
     f'  Contoh = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("{b64}", BinaryEncoding.Base64), Compression.Deflate)), Nama),',
     '  Sumber = if Server = null or Server = "" then Contoh else PostgreSQL.Database(Server, "postgres", [Query="select * from laporan.harga"]),',
     '  Tipe = Table.TransformColumnTypes(Sumber, {%s}, "en-US")' % ", ".join(f'{{"{k[0]}", {k[2]}}}' for k in kol), "in", "  Tipe"]
rata = "AVERAGE(harga[harga_rp])"
def semua(x): return f"CALCULATE({x}, REMOVEFILTERS(harga[musim]))"
rp = '"Rp"#,0'
ukuran = [
 ("Rata-rata", rata, rp), ("Terendah", "MIN(harga[harga_rp])", rp), ("Tertinggi", "MAX(harga[harga_rp])", rp),
 ("Terakhir", f"VAR t = {semua('LASTNONBLANK(harga[tanggal], ' + semua(rata) + ')')} RETURN CALCULATE({rata}, REMOVEFILTERS(harga[musim]), harga[tanggal] = t)", rp),
 ("Perubahan 4 minggu", f"VAR t = {semua('MAX(harga[minggu])')} VAR a = CALCULATE({rata}, REMOVEFILTERS(harga[musim], harga[tanggal]), harga[minggu] = t) VAR b = CALCULATE({rata}, REMOVEFILTERS(harga[musim], harga[tanggal]), harga[minggu] = t - 28) RETURN DIVIDE(a - b, b)", "0.0%"),
 ("Volatilitas", f"STDEVX.P(ADDCOLUMNS(CALCULATETABLE(VALUES(harga[minggu]), REMOVEFILTERS(harga[musim])), \"r\", VAR w = harga[minggu] VAR a = CALCULATE({rata}, REMOVEFILTERS(harga[musim])) VAR b = CALCULATE({rata}, REMOVEFILTERS(harga[musim], harga[tanggal], harga[minggu]), harga[minggu] = w - 7) RETURN IF(NOT ISBLANK(a) && NOT ISBLANK(b), LN(a / b))), [r])", "0.000"),
 ("Hujan", f'CALCULATE({rata}, harga[musim] = "Hujan")', rp), ("Kemarau", f'CALCULATE({rata}, harga[musim] = "Kemarau")', rp)]
kolom = [{"name": n, "dataType": t, "sourceColumn": n, "summarizeBy": "none", **({"formatString": "dd/MM/yyyy"} if n == "tanggal" else {})} for n, t, _ in kol]
kolom.append({"type": "calculated", "name": "minggu", "dataType": "dateTime", "expression": "harga[tanggal] - WEEKDAY(harga[tanggal], 2) + 7", "formatString": "dd/MM/yyyy", "summarizeBy": "none"})
tulis(M / "model.bim", {"compatibilityLevel": 1567, "model": {"culture": "id-ID", "defaultPowerBIDataSourceVersion": "powerBI_V3",
  "expressions": [{"name": "Server", "kind": "m", "expression": '"" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=false]'}],
  "tables": [{"name": "harga", "columns": kolom, "measures": [{"name": n, "expression": e, "formatString": f} for n, e, f in ukuran],
    "partitions": [{"name": "harga", "mode": "import", "source": {"type": "m", "expression": m}}]}]}})
tulis(M / "definition.pbism", {"version": "4.0", "settings": {}})
tulis(OUT / "CANGKIRA.pbip", {"version": "1.0", "artifacts": [{"report": {"path": "CANGKIRA.Report"}}], "settings": {"enableAutoRecovery": True}})
tulis(R / "definition.pbir", {"version": "4.0", "datasetReference": {"byPath": {"path": "../CANGKIRA.SemanticModel"}}})
D = R / "definition"
tulis(D / "version.json", {"$schema": S + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
tulis(D / "report.json", {"$schema": S + "report/1.0.0/schema.json", "layoutOptimization": "None",
  "themeCollection": {"customTheme": {"name": "cangkira.json", "reportVersionAtImport": "5.55", "type": "RegisteredResources"}},
  "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "cangkira.json", "path": "cangkira.json", "type": "CustomTheme"}]}]})
tulis(R / "StaticResources/RegisteredResources/cangkira.json", {"name": "CANGKIRA",
  "dataColors": ["#5A8A72", "#D6A865", "#6AA6A4", "#CF8A76", "#9389BD", "#7D9CC0"], "background": "#FFFFFF", "foreground": "#14231A", "tableAccent": "#5A8A72",
  "textClasses": {k: {"fontFace": "Segoe UI", "color": "#14231A"} for k in ("label", "title", "callout", "header")},
  "visualStyles": {"page": {"*": {"background": [{"color": {"solid": {"color": "#F5F3ED"}}, "transparency": 0}]}},
    "*": {"*": {"background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}], "border": [{"show": True, "color": {"solid": {"color": "#E5E1D6"}}, "radius": 16}]}}}})
tulis(D / "pages/pages.json", {"$schema": S + "pagesMetadata/1.0.0/schema.json", "pageOrder": ["dashboard"], "activePageName": "dashboard"})
tulis(D / "pages/dashboard/page.json", {"$schema": S + "page/1.0.0/schema.json", "name": "dashboard", "displayName": "Dashboard", "displayOption": "FitToPage", "width": 1280, "height": 900})

def f(n, jenis="Column"):
    return {"field": {jenis: {"Expression": {"SourceRef": {"Entity": "harga"}}, "Property": n}}, "queryRef": f"harga.{n}", "nativeQueryRef": n}
def u(n): return f(n, "Measure")
def visual(nama, jenis, x, y, w, h, peran, judul=None, objek=None):
    v = {"visualType": jenis, "query": {"queryState": {k: {"projections": p} for k, p in peran.items()}}}
    if objek: v["objects"] = objek
    if judul: v["visualContainerObjects"] = {"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{judul}'"}}}}}]}
    tulis(D / f"pages/dashboard/visuals/{nama}/visual.json", {"$schema": S + "visualContainer/1.0.0/schema.json", "name": nama,
      "position": {"x": x, "y": y, "z": 0, "width": w, "height": h, "tabOrder": y * 10 + x // 10}, "visual": v})
def mode(s): return {"data": [{"properties": {"mode": {"expr": {"Literal": {"Value": f"'{s}'"}}}}}]}
visual("tanggal", "slicer", 16, 16, 512, 96, {"Values": [f("tanggal")]}, "Rentang tanggal", mode("Between"))
visual("komoditas", "slicer", 544, 16, 352, 96, {"Values": [f("komoditas")]}, "Komoditas", mode("Dropdown"))
visual("musim", "slicer", 912, 16, 352, 96, {"Values": [f("musim")]}, "Musim", mode("Dropdown"))
for i, n in enumerate(["Terakhir", "Rata-rata", "Perubahan 4 minggu", "Terendah", "Tertinggi"]):
    visual(f"kpi{i}", "card", 16 + i * 251, 128, 243, 112, {"Values": [u(n)]})
visual("tren", "lineChart", 16, 256, 820, 340, {"Category": [f("tanggal")], "Series": [f("komoditas")], "Y": [u("Rata-rata")]}, "Tren harga")
visual("banding", "clusteredBarChart", 852, 256, 412, 340, {"Category": [f("komoditas")], "Y": [u("Rata-rata")]}, "Rata-rata per komoditas")
visual("ringkas", "tableEx", 16, 612, 1248, 272, {"Values": [f("komoditas")] + [u(n) for n in ["Terakhir", "Rata-rata", "Perubahan 4 minggu", "Volatilitas", "Hujan", "Kemarau"]]}, "Ringkasan komoditas")
print(len(rows), "baris")
