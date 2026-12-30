"""Eenmalig overzicht 8 aug - 30 dec 2026 voor een lezer zonder context. Leest alleen data/."""
import json,sys,html,statistics as st
from collections import defaultdict
from datetime import date
from pathlib import Path
R=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(R/'scripts')); import meta
L=lambda f:[json.loads(l) for l in (R/'data'/f).read_text().splitlines()]
u=meta.units; P=L('picks.jsonl'); K=L('calibration.jsonl'); S=L('shadow.jsonl')
D=[p for p in P if p['result'] in meta.BESLIST]
pj=lambda p:p.get('strategie')=='prijsjacht'
M=[p for p in D if not pj(p)]; J=[p for p in D if pj(p)]
nl=lambda x,d=0,t=0:(f'{x:+,.{d}f}' if t else f'{x:,.{d}f}').replace(',','~').replace('.',',').replace('~','.').replace('-','−')
eur=lambda x:('+' if x>0 else '−')+'€'+nl(abs(x)*5,0)
som=lambda q:sum(map(u,q)); win=lambda q:sum(p['result']=='won' for p in q)
clv=lambda q:[p['closing']['clv'] for p in q if 'clv' in (p.get('closing') or {}) and not (p['closing'].get('pinnacle') or {}).get('oud')]
kM,kJ=clv(M+[p for p in P if p['result']=='void' and not pj(p)]),clv(J)
ver=sum(p['my_prob'] for p in M); nod=sum(p['implied_prob'] for p in M)
# lijn
dag=defaultdict(float)
for p in D: dag[p['run_date']]+=u(p)
c=0;pt=[('2026-08-07',0.)]
for d in sorted(dag): c+=dag[d]; pt.append((d,c))
assert abs(c-som(D))<1e-9
x0,x1=date(2026,8,7).toordinal(),date(2026,12,31).toordinal()
X=lambda d:50+(date.fromisoformat(d).toordinal()-x0)/(x1-x0)*830
Y=lambda v:30+(5-v)/50*250
lijn=' '.join(f'{X(d):.1f},{Y(v):.1f}' for d,v in pt)
grid=''.join(f'<line x1="50" x2="880" y1="{Y(v):.0f}" y2="{Y(v):.0f}" class="{"nul" if v==0 else "gr"}"/><text x="42" y="{Y(v)+4:.0f}" text-anchor="end">{nl(v)}</text>' for v in(0,-10,-20,-30,-40))
mnd=''.join(f'<text x="{X(d):.0f}" y="308">{n}</text>' for d,n in(('2026-08-08','aug'),('2026-09-01','sep'),('2026-10-01','okt'),('2026-11-01','nov'),('2026-12-01','dec')))
low=min(pt,key=lambda q:q[1])
# balken
bk=[]
for lo,hi,n in((.5,.6,'50–60%'),(.6,.7,'60–70%'),(.7,1,'70% of meer')):
    q=[p for p in M if lo<=p['my_prob']<hi]; bk.append((n,len(q),st.mean(p['my_prob'] for p in q)*100,win(q)/len(q)*100))
