#!/usr/bin/env python3
"""지수·환율을 가져와 data.json에 저장한다.

구형 아이패드 사파리에서 TradingView 위젯이 뜨지 않아 모든 지수를
이 파일로 내려받아 자체 카드로 표시한다.
소스: 국내 지수는 네이버금융, 미국 지수·환율은 CNBC를 우선 쓰고
실패하면 Yahoo Finance, Stooq 순으로 대체한다.
값이 바뀌지 않으면 파일을 건드리지 않는다.
"""
import csv
import io
import json
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

KST = timezone(timedelta(hours=9))
OUT = Path(__file__).resolve().parent.parent / "data.json"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept": "application/json,text/plain,*/*"}

INDICES = [
    {"key": "kospi", "name": "코스피", "naver": "KOSPI",
     "yahoo": "%5EKS11", "stooq": "%5Ekospi"},
    {"key": "kosdaq", "name": "코스닥", "naver": "KOSDAQ",
     "yahoo": "%5EKQ11", "stooq": "%5Ekosdaq"},
    {"key": "sp500", "name": "S&P 500", "cnbc": ".SPX",
     "yahoo": "%5EGSPC", "stooq": "%5Espx"},
    {"key": "nasdaq100", "name": "나스닥100", "cnbc": ".NDX",
     "yahoo": "%5ENDX", "stooq": "%5Endq"},
    {"key": "dow", "name": "다우", "cnbc": ".DJI",
     "yahoo": "%5EDJI", "stooq": "%5Edji"},
    {"key": "usdkrw", "name": "원/달러", "cnbc": "KRW%3D",
     "yahoo": "KRW%3DX", "stooq": "usdkrw"},
    {"key": "vix", "name": "VIX", "cnbc": ".VIX",
     "yahoo": "%5EVIX", "stooq": "%5Evix"},
    {"key": "sox", "name": "필라델피아반도체", "cnbc": ".SOX",
     "yahoo": "%5ESOX", "stooq": "%5Esox"},
]


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as res:
        return res.read().decode("utf-8", "replace")


def num(value):
    if value is None:
        return None
    return float(str(value).replace(",", "").replace("%", "").strip())


def make(name, price, prev_close, spark, source, traded_at=None):
    if price is None or prev_close in (None, 0):
        raise ValueError("가격 데이터 없음")
    change = round(price - prev_close, 2)
    return {
        "name": name,
        "price": round(price, 2),
        "change": change,
        "change_percent": round(change / prev_close * 100, 2),
        "previous_close": round(prev_close, 2),
        "spark": [round(v, 2) for v in spark if v is not None][-30:],
        "source": source,
        "traded_at": traded_at,
    }


def from_naver(idx):
    code = idx["naver"]
    basic = json.loads(fetch(f"https://m.stock.naver.com/api/index/{code}/basic"))
    price = num(basic.get("closePrice"))
    change = num(basic.get("compareToPreviousClosePrice"))
    if price is None or change is None:
        raise ValueError(f"네이버 응답 이상: {basic}")
    direction = str((basic.get("compareToPreviousPrice") or {}).get("code", ""))
    if direction in ("4", "5"):
        change = -abs(change)
    elif direction in ("1", "2"):
        change = abs(change)
    spark = []
    try:
        rows = json.loads(fetch(
            f"https://m.stock.naver.com/api/index/{code}/price?pageSize=30&page=1"))
        spark = [num(r.get("closePrice")) for r in reversed(rows)]
    except Exception as exc:
        print(f"  스파크라인 실패({code}): {exc}", file=sys.stderr)
    return make(idx["name"], price, price - change, spark, "네이버금융",
                basic.get("localTradedAt"))


def from_cnbc(idx):
    url = ("https://quote.cnbc.com/quote-html-webservice/restQuote/"
           f"symbolType/symbol?symbols={idx['cnbc']}&requestMethod=itv"
           "&noform=1&partnerId=2&fund=1&exthrs=1&output=json")
    data = json.loads(fetch(url))
    quote = data["FormattedQuoteResult"]["FormattedQuote"][0]
    price = num(quote.get("last"))
    prev = num(quote.get("previous_day_closing"))
    if prev is None and price is not None and quote.get("change") is not None:
        prev = price - num(quote["change"])
    return make(idx["name"], price, prev, [], "CNBC",
                quote.get("last_time"))


def from_yahoo(idx):
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{idx['yahoo']}"
           "?range=1mo&interval=1d")
    data = json.loads(fetch(url))
    result = data["chart"]["result"][0]
    closes = [c for c in result["indicators"]["quote"][0]["close"]
              if c is not None]
    if len(closes) < 2:
        raise ValueError("Yahoo 종가 부족")
    price = result["meta"].get("regularMarketPrice") or closes[-1]
    traded = None
    ts = result["meta"].get("regularMarketTime")
    if ts:
        traded = datetime.fromtimestamp(ts, KST).isoformat(timespec="seconds")
    return make(idx["name"], price, closes[-2], closes, "Yahoo Finance", traded)


def from_stooq(idx):
    text = fetch(f"https://stooq.com/q/d/l/?s={idx['stooq']}&i=d")
    rows = list(csv.DictReader(io.StringIO(text)))
    closes = [num(r["Close"]) for r in rows
              if r.get("Close") not in (None, "", "N/D")]
    if len(closes) < 2:
        raise ValueError("Stooq 종가 부족")
    return make(idx["name"], closes[-1], closes[-2], closes, "Stooq",
                rows[-1].get("Date"))


def providers(idx):
    order = []
    if "naver" in idx:
        order.append(("네이버", from_naver))
    if "cnbc" in idx:
        order.append(("CNBC", from_cnbc))
    order.append(("Yahoo", from_yahoo))
    order.append(("Stooq", from_stooq))
    return order


def load_old():
    try:
        return json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:
        return {}


def main():
    old = load_old()
    result = {}
    for idx in INDICES:
        for label, fn in providers(idx):
            try:
                value = fn(idx)
                if not value["spark"] and old.get(idx["key"], {}).get("spark"):
                    value["spark"] = old[idx["key"]]["spark"]
                result[idx["key"]] = value
                print(f"{idx['name']}: {value['price']} ({label})")
                break
            except Exception as exc:
                print(f"{idx['name']} {label} 실패: {exc}", file=sys.stderr)
        else:
            if idx["key"] in old:
                result[idx["key"]] = old[idx["key"]]
                print(f"{idx['name']}: 이전 값 유지", file=sys.stderr)
    if len(result) < len(INDICES):
        print("데이터를 가져오지 못해 종료", file=sys.stderr)
        return 1
    if all(old.get(k) == result[k] for k in result):
        print("변경 없음, data.json 그대로 둠")
        return 0
    payload = {"updated_at": datetime.now(KST).isoformat(timespec="seconds")}
    payload.update(result)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(f"data.json 갱신: {payload['updated_at']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
