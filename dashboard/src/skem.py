import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
import sys;sys.path.insert(0,SRC)
from common import *
SANS="font-family:'IBM Plex Sans',sans-serif"
n=[0]
WATER='#2F8FD0'; PEN='#C9A227'
def arrow(x,y,length,d,label,color=WATER,dash=False,head=True,sw=5):
    n[0]+=1;i=n[0];h=6 if head else 0
    st=f"overflow: visible; fill: none; stroke: {color}; stroke-width: {sw}; stroke-linecap: butt; stroke-linejoin: round"+("; stroke-dasharray: 8 6" if dash else "")
    mk=f'<defs><marker id="sk-head-{i}" orient="auto" markerWidth="4" markerHeight="4" refX="1" refY="2" overflow="visible"><path d="M0 0 L3 2 L0 4 Z" fill="{color}" stroke="none" style="stroke: none; fill: {color}"/></marker></defs>' if head else ''
    me=f' marker-end="url(#sk-head-{i})"' if head else ''
    if d in('r','l'):
        p=f"M 0 6 L {length-h} 6" if d=='r' else f"M {length} 6 L {h} 6"
        return f'<svg role="img" aria-label="{label}" width="{length}" height="12" viewBox="0 0 {length} 12" preserveAspectRatio="none" style="position:absolute;left:{x}px;top:{y-6}px;width:{length}px;height:12px;{st}">{mk}<path d="{p}"{me}></path></svg>'
    p=f"M 6 0 L 6 {length-h}" if d=='d' else f"M 6 {length} L 6 {h}"
    return f'<svg role="img" aria-label="{label}" width="12" height="{length}" viewBox="0 0 12 {length}" preserveAspectRatio="none" style="position:absolute;left:{x-6}px;top:{y}px;width:12px;height:{length}px;{st}">{mk}<path d="{p}"{me}></path></svg>'
def lbl(x,y,t,color='#174F80',anchor='l'):
    tf='' if anchor=='l' else ('transform:translateX(-100%);' if anchor=='r' else 'transform:translateX(-50%);')
    return f'<div style="position:absolute;left:{x}px;top:{y}px;{tf}font-size:12px;color:{color};white-space:nowrap;line-height:1.3">{t}</div>'
def card(x,y,w,h,inner,bg='#fff',bd='#C9D1DA'):
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;background:{bg};border:1px solid {bd};border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;gap:8px">{inner}</div>'
def kv(k,v,u,vc='#14202E',big=False):
    return f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-size:13px"><span style="color:#5A6675">{k}</span><span style="{MONO};font-size:{20 if big else 15}px;font-weight:500;color:{vc}">{v}<span style="font-size:11px;color:#5A6675;{SANS}"> {u}</span></span></div>'
def ttl(t,sub=''):
    return f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px"><b style="font-size:15px">{t}</b><span style="font-size:12px;color:#5A6675">{sub}</span></div>'
def plant(name,total,units,load,tf,sens,cap=''):
    on=[float(l.replace(',','.'))>0 for l in load]
    w=f'{70/len(units):.1f}'
    hd=''.join(f'<th scope="col" style="width:{w}%;text-align:center;padding:4px 2px;background:{"#2E7D4F" if o else "#F3F5F7"};color:{"#fff" if o else "#5A6675"}">{u}</th>' for u,o in zip(units,on))
    row=lambda k,vals,unit:f'<tr><th scope="row" style="text-align:left;font-weight:500;padding:5px 4px;{SANS};font-size:12px">{k} <span style="color:#5A6675;font-weight:400">{unit}</span></th>'+''.join(f'<td style="text-align:center;padding:5px 2px{";font-weight:600" if o and k=="Beban" else ""}">{v}</td>' for v,o in zip(vals,on))+'</tr>'
    srow='<tr><th scope="row" style="text-align:left;font-weight:500;padding:5px 4px;'+SANS+';font-size:12px">Flow sens <span style="color:#5A6675;font-weight:400">m³/s</span></th>'+''.join(f'<td colspan="{c}" style="text-align:center;padding:5px 2px;border-left:1px solid #E6EAEF">{v}</td>' for c,v in sens)+'</tr>'
    tb=f'<table class="t" style="font-size:13px;table-layout:fixed"><thead><tr><th scope="col" style="width:30%;text-align:left;padding:4px">Unit</th>{hd}</tr></thead><tbody style="{MONO}">{row("Beban",load,"MW")}{row("Turbine flow",tf,"m³/s")}{srow}</tbody></table>'
    return ttl(name,cap)+f'<div style="display:flex;align-items:baseline;gap:8px"><span style="font-size:12px;color:#5A6675">Total load</span><span style="{MONO};font-size:24px;font-weight:600">{total}</span><span style="font-size:12px;color:#5A6675">MW</span></div>'+tb
