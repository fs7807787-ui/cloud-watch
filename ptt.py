"""PTT 優惠情報監控（GitHub 雲端執行，約每 10 分鐘）

讀 PTT 官方提供的 Atom 訂閱（網站允許程式讀取），新文章標題或內容有 bug 價相關關鍵字就發 ntfy。
使用者規則：價差低於 NT$3,000 的不通知；看不出價差的照樣通知，但標明「價差看不出來」，
超商、咖啡、飲料、餐點這類小額商品看不出價差時不通知。
沒寫「bug」也能抓：標題是飯店、機票或訂房網（Klook、KKday、易遊網…），價格卻只有 1～99 元，就當作疑似 bug 價。
第一次執行只記下現有文章，不發通知（避免一次湧入）。只用 Python 標準函式庫。
"""
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser

from mailer import send_mail

BOARDS = {"Lifeismoney": "省錢板", "Japan_Travel": "日旅板", "Tour-Agency": "國旅板"}
# 「1/1元日」「1/1元旦」「元月」「元宵」「元素」這類的「元」不是價錢（2026/12/29 小網神社參拜誤報）；「1元日本機票」「1元月租」仍算價錢
YUAN = r"元(?!旦|宵|素|老|件|氣|日(?![本圓幣航租式系月])|月(?![租費票]))"
KEYWORDS = {"BUG": r"bug", "標錯": r"標錯", "錯價": r"錯價", "誤標": r"誤標", "價格錯誤": r"價格錯誤",
            "0元": r"(?<![\d.,])0\s?" + YUAN, "1元": r"(?<![\d.,])1\s?" + YUAN, "快搶": r"快搶", "神價": r"神價",
            "標價錯誤": r"(?:標價|定價|價格)(?:錯誤|異常|設錯|打錯)", "少一個0": r"少(?:打|標|了)?\s?[一1]?個?\s?(?:0|零)(?!\d)",
            "特斯拉": r"特斯拉|tesla"}
MIN_DIFF = 3000
# 看不出價差時，標題是超商、咖啡、飲料、餐點這類小額東西就不通知（價差不可能到 NT$3,000）
SMALL = re.compile(r"咖啡|拿鐵|美式|飲料|手搖|奶茶|紅茶|綠茶|茶飲|早餐|午餐|晚餐|便當|漢堡|薯條|炸雞|披薩|甜甜圈|麵包|蛋糕|冰淇淋|霜淇淋|"
                   r"超商|7-?11|7-?eleven|小七|全家|萊爾富|ok超商|ok mart|星巴克|路易莎|cama|麥當勞|肯德基|摩斯|漢堡王|"
                   r"85度c|cafe|coffee|latte|"
                   # 2026/12/29 補手搖飲品牌與「第二杯」（12/22 Coco 第二杯 0 元誤報）
                   r"coco|都可|50嵐|五十嵐|清心|可不可|迷客夏|大苑子|珍煮丹|鮮茶道|茶湯會|春水堂|得正|麻古|萬波|一沐日|龜記|先喝道|老賴茶棧|"
                   r"再睡5分鐘|茶之魔手|吳家紅茶|水巷茶弄|第二杯|一杯|兩杯|大杯|中杯|飲品|奶蓋|珍奶|珍珠奶茶", re.I)
# 飯店、機票、訂房網：標題有這些字，價格卻只有 1～99 元，就算沒寫 bug 也通知（2026/12/25 Klook 高雄萬豪一晚 5 元）
TRAVEL = re.compile(r"klook|kkday|客路|agoda|booking|trip\.com|易遊網|eztravel|expedia|hotels\.com|asiayo|訂房|住宿|飯店|酒店|旅館|旅店|"
                    r"萬豪|洲際|希爾頓|凱悅|喜來登|威斯汀|晶華|漢來|hotel|marriott|hilton|hyatt|機票|航空|來回票", re.I)
_LOW = r"(?:(?:NT\$|NTD|TWD|\$|＄)\s?[1-9]\d?(?![\d,.])(?!\s?(?:元|塊)?\s?(?:折|回饋|優惠券|折價|點))|(?<![\d.,$＄])[1-9]\d?\s?(?:" + YUAN + r"|塊)(?!\s?(?:折|回饋|優惠券|折價|點)))"
LOW_TITLE = re.compile(r"(?<!折)(?<!省)(?<!抵)(?<!減)(?<!饋)(?<!加)(?<!送)" + _LOW, re.I)
LOW_BODY = re.compile(r"(?:實付|只要|只花|只付|變成|一晚|每晚|兩晚|總價|房價|票價)[^\d。\n]{0,6}" + _LOW, re.I)
DATA = os.environ.get("PTT_FILE", "data/ptt.json")
NTFY_TOPIC = os.environ.get("NTFY_BUG_TOPIC", "").strip()
UA = "Mozilla/5.0 (compatible; personal-deal-alert/1.0)"
RP = urllib.robotparser.RobotFileParser("https://www.ptt.cc/robots.txt")


def log(*a):
    print(*a, flush=True)


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Cookie": "over18=1"}), timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except Exception as e:
        log("讀取失敗", url, repr(e))
        return ""


