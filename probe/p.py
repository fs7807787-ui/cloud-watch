import urllib.request,re,urllib.error,time,urllib.robotparser
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Accept-Language":"zh-TW,zh;q=0.9"}),timeout=40) as r: return r.status,r.geturl(),r.read().decode("utf-8","replace")
    except urllib.error.HTTPError as e: return e.code,u,e.read().decode("utf-8","replace")
    except Exception as e: return 0,u,repr(e)
q="?checkIn=2027-01-15&checkOut=2027-01-16"
for n,u in {
 "ez_robots":"https://hotel.eztravel.com.tw/robots.txt",
 "ez_home":"https://hotel.eztravel.com.tw/",
 "ez_list":"https://hotel.eztravel.com.tw/list-kaohsiung-720/"+q,
 "ez_list2":"https://hotel.eztravel.com.tw/list-kaohsiung-720/?checkin=20270115&checkout=20270116",
 "ez_detail":"https://hotel.eztravel.com.tw/detail-kaohsiung-720-73271952/"+q,
 "ez_sitemap":"https://hotel.eztravel.com.tw/sitemap/sitemap.xml",
 "klook_robots":"https://www.klook.com/robots.txt",
 "klook_detail":"https://www.klook.com/zh-TW/hotels/detail/588364-kaohsiung-marriott-hotel/",
 "klook_detail_date":"https://www.klook.com/zh-TW/hotels/detail/588364-kaohsiung-marriott-hotel/?check_in=2027-01-15&check_out=2027-01-16&room_num=1&adult_num=2",
 "klook_hotels":"https://www.klook.com/zh-TW/hotels/"}.items():
    s,f,t=get(u); print("=====",n,s,len(t),f)
    ti=re.search(r"<title[^>]*>(.*?)</title>",t,re.S); print("title",ti and ti[1][:120])
    print("萬豪",t.count("萬豪"),"price",len(re.findall(r'(?i)"[a-z_]*price[a-z_]*"',t)),"NT$",len(re.findall(r"(?:NT\$|TWD)\s?[\d,]+",t)))
    print("NT樣本",re.findall(r"(?:NT\$|TWD)\s?[\d,]+",t)[:15])
    for m in list(re.finditer(r"萬豪",t))[:40:8]: print("  ~",t[max(0,m.start()-100):m.end()+250].replace("\n"," "))
    print("links",sorted(set(re.findall(r'(?:href="|https://[a-z.]*)(/[^"\\ ]*(?:list-|/hotels/|city)[^"\\ ]*)',t)))[:25])
    if s!=200 or len(t)<6000: print("HEAD",t[:1800])
    time.sleep(3)
