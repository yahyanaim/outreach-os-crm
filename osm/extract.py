import osmium, json, csv, re, sys
cities=csv.writer(open('cities.csv','w'))
poi=csv.writer(open('poi.csv','w'))
for obj in osmium.FileProcessor('ma.pbf',osmium.osm.NODE|osmium.osm.WAY).with_locations('sparse_mem_array'):
 if not obj.tags:continue
 t=dict(obj.tags)
 name=t.get('name:fr') or t.get('name') or t.get('name:en')
 if not name: continue
 if obj.is_node():
  lat,lon=obj.location.lat,obj.location.lon
  if t.get('place') in ('city','town','village'):
   for a in set([name,t.get('name'),t.get('name:en'),t.get('name:ar'),t.get('alt_name')])-{None}:
    cities.writerow([a,lat,lon,t['place']])
 else:
  if not len(obj.nodes) or not obj.nodes[0].location.valid():continue
  lat,lon=obj.nodes[0].lat,obj.nodes[0].lon
 cats=' '.join(t[k] for k in ('healthcare','amenity','shop','craft','office','tourism','leisure','industrial','healthcare:speciality') if k in t)
 web=t.get('website') or t.get('contact:website','')
 tel=t.get('phone') or t.get('contact:phone','')
 email=t.get('email') or t.get('contact:email','')
 if not (web or tel or email or cats):continue
 row=[('node' if obj.is_node() else 'way')+'/'+str(obj.id),name,cats,t.get('addr:city',''),lat,lon,web,tel,email]
 poi.writerow(row)
