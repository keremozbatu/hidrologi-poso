/**
 * Database Google Sheet untuk Dashboard Hidrologi PLTA Poso (GitHub Pages).
 *
 * Sheet:
 *   _store      : 1 baris per dokumen (harian/y2026, harian/neraca, ...). JSON dipotong per 45.000 karakter.
 *                 Jangan diedit manual.
 *   Data Harian : salinan yang bisa dibaca orang (tanggal, CH, elevasi, outflow, inflow, evaporasi).
 *
 * Pasang:
 *   1. Di Sheet: Ekstensi > Apps Script, tempel file ini, simpan.
 *   2. Isi KODE_ADMIN_BARU di bawah, pilih fungsi setup, klik Jalankan, izinkan akses.
 *      Setelah berhasil, kosongkan lagi KODE_ADMIN_BARU lalu simpan (kode sudah tersimpan di Script Properties).
 *   3. Terapkan > Deployment baru > Jenis: Aplikasi web.
 *      Jalankan sebagai: Saya. Yang memiliki akses: Siapa saja. Salin URL yang berakhiran /exec ke dashboard/config.js.
 *   4. Setiap mengubah file ini: Terapkan > Kelola deployment > Edit > Versi: Versi baru.
 */

const KODE_ADMIN_BARU = '';   // isi sekali saat setup, lalu kosongkan lagi
const SH_STORE = '_store';
const SH_HARIAN = 'Data Harian';
const CHUNK = 45000;
const PATH_OK = /^harian\/(y\d{4}|neraca)$/;

function setup() {
  const ss = SpreadsheetApp.getActive();
  const st = ss.getSheetByName(SH_STORE) || ss.insertSheet(SH_STORE);
  st.getRange(1, 1, 1, 5).setValues([['Dokumen', 'File sumber', 'Diupload (web)', 'Disimpan (server)', 'JSON (potongan 1, lanjut ke kanan)']]);
  header_(st, 5);
  st.getRange('A:Z').setNumberFormat('@');
  st.setColumnWidth(5, 400);

  const hr = ss.getSheetByName(SH_HARIAN) || ss.insertSheet(SH_HARIAN, 0);
  hr.getRange(1, 1, 1, 8).setValues([['Tanggal', 'CH DAS (mm)', 'Elevasi (mdpl)', 'Outflow (m³/s)', 'Inflow (m³/s)', 'Evaporasi (mm)', 'File sumber', 'Diupload']]);
  header_(hr, 8);
  hr.setFrozenRows(1);
  hr.setColumnWidths(1, 8, 120);

  const sh1 = ss.getSheetByName('Sheet1') || ss.getSheetByName('Lembar1');
  if (sh1 && sh1.getLastRow() === 0 && ss.getSheets().length > 2) ss.deleteSheet(sh1);

  if (KODE_ADMIN_BARU) {
    if (KODE_ADMIN_BARU.length < 8) throw new Error('Kode admin minimal 8 karakter.');
    PropertiesService.getScriptProperties().setProperty('ADMIN_KEY', KODE_ADMIN_BARU);
  }
  const ada = !!PropertiesService.getScriptProperties().getProperty('ADMIN_KEY');
  Logger.log(ada ? 'Setup selesai. Kode admin tersimpan. Kosongkan KODE_ADMIN_BARU lalu deploy.' : 'Setup selesai, TAPI kode admin belum ada: isi KODE_ADMIN_BARU lalu jalankan setup lagi.');
}

function doGet(e) {
  const a = (e && e.parameter && e.parameter.a) || 'get';
  if (a === 'ping') return out_({ ok: true, ping: 'pong', key: !!PropertiesService.getScriptProperties().getProperty('ADMIN_KEY') });
  const st = SpreadsheetApp.getActive().getSheetByName(SH_STORE);
  const docs = [];
  if (st && st.getLastRow() > 1) {
    const v = st.getRange(2, 1, st.getLastRow() - 1, st.getLastColumn()).getValues();
    v.forEach((r) => {
      if (!PATH_OK.test(String(r[0]))) return;
      try { docs.push(JSON.parse(r.slice(4).join(''))); } catch (err) { /* baris rusak: lewati */ }
    });
  }
  return out_({ ok: true, docs: docs, at: new Date().toISOString() });
}

