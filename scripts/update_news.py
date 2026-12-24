import html, json, re, urllib.request
from datetime import datetime, timezone, timedelta
url = "https://news.nate.com/rank/interest?sc=all&p=day"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
raw = urllib.request.urlopen(req, timeout=20).read()
page = raw.decode("euc-kr", "ignore")
items = []
for m in re.finditer(r'<a href="(//news\.nate\.com/view/[^"]+)" class="lt1".*?<h2 class="tit">(.*?)</h2>.*?<span class="medium">([^<]*)<em>([^<]*)</em>', page, re.S):
    title = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
    items.append({"title": title, "link": "https:" + m.group(1), "source": m.group(3).strip(), "date": m.group(4).strip()})
    if len(items) >= 6:
        break
kst = timezone(timedelta(hours=9))
out = {"updated_at": datetime.now(kst).isoformat(timespec="seconds"), "items": items}
with open("news.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(len(items))
