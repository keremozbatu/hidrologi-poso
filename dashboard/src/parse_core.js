/* Parser Excel "Analisa Hidrologi Base" (satu sumber).
 * Dipakai: website (tombol upload, lewat dash_site.py) dan Apps Script (sinkron otomatis dari Drive,
 * disalin ke apps-script/Code.gs oleh build_site.py). Jangan edit salinannya di Code.gs.
 * X = library SheetJS (XLSX). Tanpa akses DOM / window. */
var HP = (function () {
  const BL = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
  const SHEETS = ['Base Dashboard', 'Simulasi Air', 'ECE', 'Perbandingan ECE', 'Kurva Tampungan', 'Raw_CH'];
  const READ_OPTS = { cellDates: true, sheets: SHEETS, cellFormula: false, cellHTML: false, cellText: false };
  const ST = ['Tentena', 'Salukaia', 'Panjo', 'Mayasari', 'Tindoli', 'Sulewana', 'Pandiri'];
  const OK = '#2E7D4F', WR = '#B7791F', BD = '#B42318';
  const p2 = (n) => String(n).padStart(2, '0');
  const lb = (s) => { const p = s.split('-'); return (+p[2]) + ' ' + BL[+p[1] - 1] + ' ' + p[0]; };
  function ds(v) {
    if (v instanceof Date && !isNaN(v)) { const t = new Date(v.getTime() + 12 * 3600e3); return t.getFullYear() + '-' + p2(t.getMonth() + 1) + '-' + p2(t.getDate()); }
    if (typeof v === 'number' && v > 20000 && v < 80000) { const t = new Date(Date.UTC(1899, 11, 30) + Math.round(v) * 864e5); return t.getUTCFullYear() + '-' + p2(t.getUTCMonth() + 1) + '-' + p2(t.getUTCDate()); }
    return null;
  }
  const nv = (v) => (typeof v === 'number' && isFinite(v)) ? Math.round(v * 1000) / 1000 : null;

  /** Baca workbook (hasil X.read(..., READ_OPTS)). Lempar Error bila Base Dashboard tidak ada. */
  function read(X, wb) {
    const ws = wb.Sheets['Base Dashboard'];
    if (!ws) throw new Error('Sheet "Base Dashboard" tidak ditemukan. Sheet yang ada: ' + wb.SheetNames.join(', '));
    const raw = X.utils.sheet_to_json(ws, { header: 1, raw: true, range: 3, defval: null });
    const rows = [];
    raw.forEach((r) => { const d = ds(r[0]), el = nv(r[4]); if (d && el) rows.push([d, nv(r[3]), el, nv(r[5]), nv(r[6]), nv(r[7])]); });
    const ck = checkRows(rows);
    const nb = rows.length ? parseNb(X, wb, rows) : { nb: null, checks: [] };
    const cp = parseCh(X, wb);
    return { rows, nb: nb.nb, chm: cp.chm, msg: ck.msg, mc: ck.mc, fatal: !!ck.fatal, rowChecks: ck.checks, nbChecks: nb.checks, chChecks: cp.checks };
  }

  /** Cek kualitas data harian. rows diurutkan di tempat. */
  function checkRows(rows) {
    const C = [];
    if (!rows.length) return { msg: 'Tidak ada baris data yang terbaca (kolom A tanggal dan kolom E elevasi harus terisi).', mc: BD, checks: [], fatal: true };
    rows.sort((a, b) => a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0);
    const day = (s) => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) / 864e5;
    let dup = 0; const gaps = [], jumps = [];
    for (let i = 1; i < rows.length; i++) {
      const g = day(rows[i][0]) - day(rows[i - 1][0]);
      if (g === 0) dup++; else if (g > 1) gaps.push(lb(rows[i - 1][0]) + ' → ' + lb(rows[i][0]) + ' (' + (g - 1) + ' hari)');
      if (g === 1 && Math.abs(rows[i][2] - rows[i - 1][2]) > 0.25) jumps.push(lb(rows[i][0]) + ' (' + ((rows[i][2] - rows[i - 1][2]) * 100).toFixed(0) + ' cm)');
    }
    C.push({ col: OK, t: rows.length + ' hari terbaca', d: lb(rows[0][0]) + ' s.d. ' + lb(rows[rows.length - 1][0]) });
    C.push(gaps.length ? { col: WR, t: gaps.length + ' celah tanggal', d: gaps.slice(0, 4).join(' · ') + (gaps.length > 4 ? ' · …' : '') } : { col: OK, t: 'Tanggal berurutan', d: 'Tidak ada hari yang hilang.' });
    if (dup) C.push({ col: BD, t: dup + ' tanggal ganda', d: 'Baris dengan tanggal sama, yang terakhir dipakai.' });
    const cnt = (k) => rows.filter((r) => r[k] == null).length;
    const em = [['CH', cnt(1)], ['outflow', cnt(3)], ['inflow', cnt(4)]].filter((x) => x[1]);
    const chE = rows.filter((r) => r[1] == null).slice(0, 4).map((r) => lb(r[0]));
    C.push(em.length ? { col: WR, t: 'Nilai kosong', d: em.map((x) => x[0] + ' ' + x[1] + ' hari').join(' · ') + (chE.length ? ' (CH: ' + chE.join(', ') + (cnt(1) > 4 ? ', …' : '') + ')' : '') } : { col: OK, t: 'CH, inflow, outflow lengkap', d: 'Tidak ada sel kosong.' });
    const ev = cnt(5); if (ev) C.push({ col: WR, t: 'Evaporasi kosong ' + ev + ' hari', d: 'Tidak dipakai di Dashboard, hanya dicatat.' });
    const out = rows.filter((r) => r[2] < 505 || r[2] > 515);
    C.push(out.length ? { col: BD, t: out.length + ' elevasi di luar 505–515 mdpl', d: out.slice(0, 4).map((r) => lb(r[0]) + ' = ' + r[2]).join(' · ') + '. Cek satuan (mdpl, bukan cm/m relatif).' } : { col: OK, t: 'Elevasi dalam rentang wajar', d: '505–515 mdpl.' });
    const neg = rows.filter((r) => (r[1] != null && r[1] < 0) || (r[3] != null && r[3] < 0)).length;
    if (neg) C.push({ col: BD, t: neg + ' hari CH/outflow negatif', d: 'Nilai negatif tidak wajar untuk CH dan outflow.' });
    if (jumps.length) C.push({ col: WR, t: jumps.length + ' lonjakan elevasi > 25 cm/hari', d: jumps.slice(0, 4).join(' · ') });
    const fatal = out.length > rows.length * 0.05;
    return { msg: fatal ? 'Banyak elevasi di luar rentang. Cek file sebelum disimpan.' : 'Cek selesai. Periksa catatan di bawah, lalu tekan Simpan.', mc: fatal ? BD : '#14202E', checks: C, fatal };
  }

  function parseNb(X, wb, rows) {
    const need = ['Simulasi Air', 'ECE', 'Perbandingan ECE', 'Kurva Tampungan'], miss = need.filter((n) => !wb.Sheets[n]);
    if (miss.length) return { nb: null, checks: [{ col: WR, t: 'Neraca Air tidak di-update', d: 'Sheet tidak ada: ' + miss.join(', ') + '.' }] };
    const J = (n, r0) => X.utils.sheet_to_json(wb.Sheets[n], { header: 1, raw: true, range: r0, defval: null });
    const C = [];
    let el0 = null; const sim = [];
    J('Simulasi Air', 3).forEach((r) => { const d = ds(r[0]); if (!d) return; if (String(r[7]).toUpperCase() === 'AWAL') { el0 = nv(r[6]); return; } if (r[1] != null && nv(r[6]) != null) sim.push([d, nv(r[1]), nv(r[3]), nv(r[6]), String(r[7] || '').toUpperCase()]); });
    const ece = J('ECE', 6).slice(0, 12).map((r) => ({ b: r[0], ece: nv(r[1]), turb: nv(r[4]), gate: nv(r[5]), inPlan: nv(r[7]), inReal: nv(r[8]), elEnd: nv(r[12]), dEl: nv(r[16]) }));
    const scC = wb.Sheets['ECE']['P1'], sc = scC && typeof scC.v === 'string' ? scC.v.trim().toUpperCase() : 'KERING';
    const prod = J('Perbandingan ECE', 5).slice(0, 12).map((r) => ({ b: r[1], plan: nv(r[2]), real: nv(r[3]) }));
    const curve = []; J('Kurva Tampungan', 2).forEach((r) => { const e = nv(r[0]), v = nv(r[3]); if (e != null && v != null) curve.push([e, Math.round(v)]); });
    let fatal = false;
    const eOk = ece.length === 12 && ece.every((e) => e.ece != null && e.inPlan != null);
    C.push(eOk ? { col: OK, t: 'ECE 12 bulan · skenario ' + sc, d: 'Total ' + ece.reduce((a, e) => a + e.ece, 0).toLocaleString('id-ID') + ' GWh.' } : { col: BD, t: 'Sheet ECE tidak lengkap', d: 'Baris 7–18 (Januari–Desember) harus berisi ECE dan inflow rencana.' });
    if (!eOk) fatal = true;
    const mono = curve.length >= 3 && curve.every((c, k) => !k || (c[0] > curve[k - 1][0] && c[1] > curve[k - 1][1]));
    C.push(mono ? { col: OK, t: 'Kurva tampungan ' + curve.length + ' titik', d: curve[0][0] + '–' + curve[curve.length - 1][0] + ' mdpl, naik konsisten.' } : { col: BD, t: 'Kurva tampungan tidak valid', d: 'Elevasi dan tampungan gabungan (kolom A dan D) harus naik berurutan.' });
    if (!mono) fatal = true;
    const RE = sim.filter((r) => r[4] === 'REAL');
    if (!sim.length || !RE.length || el0 == null) { C.push({ col: BD, t: 'Sheet Simulasi Air tidak terbaca', d: 'Perlu baris AWAL dan baris REAL (kolom A tanggal, G elevasi, H sumber inflow).' }); fatal = true; }
    else {
      const lr = RE[RE.length - 1][0], lb0 = rows[rows.length - 1][0];
      C.push(lr === lb0 ? { col: OK, t: 'Simulasi Air REAL s.d. ' + lb(lr), d: sim.length + ' hari, sama dengan Base Dashboard.' } : { col: WR, t: 'Tanggal tidak sama', d: 'Simulasi Air REAL s.d. ' + lb(lr) + ', Base Dashboard s.d. ' + lb(lb0) + '.' });
      const bm = new Map(rows.map((r) => [r[0], r[2]])), dif = RE.filter((r) => bm.has(r[0]) && Math.abs(bm.get(r[0]) - r[3]) > 0.01);
      if (dif.length) C.push({ col: WR, t: dif.length + ' hari elevasi beda > 1 cm', d: 'Simulasi Air vs Base Dashboard, mis. ' + dif.slice(0, 3).map((r) => lb(r[0])).join(', ') + '.' });
      const cm = +lr.slice(5, 7) - 1, empty = prod.slice(0, cm).filter((q) => q.real == null).length;
      if (empty) C.push({ col: WR, t: 'Realisasi produksi kosong ' + empty + ' bulan', d: 'Sheet Perbandingan ECE kolom D, sebelum bulan berjalan.' });
    }
    return { nb: fatal ? null : { sim, ece, prod, curve, el0, sc }, checks: fatal ? C.concat([{ col: BD, t: 'Neraca Air tidak akan di-update', d: 'Perbaiki sheet di atas. Data Dashboard tetap bisa disimpan.' }]) : C };
  }

  // Raw_CH: CH harian per stasiun ARR -> rekap bulanan untuk IDW Peta DAS
  function parseCh(X, wb) {
    const ws = wb.Sheets['Raw_CH'];
    if (!ws) return { chm: null, checks: [{ col: WR, t: 'Peta DAS tidak di-update', d: 'Sheet Raw_CH tidak ada.' }] };
    const A = X.utils.sheet_to_json(ws, { header: 1, raw: true, defval: null });
    const hi = A.findIndex((r) => r && String(r[0] || '').trim().toLowerCase() === 'tanggal');
    if (hi < 0) return { chm: null, checks: [{ col: WR, t: 'Peta DAS tidak di-update', d: 'Raw_CH: baris judul "Tanggal" tidak ditemukan.' }] };
    const hd = A[hi].map((v) => String(v || '').trim().toLowerCase());
    const ci = {}; ST.forEach((s) => { const k = hd.findIndex((h) => h.startsWith('ch - ' + s.toLowerCase())); if (k >= 0) ci[s] = k; });
    const ti = hd.findIndex((h) => h.startsWith('ch rata-rata das'));
    const miss = ST.filter((s) => ci[s] == null);
    if (miss.length > 3 || ti < 0) return { chm: null, checks: [{ col: WR, t: 'Peta DAS tidak di-update', d: 'Raw_CH: kolom ' + (ti < 0 ? '"CH Rata-rata DAS" ' : '') + (miss.length ? 'CH - ' + miss.join(', ') : '') + ' tidak ditemukan.' }] };
    const num = (v) => typeof v === 'number' && isFinite(v);
    const M = {};
    let neg = 0;
    A.slice(hi + 1).forEach((r) => {
      const d = ds(r[0]); if (!d) return;
      const k = d.slice(0, 7), day = +d.slice(8, 10);
      const o = M[k] || (M[k] = { s: {}, th: 0, hb: 0, nd: new Date(Date.UTC(+k.slice(0, 4), +k.slice(5, 7), 0)).getUTCDate(), dd: {} });
      let any = false;
      ST.forEach((s) => { if (ci[s] == null) return; const v = r[ci[s]]; if (!num(v)) return; if (v < 0) { neg++; return; } const a = o.s[s] || (o.s[s] = [0, 0]); a[0] += v; a[1]++; (o.dd[s] = o.dd[s] || {})[day] = v; any = true; });
      if (num(r[ti])) o.th += r[ti];
      if (any && day > o.hb) o.hb = day;
    });
    const chm = {};
    // stasiun dengan data harian identik dengan stasiun lain (>= 80% hari hujan sama, min 5 hari): stasiun pertama dari pasangan tidak dipakai
    const ident = (a, b) => { const d = Object.keys(a).filter((x) => x in b && (a[x] > 0 || b[x] > 0)); return d.length >= 5 && d.filter((x) => Math.abs(a[x] - b[x]) < 1e-9).length / d.length >= 0.8; };
    Object.values(M).forEach((o) => { const dup = []; ST.forEach((s1, i) => ST.slice(i + 1).forEach((s2) => { if (o.dd[s1] && o.dd[s2] && !dup.includes(s1) && ident(o.dd[s1], o.dd[s2])) dup.push(s1); })); o.dup = dup; delete o.dd; });
    Object.keys(M).sort().forEach((k) => { const o = M[k]; if (!o.hb) return; Object.values(o.s).forEach((a) => { a[0] = Math.round(a[0] * 100) / 100; }); o.th = Math.round(o.th * 100) / 100; chm[k] = o; });
    const ks = Object.keys(chm);
    if (!ks.length) return { chm: null, checks: [{ col: WR, t: 'Peta DAS tidak di-update', d: 'Raw_CH tidak berisi angka CH stasiun.' }] };
    const lk = ks[ks.length - 1], lo = chm[lk], lbk = (k) => BL[+k.slice(5, 7) - 1] + ' ' + k.slice(0, 4);
    const C = [{ col: OK, t: 'CH per stasiun ' + ks.length + ' bulan', d: lbk(ks[0]) + ' s.d. ' + lbk(lk) + (lo.hb < lo.nd ? ' (1–' + lo.hb + ' ' + BL[+lk.slice(5, 7) - 1] + ')' : '') + ' · ' + Object.keys(ci).length + ' stasiun. Peta DAS menghitung IDW otomatis.' }];
    if (miss.length) C.push({ col: WR, t: 'Kolom stasiun tidak ada', d: 'Raw_CH: CH - ' + miss.join(', ') + '.' });
    if (neg) C.push({ col: WR, t: neg + ' nilai CH stasiun negatif', d: 'Raw_CH: nilai negatif diabaikan.' });
    return { chm, checks: C };
  }

  /** Dokumen database dari hasil read(): [{ path, data }]. */
  function docs(r, file, at) {
    const by = {}; r.rows.forEach((x) => { (by[x[0].slice(0, 4)] = by[x[0].slice(0, 4)] || new Map()).set(x[0], x); });
    const out = [];
    Object.keys(by).sort().forEach((y) => {
      const rows = Array.from(by[y].values()).map((x) => ({ d: x[0], ch: x[1], el: x[2], o: x[3], i: x[4], ev: x[5] }));
      const ch = {}; if (r.chm) Object.keys(r.chm).forEach((k) => { if (k.slice(0, 4) === y) ch[k] = r.chm[k]; });
      out.push({ path: 'harian/y' + y, data: Object.keys(ch).length ? { y, rows, file, at, ch } : { y, rows, file, at } });
    });
    if (r.nb) {
      const n = r.nb;
      out.push({ path: 'harian/neraca', data: { kind: 'neraca', file, at, el0: n.el0, sc: n.sc, ece: n.ece, prod: n.prod,
        sim: n.sim.map((x) => ({ d: x[0], o: x[1], i: x[2], el: x[3], s: x[4] })), curve: n.curve.map((c) => ({ e: c[0], s: c[1] })) } });
    }
    return out;
  }

  return { BL, SHEETS, READ_OPTS, ds, nv, lb, read, checkRows, docs };
})();
