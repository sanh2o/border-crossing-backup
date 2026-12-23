"""Public sources only, one request at a time: US truck counts by port (BTS)."""
import json,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
R=Path(__file__).resolve().parents[1]/'raw'; R.mkdir(parents=True,exist_ok=True)
def get(u,q=None):
    u+=('?'+urllib.parse.urlencode(q) if q else ''); time.sleep(.7)
    try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research script'}),timeout=90).read()
    except urllib.error.HTTPError as e: print(e.code,u[:140],e.read()[:160]); return None
f=R/'crossings.json'
if not f.exists():
    b=get('https://data.bts.gov/resource/keg4-3bc2.json',{'$select':'date,port_name,state,port_code,measure,value','$where':"border='US-Canada Border' AND date>='2015-01-01' AND measure in('Trucks','Truck Containers Loaded','Personal Vehicles')",'$limit':100000,'$order':'date,port_code,measure'}); f.write_bytes(b); print('crossings',len(json.loads(b)))