D=[]
# lake
D.append(card(16,16,250,176,ttl('Danau Poso','lake')+f'<div style="height:16px;border-radius:4px;background:linear-gradient(#7FC1EA,#2F8FD0)"></div>'+kv('Level','509,56','mdpl','#B42318',True)+kv('Outlet flow','160,10','m³/s')+'<div style="display:flex;gap:8px">'+f'<div style="flex:1;border-top:1px solid #E6EAEF;padding-top:6px">{kv("Used","66,81","")}</div><div style="flex:1;border-top:1px solid #E6EAEF;padding-top:6px">{kv("Spare","93,29","")}</div></div>',bg='#F4F9FD',bd='#9CC3E6'))
D.append(arrow(266,96,50,'r','Aliran danau ke bendungan'))
# dam
gates='<table class="t" style="font-size:12px;table-layout:fixed"><thead><tr><th scope="col" style="width:25%;text-align:left;padding:4px">Gate</th><th scope="col" style="width:18%;padding:4px">mm</th><th scope="col" style="width:18%;padding:4px">%</th><th scope="col" style="width:39%;text-align:left;padding:4px">Status</th></tr></thead><tbody style="'+MONO+'">'+''.join(f'<tr><th scope="row" style="text-align:left;padding:4px;{SANS};font-weight:500">Radial {g}</th><td style="padding:4px">{a}</td><td style="padding:4px">{b}</td><td style="text-align:left;padding:4px;{SANS};color:#1E5C38;font-weight:600">Normal</td></tr>' for g,a,b in [(1,'−1','−0,0'),(2,'0','0,0'),(3,'−2','−0,0')])+f'<tr><th scope="row" style="text-align:left;padding:4px;{SANS}">Total</th><td style="padding:4px">−3</td><td style="padding:4px">−0,0</td><td style="padding:4px"><br></td></tr></tbody></table>'
D.append(card(316,16,320,236,ttl('Bendungan','3 radial gate')+kv('Dam level','509,38','mdpl')+gates))
D.append(arrow(636,60,150,'r','Aliran radial gate ke sungai',dash=True,sw=3))
D.append(lbl(646,34,'R. gate outlet <b style="font-family:IBM Plex Mono">−0,00</b> m³/s'))
D.append(lbl(792,52,'Sungai Poso','#5A6675'))
EF='#0F7B6C'
D.append(arrow(636,130,150,'r','Debit lingkungan dari bendungan ke Sungai Poso',color=EF,sw=4))
D.append(lbl(646,92,'Debit lingkungan (e-flow)<br><b style="font-family:IBM Plex Mono">5,00</b> m³/s',EF))
D.append(lbl(792,122,'Sungai Poso','#5A6675'))
# headrace
D.append(arrow(476,252,40,'d','Headrace ke PLTA Poso 1',color=PEN))
D.append(lbl(490,260,'Headrace','#7A5C00'))
# Poso 1
D.append(card(236,292,480,200,plant('PLTA Poso 1','29,56',['U1','U2','U3','U4'],['0,00','0,00','0,00','29,56'],['0,00','0,00','0,00','66,81'],[(2,'0,00'),(2,'65,17')],'4 unit')))
# tailrace P1 -> weir
D.append(arrow(716,452,84,'r','Tailrace Poso 1 ke weir'))
D.append(lbl(722,402,'Tailrace P1<br><b style="font-family:IBM Plex Mono">66,81</b> m³/s'))
# weir / headpond
D.append(card(800,372,224,156,ttl('Weir · Headpond','Poso 2')+kv('Level','452,25','mdpl',big=True)+kv('Weir inlet','66,81','m³/s')+kv('Spill flow','−3,52','m³/s','#B42318'),bg='#F4F9FD',bd='#9CC3E6'))
# penstocks
D.append(arrow(900,528,62,'d','Penstock ke PLTA Poso 2B',color=PEN))
D.append(arrow(830,528,34,'d','Penstock ke PLTA Poso 2A',color=PEN,head=False))
D.append(arrow(266,556,570,'l','Penstock ke PLTA Poso 2A',color=PEN,head=False))
D.append(arrow(266,556,34,'d','Penstock ke PLTA Poso 2A',color=PEN))
D.append(lbl(560,532,'Penstock','#7A5C00'))
D.append(card(16,590,500,200,plant('PLTA Poso 2A','47,06',['U1','U2','U3'],['47,06','0,00','0,00'],['37,65','0,00','0,00'],[(1,'39,80'),(1,'0,00'),(1,'0,00')],'3 unit')))
D.append(card(560,590,464,200,plant('PLTA Poso 2B','40,85',['U1','U2','U3','U4'],['0,00','40,85','0,00','0,00'],['0,00','32,68','0,00','0,00'],[(2,'15,01'),(2,'0,00')],'4 unit')))
# tailrace 2A/2B
D.append(arrow(266,790,48,'d','Tailrace Poso 2A ke sungai'))
D.append(arrow(792,790,48,'d','Tailrace Poso 2B ke sungai'))
D.append(lbl(280,798,'Tailrace 2A <b style="font-family:IBM Plex Mono">37,65</b> m³/s'))
D.append(lbl(806,798,'Tailrace 2B <b style="font-family:IBM Plex Mono">32,68</b> m³/s'))
D.append('<div style="position:absolute;left:16px;top:838px;width:1008px;height:26px;border-radius:6px;background:linear-gradient(90deg,#BFDDF2,#7FC1EA);color:#174F80;font-size:12px;font-weight:600;display:flex;align-items:center;padding-left:12px;box-sizing:border-box">Sungai Poso (hilir) · total tailrace Poso 2 = 70,33 m³/s</div>')
diagram=f'<section aria-label="Skema sistem air PLTA Poso" style="flex:none;width:1042px;height:882px;position:relative;background:#fff;border:1px solid #DDE2E8;border-radius:10px;box-sizing:border-box">\n'+'\n'.join(D)+'\n</section>'
def mini(l,v,u,sub='',vc='#14202E'):
    return f'<div style="border:1px solid #E6EAEF;border-radius:8px;padding:10px 12px"><div style="font-size:12px;color:#5A6675">{l}</div><div style="{MONO};font-size:20px;font-weight:500;color:{vc}">{v}<span style="font-size:12px;color:#5A6675;{SANS}"> {u}</span></div>'+(f'<div style="font-size:12px;color:#5A6675">{sub}</div>' if sub else '')+'</div>'
