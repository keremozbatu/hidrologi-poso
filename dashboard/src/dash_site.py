import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
# site-only dashboard: data from window.HIDRO (embedded Excel, replaced by db after upload)
def build(kp,left,bot):
    kp=(kp.replace('data 13 Des 2026','{{k.tgl}}')
          .replace('Rata-rata Des {{k.infM}}','Rata-rata {{k.mon}} {{k.infM}}')
          .replace('Rata-rata Des {{k.outM}}','Rata-rata {{k.mon}} {{k.outM}}')
          .replace('Kumulatif Des {{k.chM}} mm','Kumulatif {{k.mon}} {{k.chM}} mm'))
    for a,b in [('data 13 Des 2026',0),('Rata-rata Des',0),('Kumulatif Des',0)]:
        assert a not in kp,a
    status=('<div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px">'
      '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;background:{{st.bg}};border:1px solid {{st.bd}};color:{{st.fg}};padding:10px 14px;border-radius:8px;font-size:14px">'
      '<span style="width:10px;height:10px;border-radius:50%;background:{{st.dot}}"></span><b>Status: {{st.t}}</b><span>{{st.msg}}</span></div>'
      '<a href="#update-data" style="display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;border:1px solid #1F6FB2;border-radius:8px;color:#1F6FB2;background:#fff;font-size:14px;font-weight:600;text-decoration:none">'
      '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 16V4M7 9l5-5 5 5"></path><path d="M4 16v4h16v-4"></path></svg>Update data</a></div>')
    up=('<section class="card" id="update-data" style="display:flex;flex-direction:column;gap:12px">'
      '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline"><h2 style="margin:0;font-size:16px;font-weight:600">Update data harian dari Excel</h2>'
      '<span style="font-size:12px;color:#5A6675">Sumber aktif: {{src}}</span></div>'
      '<p style="margin:0;font-size:14px;line-height:1.55;color:#14202E;max-width:900px">Upload file <b>Analisa Hidrologi Base</b> (.xlsx). Yang dibaca: sheet <b>Base Dashboard</b> (A tanggal, D CH, E elevasi, F outflow, G inflow, H evaporasi), <b>Simulasi Air</b>, <b>ECE</b>, <b>Perbandingan ECE</b>, <b>Kurva Tampungan</b> dan <b>Raw_CH</b> (CH harian per stasiun ARR). '
      'Data dicek dulu, lalu disimpan ke database website setelah tombol Simpan ditekan. Semua yang membuka website langsung melihat data baru.</p>'
      '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px">'
      '<label class="upbtn"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"></path><path d="M14 3v6h6"></path></svg>Pilih file Excel'
      '<input type="file" accept=".xlsx,.xlsm" data-on-change="onFile"></label>'
      '<span style="font-size:13px;color:#5A6675">{{up.file}}</span></div>'
      '<p style="margin:0;font-size:14px;color:{{up.mc}};font-weight:500">{{up.msg}}</p>'
      '<div style="display:flex;flex-direction:column;gap:8px">'
      '<template data-for="up.checks" data-as="c"><div style="display:flex;gap:10px;font-size:13px;line-height:1.45"><span style="flex:none;width:8px;height:8px;margin-top:6px;border-radius:50%;background:{{c.col}}"></span><div><b>{{c.t}}</b><br><span style="color:#5A6675">{{c.d}}</span></div></div></template>'
      '</div>'
      '<div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center">'
      '<button type="button" class="savebtn" data-on-click="onSave" disabled="{{up.dis}}">Simpan ke database</button>'
      '<span style="font-size:12px;color:#5A6675">{{up.note}}</span></div>'
      '<p style="margin:0;font-size:12px;color:#5A6675;border-top:1px solid #E6EAEF;padding-top:10px">Yang ikut ter-update: Dashboard (sheet Base Dashboard), Neraca Air (sheet Simulasi Air, ECE, Perbandingan ECE, Kurva Tampungan) dan peta CH bulanan di Peta DAS (sheet Raw_CH, IDW dihitung otomatis). Data Telemetri dan Peta Skematik belum.</p>'
      '</section>')
    return status, kp, left, bot, up