function doPost(e) {
  let b;
  try { b = JSON.parse(e.postData.contents); } catch (err) { return out_({ ok: false, err: 'json', msg: 'Isi kiriman bukan JSON' }); }
  const key = PropertiesService.getScriptProperties().getProperty('ADMIN_KEY');
  if (!key) return out_({ ok: false, err: 'setup', msg: 'Kode admin belum di-setup di Apps Script' });
  if (String(b.key || '') !== key) return out_({ ok: false, err: 'key', msg: 'Kode admin salah' });
  const path = String(b.path || '');
  if (!PATH_OK.test(path)) return out_({ ok: false, err: 'path', msg: 'Dokumen tidak dikenal: ' + path });
  const d = b.data || {};
  const json = JSON.stringify(d);
  if (json.length > 2000000) return out_({ ok: false, err: 'size', msg: 'Data terlalu besar' });

  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const st = SpreadsheetApp.getActive().getSheetByName(SH_STORE);
    if (!st) return out_({ ok: false, err: 'setup', msg: 'Sheet _store belum ada, jalankan setup' });
    const parts = [];
    for (let i = 0; i < json.length; i += CHUNK) parts.push(json.slice(i, i + CHUNK));
    const row = [path, String(d.file || ''), String(d.at || ''), Utilities.formatDate(new Date(), 'Asia/Makassar', 'yyyy-MM-dd HH:mm')].concat(parts);

    const last = st.getLastRow();
    let r = 0;
    if (last > 1) {
      const keys = st.getRange(2, 1, last - 1, 1).getValues();
      for (let i = 0; i < keys.length; i++) if (keys[i][0] === path) { r = i + 2; break; }
    }
    if (!r) r = last + 1;
    const lastCol = Math.max(st.getLastColumn(), row.length);
    st.getRange(r, 1, 1, lastCol).clearContent();
    st.getRange(r, 1, 1, row.length).setNumberFormat('@').setValues([row]);

    if (/^harian\/y\d{4}$/.test(path) && Array.isArray(d.rows)) harian_(String(d.y), d.rows, String(d.file || ''), String(d.at || ''));
    return out_({ ok: true, path: path, chars: json.length, parts: parts.length });
  } finally {
    lock.releaseLock();
  }
}

/** Tulis ulang baris satu tahun di sheet Data Harian. */
function harian_(y, rows, file, at) {
  const hr = SpreadsheetApp.getActive().getSheetByName(SH_HARIAN);
  if (!hr) return;
  const last = hr.getLastRow();
  let keep = [];
  if (last > 1) {
    keep = hr.getRange(2, 1, last - 1, 8).getValues().filter((r) => r[0] && String(r[0]).slice(0, 4) !== y);
    hr.getRange(2, 1, last - 1, 8).clearContent();
  }
  const n = (v) => (typeof v === 'number' && isFinite(v) ? v : '');
  const neu = rows.filter((o) => o && typeof o.d === 'string')
    .map((o) => [o.d, n(o.ch), n(o.el), n(o.o), n(o.i), n(o.ev), file, at]);
  const all = keep.concat(neu).sort((a, b) => (String(a[0]) < String(b[0]) ? -1 : 1));
  if (!all.length) return;
  hr.getRange(2, 1, all.length, 1).setNumberFormat('@');          // tanggal sebagai teks
  hr.getRange(2, 2, all.length, 5).setNumberFormat('0.000');
  hr.getRange(2, 7, all.length, 2).setNumberFormat('@');          // nama file tidak dibaca sebagai rumus
  hr.getRange(2, 1, all.length, 8).setValues(all);
}

function header_(sh, n) {
  sh.getRange(1, 1, 1, n).setFontWeight('bold').setBackground('#D9D9D9').setFontColor('#000000');
}

function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