bal=''.join(f'<div class="grp"><h3>Model zei {n} <small>{k} bets</small></h3>'+''.join(f'<div class="b"><span>{t}</span><i><em class="{c}" style="width:{v:.0f}%"></em></i><b>{v:.0f}%</b></div>' for t,v,c in(('verwacht',a,'co'),('echt gewonnen',b,'gr2')))+'</div>' for n,k,a,b in bk)
def tab(kop,rij): return '<div class="scroll"><table><thead><tr>'+''.join(f'<th{" class=n" if i else ""}>{h}</th>' for i,h in enumerate(kop))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td{" class=n" if i else " class=name"}>{v}</td>' for i,v in enumerate(r))+'</tr>' for r in rij)+'</tbody></table></div>'
def rij(n,q): return (n,len(q),win(q),nl(som(q),1,1),f'<span class="{"plus" if som(q)>0 else "min"}">{eur(som(q))}</span>')
H=('','bets','gewonnen','eenheden','bij €5 per bet')
run=tab(H,[rij(n,[p for p in M if p['run']==r]) for r,n in(('A','Run A: grote competities'),('B','Run B: kleinere competities'),('C','Run C: landenteams'))]+[rij('Eigen model samen',M),rij('Prijzen vergelijken (A en B)',J),rij('<b>Alles samen</b>',D)])
f=lambda m,s=None:[p for p in M if p['market']==m and (s is None or p['selection'].startswith(s))]
ou=f('Over/Under'); un=[p for p in ou if p['selection'].split()[0]=='Under']; ov=[p for p in ou if p not in un]; assert all(p['selection'].split()[0]=='Over' for p in ov)
mk=tab(H,[rij('Weinig doelpunten (Under)',un),rij('Wie wint, of gelijkspel',f('1X2')),rij('Handicap (voorsprong vooraf)',f('Asian Handicap')),rij('Dubbele kans',f('Double Chance')),rij('Winnaar, geld terug bij gelijk',f('Draw No Bet')),rij('Veel doelpunten (Over)',ov),rij('Beide ploegen scoren',f('BTTS'))])
ma=tab(H,[rij(n,[p for p in D if p['run_date'][5:7]==m]) for m,n in(('08','Augustus (vanaf de 8e)'),('09','September'),('10','Oktober'),('11','November'),('12','December (t/m 27e)'))])
af=[r for r in S if r.get('failed_gate')!='meetstand' and r['result'] in meta.BESLIST]
sx=[r for r in S if r.get('methode')=='schoten_xg']; ksx=clv(sx)
duels=len({(r['date'],r['match']) for r in K}); comp=len({r['competition'] for r in K})
geen=sum(p['result']=='void' for p in P); open_=sum(p['result']=='pending' for p in P)
pct=lambda v,d=1:nl(v*100,d,1)+'%'
roi=lambda q:som(q)/len(q)
F=dict(duels=duels,comp=comp,pub=len(P),D=len(D),M=len(M),geen=geen,open=open_,ver=ver,nod=nod,win=win(M),kM=len(kM),cM=st.mean(kM),J=len(J),cJ=st.mean(kJ),sJ=som(J),roiM=roi(M),af=len(af),roiaf=roi(af),sx=len(ksx),cs=st.mean(ksx),low=low)
print(F)
T='Wat vijf maanden voetbalbets opleverden'
page=f'''<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8"><title>{T}</title>
<meta name="claude:search" content="Overzicht in gewone taal van een voetbalbet-experiment van augustus tot en met december 2026: de resultaten, hoe de bets werden gekozen, waarom het eigen rekenmodel verloor en wat het vergelijken van prijzen tot nu toe liet zien. Groene kopband, grafiek met de lopende stand, tabellen en een woordenlijst.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0b1512);--ink:light-dark(#0d1f1b,#e8f1ee);--mute:light-dark(#53645f,#9db1ab);--line:light-dark(#dfe6e3,#22332e);--soft:light-dark(#f3f7f5,#12201c);--co:light-dark(#d4472f,#d95540);--gr:light-dark(#0f8a70,#34a98d)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}}
h1,h2,h3{{font-family:"Inter Tight",Inter,sans-serif;line-height:1.12;margin:0}}h1{{font-size:clamp(32px,5vw,50px);max-width:19ch}}h2{{font-size:clamp(25px,3.2vw,34px);margin-bottom:12px;max-width:26ch}}h3{{font-size:18px;margin:0 0 6px}}
section,header,footer{{padding:clamp(32px,5vw,60px) max(5vw,16px)}}.in{{max-width:960px;margin:0 auto}}p{{max-width:68ch;margin:0 0 16px}}.alt{{background:var(--soft)}}
header{{background:#00463c;color:#fff}}header p{{color:#d9ece6;font-size:18px;margin-top:18px}}
.kpi{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;border-top:1px solid #2c6b60;margin-top:28px;padding-top:18px}}.kpi b{{display:block;font:700 clamp(27px,4vw,42px)/1.1 "Inter Tight",sans-serif;color:#e6f5c8}}.kpi span{{font-size:15px;color:#c4ddd6}}
@media(max-width:620px){{.kpi{{grid-template-columns:minmax(0,1fr)}}}}
svg{{width:100%;height:auto;display:block;touch-action:pan-y}}svg text{{fill:var(--mute);font-size:14px}}@media(max-width:600px){{svg text{{font-size:23px}}}}.gr{{stroke:var(--line)}}.nul{{stroke:var(--mute)}}.fase{{fill:var(--line);opacity:.55}}.lab{{fill:var(--ink)!important;font-weight:600}}
#tip{{min-height:1.6em;font-size:15px;color:var(--mute);margin:6px 0 24px}}
.scroll{{overflow-x:auto;margin:0 0 26px}}table{{border-collapse:collapse;width:100%;font-size:15px}}th{{color:var(--mute);font-size:13px;text-align:left;font-weight:600}}th,td{{padding:9px 12px 9px 0;border-bottom:1px solid var(--line)}}.n{{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}}.plus{{color:var(--gr);font-weight:600}}.min{{color:var(--co);font-weight:600}}
.grp{{margin:0 0 22px}}.grp small{{font:400 14px Inter,sans-serif;color:var(--mute)}}.b{{display:grid;grid-template-columns:8.2em minmax(0,1fr) 3em;gap:10px;align-items:center;font-size:15px;margin:4px 0}}.b i{{display:block}}.b em{{display:block;height:16px;border-radius:0 4px 4px 0}}.co{{background:var(--co)}}.gr2{{background:var(--gr)}}.b b{{text-align:right}}
ol{{padding-left:1.3em;max-width:68ch}}li{{margin-bottom:12px}}dl{{display:grid;grid-template-columns:minmax(0,11em) minmax(0,1fr);gap:10px 20px;margin:0}}dt{{font-weight:600}}dd{{margin:0}}@media(max-width:600px){{dl{{grid-template-columns:minmax(0,1fr);gap:2px}}dd{{margin-bottom:12px}}table{{font-size:13px}}th,td{{padding-right:8px}}.b{{grid-template-columns:7.2em minmax(0,1fr) 2.8em}}}}
.two{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}}@media(max-width:700px){{.two{{grid-template-columns:minmax(0,1fr)}}}}footer{{color:var(--mute);font-size:14px}}
</style></head><body>
<header><div class="in"><h1>{T}</h1>
<p>Vanaf 8 augustus 2026 zocht een computer elke nacht naar voetbalweddenschappen met een te hoge uitbetaling. Dat gebeurde eerst met een eigen rekenmodel. Dat model verloor geld en was te zeker van zichzelf. Sinds 17 december komen de bets alleen nog uit het vergelijken van prijzen. Dat begin is goed, maar nog te klein om op te bouwen.</p>
<div class="kpi"><div><b>{eur(som(D))}</b><span>resultaat van alle {len(D)} besliste bets, omgerekend naar €5 per bet</span></div>
<div><b>{eur(som(M))}</b><span>met het eigen model: {len(M)} bets, {win(M)} gewonnen</span></div>
<div><b>{eur(som(J))}</b><span>met prijzen vergelijken: {len(J)} bets, {win(J)} gewonnen</span></div></div></div></header>

<section><div class="in"><h2>Het idee: zoek een prijs die te hoog is</h2>
<p>Een bookmaker geeft op elke uitslag een koers. Bij koers 2,00 krijg je €10 terug voor een inzet van €5. Je speelt dan quitte als je de helft van de keren wint.</p>
<p>Denk je dat iets 60% kans heeft, terwijl de koers maar op 50% rekent? Dan is de prijs te hoog en heet de bet een <b>valuebet</b>. Op de lange termijn verdien je daaraan, maar alleen als jouw 60% klopt. Daar ging het mis.</p></div></section>

<section class="alt"><div class="in"><h2>Hoe een bet tot stand kwam</h2>
<ol><li><b>Wedstrijden verzamelen.</b> Drie taken verdeelden het werk. Run A deed de grote competities, Run B de kleinere en Run C de landenteams. Samen rekenden ze sinds 22 augustus {nl(duels)} wedstrijden door, uit {comp} competities en toernooien.</li>
<li><b>Zelf de kans schatten.</b> Het model keek vooral naar de kwaliteit van de doelkansen die ploegen maken en weggeven, en ook naar hun doelpunten thuis en uit.</li>
<li><b>Vergelijken met de koers.</b> Alleen bij een groot verschil ging een wedstrijd door. Eerst was 3 procentpunt genoeg, vanaf 31 augustus 8.</li>
<li><b>Extra controles.</b> Klopte het ook met een tweede berekening? Waren er blessures? Was de ploeg geen grote underdog?</li>
<li><b>Vastleggen en nakijken.</b> Elke bet kwam vóór de wedstrijd in een logboek en kreeg daarna de uitslag. Ook afgevallen bets werden bijgehouden.</li></ol>
<p>Dat leverde {len(P)} bets op. Daarvan zijn er {len(D)} gewonnen of verloren. Bij {geen} ging de inzet terug, of werd de bet vooraf ingetrokken of de wedstrijd afgelast. De laatste {open_} worden op 30 december gespeeld en tellen nog niet mee.</p></div></section>

<section><div class="in"><h2>De stand daalde tot eind oktober en herstelde daarna een beetje</h2>
<p>De lijn telt winst en verlies op in <b>eenheden</b>. Eén eenheid is één inzet, hier €5.</p>
<svg id="g" viewBox="0 0 900 315" role="img" aria-label="Lopende stand: van 0 in augustus naar een dieptepunt van {nl(low[1],1)} op {int(low[0][8:])} {dict([('10','oktober'),('11','november')])[low[0][5:7]]} en {nl(som(D),1)} eind december">
<rect class="fase" x="{X('2026-12-17'):.0f}" y="30" width="{880-X('2026-12-17'):.0f}" height="250"/>{grid}{mnd}<polyline points="{lijn}" fill="none" stroke="var(--gr)" stroke-width="2.5" stroke-linejoin="round"/><circle id="dot" cx="{X(pt[-1][0]):.1f}" cy="{Y(pt[-1][1]):.1f}" r="5" fill="var(--gr)" stroke="var(--bg)" stroke-width="2"/>
<text class="lab" x="{X(low[0]):.0f}" y="{Y(low[1])+20:.0f}" text-anchor="middle">laagste: {nl(low[1],1)}</text><text class="lab" x="{X(pt[-1][0])-8:.0f}" y="{Y(pt[-1][1])-14:.0f}" text-anchor="end">nu: {nl(som(D),1)}</text><text x="880" y="22" text-anchor="end">grijs: prijzen vergelijken</text></svg>
<p id="tip">Beweeg over de lijn voor de stand per dag.</p>
{ma}</div></section>

<section class="alt"><div class="in"><h2>Grote competities verloren weinig, kleinere veel meer</h2>
{run}<p>De winst van Run C komt uit maar {len([p for p in M if p['run']=='C'])} bets. Dat kan nog geluk zijn. Ook het verschil tussen Run A en B is niet groot genoeg om toeval uit te sluiten.</p>
<h3>Per soort weddenschap, alleen het eigen model</h3>{mk}
<p>Het grootste verlies zat bij bets op weinig doelpunten. “Beide ploegen scoren” deed het goed, maar bij zeven soorten is er altijd wel één die er toevallig uitspringt.</p></div></section>

<section><div class="in"><h2>De hoofdoorzaak: het model was te zeker van zichzelf</h2>
<p>Het model verwachtte ongeveer {nl(ver)} van de {len(M)} bets te winnen. Het werden er {win(M)}. Om quitte te spelen waren er ongeveer {nl(nod)} nodig.</p>
{bal}
<p>Over alle wedstrijden samen zat het model niet ver naast de bookmakers. Maar we kozen juist de wedstrijden waar het verschil het grootst was. Dat waren vaak geen fouten van de bookmaker, maar fouten van ons model.</p>
<h3>De extra controles losten dat niet op</h3>
<p>De {nl(len(af))} afgekeurde bets zouden {pct(roi(af))} per ingezette euro hebben opgeleverd. De bets die we wel speelden: {pct(roi(M))}. Dat scheelt bijna niets. Drie controles hielden wel duidelijk slechte bets tegen: die op blessures en andere omstandigheden, die op extreem hoge koersen en de strengere eis bij weinig doelpunten.</p></div></section>

<section class="alt"><div class="in"><h2>Was het pech? Voor een deel misschien, maar niet alleen</h2>
<p>Winst en verlies schommelen sterk. Alleen op basis van de uitslagen kan een verlies van {nl(abs(roi(M))*100,1)}% nog pech zijn. Daarom keken we ook naar een betere maat: de <b>slotkoers</b>, de laatste prijs voor de aftrap. Daarin zit alle informatie die de markt dan heeft. Wie steeds een betere prijs heeft dan de slotkoers, doet het goed, ook in een week met verlies.</p>
<div class="two"><div><h3>Eigen model: {pct(st.mean(kM))}</h3><p>Gemiddeld over {len(kM)} bets was onze prijs slechter dan de eerlijke slotkoers. Dat is te vaak gemeten om toeval te zijn. In een test op oude wedstrijden kwam blind gokken ongeveer even slecht uit (−1,9%).</p></div>
<div><h3>Prijzen vergelijken: {pct(st.mean(kJ))}</h3><p>Hier was onze prijs gemiddeld beter, over {len(kJ)} bets. Dat zijn er te weinig: twee uitschieters bepalen een groot deel. In de laatste vijf bets lag het gemiddelde onder nul.</p></div></div></div></section>

<section><div class="in"><h2>In december veranderde de aanpak</h2>
<ol><li><b>2 december: de belangrijkste gegevensbron viel weg.</b> Zonder cijfers over doelkansen kon het model niet verder.</li>
<li><b>6 december: de meting met slotkoersen gaf de doorslag.</b> Het model had geen aantoonbaar voordeel. Sinds 7 december draait een vereenvoudigde versie alleen nog op papier, zonder geld. Ook die blijft achter bij de slotkoers: {pct(st.mean(ksx))} over {len(ksx)} metingen.</li>
<li><b>17 december: echte bets op prijsverschil.</b> We voorspellen niets meer zelf. Pinnacle geldt als een van de scherpste bookmakers. Geeft Unibet voor dezelfde uitslag minstens 2% meer dan de eerlijke prijs van Pinnacle, dan is dat een bet van €5.</li></ol>
<p>Dat zijn vooral bets op hoge koersen, van 2,70 tot 5,50. Je verliest dus vaker dan je wint, ook als de aanpak werkt. Eén winst van {eur(max(map(u,J)))} maakte het grootste deel van het verschil.</p></div></section>

<section class="alt"><div class="in"><h2>Wat we nu weten, met het oog op 2027</h2>
<ol><li><b>Value met een eigen model werkte niet.</b> Meer regels en strengere grenzen maakten daar geen winst van.</li>
<li><b>Value via prijsvergelijking is veelbelovend, maar niet bewezen.</b> We spraken af om bij 30 bets te kijken of de prijs gemiddeld beter is dan de slotkoers. Nu staan we op {len(kJ)}.</li>
<li><b>Over tips weten we nog niets.</b> We hebben nooit tips van anderen bijgehouden. Of ze werken, valt uit deze cijfers niet af te leiden.</li>
<li><b>De meetmethode is wel bruikbaar.</b> Noteer bij elke tip vooraf de bron, de prijs en het tijdstip, en vergelijk daarna met de slotkoers. Houd tips en value apart, zodat je ziet welke van de twee werkt.</li></ol></div></section>

<section><div class="in"><h2>Goed om te weten bij deze cijfers</h2>
<p>Alle eurobedragen gaan uit van €5 per bet. Voor de tijd van het model is dat een omrekening. Het logboek laat niet zien of en voor hoeveel jij die bets echt hebt gespeeld.</p>
<p>De prijzen zijn meestal ’s nachts gemeten en kunnen ’s ochtends anders zijn geweest. In december vielen Run A en B op tien dagen helemaal of deels uit. De spelregels zijn onderweg een paar keer aangepast, dus de maanden zijn niet precies vergelijkbaar.</p>
<h3 style="margin-top:28px">Woordenlijst</h3><dl><dt>Koers</dt><dd>Wat je terugkrijgt per ingezette euro, inclusief je inzet.</dd><dt>Eenheid</dt><dd>Eén vaste inzet. Hier €5.</dd><dt>Valuebet</dt><dd>Een bet waarvan de prijs hoger is dan de echte kans rechtvaardigt.</dd><dt>Slotkoers</dt><dd>De laatste prijs voor de aftrap. Onze maat voor een goede of slechte prijs, ook wel CLV genoemd.</dd><dt>Under / Over</dt><dd>Een bet op minder of meer doelpunten dan een afgesproken aantal.</dd><dt>Handicap</dt><dd>Eén ploeg krijgt voor de bet een denkbeeldige voorsprong of achterstand.</dd></dl></div></section>
<footer><div class="in"><p>Berekend uit het logboek op 30 december 2026. Beslissingsondersteuning, geen winnend systeem. Na de bookmakermarge is de verwachtingswaarde negatief.</p></div></footer>
<script>{{const P={json.dumps([[d,round(v,1),round(X(d),1),round(Y(v),1)] for d,v in pt])},g=document.getElementById('g'),t=document.getElementById('tip'),o=document.getElementById('dot'),m=['aug','sep','okt','nov','dec'];
g.addEventListener('pointermove',e=>{{const r=g.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*900;const p=P.reduce((a,b)=>Math.abs(b[2]-x)<Math.abs(a[2]-x)?b:a);o.setAttribute('cx',p[2]);o.setAttribute('cy',p[3]);const f=v=>(v>0?'+':v<0?'−':'')+Math.abs(v).toLocaleString('nl-NL');t.textContent=`${{+p[0].slice(8)}} ${{m[+p[0].slice(5,7)-8]}}: ${{f(p[1])}} eenheden (${{f(Math.round(p[1]*5))}} euro)`}})}}</script>
</body></html>'''
(R/'runs/2026-12-30-overzicht-a-tm-c.html').write_text(page)
