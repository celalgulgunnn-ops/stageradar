import json, time, urllib.request, urllib.parse, pathlib, datetime
root=pathlib.Path(__file__).resolve().parents[1]
out=root/'artists-discovered.json'
state=root/'artist-discovery-state.json'
artists={a['id']:a for a in json.loads(out.read_text())} if out.exists() else {}
cursor=json.loads(state.read_text()) if state.exists() else {}
genres=['dj','techno','house','trance','drum and bass','dubstep','hardstyle','electro','progressive house','afro house','melodic techno']
errors=[]
for genre in genres:
    offset=cursor.get(genre,0)
    if offset is None: continue
    try:
        url='https://musicbrainz.org/ws/2/artist/?'+urllib.parse.urlencode({'query':'tag:"'+genre+'"','fmt':'json','limit':100,'offset':offset})
        time.sleep(1.2)
        req=urllib.request.Request(url,headers={'User-Agent':'StageRadar/0.1 (https://github.com/celalgulgunnn-ops/stageradar)'})
        with urllib.request.urlopen(req,timeout=40) as response: data=json.load(response)
        batch=data['artists']
        for a in batch:
            key=a['id']
            old=artists.get(key,{})
            artists[key]={'id':key,'name':a['name'],'country':a.get('country'),'description':a.get('disambiguation',''),'genres':sorted(set(old.get('genres',[])+[genre])),'source_url':'https://musicbrainz.org/artist/'+key,'verification':'pending'}
        cursor[genre]=offset+len(batch) if batch and offset+len(batch)<data['count'] else None
    except Exception as e: errors.append({'genre':genre,'error':str(e)})
out.write_text(json.dumps(sorted(artists.values(),key=lambda a:a['id']),ensure_ascii=False,indent=2)+'\n')
state.write_text(json.dumps(cursor,indent=2)+'\n')
(root/'artist-discovery-status.json').write_text(json.dumps({'updated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'total':len(artists),'errors':errors},indent=2)+'\n')
