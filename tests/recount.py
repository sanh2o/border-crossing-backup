"""Independent recount from the raw counts, sharing no code with scripts/analyse.py."""
import json,statistics
from pathlib import Path
R=Path(__file__).resolve().parents[1]; T={}; S={}
for r in json.loads((R/'raw/crossings.json').read_text()):
    if r['measure']!='Trucks': continue
    c=r['port_code'].rjust(4,'0'); y,mo=int(r['date'][:4]),int(r['date'][5:7]); assert (c,y,mo) not in T,'duplicate row'; T[c,y,mo]=int(float(r['value'])); S[c]=r['state']
D=json.loads((R/'web/data/study.json').read_text()); ports={l.split('|')[1]:l.split('|')[0] for l in (R/'config/ports.psv').read_text().splitlines() if l[0]!='#'}
def normal(c):  # January and March version only
    q=[T[c,y,2]/((T.get((c,y,1),0)+T.get((c,y,3),0))/2) for y in (2015,2016,2017,2018,2019,2023,2024,2026) if (c,y,2) in T and T.get((c,y,1),0)+T.get((c,y,3),0)]
    return statistics.median(q)*(T.get((c,2022,1),0)+T.get((c,2022,3),0))/2
bad=0
for e in D['events']:
    c=ports[e['name']]; miss=round(T[c,2022,2]-normal(c)); print(e['name'],miss,e['missing'][0]); bad+=abs(miss-e['missing'][0])>1; bad+=not max(e['took'])<1
last=[(2025,11),(2025,12)]+[(2026,i) for i in range(1,11)]; allc=sum(T.get((c,*k),0) for c in S for k in last); three=sum(T[c,*k] for c in('3801','3802','0901') for k in last); print(round(allc/365),round(three/allc,3)); bad+=round(allc/365)!=D['total_day'] or round(three/allc,3)!=D['top3']
dr=json.loads((R/'raw/drive.json').read_text()); now=lambda c:statistics.mean(T[c,2026,i] for i in(8,9,10)) if c in('3801','3802') else sum(T.get((c,*k),0) for k in last)/12
for p in D['ports']:
    c=ports[p['name']]; i=dr['codes'].index(c); room=sum(max(0,max(v for (q,_,_),v in T.items() if q==o)-now(o)) for j,o in enumerate(dr['codes']) if o!=c and dr['minutes'][i][j] is not None and dr['minutes'][i][j]<=180); left=max(0,now(c)-room)*12/365
    if abs(left-p['left'])>1: bad+=1; print('differs',p['name'],left,p['left'])
print('RECOUNT','OK' if not bad else f'{bad} PROBLEMS'); raise SystemExit(bool(bad))
