import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
SITE=False
FONT='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600;700&display=swap">'
CSS='''body{margin:0;background:#F3F5F7}
a{color:#1F6FB2}a:hover{color:#174F80}
.nav{color:#D6DEE8;text-decoration:none;padding:0 12px;min-height:44px;border-radius:8px;font-size:14px;display:flex;align-items:center;gap:12px;box-sizing:border-box}
.nav:hover{background:#22344A;color:#fff}
.nav.on{background:#1F6FB2;color:#fff;font-weight:500}
.t{width:100%;border-collapse:separate;border-spacing:0;overflow:clip;font-size:13px}
.t th,.t td{padding:9px 10px;border-bottom:1px solid #E6EAEF;text-align:right}
.t thead th{background:#F3F5F7;color:#5A6675;font-weight:600;font-size:12px}
.t tbody tr:last-child td,.t tbody tr:last-child th{border-bottom:none}
.t tfoot th,.t tfoot td{border-top:2px solid #14202E;border-bottom:none;font-weight:600}'''
IC={
'Main':'<rect x="3" y="3" width="7" height="9" rx="1"></rect><rect x="14" y="3" width="7" height="5" rx="1"></rect><rect x="14" y="12" width="7" height="9" rx="1"></rect><rect x="3" y="16" width="7" height="5" rx="1"></rect>',
'DataTelemetri':'<path d="M4.9 19.1a10 10 0 0 1 0-14.2M19.1 4.9a10 10 0 0 1 0 14.2M7.8 16.2a6 6 0 0 1 0-8.4M16.2 7.8a6 6 0 0 1 0 8.4"></path><circle cx="12" cy="12" r="2"></circle>',
'DataHujan':'<path d="M20 16.6A5 5 0 0 0 18 7h-1.3A8 8 0 1 0 4 15.3"></path><path d="M8 19v2M8 13v2M16 19v2M16 13v2M12 21v2M12 15v2"></path>',
'DataInflow':'<path d="M2 6c2-2 4-2 6 0s4 2 6 0 4-2 6 0"></path><path d="M2 12c2-2 4-2 6 0s4 2 6 0 4-2 6 0"></path><path d="M2 18c2-2 4-2 6 0s4 2 6 0 4-2 6 0"></path>',
'Simulasi':'<path d="M12 3v18M5 21h14M3 7h18"></path><path d="M6 7l-3 7a3 3 0 0 0 6 0zM18 7l-3 7a3 3 0 0 0 6 0z"></path>',
'Skematik':'<rect x="2" y="9" width="6" height="6" rx="1"></rect><rect x="16" y="3" width="6" height="6" rx="1"></rect><rect x="16" y="15" width="6" height="6" rx="1"></rect><path d="M8 12h4M12 6v12M12 6h4M12 18h4"></path>',
'PetaDAS':'<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"></path><path d="M9 4v14M15 6v14"></path>',
}
MENU=[('Main','Dashboard'),('DataTelemetri','Data Telemetri'),('Simulasi','Neraca Air'),('PetaDAS','Peta DAS'),('Skematik','Peta Skematik')]
def link(k,lbl,act):
    return f'<a href="{k}.dc.html" class="nav{" on" if k==act else ""}"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{IC[k]}</svg>{lbl}</a>'
def sidebar(act,style="flex:1 1 220px"):
    return (f'<aside style="{style};background:#14202E;color:#fff;padding:24px 14px;box-sizing:border-box;display:flex;flex-direction:column;gap:28px">\n'
    '<div style="display:flex;align-items:center;gap:12px;padding:0 6px">\n<div data-picture-slot="contain" style="width:48px;height:48px;flex:none;border-radius:10px;background:#22344A;color:#B8C4D2;font-size:11px;display:flex;align-items:center;justify-content:center">Logo</div>\n'
    '<div><div style="font-weight:600;font-size:15px">Hidrologi PLTA Poso</div><div style="font-size:12px;color:#B8C4D2">Danau Poso &amp; DAS</div></div>\n</div>\n'
    '<nav aria-label="Menu utama" style="display:flex;flex-direction:column;gap:4px">\n'+"\n".join(link(k,l,act) for k,l in MENU)+
    '\n</nav>\n'
    '<div style="margin-top:auto;padding:0 6px;font-size:12px;color:#B8C4D2;line-height:1.6">Data harian s.d.<br><span style="color:#fff">13 Des 2026</span><br>Telemetri: <span style="color:#fff">Nov 2026</span></div>\n</aside>')
