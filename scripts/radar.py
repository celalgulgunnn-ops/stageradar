import json, urllib.request, re, datetime, html
from pathlib import Path
from zoneinfo import ZoneInfo
p=Path("events.json")
events=json.loads(p.read_text())
sources={"Pattaya":["https://republic-nightclub.com/events/","https://www.esmebeachclub.com/happenings","https://www.alexabeachclub.com/events/","https://www.sinabeach.com/","https://hushpattaya.com/en/calendar","https://youmevent.com/pattaya/weekend","https://hotel.hardrock.com/pattaya/events-calendar.aspx","https://www.bahtbeat.com/guides/whats-on/"],"Bangkok":["https://ra.co/events/th/bangkok","https://dancefloor.fm/en/events/bangkok","https://www.clubber.agency/en/events/bangkok/techno/","https://megatix.in.th/","https://www.ticketmelon.com/","https://www.thaiticketmajor.com/"],"Antalya":["https://www.bubilet.com.tr/antalya","https://www.biletix.com/search/ANTALYA/en?city=Antalya&searchq=","https://biletinial.com/","https://www.antalya.bel.tr/","https://www.passolig.com.tr/","https://www.songkick.com/"]}
report=[]
def walk(x):
    if isinstance(x,dict):
        if "Event" in str(x.get("@type","")) and x.get("startDate") and x.get("name"): yield x
        for v in x.values(): yield from walk(v)
    elif isinstance(x,list):
        for v in x: yield from walk(v)
for city, urls in sources.items():
 for url in urls:
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"StageRadar/0.2 public event index"})
        with urllib.request.urlopen(req,timeout=25) as response: body=response.read().decode("utf-8","replace")
        count=0
        for raw in re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',body,re.S|re.I):
            try: data=json.loads(raw)
            except ValueError: continue
            for e in walk(data):
                start=str(e["startDate"])
                try: date=datetime.date.fromisoformat(start[:10]).isoformat()
                except ValueError: continue
                if date < datetime.datetime.now(ZoneInfo("Europe/Istanbul" if city=="Antalya" else "Asia/Bangkok")).date().isoformat(): continue
                if "Cancelled" in str(e.get("eventStatus","")): continue
                loc=e.get("location",{})
                venue=loc.get("name","") if isinstance(loc,dict) else ""
                if not venue: continue
                address=loc.get("address",{})
                if city.casefold() not in json.dumps(address,ensure_ascii=False).casefold() and city.casefold() not in venue.casefold() and city.casefold() not in url.casefold(): continue
                name=html.unescape(str(e["name"]))
                if any(x["city"]==city and x["date"]==date and x["name"].casefold()==name.casefold() for x in events): continue
                artist=e.get("performer",{})
                artist=artist.get("name","") if isinstance(artist,dict) else ""
                events.append(dict(city=city,date=date,time=start[11:16] if len(start)>15 else "",name=name,venue=venue,artist=artist or "Not announced",genre="Club",source=url,price="",id=date+name))
                count+=1
        report.append(dict(source=url,new=count,status="ok"))
    except Exception as exc: report.append(dict(source=url,status="error",message=str(exc)))
p.write_text(json.dumps(events,ensure_ascii=False,indent=2)+"\n")
Path("radar-status.json").write_text(json.dumps(dict(checked_at=datetime.datetime.now(ZoneInfo("Asia/Bangkok")).isoformat(),sources=report),indent=2)+"\n")
print(json.dumps(report))
