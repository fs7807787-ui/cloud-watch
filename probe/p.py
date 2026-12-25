import re,json,urllib.request,urllib.error,time,subprocess
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
def req(u,d=None):
    h={"User-Agent":UA,"Accept-Language":"zh-TW"}
    if d is not None: h.update({"Content-Type":"application/json","Accept":"application/json"}); d=json.dumps(d).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(u,data=d,headers=h),timeout=40) as r: return r.status,r.read().decode("utf-8","replace")
    except urllib.error.HTTPError as e: return e.code,e.read().decode("utf-8","replace")[:900]
    except Exception as e: return 0,repr(e)
for c,name in ((720,"kaohsiung"),(617,"taipei")):
    st,t=req(f"https://hotel.eztravel.com.tw/list-{name}-{c}/")
    m=re.search(r"window\.__NUXT__=(.*?);?</script>",t,re.S)
    open("n.js","w").write("const vm=require('vm');const x=vm.runInNewContext("+json.dumps(m[1])+",{});const l=x.state.listV2;console.log(Object.keys(l),JSON.stringify(l.cityInfo).slice(0,600));for(const h of l.hotelListData.slice(0,30))console.log(h.hotelID,h.hotelName,h.star,h.twdPriceWithTax,h.twdPrice);console.log('N',l.hotelListData.length)")
    r=subprocess.run(["node","n.js"],capture_output=True,text=True); print("PAGE",name,st,r.stdout[:3000],r.stderr[:500])
print("ROBOTS",req("https://hpapi.eztravel.com.tw/robots.txt"))
d={"cityID":720,"provinceID":0,"checkInDate":"2027-01-15","checkOutDate":"2027-01-16","person":2,"hotelQuerySettingList":{"2":"5"},"isCanReserve":True,"districtID":0,"hotelDataType":0,"hotelType":0,"facility":0,"payType":0,"direction":0,"orderBy":0,"pageIndex":1,"pageSize":20,"isSearchPromote":False,"isFreeCancel":False,"isInstantConfirm":False}
st,x=req("https://hpapi.eztravel.com.tw/api/hotel/public/listV2",d); print("API",st,len(x),x[:3000])
