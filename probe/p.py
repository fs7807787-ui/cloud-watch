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
H="https://hotel.eztravel.com.tw"
s,f,b=get(H+"/dist/37.5f3246d.js")
for m in re.finditer(r"/list\?CityID=|/list-|checkIn|CheckIn",b): print("JS",b[max(0,m.start()-200):m.end()+350].replace("\n"," "))
s,f,b=get(H+"/dist/app/d64798df.9602f5b.js")
for m in re.finditer(r"/api/hotel/public/listV2|listForSEO",b): print("JS2",b[max(0,m.start()-500):m.end()+700].replace("\n"," "))
for u in ["/list?CityID=720&CheckInDate=2027-01-15&CheckOutDate=2027-01-16&RoomQuantity=1&AdultQuantity=2","/list?CityID=720&checkIn=2027-01-15&checkOut=2027-01-16","/list?CityID=720&CheckIn=20270115&CheckOut=20270116"]:
    s,f,t=get(H+u); print("LIST",u,s,len(t),f,"hotelID",len(set(re.findall(r'hotelID"?:"?(\d+)',t))),"dates",re.findall(r"2027.{0,3}01.{0,3}1[56]",t)[:8])
    i=t.find("window.__NUXT__"); print(t[i:i+700]); print("...",t[-1500:][:1200] if "NUXT" in t[-3000:] else "")
print("##### ASIAYO")
s,f,t=get("https://asiayo.com/zh-tw/list/tw/kaohsiung-city/?checkin=2027-01-15&checkout=2027-01-16&adult=2")
i=t.find("__NEXT_DATA__"); print("next",i, "next_f",t.count("__next_f"))
for m in list(re.finditer(r'(?:TWD |NT\$ |"?\w*[pP]rice\w*\\?":)[\\"]*[\d,]{3,}',t))[:60:6]: print(" ~",t[max(0,m.start()-300):m.end()+200].replace("\n"," "))
print("date",[t[max(0,m.start()-60):m.end()+30] for m in re.finditer("2027-01-15",t)][:8])
print("##### SETTOUR")
s,f,t=get("https://hotel.settour.com.tw/")
print(sorted(set(re.findall(r'href="([^"]+)"',t)))[:90])
print([t[max(0,m.start()-300):m.end()+100].replace("\n"," ") for m in re.finditer("萬豪|2027-01",t)][:4])
print("##### BIGGO")
for q in ("高雄萬豪酒店","高雄萬豪酒店 Klook"):
    s,f,t=get("https://biggo.com.tw/s/"+urllib.parse.quote(q)+"/")
    print(q,s,len(t))
    for m in list(re.finditer("klook",t,re.I))[:24:3]: print(" ~",t[max(0,m.start()-250):m.end()+500].replace("\n"," "))
print("##### HC")
s,f,t=get("https://www.hotelscombined.com.tw/Place/Kaohsiung.htm")
for m in list(re.finditer(r"NT\$[\d,]+",t))[20:60:10]: print(" ~",t[max(0,m.start()-400):m.end()+200].replace("\n"," "))