SCRIPT=r'''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { yr: null, up: { phase: 'idle', file: 'Belum ada file dipilih', msg: '', mc: '#14202E', checks: [], rows: null } }; }
  loadX() {
    if (window.XLSX) return Promise.resolve(window.XLSX);
    if (!this._xp) this._xp = new Promise((res, rej) => {
      const s = document.createElement('script');
      s.src = 'https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js';
      s.onload = () => res(window.XLSX); s.onerror = () => { this._xp = null; rej(new Error('Library pembaca Excel gagal dimuat. Cek koneksi internet lalu coba lagi.')); };
      document.head.appendChild(s);
    });
    return this._xp;
  }
  setUp(o) { this.setState({ up: Object.assign({}, this.state.up, o) }); }
  async onFile(e) {
    const fl = e.target.files && e.target.files[0]; if (!fl) return;
    this.setUp({ phase: 'loading', file: fl.name, msg: 'Membaca file…', mc: '#14202E', checks: [], rows: null });
    try {
      const X = await this.loadX();
      const wb = X.read(await fl.arrayBuffer(), { type: 'array', cellDates: true });
      const ws = wb.Sheets['Base Dashboard'];
      if (!ws) throw new Error('Sheet "Base Dashboard" tidak ditemukan. Sheet yang ada: ' + wb.SheetNames.join(', '));
      const raw = X.utils.sheet_to_json(ws, { header: 1, raw: true, range: 3, defval: null });
      const p2 = (n) => String(n).padStart(2, '0');
      const ds = (v) => {
        if (v instanceof Date && !isNaN(v)) { const t = new Date(v.getTime() + 12 * 3600e3); return t.getFullYear() + '-' + p2(t.getMonth() + 1) + '-' + p2(t.getDate()); }
        if (typeof v === 'number' && v > 20000 && v < 80000) { const t = new Date(Date.UTC(1899, 11, 30) + Math.round(v) * 864e5); return t.getUTCFullYear() + '-' + p2(t.getUTCMonth() + 1) + '-' + p2(t.getUTCDate()); }
        return null;
      };
      const nv = (v) => (typeof v === 'number' && isFinite(v)) ? Math.round(v * 1000) / 1000 : null;
      const rows = [];
      raw.forEach((r) => { const d = ds(r[0]), el = nv(r[4]); if (d && el) rows.push([d, nv(r[3]), el, nv(r[5]), nv(r[6]), nv(r[7])]); });
      const ck = this.check(rows), nb = this.parseNb(X, wb, ds, nv, rows), cp = this.parseCh(X, wb, ds);
      ck.checks = ck.checks.concat(nb.checks, cp.checks);
      this.setUp(Object.assign({ phase: 'ready', rows, nb: nb.nb, chm: cp.chm }, ck));
    } catch (err) {
      this.setUp({ phase: 'error', msg: err.message || String(err), mc: '#B42318', checks: [], rows: null });
    }
  }
  parseCh(X, wb, ds) {
    // Raw_CH: CH harian per stasiun ARR -> rekap bulanan untuk IDW Peta DAS
    const ok = '#2E7D4F', wr = '#B7791F', BL = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const ws = wb.Sheets['Raw_CH'];
    if (!ws) return { chm: null, checks: [{ col: wr, t: 'Peta DAS tidak di-update', d: 'Sheet Raw_CH tidak ada.' }] };
    const A = X.utils.sheet_to_json(ws, { header: 1, raw: true, defval: null });
    const hi = A.findIndex((r) => r && String(r[0] || '').trim().toLowerCase() === 'tanggal');
    if (hi < 0) return { chm: null, checks: [{ col: wr, t: 'Peta DAS tidak di-update', d: 'Raw_CH: baris judul "Tanggal" tidak ditemukan.' }] };
    const hd = A[hi].map((v) => String(v || '').trim().toLowerCase());
    const ST = ['Tentena', 'Salukaia', 'Panjo', 'Mayasari', 'Tindoli', 'Sulewana', 'Pandiri'];
    const ci = {}; ST.forEach((s) => { const k = hd.findIndex((h) => h.startsWith('ch - ' + s.toLowerCase())); if (k >= 0) ci[s] = k; });
    const ti = hd.findIndex((h) => h.startsWith('ch rata-rata das'));
    const miss = ST.filter((s) => ci[s] == null);
    if (miss.length > 3 || ti < 0) return { chm: null, checks: [{ col: wr, t: 'Peta DAS tidak di-update', d: 'Raw_CH: kolom ' + (ti < 0 ? '"CH Rata-rata DAS" ' : '') + (miss.length ? 'CH - ' + miss.join(', ') : '') + ' tidak ditemukan.' }] };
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
    if (!ks.length) return { chm: null, checks: [{ col: wr, t: 'Peta DAS tidak di-update', d: 'Raw_CH tidak berisi angka CH stasiun.' }] };
    const lk = ks[ks.length - 1], lo = chm[lk], lbk = (k) => BL[+k.slice(5, 7) - 1] + ' ' + k.slice(0, 4);
    const C = [{ col: ok, t: 'CH per stasiun ' + ks.length + ' bulan', d: lbk(ks[0]) + ' s.d. ' + lbk(lk) + (lo.hb < lo.nd ? ' (1–' + lo.hb + ' ' + BL[+lk.slice(5, 7) - 1] + ')' : '') + ' · ' + Object.keys(ci).length + ' stasiun. Peta DAS menghitung IDW otomatis.' }];
    if (miss.length) C.push({ col: wr, t: 'Kolom stasiun tidak ada', d: 'Raw_CH: CH - ' + miss.join(', ') + '.' });
    if (neg) C.push({ col: wr, t: neg + ' nilai CH stasiun negatif', d: 'Raw_CH: nilai negatif diabaikan.' });
    return { chm, checks: C };
  }
  parseNb(X, wb, ds, nv, rows) {
    const ok = '#2E7D4F', wr = '#B7791F', bd = '#B42318', BL = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const lb = (s) => { const p = s.split('-'); return (+p[2]) + ' ' + BL[+p[1] - 1] + ' ' + p[0]; };
    const need = ['Simulasi Air', 'ECE', 'Perbandingan ECE', 'Kurva Tampungan'], miss = need.filter((n) => !wb.Sheets[n]);
    if (miss.length) return { nb: null, checks: [{ col: wr, t: 'Neraca Air tidak di-update', d: 'Sheet tidak ada: ' + miss.join(', ') + '.' }] };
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
    C.push(eOk ? { col: ok, t: 'ECE 12 bulan · skenario ' + sc, d: 'Total ' + ece.reduce((a, e) => a + e.ece, 0).toLocaleString('id-ID') + ' GWh.' } : { col: bd, t: 'Sheet ECE tidak lengkap', d: 'Baris 7–18 (Januari–Desember) harus berisi ECE dan inflow rencana.' });
    if (!eOk) fatal = true;
    const mono = curve.length >= 3 && curve.every((c, k) => !k || (c[0] > curve[k - 1][0] && c[1] > curve[k - 1][1]));
    C.push(mono ? { col: ok, t: 'Kurva tampungan ' + curve.length + ' titik', d: curve[0][0] + '–' + curve[curve.length - 1][0] + ' mdpl, naik konsisten.' } : { col: bd, t: 'Kurva tampungan tidak valid', d: 'Elevasi dan tampungan gabungan (kolom A dan D) harus naik berurutan.' });
    if (!mono) fatal = true;
    const RE = sim.filter((r) => r[4] === 'REAL');
    if (!sim.length || !RE.length || el0 == null) { C.push({ col: bd, t: 'Sheet Simulasi Air tidak terbaca', d: 'Perlu baris AWAL dan baris REAL (kolom A tanggal, G elevasi, H sumber inflow).' }); fatal = true; }
    else {
      const lr = RE[RE.length - 1][0], lb0 = rows[rows.length - 1][0];
      C.push(lr === lb0 ? { col: ok, t: 'Simulasi Air REAL s.d. ' + lb(lr), d: sim.length + ' hari, sama dengan Base Dashboard.' } : { col: wr, t: 'Tanggal tidak sama', d: 'Simulasi Air REAL s.d. ' + lb(lr) + ', Base Dashboard s.d. ' + lb(lb0) + '.' });
      const bm = new Map(rows.map((r) => [r[0], r[2]])), dif = RE.filter((r) => bm.has(r[0]) && Math.abs(bm.get(r[0]) - r[3]) > 0.01);
      if (dif.length) C.push({ col: wr, t: dif.length + ' hari elevasi beda > 1 cm', d: 'Simulasi Air vs Base Dashboard, mis. ' + dif.slice(0, 3).map((r) => lb(r[0])).join(', ') + '.' });
      const cm = +lr.slice(5, 7) - 1, empty = prod.slice(0, cm).filter((q) => q.real == null).length;
      if (empty) C.push({ col: wr, t: 'Realisasi produksi kosong ' + empty + ' bulan', d: 'Sheet Perbandingan ECE kolom D, sebelum bulan berjalan.' });
    }
    return { nb: fatal ? null : { sim, ece, prod, curve, el0, sc }, checks: fatal ? C.concat([{ col: bd, t: 'Neraca Air tidak akan di-update', d: 'Perbaiki sheet di atas. Data Dashboard tetap bisa disimpan.' }]) : C };
  }
  check(rows) {
    const H = window.HIDRO, BL = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const lb = (s) => { const p = s.split('-'); return (+p[2]) + ' ' + BL[+p[1] - 1] + ' ' + p[0]; };
    const C = [], ok = '#2E7D4F', wr = '#B7791F', bd = '#B42318';
    if (!rows.length) return { msg: 'Tidak ada baris data yang terbaca (kolom A tanggal dan kolom E elevasi harus terisi).', mc: bd, checks: [] };
    rows.sort((a, b) => a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0);
    const day = (s) => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) / 864e5;
    let dup = 0, gaps = [], jumps = [];
    for (let i = 1; i < rows.length; i++) {
      const g = day(rows[i][0]) - day(rows[i - 1][0]);
      if (g === 0) dup++; else if (g > 1) gaps.push(lb(rows[i - 1][0]) + ' → ' + lb(rows[i][0]) + ' (' + (g - 1) + ' hari)');
      if (g === 1 && Math.abs(rows[i][2] - rows[i - 1][2]) > 0.25) jumps.push(lb(rows[i][0]) + ' (' + ((rows[i][2] - rows[i - 1][2]) * 100).toFixed(0) + ' cm)');
    }
    C.push({ col: ok, t: rows.length + ' hari terbaca', d: lb(rows[0][0]) + ' s.d. ' + lb(rows[rows.length - 1][0]) });
    C.push(gaps.length ? { col: wr, t: gaps.length + ' celah tanggal', d: gaps.slice(0, 4).join(' · ') + (gaps.length > 4 ? ' · …' : '') } : { col: ok, t: 'Tanggal berurutan', d: 'Tidak ada hari yang hilang.' });
    if (dup) C.push({ col: bd, t: dup + ' tanggal ganda', d: 'Baris dengan tanggal sama, yang terakhir dipakai.' });
    const cnt = (k) => rows.filter((r) => r[k] == null).length;
    const em = [['CH', cnt(1)], ['outflow', cnt(3)], ['inflow', cnt(4)]].filter((x) => x[1]);
    const chE = rows.filter((r) => r[1] == null).slice(0, 4).map((r) => lb(r[0]));
    C.push(em.length ? { col: wr, t: 'Nilai kosong', d: em.map((x) => x[0] + ' ' + x[1] + ' hari').join(' · ') + (chE.length ? ' (CH: ' + chE.join(', ') + (cnt(1) > 4 ? ', …' : '') + ')' : '') } : { col: ok, t: 'CH, inflow, outflow lengkap', d: 'Tidak ada sel kosong.' });
    const ev = cnt(5); if (ev) C.push({ col: wr, t: 'Evaporasi kosong ' + ev + ' hari', d: 'Tidak dipakai di Dashboard, hanya dicatat.' });
    const out = rows.filter((r) => r[2] < 505 || r[2] > 515);
    C.push(out.length ? { col: bd, t: out.length + ' elevasi di luar 505–515 mdpl', d: out.slice(0, 4).map((r) => lb(r[0]) + ' = ' + r[2]).join(' · ') + '. Cek satuan (mdpl, bukan cm/m relatif).' } : { col: ok, t: 'Elevasi dalam rentang wajar', d: '505–515 mdpl.' });
    const neg = rows.filter((r) => (r[1] != null && r[1] < 0) || (r[3] != null && r[3] < 0)).length;
    if (neg) C.push({ col: bd, t: neg + ' hari CH/outflow negatif', d: 'Nilai negatif tidak wajar untuk CH dan outflow.' });
    if (jumps.length) C.push({ col: wr, t: jumps.length + ' lonjakan elevasi > 25 cm/hari', d: jumps.slice(0, 4).join(' · ') });
    const cur = new Map(H.base.map((r) => [r[0], r]));
    let nw = 0, ch = 0;
    rows.forEach((r) => { const o = cur.get(r[0]); if (!o) nw++; else if (r.some((v, i) => i && (v == null ? o[i] != null : o[i] == null || Math.abs(v - o[i]) > 0.0015))) ch++; });
    const lastOld = H.base[H.base.length - 1][0];
    C.push({ col: nw ? ok : wr, t: nw + ' hari baru, ' + ch + ' hari berubah', d: 'Dibanding data aktif (s.d. ' + lb(lastOld) + ').' + (rows[rows.length - 1][0] < lastOld ? ' File ini berakhir lebih awal dari data aktif.' : '') });
    const fatal = out.length > rows.length * 0.05;
    return { msg: fatal ? 'Banyak elevasi di luar rentang. Cek file sebelum disimpan.' : 'Cek selesai. Periksa catatan di bawah, lalu tekan Simpan.', mc: fatal ? '#B42318' : '#14202E', checks: C, fatal };
  }
  async onSave() {
    const H = window.HIDRO, u = this.state.up;
    if (!u.rows || u.phase !== 'ready') return;
    if (!H.db) { this.setUp({ msg: 'Database tidak tersedia di tampilan ini. Buka website dari claude.ai dalam keadaan login.', mc: '#B42318' }); return; }
    this.setUp({ phase: 'saving', msg: 'Menyimpan…', mc: '#14202E' });
    const by = {}; u.rows.forEach((r) => { (by[r[0].slice(0, 4)] = by[r[0].slice(0, 4)] || new Map()).set(r[0], r); });
    const n = new Date(), p2 = (x) => String(x).padStart(2, '0');
    const at = n.getFullYear() + '-' + p2(n.getMonth() + 1) + '-' + p2(n.getDate()) + ' ' + p2(n.getHours()) + ':' + p2(n.getMinutes());
    try {
      for (const y of Object.keys(by).sort()) {
        const rows = [...by[y].values()].map((r) => ({ d: r[0], ch: r[1], el: r[2], o: r[3], i: r[4], ev: r[5] }));
        const ch = {}; if (u.chm) Object.keys(u.chm).forEach((k) => { if (k.slice(0, 4) === y) ch[k] = u.chm[k]; });
        await H.db.doc('harian/y' + y).set(Object.keys(ch).length ? { y, rows, file: u.file, at, ch } : { y, rows, file: u.file, at });
      }
      if (u.nb) {
        const n = u.nb;
        await H.db.doc('harian/neraca').set({ kind: 'neraca', file: u.file, at, el0: n.el0, sc: n.sc, ece: n.ece, prod: n.prod,
          sim: n.sim.map((r) => ({ d: r[0], o: r[1], i: r[2], el: r[3], s: r[4] })), curve: n.curve.map((c) => ({ e: c[0], s: c[1] })) });
      }
      this.setUp({ phase: 'done', msg: 'Tersimpan (' + Object.keys(by).length + ' tahun, ' + u.rows.length + ' hari' + (u.nb ? ', Neraca Air ikut' : ', Neraca Air tidak') + (u.chm ? ', CH Peta DAS ikut' : '') + '). Website sudah memakai data baru.', mc: '#2E7D4F', rows: null, nb: null, chm: null });
    } catch (err) {
      this.setUp({ phase: 'ready', msg: 'Gagal menyimpan: ' + (err && err.message || err) + '. Hanya pemilik/editor website yang bisa menyimpan.', mc: '#B42318' });
    }
  }
  renderVals() {
    const H = window.HIDRO, B = H.base, n = B.length;
    const BL = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const f = (v, d) => v == null || isNaN(v) ? '–' : v.toFixed(d).replace('.', ',');
    const sg = (v, d) => v == null || isNaN(v) ? '–' : (v >= 0 ? '+' : '') + f(v, d);
    const lb = (s, y) => { const p = s.split('-'); return (+p[2]) + ' ' + BL[+p[1] - 1] + (y ? ' ' + p[0] : ''); };
    const doy = (s) => Math.round((Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) - Date.UTC(+s.slice(0, 4), 0, 1)) / 864e5);
    const el = {}; B.forEach((r) => { const y = r[0].slice(0, 4); (el[y] = el[y] || [])[doy(r[0])] = r[2]; });
    const YRS = Object.keys(el).sort(), yr = YRS.includes(this.state.yr) ? this.state.yr : YRS[YRS.length - 1];
    const X = (i) => 44 + i * 1040 / 365, Y = (v) => 16 + (513 - Math.max(508.7, Math.min(513.3, v))) / 4 * 248;
    const path = (a) => { let s = '', pen = false; for (let i = 0; i < a.length; i++) { const v = a[i]; if (v == null) { pen = false; continue; } s += (pen ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1) + ' '; pen = true; } return s.trim() || 'M0 0'; };
    const sel = el[yr], idx = []; sel.forEach((v, i) => { if (v != null) idx.push(i); });
    let mx = idx[0], mn = idx[0], sum = 0; idx.forEach((i) => { if (sel[i] > sel[mx]) mx = i; if (sel[i] < sel[mn]) mn = i; sum += sel[i]; });
    const dd = (i) => { const t = new Date(+yr, 0, 1 + i); return t.getDate() + ' ' + BL[t.getMonth()]; };
    const L = B[n - 1], P = B[n - 2], mon = L[0].slice(0, 7), M = B.filter((r) => r[0].slice(0, 7) === mon);
    const avg = (A, k) => { const v = A.map((r) => r[k]).filter((x) => x != null); return v.length ? v.reduce((a, b) => a + b, 0) / v.length : null; };
    const sm = (A, k) => A.reduce((a, r) => a + (r[k] || 0), 0);
    const r = {}, W = B.slice(n - 8);
    for (let j = 0; j < 7; j++) {
      const t = W[j + 1], pv = W[j], de = (t[2] - pv[2]) * 100;
      r['r' + j] = { d: lb(t[0]), ch: f(t[1], 1), el: f(t[2], 3), dEl: sg(de, 1), inf: f(t[4], 1), out: f(t[3], 1), bal: t[4] == null || t[3] == null ? '–' : sg(t[4] - t[3], 1) };
    }
    const W7 = W.slice(1), i7 = avg(W7, 4), o7 = avg(W7, 3);
    const gap = (510.1 - L[2]) * 100;
    const st = L[2] < 510.1 ? { t: 'KRITIS RENDAH', msg: 'Elevasi ' + f(gap, 1) + ' cm di bawah WLO 510,10', bg: '#FBE9E7', bd: '#E3A59E', fg: '#9A1C12', dot: '#B42318' }
      : L[2] > 512.2 ? { t: 'DI ATAS BATAS ATAS', msg: 'Elevasi ' + f((L[2] - 512.2) * 100, 1) + ' cm di atas 512,20', bg: '#FDF3E1', bd: '#E8C27A', fg: '#7A4E00', dot: '#B7791F' }
      : { t: 'NORMAL', msg: 'Elevasi dalam rentang operasi 510,10–512,20', bg: '#E8F5EC', bd: '#9BCFAE', fg: '#1E6B3A', dot: '#2E7D4F' };
    const u = this.state.up;
    return {
      ...r, yr, st, src: H.src,
      sub: 'Data harian ' + lb(B[0][0], 1) + ' – ' + lb(L[0], 1) + ' · PLTA Poso',
      years: YRS.map((y) => ({ y, pick: () => this.setState({ yr: y }), bg: y === yr ? '#14202E' : 'transparent', fg: y === yr ? '#ffffff' : '#14202E' })),
      c: { sel: path(sel), others: YRS.filter((y) => y !== yr).map((y) => path(el[y])).join(' '), lx: X(idx[idx.length - 1]).toFixed(1), ly: Y(sel[idx[idx.length - 1]]).toFixed(1) },
      s: { max: f(sel[mx], 3), maxD: dd(mx), min: f(sel[mn], 3), minD: dd(mn), avg: f(sum / idx.length, 3), n: idx.length },
      k: { tgl: 'data ' + lb(L[0], 1), mon: BL[+mon.slice(5) - 1], el: f(L[2], 3), dEl: P ? sg((L[2] - P[2]) * 100, 1) : '–', inf: f(L[4], 1), infM: f(avg(M, 4), 1), out: f(L[3], 1), outM: f(avg(M, 3), 1), ch: f(L[1], 1), chM: f(sm(M, 1), 1) },
      a: { ch: f(avg(W7, 1), 1), el: f(avg(W7, 2), 3), dEl: sg((W[7][2] - W[0][2]) * 100 / 7, 1), inf: f(i7, 1), out: f(o7, 1), bal: i7 == null || o7 == null ? '–' : sg(i7 - o7, 1) },
      up: { file: u.file, msg: u.msg || (H.db ? 'Pilih file untuk mulai.' : 'Pilih file untuk mulai. Penyimpanan aktif saat website dibuka dari claude.ai.'), mc: u.mc, checks: u.checks || [], dis: !(u.phase === 'ready' && u.rows && !u.fatal), note: u.phase === 'ready' && u.fatal ? 'Simpan dikunci: elevasi banyak di luar rentang.' : '' },
      onFile: (e) => this.onFile(e), onSave: () => this.onSave()
    };
  }
}'''
