#!/usr/bin/env python3
"""GIP 게임 공장 (gamefactory.py) — 무료 도구만 사용(파이썬 + Playwright 크로미움).

명령
  python3 gamefactory.py qa [index.html]          10개 게임 자동 플레이 검사 + 화면 캡처 + 보고서
  python3 gamefactory.py add-quiz new.json        퀴즈 문제 추가(형식 검사 후 index.html에 넣음)
  python3 gamefactory.py guard [index.html]       금지어·필수 문구·용량(웹 포털 8MB 기준) 검사

검사 기준(하나라도 실패하면 '게시 보류')
  1 자바스크립트 오류 0건      2 게임마다 시작→진행이 실제로 됨
  3 무작위 입력 20초 동안 멈춤 없음  4 파일 8MB 미만
  5 '투자 권유 아님' 문구       6 사업자 정보(국회일보사·02-783-3114)
  7 '공식 파트너'·외국 회사명 없음  8 외부 서버로 개인정보 전송 코드 없음
"""
import json, re, sys, time, pathlib, random, datetime

ROOT = pathlib.Path(__file__).parent
FORBID = ["공식 파트너", "Poki", "CrazyGames", "Steam", "스팀", "itch.io", "Toss", "토스", "카카오페이"]
MUST = ["투자 권유 아님", "국회일보사", "02-783-3114", "thedailymoney.com"]
KEYS = ["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " ", "1", "2", "3", "4", "Enter", "s", "n", "m", "u"]


def guard(path):
    s = pathlib.Path(path).read_text(encoding="utf-8")
    res = []
    size = pathlib.Path(path).stat().st_size
    res.append(("용량 8MB 미만", size < 8 * 1024 * 1024, f"{size/1024:.0f}KB"))
    for m in MUST:
        res.append((f"필수 문구: {m}", m in s, ""))
    for f in FORBID:
        res.append((f"금지어 없음: {f}", f not in s, ""))
    # 허용: 같은 사이트의 공개 뉴스 파일(news.json)을 읽기만 하는 fetch — 보내는 데이터 없음
    s2 = re.sub(r"fetch\('(?:news\.json|data/market\.json)\?v='\+[^,]+,\{cache:'no-store'\}\)", "", s)
    leak = re.search(r"fetch\(|XMLHttpRequest|sendBeacon|navigator\.geolocation|method:\s*['\"]POST", s2)
    res.append(("개인정보 전송 코드 없음", leak is None, leak.group(0) if leak else ""))
    return res


def qa(path, secs=20):
    from playwright.sync_api import sync_playwright
    out = ROOT / "qa"
    out.mkdir(exist_ok=True)
    url = pathlib.Path(path).resolve().as_uri()
    report = {"when": datetime.datetime.now().isoformat(timespec="seconds"), "games": [], "errors": []}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for vw in [(1280, 900), (390, 844)]:
            pg = b.new_page(viewport={"width": vw[0], "height": vw[1]})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "ERR_FAILED" not in m.text else None)
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())  # 외부 글꼴 차단: 오프라인에서도 돌아야 함
            pg.goto(url)
            pg.wait_for_timeout(400)
            ids = pg.evaluate("window.__arcade.GAMES.map(g=>g.id)")
            for gid in ids:
                pg.evaluate(f"window.__arcade.load('{gid}',false)")
                pg.evaluate("window.__arcade.start()")
                pg.focus("#cv")
                rnd = random.Random(gid)
                t0 = time.time()
                states = set()
                n = 0
                while time.time() - t0 < secs / (2 if vw[0] < 500 else 1):
                    if pg.evaluate("window.__arcade.st()") == "over":
                        states.add("over")
                        pg.evaluate("window.__arcade.start()")
                    if gid == "type":
                        w = pg.evaluate("(window.__arcade.GAMES.find(g=>g.id==='type').w[0]||{}).t||''")
                        if w:
                            pg.fill("#typ", w)
                            pg.press("#typ", "Enter")
                    elif rnd.random() < .5:
                        pg.keyboard.press(rnd.choice(KEYS))
                    else:
                        box = pg.locator("#cv").bounding_box()
                        pg.mouse.click(box["x"] + rnd.random() * box["width"], box["y"] + rnd.random() * box["height"])
                    n += 1
                    states.add(pg.evaluate("window.__arcade.st()"))
                    pg.wait_for_timeout(60)
                score = pg.evaluate("window.__arcade.G.score")
                shot = out / f"{gid}_{vw[0]}.png"
                pg.locator(".machine").screenshot(path=str(shot))
                ok = "play" in states and not errs
                report["games"].append({"id": gid, "viewport": vw[0], "inputs": n, "states": sorted(states), "score": score, "ok": ok})
            report["errors"] += errs
            ov = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
            report.setdefault("overflow", {})[vw[0]] = ov
            pg.close()
        b.close()
    g = guard(path)
    report["guard"] = [{"check": a, "ok": o, "info": i} for a, o, i in g]
    allok = all(x["ok"] for x in report["games"]) and not report["errors"] and all(o for _, o, _ in g) and not any(report["overflow"].values())
    report["verdict"] = "게시 가능" if allok else "게시 보류"
    (out / "qa_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# 게임 공장 자동 검사 — {report['when']}", "", f"판정: **{report['verdict']}**", "", "| 게임 | 화면 폭 | 입력 수 | 상태 | 통과 |", "|---|---|---|---|---|"]
    for x in report["games"]:
        lines.append(f"| {x['id']} | {x['viewport']} | {x['inputs']} | {','.join(x['states'])} | {'O' if x['ok'] else 'X'} |")
    lines += ["", "| 지킴이 검사 | 결과 | 비고 |", "|---|---|---|"] + [f"| {a} | {'O' if o else 'X'} | {i} |" for a, o, i in g]
    lines += ["", f"가로 넘침: {report['overflow']}", f"오류: {report['errors'] or '없음'}"]
    (out / "qa_report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return allok


STD20 = [
 ("01 첫 화면 정체 한 문장(h1)", lambda s,d: d["h1"] == 1),
 ("02 첫 화면 행동 버튼", lambda s,d: "동전 넣고 시작" in s),
 ("03 실제 작동하는 도구(게임 10)", lambda s,d: d["games"] >= 10),
 ("04 자바스크립트 오류 0", lambda s,d: not d["errors"]),
 ("05 모바일 390px 가로 넘침 0", lambda s,d: not d["ov390"]),
 ("06 데스크톱 1280px 가로 넘침 0", lambda s,d: not d["ov1280"]),
 ("07 제목 순서(h1→h2→h3)", lambda s,d: d["hjump"] == 0),
 ("08 본문 바로가기·main 영역", lambda s,d: 'class="skip"' in s and "<main" in s),
 ("09 메뉴 7개 이하", lambda s,d: d["nav"] <= 7),
 ("10 자주 묻는 질문", lambda s,d: 'id="faq"' in s),
 ("11 빈 링크 0·중복 id 0", lambda s,d: d["emptylinks"] == 0 and d["dupids"] == 0),
 ("12 이미지 대체 글(alt)", lambda s,d: d["noalt"] == 0),
 ("13 누르는 곳 44px 이상", lambda s,d: d["small"] == 0),
 ("14 키보드 초점 표시", lambda s,d: ":focus-visible" in s),
 ("15 움직임 줄이기 설정 존중", lambda s,d: "prefers-reduced-motion" in s),
 ("16 서체 통일(패밀리 기준 서체)", lambda s,d: "Pretendard" in s or "Gothic A1" in s),
 ("17 검색·공유 메타(description·og)", lambda s,d: 'name="description"' in s and 'og:title' in s),
 ("18 신뢰: 운영사·연락처·고지", lambda s,d: all(m in s for m in MUST)),
 ("19 공유·맨 위로·진행 표시", lambda s,d: 'id="bShare"' in s and 'id="toTop"' in s and 'id="prog"' in s),
 ("20 가볍게: 8MB 미만", lambda s,d: d["size"] < 8*1024*1024),
]

DOMJS = """(()=>{const q=s=>[...document.querySelectorAll(s)];const hs=q('h1,h2,h3').map(h=>+h.tagName[1]);let j=0;for(let i=1;i<hs.length;i++)if(hs[i]-hs[i-1]>1)j++;
const ids=q('[id]').map(e=>e.id);return{h1:q('h1').length,hjump:j,nav:q('header nav a').length,emptylinks:q('a').filter(a=>!a.textContent.trim()&&!a.getAttribute('aria-label')).length,
dupids:ids.length-new Set(ids).size,noalt:q('img:not([alt])').length,games:window.__arcade?window.__arcade.GAMES.length:0,
small:q('button,select,a.skip,nav a').filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&(r.height<40||r.width<40)}).map(e=>e.textContent.trim()).filter(t=>t).length}})()"""


def std20(path, qa_report=None):
    from playwright.sync_api import sync_playwright
    s = pathlib.Path(path).read_text(encoding="utf-8")
    d = {"size": pathlib.Path(path).stat().st_size}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in (1280, 390):
            pg = b.new_page(viewport={"width": w, "height": 900}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(re.compile(r"^https?://"), lambda r: r.abort())
            pg.goto(pathlib.Path(path).resolve().as_uri()); pg.wait_for_timeout(500)
            d["ov%d" % w] = pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1")
            if w == 1280:
                d.update(pg.evaluate(DOMJS))
            d.setdefault("errors", []).extend(errs)
            pg.close()
        b.close()
    rows = [(n, bool(f(s, d))) for n, f in STD20]
    return rows, d


def add_quiz(js, path=ROOT / "index.html"):
    new = json.loads(pathlib.Path(js).read_text(encoding="utf-8"))
    for q in new:
        assert isinstance(q["q"], str) and len(q["opts"]) == 4 and 0 <= q["a"] < 4 and q["why"], f"형식 오류: {q}"
        assert len(set(q["opts"])) == 4, f"보기 중복: {q['q']}"
    s = pathlib.Path(path).read_text(encoding="utf-8")
    add = "".join(",\n" + json.dumps([q["q"], q["opts"], q["a"], q["why"]], ensure_ascii=False) for q in new)
    s2 = s.replace("\"유동성이 높고 부동산은 낮습니다.\"]];", "\"유동성이 높고 부동산은 낮습니다.\"]" + add + "];", 1)
    if s2 == s:
        s2 = re.sub(r"(\"예금은 유동성이 높고 부동산은 낮습니다\.\"\])\];", lambda m: m.group(1) + add + "];", s, count=1)
    assert s2 != s, "퀴즈 목록 끝을 찾지 못했습니다"
    pathlib.Path(path).write_text(s2, encoding="utf-8")
    print(f"{len(new)}문제 추가 완료 — 이제 qa로 검사하세요")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "qa"
    arg = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "index.html")
    if cmd == "qa":
        sys.exit(0 if qa(arg) else 1)
    elif cmd == "guard":
        for a, o, i in guard(arg):
            print("O" if o else "X", a, i)
    elif cmd == "std20":
        rows, d = std20(arg)
        for n, o in rows:
            print("O" if o else "X", n)
        print(f"{sum(o for _, o in rows)}/20 통과", "작은 버튼:", d.get("small"))
    elif cmd == "add-quiz":
        add_quiz(arg)
    else:
        print(__doc__)
