import sys, json, statistics, datetime as dt, collections
sys.path.insert(0, ".")
import trip
from concurrent.futures import ThreadPoolExecutor
today = dt.datetime.now(trip.TZ).date()
jobs = [(c, d) for c in trip.CITIES for d in trip.dates(today)]
def f(job):
    c, d = job
    ci = dt.date.fromisoformat(d)
    url = (f"https://tw.trip.com/hotels/list?city={c}&checkin={ci:%Y/%m/%d}&checkout={ci + dt.timedelta(1):%Y/%m/%d}"
           f"&adult=2&crn=1&curr=TWD{trip.STAR_FILTER}")
    return c, d, trip.parse(trip.get(url)[1])
STD = lambda b: ('大床' in b or '雙人床' in b or '單人床' in b) and not any(x in b for x in ('及', '和', '3張', '4張'))
ok = collections.defaultdict(list); ex = collections.defaultdict(list); info = {}
with ThreadPoolExecutor(3) as pool:
    for c, d, items in pool.map(f, jobs):
        for hid, name, price, bed, star in items:
            why = trip.star_bad(c, hid, name, star)
            info[hid] = (trip.CITIES[c], name, star, why)
            if STD(bed):
                (ex if why else ok)[(c, d)].append((hid, price))
med = {k: statistics.median([p for _, p in v]) for k, v in ok.items() if v}
R = collections.defaultdict(list)
for k, v in ex.items():
    for hid, p in v:
        if k in med: R[hid].append(p / med[k])
out = []
for hid, (city, name, star, why) in info.items():
    if why:
        r = R.get(hid)
        out.append([city, name, star[0], star[1], why, round(statistics.mean(r), 2) if r else None, len(r or [])])
out.sort(key=lambda x: -(x[5] or 0))
for o in out: print("EX", json.dumps(o, ensure_ascii=False))
