/* GIP 미끼 상품 리드 블록 — 결과 공유 · 다음 단계 · 새 소식 받기
   쓰는 법: <script>window.GIP_LEAD={after:'#diag',site:'bojo24',title:'…',share:'…',next:{label:'…',href:'#…'},more:{label:'…',href:'…'}}</script>
            <script src="/gip-lead.js" defer></script>
   개인정보를 받지 않고(입력칸 없음), 결과 내용도 공유 문구에 넣지 않습니다. */
(function () {
  var C = window.GIP_LEAD;
  if (!C || document.getElementById('gip-lead')) return;
  var anchor = document.querySelector(C.after || C.before);
  if (!anchor) return;

  function utm(href, medium) {
    if (!/^https?:/.test(href)) return href;
    try {
      var u = new URL(href, location.href);
      if (u.hostname === location.hostname) return u.href;
      u.searchParams.set('utm_source', C.site || location.hostname);
      u.searchParams.set('utm_medium', medium || 'lead');
      u.searchParams.set('utm_campaign', 'free-tool');
      return u.href;
    } catch (e) { return href; }
  }
  function shareUrl() {
    var u = new URL(location.href);
    u.hash = (C.after || C.before || '').charAt(0) === '#' ? (C.after || C.before) : '';
    u.searchParams.set('utm_source', 'share');
    u.searchParams.set('utm_medium', 'lead');
    u.searchParams.set('utm_campaign', C.site || 'gip');
    return u.href;
  }
  function esc(t) { return String(t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  var css = '#gip-lead{box-sizing:border-box;max-width:960px;margin:24px auto;padding:20px 20px 18px;border:1px solid rgba(30,63,44,.25);border-radius:14px;background:#F8F5EE;color:#1E3F2C;font:inherit;line-height:1.55}' +
    '#gip-lead *{box-sizing:border-box}#gip-lead .gl-k{margin:0 0 4px;font-size:13px;font-weight:700;color:#C2553A;letter-spacing:.02em}' +
    '#gip-lead h3{margin:0 0 6px;font-size:20px;line-height:1.35;color:#1E3F2C}#gip-lead p{margin:0 0 12px;font-size:15px;color:#3d4a42}' +
    '#gip-lead .gl-row{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}' +
    '#gip-lead button,#gip-lead a.gl-b{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 16px;border-radius:10px;border:1px solid #1E3F2C;background:#fff;color:#1E3F2C;font:inherit;font-size:15px;font-weight:700;text-decoration:none;cursor:pointer;max-width:100%;white-space:normal;text-align:center}' +
    '#gip-lead button.p,#gip-lead a.gl-b.p{background:#1E3F2C;color:#fff}#gip-lead a.gl-b.n{background:#DFA43A;border-color:#DFA43A;color:#1E1A10}' +
    '#gip-lead .gl-f{font-size:13px;color:#4A5A50;margin:0}#gip-lead .gl-f a{color:#1E3F2C;font-weight:700}' +
    '#gip-lead .gl-t{min-height:20px;font-size:13px;color:#C2553A;margin:0 0 6px}' +
    '@media(max-width:520px){#gip-lead{margin:16px 12px;padding:16px}#gip-lead .gl-row>*{flex:1 1 100%}}';
  var st = document.createElement('style');
  st.id = 'gip-lead-css';
  st.textContent = css;
  document.head.appendChild(st);

  var box = document.createElement('aside');
  box.id = 'gip-lead';
  box.setAttribute('aria-label', '결과 공유와 다음 단계');
  var next = C.next ? '<a class="gl-b n" href="' + esc(utm(C.next.href, 'lead-next')) + '">' + esc(C.next.label) + ' →</a>' : '';
  var more = C.more ? '<a class="gl-b" href="' + esc(utm(C.more.href, 'lead-more')) + '">' + esc(C.more.label) + '</a>' : '';
  box.innerHTML =
    '<p class="gl-k">무료로 써 보셨나요?</p>' +
    '<h3>' + esc(C.title || '이 무료 도구를 가족·지인에게 보내 주세요') + '</h3>' +
    '<p>' + esc(C.lead || '결과 내용은 보내지 않고, 이 도구 주소만 보냅니다.') + '</p>' +
    '<div class="gl-row"><button type="button" class="p" id="gip-lead-share">카톡·문자로 보내기</button><button type="button" id="gip-lead-copy">링크 복사</button></div>' +
    '<p class="gl-t" id="gip-lead-t" role="status" aria-live="polite"></p>' +
    ((next || more) ? '<div class="gl-row">' + next + more + '</div>' : '') +
    '<p class="gl-f">새 소식 받기: <a href="https://t.me/chochanwoo_jikseol" target="_blank" rel="noopener">텔레그램 「조찬우의 직설」</a> · <a href="https://www.threads.com/@chanwoo.c" target="_blank" rel="noopener">스레드 @chanwoo.c</a> — 가입·결제 없이 무료</p>';

  if (C.after) anchor.parentNode.insertBefore(box, anchor.nextSibling);
  else anchor.parentNode.insertBefore(box, anchor);

  var tip = document.getElementById('gip-lead-t');
  var text = (C.share || document.title) + '\n';
  function say(t) { tip.textContent = t; setTimeout(function () { if (tip.textContent === t) tip.textContent = ''; }, 4000); }
  function copy() {
    var t = text + shareUrl();
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(t).then(function () { say('링크를 복사했습니다. 카톡 대화창에 붙여 넣으세요.'); }, fallback);
    }
    fallback();
    function fallback() {
      var a = document.createElement('textarea');
      a.value = t; a.setAttribute('readonly', ''); a.style.position = 'fixed'; a.style.opacity = '0';
      document.body.appendChild(a); a.select();
      try { document.execCommand('copy'); say('링크를 복사했습니다. 카톡 대화창에 붙여 넣으세요.'); } catch (e) { say('복사가 안 되면 주소창의 주소를 보내 주세요.'); }
      document.body.removeChild(a);
    }
  }
  document.getElementById('gip-lead-share').addEventListener('click', function () {
    if (navigator.share) {
      navigator.share({ title: document.title, text: C.share || '', url: shareUrl() }).catch(function () {});
    } else { copy(); }
  });
  document.getElementById('gip-lead-copy').addEventListener('click', copy);
})();

/* 대표 무료 도구 한 줄 (홈 맨 위) — window.GIP_HERO={label:'…',promise:'…',href:'#…'} */
(function () {
  var H = window.GIP_HERO;
  if (!H || document.getElementById('gip-hero')) return;
  var host = document.querySelector('main') || document.body;
  var a = document.createElement('a');
  a.id = 'gip-hero';
  a.href = H.href;
  a.setAttribute('aria-label', H.label + ' — ' + H.promise);
  a.innerHTML = '<b></b><span></span><i>→</i>';
  a.querySelector('b').textContent = '무료 · ' + H.label;
  a.querySelector('span').textContent = H.promise;
  var st = document.createElement('style');
  st.textContent = '#gip-hero{box-sizing:border-box;display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;max-width:960px;margin:10px auto;padding:10px 14px;border-radius:12px;background:#1E3F2C;color:#fff;text-decoration:none;font:inherit;line-height:1.45}#gip-hero b{color:#DFA43A;font-size:14px}#gip-hero span{flex:1 1 220px;font-size:14px}#gip-hero i{font-style:normal;font-weight:700;color:#DFA43A}@media(max-width:520px){#gip-hero{margin:8px 12px}}';
  document.head.appendChild(st);
  host.insertBefore(a, host.firstChild);
})();