def entries(board):
    # 不加參數會拿到好幾個小時前的快取版本，加上時間參數才是最新的
    x = get(f"https://www.ptt.cc/atom/{board}.xml?t={int(time.time())}")
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", x, re.S):
        title = html.unescape(re.sub(r"<[^>]+>", "", (re.search(r"<title[^>]*>(.*?)</title>", e, re.S) or [None, ""])[1])).strip()
        link = (re.search(r'<link[^>]*href="([^"]+)"', e) or [None, ""])[1]
        body = html.unescape(re.sub(r"<[^>]+>", " ", html.unescape((re.search(r"<content[^>]*>(.*?)</content>", e, re.S) or [None, ""])[1])))
        if link:
            out.append((link, title, body))
    return out


PRICE = re.compile(r"(?:NT\$|NTD|TWD|\$|＄)\s?([\d,]{2,9})(?!\d)|([\d,]{2,9})\s?(?:" + YUAN + r"|塊)")


def prices(text):
    vals = []
    for a, b in PRICE.findall(text):
        v = (a or b).replace(",", "")
        if v.isdigit():
            n = int(v)
            if 1 <= n <= 5_000_000:
                vals.append(n)
    return vals


def price_diff(title, body, link):
    """回傳（價差, 說明）。找不到兩個以上價格時，讀文章頁再找一次（網站規則允許才讀）。"""
    vals = prices(title + " " + body)
    if len(vals) < 2 and RP.can_fetch("*", link):
        page = get(link)
        main = re.search(r'<div id="main-content"[^>]*>(.*?)<span class="f2">', page, re.S)
        text = html.unescape(re.sub(r"<[^>]+>", " ", main.group(1) if main else page))
        vals = prices(text[:4000])
    if len(vals) < 2:
        return None, "價差看不出來"
    hi, lo = max(vals), min(vals)
    return hi - lo, f"約 ${hi:,} → ${lo:,}，價差 ${hi - lo:,}"


def cheap_travel(title, body):
    """標題是飯店、機票或訂房網，價格卻只有 1～99 元（折 50 元、回饋 30 元這種不算）"""
    return bool(TRAVEL.search(title) and (LOW_TITLE.search(title) or LOW_BODY.search(title + " " + body)))


def judge(title, body, link):
    """回傳（要不要通知, 說明, 命中的關鍵字）；沒命中回傳 (False, "", [])"""
    text = (title + " " + body).lower()
    hit = [k for k, pat in KEYWORDS.items() if re.search(pat, text)]
    cheap = cheap_travel(title, body)
    if cheap:
        hit.append("飯店／機票只要幾元到幾十元")
    if not hit or title.startswith("Re:"):
        return False, "", []
    diff, desc = price_diff(title, body, link)
    if diff is not None and diff < MIN_DIFF:
        if not cheap:
            return False, f"價差 {diff} < {MIN_DIFF}", hit
        # 文章只寫了 bug 價（例如 10 元、15 元）、沒寫原價，不能拿來算價差
        desc = "價格低得不合理，文章沒寫原價"
    elif diff is None:
        if not cheap and SMALL.search(title):
            return False, "小額商品、看不出價差", hit
        if cheap:
            desc = "價格低得不合理，文章沒寫原價"
    return True, desc, hit


def ntfy(title, msg, click, prio):
    if not NTFY_TOPIC:
        log("（還沒設定 NTFY_BUG_TOPIC）", title)
        return False
    body = json.dumps({"topic": NTFY_TOPIC, "title": title, "message": msg, "priority": prio,
                       "tags": ["loudspeaker"], "click": click}).encode()
    for i in range(4):
        try:
            req = urllib.request.Request("https://ntfy.sh/", data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                if json.loads(r.read().decode()).get("id"):
                    log("通知已送出：", title)
                    send_mail(title, msg.replace("點通知開 PTT 文章", "").rstrip(), click, "打開 PTT 文章")
                    return True
        except Exception as e:
            log("ntfy 失敗：", repr(e))
        time.sleep(5 * (i + 1))
    return False


def main():
    dry = "--dry" in sys.argv
    try:
        RP.read()
    except Exception:
        pass
    try:
        with open(DATA, encoding="utf-8") as f:
            D = json.load(f)
    except Exception:
        D = {"seen": [], "first": True}
    seen = set(D.get("seen", []))
    first = D.get("first", False) and not dry
    sent = 0
    for board, bname in BOARDS.items():
        if not RP.can_fetch("*", f"https://www.ptt.cc/atom/{board}.xml"):
            log(f"{bname}：網站規則不允許，跳過")
            continue
        es = entries(board)
        log(f"{bname}：{len(es)} 篇")
        for link, title, body in es:
            if link in seen:
                continue
            seen.add(link)
            if first:
                continue
            ok, desc, hit = judge(title, body, link)
            if not ok:
                if hit:
                    log(f"  略過（{desc}）：{title}")
                continue
            prio = 3
            msg = f"{title}\n{desc}\n關鍵字：{'、'.join(hit)}\n點通知開 PTT 文章"
            log("  命中：", title, "|", desc)
            if not dry:
                sent += ntfy(f"📢 PTT {bname}：可能有 bug 價", msg, link, prio)
            time.sleep(1)
    D["seen"] = list(seen)[-3000:]
    D["first"] = False
    D["lastRun"] = int(time.time() * 1000)
    if first:
        log(f"第一次執行：記下 {len(seen)} 篇現有文章，不發通知")
    if not dry:
        os.makedirs(os.path.dirname(DATA), exist_ok=True)
        with open(DATA, "w", encoding="utf-8") as f:
            json.dump(D, f, ensure_ascii=False)
    log(f"完成，發出 {sent} 則通知")


if __name__ == "__main__":
    main()
