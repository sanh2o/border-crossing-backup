"""raw/crossings.json, raw/drive.json, config/ports.psv -> results/results.json and web/data/study.json. Counts are trucks entering the United States.
1. Blockades of February 2022: actual minus expected, four ways of setting 'expected'.
2. Backup test: if a crossing shuts, how many of its trucks fit at crossings within three hours, using the room between their recent month and their record month since 2015."""
import json,statistics as s
from collections import defaultdict
from pathlib import Path
R=Path(__file__).resolve().parents[1]; m=defaultdict(dict); ST={}
for r in json.loads((R/'raw/crossings.json').read_text()):
    if r['measure']=='Trucks': m[r['port_code'].zfill(4)][r['date'][:7]]=int(float(r['value'])); ST[r['port_code'].zfill(4)]=r['state']
P={l.split('|')[0]:l.strip().split('|') for l in (R/'config/ports.psv').read_text().splitlines() if l and l[0]!='#'}; D=json.loads((R/'raw/drive.json').read_text()); ix={c:i for i,c in enumerate(D['codes'])}
YRS=(2015,2016,2017,2018,2019,2023,2024,2026)
def tryf(f,y):
    try: return f(y)
    except KeyError: return None
def expected(c,mode):
    a=defaultdict(int,m[c]) if len(m[c])>100 else m[c]; f={'January and March':lambda y:(a[f'{y}-01']+a[f'{y}-03'])/2,'January only':lambda y:a[f'{y}-01'],'November to January':lambda y:(a[f'{y-1}-11']+a[f'{y-1}-12']+a[f'{y}-01'])/3 if f'{y-1}-11' in m[c] else None,'January and April':lambda y:(a[f'{y}-01']+a[f'{y}-04'])/2}[mode]
    return s.median([a[f'{y}-02']/q for y in YRS if (q:=tryf(f,y))])*(tryf(f,2022) or 0)
MODES=['January and March','January only','November to January','January and April']; ev=[]
GROUP={'3801':[c for c in m if ST[c]=='Michigan' and c!='3801']+['0901'],'3310':[c for c in m if ST[c] in('Montana','Idaho') and c!='3310'],'3401':[c for c in m if ST[c] in('North Dakota','Minnesota') and c!='3401']} # every other crossing in the region, however small
name_of=lambda c:P[c][1] if c in P else c
for name,c,days in (('Detroit–Windsor','3801','7 to 13 February'),('Sweetgrass–Coutts','3310','29 January to 15 February'),('Pembina–Emerson','3401','10 to 16 February')):
    miss=[round(m[c]['2022-02']-expected(c,x)) for x in MODES]; g={a:[round(m[a].get('2022-02',0)-expected(a,x)) if len(m[a])>60 else 0 for x in MODES] for a in GROUP[c]}; net=[sum(v[i] for v in g.values()) for i in range(4)]; top=sorted(g,key=lambda a:-s.mean(g[a]))[:3]
    ev.append(dict(name=name,days=days,actual=m[c]['2022-02'],expected=[round(expected(c,x)) for x in MODES],missing=miss,net=net,took=sorted(round(n/-q,3) for n,q in zip(net,miss)),top=[dict(name=name_of(a),gain=g[a],usual=round(s.mean(m[a][k] for k in m[a] if k[:4]=='2021')),feb=m[a]['2022-02']) for a in top]))
last=[k for k in sorted(m['3801'])][-12:]; cur={c:sum(m[c].get(k,0) for k in last)/12 for c in P}; new=[k for k in last if k>='2026-08']; now={c:(s.mean(m[c][k] for k in new) if c in('3801','3802') else v) for c,v in cur.items()} # after the new bridge opened, for the two Michigan crossings it changed
def backup(limit):
    out=[]
    for c in P:
        near=sorted((D['minutes'][ix[c]][ix[a]],a) for a in P if a!=c and (D['minutes'][ix[c]][ix[a]] or 9e9)<=limit); room=[(t,a,max(0,max(m[a].values())-now[a])) for t,a in near]; r=sum(x[2] for x in room)
        n=min(((D['minutes'][ix[c]][ix[a]],a) for a in P if a!=c)); out.append(dict(code=c,name=P[c][1],lat=float(P[c][2]),lon=float(P[c][3]),day=round(now[c]*12/365),fit=round(min(1,r/now[c]),3),left=round(max(0,now[c]-r)*12/365),nearest=P[n[1]][1],minutes=n[0],alts=[[P[a][1],t,round(x*12/365)] for t,a,x in room if x>0]))
    return sorted(out,key=lambda x:-x['left'])
B=backup(180); tot={k:sum(m[c].get(k,0) for c in m) for k in m['3801']}; yr=lambda c,y:s.mean(v for k,v in m[c].items() if k[:4]==str(y))
share=[sum(sum(m[c].get(k,0) for k in last) for c in('3801','3802','0901'))/sum(tot[k] for k in last)]
DB=next(c for c in P if P[c][1]=='Del Bonita'); mo=[f'{y}-{q:02d}' for y in(2021,2022) for q in range(1,13)]
res=dict(farm=[[k,m[DB].get(k,0)] for k in mo],events=ev,modes=MODES,ports=B,top3=round(share[0],3),total_day=round(sum(tot[k] for k in last)/365),period=[last[0],last[-1]],sens={h:[x['name'] for x in backup(h)[:4]] for h in(120,180,240)},record={'detroit':max((v,k) for k,v in m['3801'].items()),'huron':max((v,k) for k,v in m['3802'].items())},
 series=dict(months=[k for k in sorted(m['3801']) if k>='2019-01'],detroit=[m['3801'][k] for k in sorted(m['3801']) if k>='2019-01'],huron=[m['3802'][k] for k in sorted(m['3802']) if k>='2019-01']),years={y:[round(yr('3801',y)),round(yr('3802',y))] for y in range(2019,2027)},after={'detroit':round(now['3801']),'huron':round(now['3802'])})
(R/'results/results.json').write_text(json.dumps(res,indent=1)+'\n'); (R/'web/data/study.json').write_text(json.dumps(res,separators=(',',':'))+'\n')
for e in ev: print(e['name'],'missing',e['missing'],'others gained',e['net'],'took',e['took'],e['top'])
print('top3',res['top3'],'per day',res['total_day'],res['years'],res['after'],res['sens'],res['record'])
for x in B: print(f"{x['name']:32s} {x['day']:5d}/day fit {x['fit']:.0%} left {x['left']:5d} nearest {x['nearest']} {x['minutes']} min")
