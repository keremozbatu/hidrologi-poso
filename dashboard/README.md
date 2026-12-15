# Dashboard Hidrologi PLTA Poso (GitHub Pages + Google Sheet)

Alamat setelah live: `https://keremozbatu.github.io/hidrologi-poso/dashboard/`

| File | Isi |
|---|---|
| `index.html` | Website lengkap (5 halaman). Dibuat dari generator, jangan diedit manual. |
| `config.js` | Alamat Web App Apps Script. Satu-satunya file yang perlu diisi. |
| `apps-script/Code.gs` | Kode database Google Sheet (tempel ke editor Apps Script). |

Tanpa `config.js` diisi, website tetap jalan dengan data bawaan (s.d. 13 Des 2026); hanya tombol Simpan yang tidak aktif.

## Pasang database (sekali)

1. Buat Google Sheet baru, misal `2026-12-15 Database Dashboard Hidrologi Poso`.
2. Di Sheet: **Ekstensi > Apps Script**. Hapus isi `Code.gs`, tempel isi `apps-script/Code.gs`, simpan.
3. Di baris `const KODE_ADMIN_BARU = '';` isi kode admin (minimal 8 karakter), simpan.
   Pilih fungsi **setup** > **Jalankan** > izinkan akses. Log harus menulis "Kode admin tersimpan".
4. Kosongkan lagi `KODE_ADMIN_BARU`, simpan. Kode sudah tersimpan di Script Properties, tidak ikut di file.
5. **Terapkan > Deployment baru** > roda gigi > **Aplikasi web**.
   Jalankan sebagai: **Saya**. Yang memiliki akses: **Siapa saja**. Klik Terapkan, salin URL yang berakhiran `/exec`.
6. Tes di browser: `URL/exec?a=ping` harus menampilkan `{"ok":true,"ping":"pong","key":true}`.
7. Tempel URL ke `config.js` (`url: 'https://script.google.com/macros/s/.../exec'`), commit.

## Update data harian

Buka dashboard > **Update data harian dari Excel** > pilih `01. Analisa Hidrologi Base.xlsx` > cek > **Simpan**.
Saat pertama simpan, browser meminta kode admin (disimpan di browser itu). Semua pengunjung lain langsung melihat data baru saat membuka/refresh halaman.

Sheet `Raw_CH` di Excel yang sama ikut dibaca (CH harian per stasiun ARR). Peta DAS lalu:
- bulan yang datanya sama dengan input QGIS: tetap memakai peta QGIS;
- bulan baru / data berubah (mis. bulan berjalan): peta dihitung otomatis di browser, yaitu IDW power 2, grid 200 m, isohyet, rata-rata DAS dan zona.
  Stasiun tidak dipakai bila: data < 90 % hari, data harian identik dengan stasiun lain, atau CH < 0,2 × median stasiun lain (median ≥ 50 mm).

Sheet yang terisi:
- `Data Harian`: tanggal, CH, elevasi, outflow, inflow, evaporasi (bisa dibaca/diunduh).
- `_store`: data mentah untuk website. Jangan diedit manual.

## Catatan

- Repo ini public: siapa saja yang tahu alamatnya bisa melihat dashboard dan data. Kode admin hanya untuk menyimpan.
- Kalau `Code.gs` diubah: **Terapkan > Kelola deployment > Edit > Versi: Versi baru** (URL tetap sama).
- Ekstensi pemblokir iklan (AdBlock) bisa memblokir koneksi ke Apps Script. Matikan untuk `keremozbatu.github.io` kalau Simpan gagal.