def page(title,body,script,w=1440,h=1300,act='Main',fixed=False):
    if fixed:
        root=f'<div style="display:flex;width:{w}px;height:{h}px;font-family:\'IBM Plex Sans\',system-ui,sans-serif;color:#14202E;background:#F3F5F7">\n{sidebar(act,"width:240px;flex:none")}\n{body}\n</div>'
    else:
        root=f'<div style="display:flex;flex-wrap:wrap;min-height:100vh;font-family:\'IBM Plex Sans\',system-ui,sans-serif;color:#14202E">\n{sidebar(act)}\n<main style="flex:999 1 560px;min-width:0;padding:28px 32px 48px;box-sizing:border-box;display:flex;flex-direction:column;gap:16px">\n{body}\n</main>\n</div>'
    return f'''<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONT}
<style>
{CSS}
</style>
</helmet>
{root}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
{script}
</script>
</body>
</html>
'''
GEN='''  gen() {
    const N = 30, M = [1.6, 1.15, 0.75, 1.0, 0.4], LAST = [32, 21.5, 14, null, 7];
    const BL = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const st = [[], [], [], [], []], rain = [], inf = [], out = [], tma = [], dates = [];
    for (let i = 0; i < N; i++) {
      const b = Math.max(0, 26 * Math.sin(0.9 * i) + 12 * Math.cos(0.37 * i) - 6); let s = 0, n = 0;
      for (let k = 0; k < 5; k++) { const v = i === N - 1 ? LAST[k] : Math.round(b * M[k] * (1 + 0.15 * Math.sin(i + k * 1.7)) * 2) / 2; st[k].push(v); if (v != null) { s += v; n++; } }
      rain.push(Math.round(s / n * 10) / 10);
      const d = new Date(2026, 10, 15 + i); dates.push(d.getDate() + ' ' + BL[d.getMonth()]);
    }
    for (let i = 0; i < N; i++) {
      inf.push(144 + 0.9 * (rain[i - 1] || 0) + 0.5 * (rain[i - 2] || 0) + 8 * Math.sin(i / 5));
      out.push(i === 10 || i === 11 ? 100 : 150);
      tma.push(i ? tma[i - 1] + (inf[i] - out[i]) * 0.0864 / 17.1 - 0.004 : 509.6);
    }
    const x = (i) => 44 + i * 640 / (N - 1);
    const line = (a, fy) => a.map((v, i) => (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + fy(v).toFixed(1)).join(' ');
    const f = (v, d) => v == null ? '–' : v.toFixed(d).replace('.', ',');
    const nf = (v) => Math.round(v).toLocaleString('id-ID');
    return { N, st, rain, inf, out, tma, dates, x, line, f, nf };
  }'''
XLAB='<g font-size="12" fill="#5A6675" text-anchor="middle"><text x="44" y="290">15 Nov</text><text x="198.5" y="290">22 Nov</text><text x="353" y="290">29 Nov</text><text x="507.5" y="290">6 Des</text><text x="662" y="290">13 Des</text></g>'
CARD='background:#fff;border:1px solid #DDE2E8;border-radius:10px;padding:18px 20px'
def head(h1,sub,right=''):
    return f'<div style="display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:12px">\n<div><h1 style="margin:0;font-size:26px;font-weight:600">{h1}</h1><p style="margin:4px 0 0;color:#5A6675;font-size:14px">{sub}</p></div>\n{right}\n</div>'
def top(left,right):
    return f'<div style="display:flex;flex-wrap:wrap;gap:16px;align-items:stretch">\n<section style="flex:3 1 520px;min-width:0;{CARD}">\n{left}\n</section>\n<section style="flex:2 1 320px;min-width:0;{CARD};display:flex;flex-direction:column;gap:14px">\n{right}\n</section>\n</div>'
def bottom(c):
    return f'<section style="{CARD}">\n{c}\n</section>'
def h2(t,legend=''):
    return f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline"><h2 style="margin:0;font-size:16px;font-weight:600">{t}</h2>{legend}</div>'
def leg(items):
    return '<div style="display:flex;flex-wrap:wrap;gap:14px;font-size:12px;color:#5A6675">'+''.join(f'<span><span style="display:inline-block;vertical-align:middle;{s}"></span> {t}</span>' for s,t in items)+'</div>'
def chip(color,bold,txt):
    return f'<div style="display:flex;gap:10px;font-size:13px;line-height:1.45;flex:1 1 220px"><span style="flex:none;width:8px;height:8px;margin-top:6px;border-radius:50%;background:{color}"></span><div><b>{bold}</b><br><span style="color:#5A6675">{txt}</span></div></div>'
MONO="font-family:'IBM Plex Mono',monospace"
