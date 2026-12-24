import json,math
LAT0,LON0=6.5178,3.3945; KX=111320*math.cos(math.radians(LAT0)); KY=110574
def xy(p): return ((p['lon']-LON0)*KX/10,(p['lat']-LAT0)*KY/10)   # 1 unit = 10 m, x east, y north
E=json.load(open(__file__.replace('geo.py','osm.json')))['elements']
def ways(f): return [e for e in E if e['type']=='way' and e.get('geometry') and f(e.get('tags',{}))]
def rels(f): return [e for e in E if e['type']=='relation' and f(e.get('tags',{}))]
