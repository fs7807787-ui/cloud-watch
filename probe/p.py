import urllib.request,re,urllib.error,time,urllib.robotparser,urllib.parse
from concurrent.futures import ThreadPoolExecutor
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Accept-Language":"zh-TW,zh;q=0.9"}),timeout=30) as r: return r.status,r.geturl(),r.read().decode("utf-8","replace")
    except urllib.error.HTTPError as e: return e.code,u,e.read().decode("utf-8","replace")
    except Exception as e: return 0,u,repr(e)
def rob(u):
    p=urllib.parse.urlsplit(u); s,f,t=get(f"{p.scheme}://{p.netloc}/robots.txt")
    if s!=200: return f"robots {s}"
    r=urllib.robotparser.RobotFileParser(); r.parse(t.splitlines()); return "允許" if r.can_fetch("*",u) else "禁止"
print("##### EZ")
s,f,t=get("https://hotel.eztravel.com.tw/list-kaohsiung-720/")
i=t.find('hotelID:73271952'); print("OBJ",t[max(0,i-1200):i+2500])
print("price words",sorted(set(re.findall(r'\b\w*[pP]rice\w*\b',t)))[:60])
js=[x if x.startswith("http") else "https://hotel.eztravel.com.tw"+x for x in sorted(set(re.findall(r'(?:src|href)="([^"]+\.js)"',t)))]
print(len(js),js[:40])
seen=set()
for u in js[:45]:
    s,f,b=get(u)
    for m in re.finditer(r'["\'`]((?:https?:)?/{1,2}[\w./${}-]*(?:api|rest|request|query|list|price|hotel)[\w./${}?=&-]*)["\'`]',b,re.I):
        if m[1] not in seen and len(m[1])<150: seen.add(m[1]); print("  API?",u[-40:],m[1],"|",b[max(0,m.start()-60):m.end()+80].replace("\n"," ") if re.search("price|hotellist|roomlist|query",m[1],re.I) else "")
print("##### OTHERS")
S={
"funtime 飯店":"https://www.funtime.com.tw/domhotel/"+urllib.parse.quote("高雄萬豪酒店"),
"funtime 城市":"https://www.funtime.com.tw/domhotel/"+urllib.parse.quote("高雄住宿"),
"biggo":"https://biggo.com.tw/s/"+urllib.parse.quote("高雄萬豪酒店")+"/",
"kkday":"https://www.kkday.com/zh-tw/product/productlist/"+urllib.parse.quote("高雄萬豪"),
"kkday hotel":"https://hotel.kkday.com/zh-tw",
"hotels.com":"https://tw.hotels.com/de1656166/hotels-kaohsiung-taiwan/",
"hotels.com2":"https://tw.hotels.com/ho565761",
"expedia":"https://www.expedia.com.tw/Kaohsiung-Hotels.d180024.Travel-Guide-Hotels",
"雄獅":"https://hotel.liontravel.com/zh-tw",
"雄獅search":"https://hotel.liontravel.com/search?CheckInDate=2027-01-15&CheckOutDate=2027-01-16&City=KHH",
"可樂":"https://hotel.colatour.com.tw/",
"東南":"https://hotel.settour.com.tw/",
"易飛":"https://www.ezfly.com/hotel/",
"asiayo":"https://asiayo.com/zh-tw/list/tw/kaohsiung-city/?checkin=2027-01-15&checkout=2027-01-16&adult=2",
"owltrip":"https://www.owlting.com/owlstay/",
"traveloka":"https://www.traveloka.com/zh-tw/hotel/taiwan/city/kaohsiung-city-10010169",
"rakuten 旅行":"https://travel.rakuten.com/tw/zh-tw/",
"樂天日本東京":"https://search.travel.rakuten.co.jp/ds/hotellist/Japan-Tokyo",
"jalan":"https://www.jalan.net/130000/LRG_136200/",
"ikyu":"https://www.ikyu.com/tokyo/140000/",
"relux":"https://rlx.jp/",
"yanolja":"https://www.yanolja.com/",
"interpark":"https://nol.interpark.com/",
"hotelscombined":"https://www.hotelscombined.com.tw/Place/Kaohsiung.htm",
"trivago":"https://www.trivago.com.tw/",
"agoda":"https://www.agoda.com/zh-tw/city/kaohsiung-tw.html",
"booking":"https://www.booking.com/city/tw/kaohsiung.zh-tw.html",
"四方通行":"https://hotel.easytravel.com.tw/",
"背包客棧":"https://www.backpackers.com.tw/forum/forumdisplay.php?f=310",
"背包客棧hotel":"https://hotel.backpackers.com.tw/",
"riyugo":"https://www.gomaji.com/",
"marriott":"https://www.marriott.com/zh-tw/hotels/khhmc-kaohsiung-marriott-hotel/overview/",
"lookin 易飛":"https://www.lookin.com.tw/",
"tripadvisor":"https://www.tripadvisor.com.tw/Hotels-g297908-Kaohsiung-Hotels.html",
}
def one(kv):
    n,u=kv; r=rob(u); s,f,t=get(u); ti=re.search(r"<title[^>]*>(.*?)</title>",t,re.S)
    p=re.findall(r"(?:NT\$|TWD|￥|¥|\$|₩)\s?[\d,]{3,}",t)
    return f"{n} | robots {r} | HTTP {s} len {len(t)} | {(ti and ti[1].strip()[:70])} | 價格 {len(p)} {p[:6]} | 萬豪 {t.count('萬豪')} klook {len(re.findall('klook',t,re.I))} date {len(re.findall('2027-01-',t))} | {f[:140]}"
with ThreadPoolExecutor(6) as ex:
    for l in ex.map(one,S.items()): print(l)
for n in ("funtime 飯店","biggo"):
    s,f,t=get(S[n]); print("-----",n)
    for m in list(re.finditer("klook|price\"|萬豪",t,re.I))[:60:5]: print("  ~",t[max(0,m.start()-150):m.end()+300].replace("\n"," "))
