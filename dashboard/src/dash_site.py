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

SCRIPT=open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'parse_core.js'),encoding='utf-8').read()+r'''
class Component extends DCLogic {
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
      const wb = X.read(await fl.arrayBuffer(), Object.assign({ type: 'array' }, HP.READ_OPTS));
      const r = HP.read(X, wb);
      const checks = r.rows.length ? r.rowChecks.concat([this.cmp(r.rows)], r.nbChecks, r.chChecks) : [];
      this.setUp({ phase: 'ready', rows: r.rows, nb: r.nb, chm: r.chm, msg: r.msg, mc: r.mc, fatal: r.fatal, checks });
    } catch (err) {
      this.setUp({ phase: 'error', msg: err.message || String(err), mc: '#B42318', checks: [], rows: null });
    }
  }
  cmp(rows) {
    // dibanding data aktif di website (hanya untuk upload manual)
    const H = window.HIDRO, lb = HP.lb;
    const cur = new Map(H.base.map((r) => [r[0], r]));
    let nw = 0, ch = 0;
    rows.forEach((r) => { const o = cur.get(r[0]); if (!o) nw++; else if (r.some((v, i) => i && (v == null ? o[i] != null : o[i] == null || Math.abs(v - o[i]) > 0.0015))) ch++; });
    const lastOld = H.base[H.base.length - 1][0];
    return { col: nw ? '#2E7D4F' : '#B7791F', t: nw + ' hari baru, ' + ch + ' hari berubah', d: 'Dibanding data aktif (s.d. ' + lb(lastOld) + ').' + (rows[rows.length - 1][0] < lastOld ? ' File ini berakhir lebih awal dari data aktif.' : '') };
  }
  async onSave() {
    const H = window.HIDRO, u = this.state.up;
    if (!u.rows || u.phase !== 'ready') return;
    if (!H.db) { this.setUp({ msg: 'Database tidak tersedia di tampilan ini. Buka website dari claude.ai dalam keadaan login.', mc: '#B42318' }); return; }
    this.setUp({ phase: 'saving', msg: 'Menyimpan…', mc: '#14202E' });
    const n = new Date(), p2 = (x) => String(x).padStart(2, '0');
    const at = n.getFullYear() + '-' + p2(n.getMonth() + 1) + '-' + p2(n.getDate()) + ' ' + p2(n.getHours()) + ':' + p2(n.getMinutes());
    const D = HP.docs(u, u.file, at), ny = D.filter((d) => d.path !== 'harian/neraca').length;
    try {
      for (const d of D) await H.db.doc(d.path).set(d.data);
      this.setUp({ phase: 'done', msg: 'Tersimpan (' + ny + ' tahun, ' + u.rows.length + ' hari' + (u.nb ? ', Neraca Air ikut' : ', Neraca Air tidak') + (u.chm ? ', CH Peta DAS ikut' : '') + '). Website sudah memakai data baru.', mc: '#2E7D4F', rows: null, nb: null, chm: null });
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
