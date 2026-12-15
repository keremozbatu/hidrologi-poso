import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
import sys,re,runpy,builtins,os,json
GEN=SRC_D+'/'
sys.path.insert(0,GEN)
import common
OUT=_os.path.join(SRC,'build')   # versi artifact claude.ai (tidak di-commit)
_os.makedirs(OUT,exist_ok=True)
os.makedirs(OUT,exist_ok=True)
# writes from the generators go to a throwaway folder, never over the design files
_open=builtins.open
def safe_open(p,mode='r',*a,**k):
    if 'w' in mode and '/_design/' in str(p): p=os.devnull   # output versi Design canvas tidak dipakai
    return _open(p,mode,*a,**k)
builtins.open=safe_open
CAP={}
cur=[None]
def page(title,body,script,w=1440,h=1300,act='Main',fixed=False):
    CAP[act]=dict(title=title,body=body,script=script,fixed=fixed); return ''
def top(left,right):
    return (f'<div class="cols"><div class="cm"><section class="card">\n{left}\n</section><!--SLOT--></div>'
            f'<aside class="rp"><section class="card rpc">\n{right}\n</section></aside></div>')
def bottom(c): return f'<!--BOT--><section class="card">\n{c}\n</section><!--/BOT-->'
common.SITE=True; common.page=page; common.top=top; common.bottom=bottom
for g in ['dash','telemetri','sim','peta','skem']:
    runpy.run_path(GEN+g+'.py',run_name='__main__')
builtins.open=_open
KEYS={'Main':'dashboard','DataTelemetri':'telemetri','Simulasi':'neraca','PetaDAS':'peta-das','Skematik':'skematik'}
def conv(b):
    m=re.search(r'<!--BOT-->(.*?)<!--/BOT-->',b,re.S)
    if m and '<!--SLOT-->' in b: b=b.replace(m.group(0),'').replace('<!--SLOT-->',m.group(1))
    b=b.replace('<!--SLOT-->','').replace('<!--BOT-->','').replace('<!--/BOT-->','')
    b=re.sub(r'<sc-for list="\{\{\s*([\w.$]+)\s*\}\}" as="(\w+)"[^>]*>',r'<template data-for="\1" data-as="\2">',b).replace('</sc-for>','</template>')
    b=re.sub(r'<sc-if value="\{\{\s*([\w.$]+)\s*\}\}"[^>]*>',r'<template data-if="\1">',b).replace('</sc-if>','</template>')
    b=re.sub(r'\bon(Click|Change|Input)="\{\{\s*([\w.$]+)\s*\}\}"',lambda m:f'data-on-{m.group(1).lower()}="{m.group(2)}"',b)
    b=re.sub(r'href="(\w+)\.dc\.html"',lambda m:f'href="#{KEYS[m.group(1)]}"',b)
    return b
pages=[]
for act,key in KEYS.items():
    c=CAP[act]; body=conv(c['body'])
    if c['fixed']:  # skematik: body is its own <main>; the side panel becomes the sticky right column
        body=body.replace('<main style="flex:1;min-width:0;padding:24px;box-sizing:border-box;display:flex;flex-direction:column;gap:16px">','<div class="skw">').replace('</main>','</div>')
        body=body.replace('<section style="flex:1;min-width:0;background:#fff;border:1px solid #DDE2E8;border-radius:10px;padding:16px 18px;display:flex;flex-direction:column;gap:12px">','<section class="card rpc sk-side">')
        body=body.replace('<div style="display:flex;gap:16px;align-items:stretch">','<div class="skrow">')
    cls=re.sub(r'class Component extends DCLogic',f'class C_{key.replace("-","_")} extends DCLogic',c['script'])
    pages.append((key,act,c['title'],body,cls))
