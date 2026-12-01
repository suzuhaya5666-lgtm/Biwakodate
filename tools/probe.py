import json, urllib.request
B="https://www.river.go.jp/kawabou/file"
g=lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"biwako-fishing-collector/0.1"}),timeout=30))
now=g(B+"/system/tmCrntTime.json")["crntObsTime"];d,t=now.split(" ")
print(now)
for n in range(1,61):
    c=f"22039004{n:05d}"
    try:
        x=g(f"{B}/files/tmlist/stg/{d.replace('/','')}/{t.replace(':','')}/{c}.json")
        hv=[(v.get("obsTime"),v.get("stg")) for v in x.get("hrValues",[])][-6:]
        print(c, {k:v for k,v in x.items() if not isinstance(v,(list,dict))}, hv)
    except Exception as e: print(c,"x",e)
