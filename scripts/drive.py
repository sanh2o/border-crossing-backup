"""Drive time between truck crossings, from the public OSRM server's table service (one request)."""
import json,urllib.request
from pathlib import Path
R=Path(__file__).resolve().parents[1]; P=[l.split('|') for l in (R/'config/ports.psv').read_text().splitlines() if l and l[0]!='#']
u='https://router.project-osrm.org/table/v1/driving/'+';'.join(f'{p[3]},{p[2]}' for p in P)+'?annotations=duration,distance'; d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research script'}),timeout=60))
(R/'raw/drive.json').write_text(json.dumps(dict(codes=[p[0] for p in P],minutes=[[round(x/60) if x is not None else None for x in r] for r in d['durations']],km=[[round(x/1000) if x is not None else None for x in r] for r in d['distances']]))); m=json.loads((R/'raw/drive.json').read_text())
for i,p in enumerate(P): print(p[1],sorted((v,P[j][1]) for j,v in enumerate(m['minutes'][i]) if j!=i and v is not None)[:3])
