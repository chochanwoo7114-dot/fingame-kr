# FINGAME 아카데미 150판 자동 완주 검사 — 사이트 폴더에서 python3 -m http.server 8765 실행 후 사용
import asyncio,json
from playwright.async_api import async_playwright
AUTO='''async(k)=>{const st=document.getElementById('acStage');for(let n=0;n<120;n++){if(document.querySelector('#acStage .ac-win'))return 'win';
 const ok=document.getElementById('acOk');if(ok&&!ok.disabled){ok.click();await new Promise(r=>setTimeout(r,30));continue}
 const nx=document.getElementById('acNx');if(nx){nx.click();continue}
 const t=[...st.querySelectorAll('[data-t]:not([disabled])')][0];if(t){t.click();const d=st.querySelector(`[data-d="${CSS.escape(t.dataset.t)}"]`);d.click();continue}
 const b=[...st.querySelectorAll('[data-j]:not([disabled]),[data-a]:not([disabled])')];if(b.length){b[Math.floor(Math.random()*b.length)].click();continue}
 const done=document.getElementById('acDone');if(done){done.click();continue}
 await new Promise(r=>setTimeout(r,50))}return 'stuck:'+st.innerText.slice(0,80)}'''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':390,'height':900});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and 'ERR_FAILED' not in m.text and 'news.json' not in m.text and errs.append(m.text))
    await pg.goto('http://localhost:8765/index.html');await pg.wait_for_timeout(1200)
    prods=await pg.evaluate("FG_PRODUCTS.map(p=>p.id)");mechs=await pg.evaluate("FG_MECH.map(m=>m.id)")
    res={};bad=[]
    for pid in prods:
      for mid in mechs:
        await pg.evaluate(f"window.__acad.openPM('{pid}','{mid}')")
        r=await pg.evaluate(AUTO,0)
        if r!='win':bad.append((pid,mid,r))
    for a in ['k5','t10','a20','a30','a40']:
      for i in range(10):
        await pg.evaluate(f"window.__acad.openEp('{a}',{i})");r=await pg.evaluate(AUTO,0)
        if r!='win':bad.append((a,i,r))
    res['bad']=bad;res['count']=await pg.evaluate("document.getElementById('acCount').textContent");res['errs']=errs[:5]
    res['picks']=await pg.evaluate("document.querySelectorAll('.ac-pick').length")
    res['streak']=await pg.evaluate("[document.getElementById('stDays').textContent,document.getElementById('stBadges').innerText.replace(/\\n/g,' ')]")
    res['ovf']=await pg.evaluate("document.documentElement.scrollWidth>innerWidth")
    await pg.evaluate("window.__acad.openPM('stk','mix')");await (await pg.query_selector('#academy')).screenshot(path='./qa_out_ac_390.png')
    pg2=await b.new_page(viewport={'width':1280,'height':900});await pg2.goto('http://localhost:8765/index.html');await pg2.wait_for_timeout(1000)
    await pg2.evaluate("window.__acad.openPM('dep','time')");await (await pg2.query_selector('#academy')).screenshot(path='./qa_out_ac_1280.png')
    await (await pg2.query_selector('#streak')).screenshot(path='./qa_out_st_1280.png')
    res['ovf1280']=await pg2.evaluate("document.documentElement.scrollWidth>innerWidth")
    print(json.dumps(res,ensure_ascii=False,indent=1));await b.close()
asyncio.run(main())