def chk(kind,b,t):
    col={'bad':'#B42318','warn':'#B7791F','ok':'#2E7D4F'}[kind]
    return f'<div style="display:flex;gap:10px;font-size:13px;line-height:1.45"><span style="flex:none;width:8px;height:8px;margin-top:6px;border-radius:50%;background:{col}"></span><div><b>{b}</b><br><span style="color:#5A6675">{t}</span></div></div>'
side=f'''<section style="flex:1;min-width:0;background:#fff;border:1px solid #DDE2E8;border-radius:10px;padding:16px 18px;display:flex;flex-direction:column;gap:12px">
{h2('Ringkasan')}
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px">
{mini('Total beban','117,47','MW','Freq 49,96 Hz')}
{mini('Poso 1','29,56','MW','1 / 4 unit jalan')}
{mini('Poso 2','87,91','MW','2 / 7 unit jalan')}
{mini('Spare Poso 2','−4,40','MW','capability 83,51','#B42318')}
</div>
<div style="border-top:1px solid #E6EAEF;padding-top:12px;display:flex;flex-direction:column;gap:10px">
<h3 style="margin:0;font-size:14px;font-weight:600">Cek konsistensi data</h3>
{chk('ok','Σ beban cocok','29,56 + 47,06 + 40,85 = 117,47 MW.')}
{chk('ok','Spare = outlet − used','160,10 − 66,81 = 93,29 m³/s.')}
{chk('warn','Debit lingkungan 5,00 m³/s','Ditetapkan dari bendungan ke Sungai Poso. Snapshot SCADA belum mencatatnya (R. gate outlet −0,00). Spare tersisa 93,29 − 5,00 = 88,29 m³/s.')}
{chk('ok','Level danau cocok','SCADA 509,56 vs rata-rata harian 13 Des 509,577 (selisih 1,7 cm).')}
{chk('warn','Headpond sedang turun','Turbine flow Poso 2 = 70,33 &gt; weir inlet 66,81. Spill −3,52 = defisit, bukan limpasan.')}
{chk('warn','Poso 2 di atas capability','87,91 MW vs 83,51 MW (spare −4,40).')}
{chk('bad','Flow sens 2B U1–2 janggal','15,01 vs turbine flow 32,68 m³/s (−54%). Poso 1 U3–4 −2,5%, 2A U1 +5,7%.')}
</div>
<div style="border-top:1px solid #E6EAEF;padding-top:12px;margin-top:auto">
<h3 style="margin:0 0 8px;font-size:14px;font-weight:600">Legenda</h3>
<div style="display:flex;flex-direction:column;gap:6px;font-size:13px">
<span><span style="display:inline-block;vertical-align:middle;width:22px;height:5px;background:{WATER}"></span> Saluran terbuka / tailrace</span>
<span><span style="display:inline-block;vertical-align:middle;width:22px;height:5px;background:{PEN}"></span> Headrace / penstock</span>
<span><span style="display:inline-block;vertical-align:middle;width:22px;border-top:3px dashed {WATER}"></span> Radial gate (tertutup)</span>
<span><span style="display:inline-block;vertical-align:middle;width:22px;border-top:4px solid #0F7B6C"></span> Debit lingkungan (e-flow)</span>
<span><span style="display:inline-block;vertical-align:middle;width:22px;height:14px;background:#2E7D4F;border-radius:2px"></span> Unit beroperasi</span>
</div>
</div>
</section>'''
head_=head('Peta Skematik','Sistem air PLTA Poso 515 MW · snapshot SCADA Water Management 13/12/2026 14:17:25','<div style="display:flex;gap:8px;font-size:13px"><span style="border:1px solid #C9D1DA;background:#fff;border-radius:8px;padding:8px 12px">Total <b style="font-family:IBM Plex Mono">117,47</b> MW</span><span style="border:1px solid #C9D1DA;background:#fff;border-radius:8px;padding:8px 12px">Freq <b style="font-family:IBM Plex Mono">49,96</b> Hz</span></div>')
host=f'<main style="flex:1;min-width:0;padding:24px;box-sizing:border-box;display:flex;flex-direction:column;gap:16px">\n{head_}\n<div style="display:flex;gap:16px;align-items:stretch">\n{diagram}\n{side}\n</div>\n</main>'
if SITE:
    import re as _re
    _g=_re.search(r'<div style="display:grid;grid-template-columns:repeat\(2,minmax\(0,1fr\)\);gap:8px">.*?</div>\n</div>',side,_re.S).group(0)
    _g=_g.replace('repeat(2,minmax(0,1fr));gap:8px','repeat(auto-fit,minmax(200px,1fr));gap:10px;margin-top:12px')
    _l=_re.search(r'<div style="display:flex;flex-direction:column;gap:6px;font-size:13px">.*?</div>',side,_re.S).group(0)
    _l=_l.replace('flex-direction:column;gap:6px','flex-wrap:wrap;gap:8px 20px')
    top_=f'<section class="card" style="display:flex;flex-direction:column">{h2("Ringkasan","<span style=\"font-size:12px;color:#5A6675\">snapshot SCADA 13/12/2026 14:17</span>")}\n{_g}\n<div style="border-top:1px solid #E6EAEF;margin-top:14px;padding-top:12px;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center"><b style="font-size:13px;font-weight:600">Legenda</b>{_l}</div></section>'
    host=f'<main style="flex:1;min-width:0;padding:24px;box-sizing:border-box;display:flex;flex-direction:column;gap:16px">\n{head_}\n{top_}\n<div class="skrow skfull">\n{diagram}\n</div>\n</main>'
open(_os.path.join(SRC,'_design')+'/Skematik.dc.html','w').write(page('Peta Skematik',host,'class Component extends DCLogic {\n  renderVals() { return {}; }\n}',w=1680,h=1010,act='Skematik',fixed=True))
print('ok')
