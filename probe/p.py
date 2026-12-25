import re,json,urllib.request,urllib.error,time
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
B="https://hotel.eztravel.com.tw"
def req(u,d=None):
    h={"User-Agent":UA,"Accept-Language":"zh-TW"}
    if d is not None: h.update({"Content-Type":"application/json","Accept":"application/json"}); d=json.dumps(d).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(u,data=d,headers=h),timeout=40) as r: return r.status,r.read().decode("utf-8","replace")
    except urllib.error.HTTPError as e: return e.code,e.read().decode("utf-8","replace")[:600]
    except Exception as e: return 0,repr(e)
t=req(B+"/list-kaohsiung-720/")[1]
for u in sorted(set(re.findall(r'src="(/dist/(?:app|37|commons)[^"]+\.js)"',t))):
    s=req(B+u)[1]
    for w in ("listV2","listForSEO","hotelQuerySettingList","getDefaultDay=","getDefaultDay\"","pageIndex","pageNo"):
        for m in list(re.finditer(re.escape(w),s))[:3]: print("JS",u[-22:],w,"::",s[max(0,m.start()-350):m.end()+450].replace("\n"," "))
    time.sleep(1)
for ep in ("listV2","listForSEO"):
  p="/api/hotel/public/listV2" if ep=="listV2" else "/api/hotel/online/listForSEO"
  for df in ("2027-01-15","20270115"):
    co="2027-01-16" if "-" in df else "20270116"
    d={"cityID":720,"provinceID":0,"checkInDate":df,"checkOutDate":co,"person":2,"hotelQuerySettingList":{},"isCanReserve":True,"districtID":0,"hotelDataType":0,"hotelType":0,"facility":0}
    st,x=req(B+p,d); print("API",ep,df,st,len(x),x[:2500]); time.sleep(3)
