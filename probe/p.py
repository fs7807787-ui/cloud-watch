import sys,re,json,time; sys.path.insert(0,'.')
import ptt, urllib.request
ptt.RP.read(); n=0
for b in ptt.BOARDS:
    for l,t,body in ptt.entries(b):
        n+=1; r=ptt.judge(t,body,l); print("PTT",b,"通知" if r[0] else "-",t,r[1:] if r[2] else "")
print("PTT total",n)
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
def get(u): 
    with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Accept-Language":"zh-TW"}),timeout=40) as r: return r.read().decode("utf-8","replace")
t=get("https://hotel.eztravel.com.tw/list-kaohsiung-720/")
i=t.index("高雄萬豪酒店"); print("BLOCK",t[max(0,i-900):i+3000])
i=t.index("window.__NUXT__"); print("NUXT",t[i:i+1500]); print("TAIL",t[-2500:])
print("價",[t[max(0,m.start()-60):m.end()+60] for m in re.finditer(r"(?i)price",t)][:12])
js=sorted(set(re.findall(r'(?:src|href)="([^"]+\.js)"',t))); print(js)
for u in js:
    u=u if u.startswith("http") else "https://hotel.eztravel.com.tw"+u if u.startswith("/") and not u.startswith("//") else "https:"+u
    try: s=get(u)
    except Exception as e: print(u,e); continue
    k=sorted(set(re.findall(r'"((?:https?:)?/{1,2}[A-Za-z0-9_./-]*(?:hotel|price|list|api|rest|soa)[A-Za-z0-9_./-]*)"',s,re.I)))
    print("JS",u,len(s),k[:40]); 
    for m in list(re.finditer(r"checkIn|checkin",s))[:3]: print("   ",s[max(0,m.start()-150):m.end()+200])
    time.sleep(1)