IC=common.IC
nav=''.join(f'<a href="#{k}" data-k="{k}" class="nav"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{IC[a]}</svg><span>{l}</span></a>' for (a,l),k in zip(common.MENU,[KEYS[a] for a,_ in common.MENU]))
tpls='\n'.join(f'<template id="tpl-{k}">\n{b}\n</template>' for k,a,t,b,s in pages)
secs=''.join(f'<section class="page" id="pg-{k}" hidden></section>' for k,a,t,b,s in pages)
scripts='\n'.join(s for k,a,t,b,s in pages)
reg=','.join(f"'{k}':C_{k.replace('-','_')}" for k,a,t,b,s in pages)
titles=json.dumps({k:t for k,a,t,b,s in pages})
CSS=common.CSS.replace('body{margin:0;background:#F3F5F7}','')
import base64
_DJ=json.load(_open(GEN+'data.json'))
BASE0=json.dumps(_DJ['base'],separators=(',',':'))
NB0=json.dumps({'sim':_DJ['sim'],'ece':_DJ['ece'],'prod':_DJ['prod'],'curve':_DJ['curve'],'el0':511.502,'sc':'KERING'},separators=(',',':'))
LOGO=base64.b64encode(_open(SRC+'/logo.png','rb').read()).decode()
html=f'''<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dashboard Hidrologi PLTA Poso</title>
<meta name="claude:search" content="Website dashboard hidrologi Danau Poso dan DAS Poso untuk operasi PLTA: elevasi danau, inflow dan outflow, curah hujan, data telemetri ARR, AWLR dan AWS, neraca air berbasis ECE dengan simulasi, peta curah hujan bulanan IDW dengan lokasi stasiun, dan skema sistem air pembangkit. Data harian bisa diperbarui dengan upload file Excel yang dicek dulu sebelum disimpan. Mirip dashboard operasi SCADA atau portal hidrologi.">
<link rel="preconnect" href="https://fonts.googleapis.com">
{common.FONT}
<style>
:root{{color-scheme:light}}
*{{box-sizing:border-box}}
html{{scroll-padding-top:16px}}
body{{margin:0;background:#F3F5F7;color:#14202E;font-family:'IBM Plex Sans',system-ui,sans-serif;overflow-x:clip}}
{CSS}
.app{{display:flex;min-height:100vh}}
.side{{position:sticky;top:0;height:100vh;width:240px;flex:none;background:#14202E;color:#fff;padding:24px 14px;display:flex;flex-direction:column;gap:28px;overflow-y:auto}}
.brand{{display:flex;align-items:center;gap:12px;padding:0 6px}}
.logo{{width:48px;height:48px;flex:none;border-radius:10px;background:#fff;display:flex;align-items:center;justify-content:center}}
.logo img{{height:40px;width:auto;display:block}}
.side nav{{display:flex;flex-direction:column;gap:4px}}
.nav:focus-visible,button:focus-visible,input:focus-visible,a:focus-visible{{outline:3px solid #7FB4E0;outline-offset:2px}}
.foot{{margin-top:auto;padding:0 6px;font-size:12px;color:#B8C4D2;line-height:1.6}}
#view{{flex:1;min-width:0;padding:28px 32px 48px}}
.page{{display:flex;flex-direction:column;gap:16px;max-width:1640px}}
.page[hidden]{{display:none}}
.card{{background:#fff;border:1px solid #DDE2E8;border-radius:10px;padding:18px 20px;min-width:0}}
.cols{{display:flex;gap:16px;align-items:flex-start}}
.cm{{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:16px}}
.rp{{flex:0 0 400px;position:sticky;top:16px;max-height:calc(100vh - 32px);overflow-y:auto;border-radius:10px}}
.rpc{{display:flex;flex-direction:column;gap:14px}}
.skw{{display:flex;flex-direction:column;gap:16px}}
.upbtn{{position:relative;display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 16px;border-radius:8px;background:#1F6FB2;color:#fff;font-size:14px;font-weight:600;cursor:pointer}}
.upbtn:focus-within{{outline:3px solid #7FB4E0;outline-offset:2px}}
.upbtn input{{position:absolute;inset:0;opacity:0;cursor:pointer;width:100%}}
.savebtn{{min-height:44px;padding:0 18px;border-radius:8px;border:1px solid #2E7D4F;background:#2E7D4F;color:#fff;font:inherit;font-size:14px;font-weight:600;cursor:pointer}}
.savebtn:disabled{{background:#E6EAEF;border-color:#E6EAEF;color:#8A96A3;cursor:not-allowed}}
.skrow{{display:flex;gap:16px;align-items:flex-start}}
.skrow > section:first-child{{flex:none}}
.skfull{{background:#fff;border:1px solid #DDE2E8;border-radius:10px;justify-content:center;overflow:hidden}}
.skfull > section{{border:none!important;border-radius:0!important}}
.sk-side{{flex:1 1 300px;min-width:300px;position:sticky;top:16px;max-height:calc(100vh - 32px);overflow-y:auto}}
@media (max-width:1100px){{.cols,.skrow{{flex-direction:column;align-items:stretch}}.rp,.sk-side{{position:static;flex:auto;max-height:none;min-width:0}}}}
#pg-peta-das button:disabled{{background:#F1F3F5!important;color:#A3ADB8!important;border-color:#E6EAEF!important;cursor:not-allowed}}
@media (max-width:600px){{#pg-peta-das button[aria-label^="Kalibrasi alat"]>span{{font-size:9px!important;padding:1px 4px!important;line-height:11px!important}}#pg-peta-das button[aria-label^="Kalibrasi alat"] span[style*="font-weight:400"]{{display:none!important}}#pg-peta-das span[style*="border:1px solid #C2621A"]{{font-size:9px!important;padding:1px 4px!important;white-space:normal!important;display:inline-block;max-width:120px}}}}
@media (max-width:860px){{.app{{flex-direction:column}}.side{{position:sticky;top:0;z-index:5;height:auto;width:auto;flex-direction:row;align-items:center;gap:12px;padding:8px 10px;overflow-x:auto}}.side nav{{flex-direction:row}}.brand>div:last-child,.foot{{display:none}}.logo{{width:36px;height:36px}}.logo img{{height:30px}}.nav{{white-space:nowrap}}#view{{padding:16px 12px 40px}}}}
@media (prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important}}}}
</style>
</head>
<body>
<div class="app">
<aside class="side" aria-label="Navigasi">
<div class="brand"><div class="logo"><img src="data:image/png;base64,{LOGO}" alt="Logo PT Poso Energy"></div><div><div style="font-weight:600;font-size:15px">Hidrologi PLTA Poso</div><div style="font-size:12px;color:#B8C4D2">Danau Poso &amp; DAS</div></div></div>
<nav aria-label="Menu utama">{nav}</nav>
<div class="foot">Data harian s.d.<br><span style="color:#fff" id="foot-last">13 Des 2026</span><br>Telemetri: <span style="color:#fff">Nov 2026</span></div>
</aside>
<main id="view">{secs}</main>
</div>
{tpls}
<script>
{{
const BASE0 = {BASE0};
const NB0 = {NB0};
const H = window.HIDRO = {{ base: BASE0, src: 'Excel bawaan (s.d. 13 Des 2026)', nb: NB0, srcN: 'Excel bawaan (01. Analisa Hidrologi Base, sheet ECE, Perbandingan ECE, Simulasi Air, Kurva Tampungan)', db: null }};
class DCLogic {{ constructor(p) {{ this.props = p || {{}}; this.state = {{}}; }} setState(o) {{ Object.assign(this.state, o); this._r && this._r(); }} }}
{scripts}
const REG = {{{reg}}}, TITLES = {titles}, inst = {{}};
const HOLE = /\\{{\\{{\\s*([\\w.$]+)\\s*\\}}\\}}/g;
const get = (sc, p) => p.split('.').reduce((o, k) => (o == null ? undefined : o[k]), sc);
const sub = (s, sc) => s.replace(HOLE, (m, p) => {{ const v = get(sc, p); return v == null ? '' : String(v); }});
function build(src, sc, out) {{
  if (src.nodeType === 3) {{ out.push(document.createTextNode(src.data.includes('{{{{') ? sub(src.data, sc) : src.data)); return; }}
  if (src.nodeType !== 1) return;
  if (src.localName === 'template' && src.dataset.for) {{
    const list = get(sc, src.dataset.for) || [], as = src.dataset.as;
    list.forEach((it) => {{ const s2 = Object.assign({{}}, sc, {{ [as]: it }}); (src.content || src).childNodes.forEach((c) => build(c, s2, out)); }});
    return;
  }}
  if (src.localName === 'template' && src.dataset.if) {{ if (get(sc, src.dataset.if)) (src.content || src).childNodes.forEach((c) => build(c, sc, out)); return; }}
  const el = document.createElementNS(src.namespaceURI, src.tagName.toLowerCase() === src.tagName ? src.tagName : src.localName);
  for (const a of src.attributes) {{
    if (a.name.startsWith('data-on-')) {{ (el._on = el._on || {{}})[a.name.slice(8)] = get(sc, a.value); continue; }}
    let v = a.value;
    if (v.includes('{{{{')) {{
      const one = v.match(/^\\{{\\{{\\s*([\\w.$]+)\\s*\\}}\\}}$/);
      if (one) {{ const r = get(sc, one[1]); if (r === false || r == null) continue; v = String(r); }} else v = sub(v, sc);
    }}
    el.setAttribute(a.name, v);
  }}
  const kids = src.localName === 'template' && src.content ? src.content.childNodes : src.childNodes;
  const arr = []; kids.forEach((c) => build(c, sc, arr)); arr.forEach((n) => el.appendChild(n));
  out.push(el);
}}
function patch(o, n) {{
  const oc = [...o.childNodes], nc = [...n.childNodes];
  nc.forEach((x, i) => {{
    const y = oc[i];
    if (!y) {{ o.appendChild(x); return; }}
    if (y.nodeType === 3 && x.nodeType === 3) {{ if (y.data !== x.data) y.data = x.data; return; }}
    if (y.nodeType === 1 && x.nodeType === 1 && y.namespaceURI === x.namespaceURI && y.localName === x.localName) {{
      for (const a of [...y.attributes]) if (!x.hasAttribute(a.name)) y.removeAttribute(a.name);
      for (const a of x.attributes) if (y.getAttribute(a.name) !== a.value) {{ y.setAttribute(a.name, a.value); if (a.name === 'value' && 'value' in y) y.value = a.value; }}
      y._on = x._on; patch(y, x); return;
    }}
    o.replaceChild(x, y);
  }});
  for (let i = nc.length; i < oc.length; i++) oc[i].remove();
}}
function render(k) {{
  const c = inst[k] || (inst[k] = new REG[k]({{}}));
  c._r = () => render(k);
  let vals;
  try {{ vals = c.renderVals(); }} catch (e) {{ console.error(e); vals = {{}}; }}
  const tpl = document.getElementById('tpl-' + k), holder = document.createElement('div'), arr = [];
  tpl.content.childNodes.forEach((n) => build(n, vals, arr));
  arr.forEach((n) => holder.appendChild(n));
  patch(document.getElementById('pg-' + k), holder);
}}
function route() {{
  let h = location.hash.slice(1), k = REG[h] ? h : null, target = null;
  if (!k && h) {{
    for (const key in REG) {{ const t = document.getElementById('tpl-' + key); if (t.content.getElementById(h)) {{ k = key; target = h; break; }} }}
  }}
  k = k || 'dashboard';
  for (const key in REG) document.getElementById('pg-' + key).hidden = key !== k;
  document.querySelectorAll('.side .nav').forEach((a) => {{ a.classList.toggle('on', a.dataset.k === k); if (a.dataset.k === k) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); }});
  document.title = TITLES[k] + ' · Hidrologi PLTA Poso';
  render(k);
  fitSk();
  const t = target && document.getElementById(target);
  if (t) t.scrollIntoView(); else if (!target) window.scrollTo(0, 0);
}}
const fire = (type) => (e) => {{ let el = e.target; while (el && el !== document) {{ if (el._on && el._on[type]) {{ el._on[type](e); return; }} el = el.parentNode; }} }};
document.addEventListener('click', fire('click'));
document.addEventListener('input', fire('change'));
document.addEventListener('change', (e) => {{ if (e.target.type === 'file') fire('change')(e); }});
const BLM = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
function refresh() {{
  const L = H.base[H.base.length - 1][0].split('-');
  document.getElementById('foot-last').textContent = (+L[2]) + ' ' + BLM[+L[1] - 1] + ' ' + L[0];
  for (const k of ['dashboard', 'neraca']) if (!document.getElementById('pg-' + k).hidden) render(k);
}}
const num = (v) => typeof v === 'number' && isFinite(v) ? v : null;
const SRCL = (f, at) => (/ \\(Drive\\)$/.test(f) ? 'sinkron Drive ' + f.replace(/ \\(Drive\\)$/, '') : 'upload ' + f) + ' · ' + at;
function applyDb(docs) {{
  const by = {{}}, chm = {{}}; let src = null, nb = null, srcC = null;
  docs.forEach((v) => {{
    if (!v) return;
    if (v.kind === 'neraca') {{
      try {{
        const n = {{
          sim: (v.sim || []).filter((o) => o && typeof o.d === 'string' && num(o.el) != null).map((o) => [o.d, num(o.o), num(o.i), o.el, String(o.s || '')]),
          ece: (v.ece || []).map((e) => ({{ b: String(e.b || ''), ece: num(e.ece), turb: num(e.turb), gate: num(e.gate), inPlan: num(e.inPlan), inReal: num(e.inReal), elEnd: num(e.elEnd), dEl: num(e.dEl) }})),
          prod: (v.prod || []).map((q) => ({{ b: String(q.b || ''), plan: num(q.plan), real: num(q.real) }})),
          curve: (v.curve || []).filter((c) => c && num(c.e) != null && num(c.s) != null).map((c) => [c.e, c.s]),
          el0: num(v.el0), sc: String(v.sc || 'KERING')
        }};
        if (n.sim.length && n.ece.length === 12 && n.prod.length === 12 && n.curve.length >= 3 && n.el0 != null) nb = {{ n, src: SRCL(String(v.file || 'Excel'), String(v.at || '')) }};
      }} catch (e) {{ console.warn('neraca', e); }}
      return;
    }}
    if (!Array.isArray(v.rows) || !/^[0-9]{{4}}$/.test(String(v.y))) return;
    by[v.y] = v.rows.filter((o) => o && typeof o.d === 'string' && typeof o.el === 'number').map((o) => [o.d, num(o.ch), o.el, num(o.o), num(o.i), num(o.ev)]);
    if (!src || String(v.at) > src.at) src = {{ at: String(v.at || ''), file: String(v.file || 'Excel') }};
    if (v.ch && typeof v.ch === 'object') {{
      const ST = ['Tentena', 'Salukaia', 'Panjo', 'Mayasari', 'Tindoli', 'Sulewana', 'Pandiri'];
      Object.keys(v.ch).forEach((k) => {{
        const o = v.ch[k];
        if (!/^[0-9]{{4}}-[0-9]{{2}}$/.test(k) || k.slice(0, 4) !== String(v.y) || !o || typeof o.s !== 'object' || !(o.hb >= 1 && o.hb <= 31)) return;
        const s = {{}}; ST.forEach((n) => {{ const a = o.s[n]; if (Array.isArray(a) && typeof a[0] === 'number' && a[1] >= 1) s[n] = [a[0], Math.min(31, a[1] | 0)]; }});
        chm[k] = {{ s, th: num(o.th), hb: o.hb | 0, nd: (o.nd | 0) || 31, dup: Array.isArray(o.dup) ? o.dup.filter((n) => ST.includes(n)) : [] }};
      }});
      if (!srcC || String(v.at) > srcC.at) srcC = {{ at: String(v.at || ''), file: String(v.file || 'Excel') }};
    }}
  }});
  H.chm = chm; H.srcC = srcC ? SRCL(srcC.file, srcC.at) : '';
  if (nb) {{ H.nb = nb.n; H.srcN = nb.src; }}
  if (Object.keys(by).length) {{
    const m = new Map();
    BASE0.forEach((r) => {{ if (!by[r[0].slice(0, 4)]) m.set(r[0], r); }});
    Object.values(by).forEach((a) => a.forEach((r) => m.set(r[0], r)));
    const b = [...m.values()].sort((a, c) => a[0] < c[0] ? -1 : a[0] > c[0] ? 1 : 0);
    if (b.length >= 8) {{ H.base = b; H.src = SRCL(src.file, src.at); }}
  }}
  refresh();
}}
(async () => {{
  try {{
    if (!(window.claude && window.claude.use)) return;
    const db = await window.claude.use('db');
    if (!db) return;
    H.db = db; refresh();
    db.collection('harian').onSnapshot((snap) => applyDb(snap.docs.map((d) => d.data())), (err) => console.warn('db', err));
  }} catch (e) {{ console.warn('db', e); }}
}})();
function fitSk() {{
  const row = document.querySelector('#pg-skematik:not([hidden]) .skrow'); if (!row) return;
  const d = row.firstElementChild, side = !!row.querySelector('.sk-side') && getComputedStyle(row).flexDirection === 'row';
  const avail = row.clientWidth - (side ? 316 : 0);
  d.style.zoom = String(Math.max(0.3, Math.min(side ? 1 : 1.4, avail / 1042)));
}}
window.addEventListener('resize', fitSk);
window.addEventListener('hashchange', route);
route();
}}
</script>
</body>
</html>
'''
# --- normalisasi tipografi: angka KPI 24px/500 Mono, h3 14px, font-family selalu dikutip
_M="font-family:'IBM Plex Mono',monospace"
html=re.sub(r'<div style="'+re.escape(_M)+r';font-size:(?:20|22|30)px"','<div style="'+_M+';font-size:24px;font-weight:500"',html)
html=re.sub(r'<div style="'+re.escape(_M)+r';font-size:(?:20|22|30)px;','<div style="'+_M+';font-size:24px;',html)
html=html.replace("font-size:24px;font-weight:600;"+_M,"font-size:24px;font-weight:500;"+_M).replace(_M+";font-size:24px;font-weight:600",_M+";font-size:24px;font-weight:500")
html=html.replace('<h3 style="margin:0;font-size:13px','<h3 style="margin:0;font-size:14px')
html=html.replace('font-family:IBM Plex Mono"',_M+'"').replace('font-family:IBM Plex Mono;',_M+';')
_open(OUT+'/index.html','w').write(html)
# --- varian GitHub Pages: database = Google Sheet lewat Apps Script (config.js)
GH=_os.path.dirname(SRC)   # folder dashboard/ (GitHub Pages)
GS_JS = r"""
// Google Sheet (Apps Script) sebagai database saat website dibuka di luar claude.ai
(() => {
  const C = window.HIDRO_GS || {}, url = String(C.url || '').trim();
  if (!/^https:\/\/script\.google\.com\/macros\/s\/[\w-]+\/exec$/.test(url)) { if (url) console.warn('config.js: url Apps Script tidak valid'); return; }
  const KEY = 'hidroPosoAdminKey';
  let timer = null;
  const load = async () => {
    const r = await fetch(url + '?a=get&t=' + Date.now(), { cache: 'no-store' });
    const j = await r.json();
    if (!j.ok) throw new Error(j.msg || j.err || 'gagal baca');
    applyDb(Array.isArray(j.docs) ? j.docs : []);
  };
  H.db = {
    gs: true,
    doc: (path) => ({
      set: async (data) => {
        let key = sessionStorage.getItem(KEY) || localStorage.getItem(KEY);
        if (!key) key = (window.prompt('Kode admin untuk menyimpan ke Google Sheet:') || '').trim();
        if (!key) throw new Error('kode admin belum diisi');
        const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify({ key, path, data }) });
        const j = await r.json();
        if (!j.ok) { if (j.err === 'key') { localStorage.removeItem(KEY); sessionStorage.removeItem(KEY); } throw new Error(j.msg || j.err || 'ditolak'); }
        localStorage.setItem(KEY, key);
        clearTimeout(timer); timer = setTimeout(() => load().catch((e) => console.warn('gs', e)), 800);
      }
    })
  };
  refresh();
  load().catch((e) => console.warn('gs', e));
})();
"""
anchor="(async () => {\n  try {\n    if (!(window.claude && window.claude.use)) return;"
assert html.count(anchor)==1
gh=html.replace(anchor, GS_JS + anchor)
gh=gh.replace('<script>\n', '<script src="config.js"></script>\n<script>\n', 1) if '<script>\n' in gh else gh
reps=[("Database tidak tersedia di tampilan ini. Buka website dari claude.ai dalam keadaan login.","Penyimpanan belum aktif: isi alamat Apps Script di dashboard/config.js."),
      ("Pilih file untuk mulai. Penyimpanan aktif saat website dibuka dari claude.ai.","Pilih file untuk mulai. Penyimpanan belum aktif (config.js belum diisi)."),
      (". Hanya pemilik/editor website yang bisa menyimpan.",". Simpan butuh kode admin yang benar."),
      ("Penyimpanan aktif saat website dibuka dari claude.ai","Penyimpanan ke Google Sheet butuh kode admin")]
for a,b in reps: gh=gh.replace(a,b)
os.makedirs(GH,exist_ok=True)
_open(GH+'/index.html','w').write(gh)
print('gh', len(gh), gh.count('config.js'), 'claude.ai' in gh)
print(len(html), [p[0] for p in pages])

# Apps Script: salin parser bersama (parse_core.js) ke Code.gs agar sinkron Drive = upload web
_gs=GH+'/apps-script/Code.gs'
_core=_open(SRC+'/parse_core.js',encoding='utf-8').read().rstrip('\n')
_m0='// ==== PARSER (disalin otomatis dari dashboard/src/parse_core.js oleh build_site.py, jangan edit di sini) ===='
_m1='// ==== /PARSER ===='
_t=_open(_gs,encoding='utf-8').read()
assert _t.count(_m0)==1 and _t.count(_m1)==1, 'penanda PARSER di Code.gs hilang'
_t=_t[:_t.index(_m0)+len(_m0)]+'\n'+_core+'\n'+_t[_t.index(_m1):]
_open(_gs,'w',encoding='utf-8').write(_t)
print('Code.gs parser', len(_core))
