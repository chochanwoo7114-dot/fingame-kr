"""FINGAME 뉴스 수집기 — 국내 경제 매체 RSS 헤드라인을 모아 news.json으로 저장 (표준 라이브러리만 사용)."""
import json, re, html, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEEDS = [
    ("연합뉴스", "https://www.yna.co.kr/rss/economy.xml"),
    ("한국경제", "https://www.hankyung.com/feed/economy"),
    ("매일경제", "https://www.mk.co.kr/rss/30100041/"),
    ("한국경제", "https://www.hankyung.com/feed/finance"),
]
RULES = [
    ("금리", ["금리", "기준금리", "연준", "Fed", "FOMC", "채권", "국채", "대출금리", "예금"]),
    ("환율", ["환율", "원·달러", "원달러", "달러", "엔화", "위안", "외환"]),
    ("물가", ["물가", "CPI", "인플레", "소비자물가", "생산자물가", "유가", "물가상승"]),
    ("부동산", ["부동산", "아파트", "집값", "전세", "분양", "주택", "청약", "재건축"]),
    ("주식", ["코스피", "코스닥", "증시", "주가", "상장", "공모주", "ETF", "나스닥", "주식", "시총"]),
    ("산업·무역", ["수출", "수입", "무역", "관세", "반도체", "자동차", "조선", "배터리", "공급망", "실적"]),
]

def tag(t):
    for name, words in RULES:
        if any(w.lower() in t.lower() for w in words):
            return name
    return "경제"

def fetch(src, url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (FINGAME news bot; +https://www.fingame.kr)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        root = ET.fromstring(r.read())
    out = []
    for it in root.iter("item"):
        t = html.unescape(re.sub(r"<[^>]+>", "", (it.findtext("title") or ""))).strip()
        u = (it.findtext("link") or "").strip()
        if not t or not u.startswith("http"):
            continue
        u = u.replace("http://", "https://", 1)
        ts = None
        d = it.findtext("pubDate")
        if d:
            try:
                ts = parsedate_to_datetime(d).astimezone(timezone.utc).isoformat()
            except Exception:
                ts = None
        out.append({"t": t[:120], "u": u, "src": src, "ts": ts, "tag": tag(t)})
    return out

def main():
    items, seen = [], set()
    for src, url in FEEDS:
        try:
            for x in fetch(src, url):
                k = re.sub(r"\W", "", x["t"])[:40]
                if k in seen:
                    continue
                seen.add(k)
                items.append(x)
        except Exception as e:
            print("skip", url, e)
    if not items:
        print("no items; keep previous news.json")
        return
    items.sort(key=lambda x: x["ts"] or "", reverse=True)
    data = {"updated": datetime.now(timezone.utc).isoformat(), "items": items[:40]}
    with open("news.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("saved", len(data["items"]))

if __name__ == "__main__":
    main()
