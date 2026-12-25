import re,json,urllib.request,urllib.error,time,subprocess
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
def req(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Accept-Language":"zh-TW"}),timeout=40) as r: return r.status,r.read().decode("utf-8","replace"),dict(r.headers)
    except urllib.error.HTTPError as e: return e.code,"",dict(e.headers)
    except Exception as e: return 0,repr(e),{}
JS=r"""const vm=require('vm');const x=vm.runInNewContext(require('fs').readFileSync('n.txt','utf8'),{},{timeout:5000});
let out=[];function w(o,p,d){if(!o||typeof o!='object'||d>9)return;if(o.hotelID&&o.twdPriceWithTax!==undefined)out.push([p,o.hotelID,o.hotelName,o.star,o.twdPriceWithTax,o.ezMemberPrice]);for(const k in o)w(o[k],p+'.'+(isNaN(k)?k:'#'),d+1)}
w(x,'',0);console.log(JSON.stringify(out));let s=JSON.stringify(x);console.log((s.match(/.{60}(?:checkIn|2026-12-|2027-0|202612|202701).{60}/gi)||[]).slice(0,5).join('\n'))"""
open("n.js","w").write(JS)
for n,c in (("taipei",617),("newtaipei",7662),("taoyuan",7570),("taichung",3849),("tainan",3847),("kaohsiung",720),("yilan",7614),("hualien",6954),("taitung",3848),("pingtung",5589),("nantou",7524),("chiayi",650358)):
    for sfx in ("","/star-5","/star-4"):
        st,t,h=req(f"https://hotel.eztravel.com.tw/list-{n}-{c}{sfx}")
        m=re.search(r"window\.__NUXT__=(.*?);?</script>",t,re.S)
        if not m: print("C",n,sfx,st,len(t),"無資料"); time.sleep(2); continue
        open("n.txt","w").write(m[1]); r=subprocess.run(["node","n.js"],capture_output=True,text=True)
        L=r.stdout.split("\n",1)
        try: o=json.loads(L[0])
        except Exception: print("C",n,sfx,st,r.stderr[:200]); continue
        u={a[1]:a for a in o}
        ti=re.search(r"<title[^>]*>(.*?)</title>",t); print("C",n,sfx,st,ti and ti[1][:30],"有價格",len(u),[(a[2],a[3],a[4]) for a in list(u.values())[:24]],"路徑",sorted({a[0] for a in o}),"快取",h.get("Age"),h.get("X-Cache"),h.get("Cache-Control"),h.get("Date"))
        if not sfx and c==720: print("DATES",L[1][:900])
        time.sleep(2)
