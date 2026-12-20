#!/usr/bin/env python3
"""코스피·코스닥 지수를 가져와 data.json에 저장한다.

소스 우선순위: 네이버금융 -> Yahoo Finance -> Stooq
값이 바뀌지 않았으면 파일을 건드리지 않아 불필요한 커밋을 막는다.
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
    {"key": "kospi", "name": "코스피", "naver": "KOSPI", "yahoo": "%5EKS11", "stooq": "%5Ekospi"},
    {"key": "kosdaq", "name": "코스닥", "naver": "KOSDAQ", "yahoo": "%5EKQ11", "stooq": "%5Ekosdaq"},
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
    # compareToPreviousClosePrice는 부호가 없을 수 있어 등락 방향 코드로 보정
    direction = str((basic.get("compareToPreviousPrice") or {}).get("code", ""))
    if direction in ("4", "5"):  # 하락 계열
        change = -abs(change)
    elif direction in ("1", "2"):  # 상승 계열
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


def from_yahoo(idx):
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{idx['yahoo']}"
           "?range=1mo&interval=1d")
    data = json.loads(fetch(url))
    result = data["chart"]["result"][0]
    closes = [c for c in result["indicators"]["quote"][0]["close"] if c is not None]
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
    closes = [num(r["Close"]) for r in rows if r.get("Close") not in (None, "", "N/D")]
    if len(closes) < 2:
        raise ValueError("Stooq 종가 부족")
    return make(idx["name"], closes[-1], closes[-2], closes, "Stooq",
                rows[-1].get("Date"))


def load_old():
    try:
        return json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:
        return {}


def main():
    old = load_old()
    result = {}
    failures = []
    for idx in INDICES:
        for label, fn in (("네이버", from_naver), ("Yahoo", from_yahoo),
                          ("Stooq", from_stooq)):
            try:
                result[idx["key"]] = fn(idx)
                print(f"{idx['name']}: {result[idx['key']]['price']} ({label})")
                break
            except Exception as exc:
                print(f"{idx['name']} {label} 실패: {exc}", file=sys.stderr)
        else:
            failures.append(idx["key"])
            if idx["key"] in old:  # 실패하면 이전 값 유지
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
