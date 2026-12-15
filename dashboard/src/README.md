# Generator dashboard

Membuat `../index.html` (GitHub Pages) dan `build/index.html` (versi artifact claude.ai) dari data JSON di folder ini.

```bash
pip install -r requirements.txt
python3 build_site.py
```

Jangan edit `../index.html` manual: perubahan hilang saat generator dijalankan ulang.

## Isi

| File | Fungsi |
|---|---|
| `build_site.py` | Menyatukan 5 halaman jadi satu website; menulis versi GitHub Pages (pakai `config.js` + Google Sheet) dan versi artifact; menyalin `parse_core.js` ke `../apps-script/Code.gs` |
| `common.py` | Komponen tampilan bersama (kartu, tabel, chip, font) |
| `dash.py` + `dash_site.py` | Dashboard + upload Excel |
| `parse_core.js` | Parser Excel Analisa Hidrologi Base, dipakai upload web dan sinkron Drive di Apps Script |
| `telemetri.py` + `tele_site.py` | Data Telemetri ARR/AWLR/AWS (filter bulan & tahun) |
| `sim.py` + `sim_site.py` | Neraca Air & simulasi |
| `peta.py` | Peta DAS, pin stasiun, status kalibrasi |
| `skem.py` | Peta Skematik |
| `data.json` | Data harian, ECE, kurva tampungan, histori stasiun |
| `tele.json` | Data telemetri bulanan Jan 2023 – Nov 2026 |
| `geo*.json` | Layer peta DAS (batas, sub-DAS, sungai, IDW) per tahun |
| `logo.png` | Logo PT Poso Energy |

## Update data sumber (`extract/`)

File mentah tidak di-commit (repo public). Taruh di `extract/input/` lalu jalankan skrip terkait:

| Skrip | Input di `extract/input/` | Output |
|---|---|---|
| `extract.py` | `f1d6e36b-01._Analisa_Hidrologi_Base.xlsx`, Data Curah Hujan/Level Muka Air/Klimatologi/Histori Stasiun (nama file lihat skrip) | `data.json` |
| `thiessen.py` | `gpkg/p.gpkg` + Analisa Hidrologi Base | bobot Thiessen di `data.json`, `geo.json` |
| `geo.py`, `geo2023-2025.py` | `gpkg/p.gpkg`, `g2023/p.gpkg`, ... (GeoPackage peta IDW) | `geo.json`, `geo2023-2025.json` |
| `idw_grid.py` | `gpkg/p.gpkg` (+ `g2023`–`g2025` untuk posisi stasiun per bulan) | `idw_grid.json`: grid 200 m (mask DAS, zona), koordinat ARR untuk IDW otomatis di Peta DAS |
| `tele_parse.py` | `telemetri/*.xlsx` (Laporan Bulanan Hidrologi dari Drive) | `tele.json` |

Setelah data diperbarui: jalankan `python3 build_site.py`, commit `../index.html` dan file JSON yang berubah.
