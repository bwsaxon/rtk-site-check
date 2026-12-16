#!/usr/bin/env python3
"""Refresh the base stations and office pins in index.html from a new RTKdata geofence KMZ.

Usage:  python3 update_stations.py "RTKdata_Base_Station_Geofences.kmz" index.html

Reads the "Base stations" and office folders the same way as the original KMZ
(Point placemarks), keeps the ZIP/city data already in the page, and rewrites the file.
Bump the cache name in sw.js (rtk-check-v1 -> v2) after updating so phones pick it up.
"""
import json, re, sys, zipfile

kmz, page = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(kmz) as z:
    name = next(n for n in z.namelist() if n.lower().endswith('.kml'))
    kml = z.read(name).decode('utf-8')

i = kml.find('<Folder><name>Base stations</name>')
if i < 0:
    sys.exit('No "Base stations" folder found in the KMZ.')
k = kml.find('<Folder><name>15 km')
sec = kml[i:k if k > i else len(kml)]
st = [(round(float(la), 4), round(float(lo), 4))
      for lo, la in re.findall(r'<Point><coordinates>([-\d.]+),([-\d.]+)', sec)]

off = []
for m in re.finditer(r'<Placemark><name>(.*?)</name><description>.*?</description>'
                     r'<styleUrl>#(\w+)</styleUrl><Point><coordinates>([-\d.]+),([-\d.]+)',
                     kml[:i], re.S):
    off.append([m.group(1), m.group(2), round(float(m.group(4)), 4), round(float(m.group(3)), 4)])

html = open(page, encoding='utf-8').read()
a = html.index('<script type="application/json" id="data">') + len('<script type="application/json" id="data">')
b = html.index('</script>', a)
data = json.loads(html[a:b].replace('<\\/', '</'))
data['st'] = [x for p in st for x in p]
data['off'] = off
blob = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
html = html[:a] + blob + html[b:]
html = re.sub(r'\d[\d,]* stations\.', f'{len(st):,} stations.', html, count=1)
open(page, 'w', encoding='utf-8').write(html)
print(f'{len(st)} base stations and {len(off)} office pins written to {page}')
