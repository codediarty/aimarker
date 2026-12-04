/* AIMarker 9.0 공통 동작: 제품 펼침 메뉴 · 아래 탭 메뉴 · 첫 화면 작업창 · 형광펜 표시 (2026.10.18) */
(function () {
  'use strict';
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var ROOT = document.body.getAttribute('data-root') || '';
  var RM = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  /* 제품 펼침 메뉴: 누르면 열고, 밖을 누르거나 Esc 면 닫기 */
  $$('.k-dd').forEach(function (dd) {
    var b = dd.querySelector('button');
    function set(on) { dd.classList.toggle('open', on); b.setAttribute('aria-expanded', on ? 'true' : 'false'); }
    b.addEventListener('click', function (e) { e.stopPropagation(); set(!dd.classList.contains('open')); });
    document.addEventListener('click', function (e) { if (!dd.contains(e.target)) set(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && dd.classList.contains('open')) { set(false); b.focus(); } });
    dd.addEventListener('focusout', function (e) { if (!e.relatedTarget || !dd.contains(e.relatedTarget)) set(false); });
  });

  /* 아래 탭의 '메뉴' → 머리글 메뉴 단추 */
  $$('[data-open-menu]').forEach(function (b) {
    b.addEventListener('click', function () { var m = document.getElementById('menuBtn'); if (m) { window.scrollTo({ top: Math.min(window.scrollY, window.scrollY), behavior: 'auto' }); m.click(); } });
  });

  /* 형광펜이 차례로 칠해지는 예시(화면에 들어오면 한 번) */
  var draws = $$('.k-draw');
  if (draws.length) {
    if (RM || !('IntersectionObserver' in window)) draws.forEach(function (d) { d.classList.add('on'); });
    else {
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { setTimeout(function () { e.target.classList.add('on'); }, 250); io.unobserve(e.target); } }); }, { threshold: 0.35 });
      draws.forEach(function (d) { io.observe(d); });
    }
  }

  /* 페이지 안 차례: 지금 읽는 곳 */
  var toc = $('.k-toc');
  if (toc && 'IntersectionObserver' in window) {
    var links = $$('a[href^="#"]', toc), map = {};
    links.forEach(function (a) { var el = document.getElementById(a.getAttribute('href').slice(1)); if (el) map[el.id] = a; });
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!(e.isIntersecting && map[e.target.id])) return;
        var a = map[e.target.id];
        links.forEach(function (x) { x.classList.remove('on'); x.removeAttribute('aria-current'); });
        a.classList.add('on'); a.setAttribute('aria-current', 'location');
        /* 휴대폰처럼 차례가 옆으로 넘칠 때: 지금 읽는 칸이 보이도록 가운데로 */
        var sc = a.parentNode;
        if (sc && sc.scrollWidth > sc.clientWidth + 2) {
          var r = a.getBoundingClientRect(), R = sc.getBoundingClientRect();
          sc.scrollLeft += (r.left - R.left) - (R.width - r.width) / 2;
        }
      });
    }, { rootMargin: '-30% 0px -60% 0px' });
    Object.keys(map).forEach(function (id) { io2.observe(document.getElementById(id)); });
  }

  /* 문서(가이드 · 약관 · 개인정보): 목차를 장 제목으로 만들고, 넓은 화면에서는 오른쪽에 고정 */
  $$('article.prose').forEach(function (art) {
    var hs = $$(':scope > h2', art);
    if (hs.length >= 4) {
      art.classList.add('ds-doc');
      var nav = $(':scope > nav.toc', art);
      if (!nav) {
        nav = document.createElement('nav'); nav.className = 'toc'; nav.setAttribute('aria-label', '목차');
        var ol = document.createElement('ol');
        hs.forEach(function (h, i) {
          if (!h.id) h.id = 's' + (i + 1);
          var li = document.createElement('li'), a = document.createElement('a');
          a.href = '#' + h.id; a.textContent = h.textContent; li.appendChild(a); ol.appendChild(li);
        });
        var b = document.createElement('b'); b.textContent = '목차';
        nav.appendChild(b); nav.appendChild(ol);
        art.insertBefore(nav, art.firstChild);
      }
      nav.classList.add('ds-doc-toc');
      /* 지금 읽는 장: 화면 위쪽(120px)을 지난 마지막 장 제목. 위로 올려도, 빨리 넘겨도 맞게 */
      var la = $$('a[href^="#"]', nav), lm = {}, cur = null, tick = false;
      la.forEach(function (a) { lm[a.getAttribute('href').slice(1)] = a; });
      function spy() {
        tick = false;
        var on = null;
        for (var i = 0; i < hs.length; i++) { if (hs[i].getBoundingClientRect().top <= 120) on = hs[i]; else break; }
        if (!on && hs.length && (window.innerHeight + window.scrollY) >= document.documentElement.scrollHeight - 2) on = hs[hs.length - 1];
        var a = on && lm[on.id];
        if (a === cur) return;
        if (cur) { cur.classList.remove('on'); cur.removeAttribute('aria-current'); }
        cur = a || null;
        if (cur) { cur.classList.add('on'); cur.setAttribute('aria-current', 'location'); }
      }
      window.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(spy); } }, { passive: true });
      window.addEventListener('resize', spy);
      spy();
    }
    /* 표: 휴대폰에서 칸마다 머리 이름을 붙여 카드처럼 읽게 */
    $$('table', art).forEach(function (t) {
      var head = t.tHead ? t.tHead.rows[0] : null;
      if (!head) { var fr = t.rows[0]; if (fr && fr.cells.length && $$('th', fr).length === fr.cells.length) { head = fr; fr.classList.add('ds-head'); } }
      if (!head || head.cells.length < 3) return;
      var names = [].map.call(head.cells, function (c) { return c.textContent.trim(); });
      t.classList.add('ds-stack');
      [].forEach.call(t.rows, function (r) { if (r === head) return; [].forEach.call(r.cells, function (c, i) { if (names[i] && !c.hasAttribute('data-l')) c.setAttribute('data-l', names[i]); }); });
    });
  });

  /* 옆으로 넘치는 코드 상자는 키보드로도 넘겨 볼 수 있게(포커스 받기) */
  $$('pre, .k-code, .code-b, .h5-code').forEach(function (el) { if (!el.hasAttribute('tabindex') && !el.closest('[aria-hidden="true"]') && el.scrollWidth > el.clientWidth + 1) { el.setAttribute('tabindex', '0'); if (!el.getAttribute('aria-label')) el.setAttribute('aria-label', '코드'); } });

  /* 주소의 #칸이 접힌 상자(details) 안에 있으면 펼쳐서 보여 줌 */
  function openHash() {
    var id = decodeURIComponent((location.hash || '').slice(1)); if (!id) return;
    var el = document.getElementById(id); if (!el) return;
    var d = el.closest ? el.closest('details') : null, opened = false;
    while (d) { if (!d.open) { d.open = true; opened = true; } d = d.parentElement && d.parentElement.closest ? d.parentElement.closest('details') : null; }
    if (opened) el.scrollIntoView();
  }
  window.addEventListener('hashchange', openHash); openHash();

  /* ---------- 12.0 첫 화면: 기업용 제품 탭 ---------- */
  (function () {
    var box = $('.bz');
    if (!box) return;
    var tabs = $$('[role="tab"]', box);
    function show(id, focus) {
      tabs.forEach(function (t) {
        var on = t.getAttribute('aria-controls') === id;
        t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1;
        if (on && focus) t.focus();
        var p = document.getElementById(t.getAttribute('aria-controls')); if (p) p.hidden = !on;
      });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { show(t.getAttribute('aria-controls')); });
      t.addEventListener('keydown', function (e) {
        var k = e.key, j = (k === 'ArrowRight' || k === 'ArrowDown') ? i + 1 : (k === 'ArrowLeft' || k === 'ArrowUp') ? i - 1 : k === 'Home' ? 0 : k === 'End' ? tabs.length - 1 : -2;
        if (j === -2) return; e.preventDefault(); j = (j + tabs.length) % tabs.length; show(tabs[j].getAttribute('aria-controls'), true);
      });
    });
    function fromHash() {
      // 13.0: AI 마킹(사이트 · 파일)은 위 'AI 마킹' 구획으로
      if (/^#(file|label|mark)$/.test(location.hash)) { var mk = document.getElementById('marking'); if (mk) mk.scrollIntoView(); return; }
      var id = { '#site': 'bp-geo', '#geo': 'bp-geo', '#commerce': 'bp-commerce', '#compliance': 'bp-compliance' }[location.hash];
      if (id) { show(id); var bz = document.getElementById('biz'); if (bz) bz.scrollIntoView(); }
    }
    fromHash(); window.addEventListener('hashchange', fromHash);
  })();

  /* 12.1 [data-focus="칸 id"]: 그 칸으로 내려가 바로 입력(첫 화면 끝 권유 등) */
  $$('[data-focus]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var t = document.getElementById(a.getAttribute('data-focus')); if (!t) return;
      e.preventDefault(); if (t.offsetParent === null) { var ed = document.querySelector('#hzSum [data-act="edit"]'); if (ed) ed.click(); }
      t.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' });
      setTimeout(function () { try { t.focus({ preventScroll: true }); } catch (x) { t.focus(); } }, RM ? 0 : 450);
    });
  });

  /* ---------- 13.4 첫 화면 예시 창(AI 초안 → 검사 → 필터링 대상 → 의미는 그대로 다듬기 → 전 · 뒤) ----------
     입력과 검사는 humanize.js(첫 화면과 /humanize/ 가 같은 도구). 여기서는 오른쪽 예시 창(#huStage)만 돌림.
     값은 huDemo JSON(예시 문단을 라이브 서버 판정 기준 · 인간화 엔진으로 잰 실제 값, 13.4: 64% → 12%). 움직임 줄이기면 끝 모양만.
     검사 결과가 나오면(am:hz-out) 예시는 멈추고 첫 화면은 한 단으로(#hzHero.has-out) */
  (function () {
    var stage = $('#huStage');
    if (!stage) return;
    var st = $('#huSt'), paper = $('#huPaper'), meter = $('#huMeter'), why = $('#huWhy'), foot = $('#huFoot'), live = $('#huLive'), replay = $('#huReplay'), badge = $('#huStamp'), hero = $('#hzHero');
    var plays = 0, LOOPS = 3;   // 끝나면 잠시 뒤 다시(세 번까지), 그다음은 '다시 보기'
    function badgeShow(kind, a, b) { if (!badge) return; badge.className = 'hz15-badge ' + kind; badge.querySelector('b').textContent = a; badge.querySelector('span').textContent = b; badge.hidden = false; void badge.offsetWidth; badge.classList.add('on'); }
    function badgeHide(soft) {   // soft: 살짝 흐려지며 사라진 뒤 숨김(장면이 바뀔 때)
      if (!badge) return; badge.classList.remove('on');
      if (soft && !RM) later(function () { if (!badge.classList.contains('on')) badge.hidden = true; }, 260); else badge.hidden = true;
    }
    function scene(k) { stage.setAttribute('data-scene', k); }
    var MF = $('.hu-m.from', meter), MT = $('.hu-m.to', meter), FOOT0 = foot ? foot.innerHTML : '', TOP = st.parentNode;
    var played = false, T = [];
    function stop() {   // 멈출 때 흐려져 있던 문장 · 결과는 다시 보이게
      T.forEach(clearTimeout); T = []; stage.classList.remove('exit');
      $$('.hu-s.out', paper).forEach(function (x) { x.classList.remove('out'); });
    }
    function stHtml(k, t) { return (k === 'spin' ? '<span class="ds-spin" aria-hidden="true"></span>' : '<span class="dot' + (k ? ' ' + k : '') + '"></span>') + '<span>' + esc(t) + '</span>'; }
    function say(k, t) {   // 13.13 단계가 바뀔 때만 새 문구가 살짝 떠오름(v13.css). '문장 3/10'처럼 끝 숫자만 바뀌면 글자만 바꿈
      var cur = st.lastElementChild, stem = function (s) { return String(s || '').replace(/[\d\s\/]+$/, ''); };
      if (cur && st.getAttribute('data-k') === (k || '') && stem(cur.textContent) === stem(t)) { cur.textContent = t; return; }
      st.setAttribute('data-k', k || ''); st.innerHTML = stHtml(k, t);
    }
    function later(fn, ms) { var id = setTimeout(function () { T = T.filter(function (x) { return x !== id; }); fn(); }, ms); T.push(id); }
    function focusTool() {   // 13.24 'AI 패턴 줄이기': 'AI 작성률 무료 검사' 단추를 누른 것과 같음(넣은 글이 없으면 같은 안내가 뜸). 안내 · 진행 표시가 보이는 곳으로 옮김
      var t = document.getElementById('hzText'), go = document.getElementById('hzCheck'), o = document.getElementById('hzOut');
      if (!t || !go) { location.href = ROOT + 'humanize/'; return; }
      var inp = document.getElementById('hzIn'), ed = document.querySelector('#hzSum [data-act="edit"]');
      if (inp && inp.hidden && ed) ed.click();
      go.click();
      var tgt = (o && o.firstElementChild) || go, r = tgt.getBoundingClientRect(), vh = window.innerHeight || document.documentElement.clientHeight;
      if (r.top < 84 || r.bottom > vh - 84) tgt.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' });
    }
    /* 낱말 단위로 바뀐 곳(뺀 말 · 넣은 말) */
    function diffOps(a, b) {
      var tk = function (x) { return x.match(/\s+|[^\s]+/g) || []; }, A = tk(a), B = tk(b), n = A.length, m = B.length, ops = [], i, j;
      if (n * m > 4000000) return [['-', a], ['+', b]];
      var W = m + 1, dp = new Uint16Array((n + 1) * W);
      for (i = n - 1; i >= 0; i--) for (j = m - 1; j >= 0; j--) dp[i * W + j] = A[i] === B[j] ? dp[(i + 1) * W + j + 1] + 1 : Math.max(dp[(i + 1) * W + j], dp[i * W + j + 1]);
      var push = function (k, t) { var l = ops[ops.length - 1]; if (l && l[0] === k) l[1] += t; else ops.push([k, t]); };
      i = 0; j = 0;
      while (i < n && j < m) { if (A[i] === B[j]) { push('=', A[i]); i++; j++; } else if (dp[(i + 1) * W + j] >= dp[i * W + j + 1]) { push('-', A[i]); i++; } else { push('+', B[j]); j++; } }
      while (i < n) push('-', A[i++]); while (j < m) push('+', B[j++]);
      var R = [], del = '', ins = '', open = false, flush = function () { if (del) R.push(['-', del]); if (ins) R.push(['+', ins]); del = ins = ''; open = false; };
      ops.forEach(function (o, k) {
        if (o[0] === '=') { var nx = ops[k + 1]; if (open && !o[1].trim() && nx && nx[0] !== '=') { del += o[1]; ins += o[1]; return; } flush(); R.push(o); return; }
        open = true; if (o[0] === '-') del += o[1]; else ins += o[1];
      });
      flush(); return R;
    }
    /* 문장 단위로 다시 써지는 모습만 보여 줌. 어느 말을 왜 바꿨는지(규칙과 이유)는 토큰으로 여는 결과 화면에서만
       (사용자 2026.10.21 · 10.24: 바꾼 말을 보여 주면 팁으로 여기고 직접 고쳐서 결제를 안 함) */
    var ICO_LOCK = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>';
    function sentHtml(a, b) {   // 바뀐 문장: 새로 들어간 말에만 밑줄(지운 말은 보여 주지 않음). 쉼표만 빠진 말은 밑줄 없이, 끝 문장 부호는 밑줄 밖으로
      if (a === b) return esc(b);
      var ops = diffOps(a, b), bare = function (x) { return String(x || '').replace(/[\s,.!?·]+/g, ''); };
      return ops.map(function (o, i) {
        if (o[0] === '=') return esc(o[1]);
        if (o[0] === '-') return '';
        var pv = ops[i - 1];
        if (pv && pv[0] === '-' && bare(pv[1]) === bare(o[1])) return esc(o[1]);
        var m = /^(\s*)([\s\S]*?)([\s.,!?]*)$/.exec(o[1]);
        return m[2] ? esc(m[1]) + '<mark class="hu-c">' + esc(m[2]) + '</mark>' + esc(m[3]) : esc(o[1]);
      }).join('');
    }
    function sbuild(list) {   // 종이에 원문 문장을 그림
      paper.innerHTML = '';
      var p = document.createElement('p'); p.className = 'hu-doc'; paper.appendChild(p);
      var S = list.map(function (pr, i) {
        if (i) p.appendChild(document.createTextNode(' '));
        var el = document.createElement('span'); el.className = 'hu-s'; el.textContent = pr[0]; p.appendChild(el);
        return { el: el, a: pr[0], b: pr[1] };
      });
      return { p: p, S: S };
    }
    function sshow(x) { x.el.className = 'hu-s ok' + (x.a === x.b ? ' same' : ''); x.el.innerHTML = sentHtml(x.a, x.b); }
    function sfinish(P) { P.S.forEach(sshow); }
    function shold(P, pre) {   // 원문 · 검출 표시(칩) · 끝 모양 가운데 가장 큰 높이를 미리 잡아 둠(도는 동안 창 높이가 변하지 않게). 처음 자리(pre)보다 줄지도 않게
      paper.classList.add('hz-calc');   // 재는 동안에는 칠하기 · 흐림 전환이 일어나지 않게(v13.css)
      paper.style.minHeight = ''; sfinish(P); var h1 = paper.offsetHeight;
      P.S.forEach(function (x) { x.el.className = 'hu-s'; x.el.textContent = x.a; }); var h2 = paper.offsetHeight;
      (DEMO && DEMO.ai || []).forEach(function (i) { if (P.S[i]) P.S[i].el.classList.add('ai'); }); var h3 = paper.offsetHeight;
      P.S.forEach(function (x) { x.el.className = 'hu-s'; });
      paper.style.minHeight = Math.max(h1, h2, h3, pre || 0) + 'px';
      void paper.offsetHeight; paper.classList.remove('hz-calc');
    }
    /* 13.13 움직임은 글자 단위 타자가 아니라 흐림 · 교차 전환으로만(사용자 2026.10.31: 글자가 하나씩 써지는 효과 대신 고급스러운 전환). 모양은 v13.css 8장 */
    var STAG = 80, RISE = 600;   // 원문: 문장마다 0.08초씩 늦게, 0.6초 동안 흐림에서 또렷하게
    function sreveal(P, done) {   // 붙여 넣은 글이 스며들듯: 문단은 살짝 떠오르고 문장은 차례로 또렷해짐(약 1.4초, 예전 타자와 같은 길이). 처음(P.g)은 흐린 원문에서 그대로
      P.S.forEach(function (x, i) { x.el.style.animationDelay = (i * STAG) + 'ms'; });
      P.p.classList.add('rise'); if (P.g) P.p.classList.add('g');
      later(function () {
        P.p.classList.remove('rise', 'g'); P.S.forEach(function (x) { x.el.style.animationDelay = ''; });
        done();
      }, (P.S.length - 1) * STAG + RISE + 60);
    }
    function sflag(P, idx, gap, done) {   // 판정 기준으로 AI 검출 문장 표시(형광펜처럼 왼쪽부터 칠해지고 'AI 패턴' 칩이 뒤따름)
      var i = 0;
      (function next() { if (i >= idx.length) return done(); var x = P.S[idx[i++]]; if (x) x.el.classList.add('ai'); later(next, gap); })();
    }
    function srewrite(P, gap, each, done) {   // 한 문장씩: 파란 표시가 문장에 앉고 → 바뀌거나 검출된 문장은 흐려지며 사라졌다가 다듬은 문장이 또렷하게(교차 전환). 그대로인 문장은 표시만 지나감
      var i = 0;
      (function next() {
        if (i >= P.S.length) return done();
        var x = P.S[i++], n = i, sw = x.a !== x.b || x.el.classList.contains('ai');
        if (each) each(n, P.S.length);
        x.el.classList.add('now');
        later(function () {
          if (sw) x.el.classList.add('out');
          later(function () { sshow(x); if (sw) x.el.classList.add('in'); later(next, Math.round(gap * 0.45)); }, 170);
        }, Math.round(gap * 0.4));
      })();
    }
    function band(r) { return r >= 40 ? 'bad' : r >= 20 ? 'mid' : 'ok'; }
    /* AI 작성률 칸: 숫자가 올라가거나 내려가며 막대가 따라 움직임 */
    function num(el, a, b, ms) {
      if (RM || a === b) { el.textContent = b; return; }
      var t0 = null;
      function f(t) { if (t0 === null) t0 = t; var k = Math.min(1, (t - t0) / ms), e = 1 - Math.pow(1 - k, 3); el.textContent = Math.round(a + (b - a) * e); if (k < 1) requestAnimationFrame(f); }
      requestAnimationFrame(f);
    }
    function setM(box, rate, label, from, cls) {
      var v = $('.v', box), pc = $('b i', box), bn = $('.bn', box), bar = $('.tr i', box), side = box === MF ? 'from' : 'to';
      if (rate == null) { box.className = 'hu-m ' + side; v.textContent = '-'; pc.hidden = true; bn.textContent = ''; bar.style.transition = 'none'; bar.style.width = '0'; return; }
      var a = from == null ? 0 : from, end = cls || band(rate);
      pc.hidden = false; bn.textContent = '';
      box.className = 'hu-m ' + side + ' ' + (RM ? end : band(a));
      bar.style.transition = 'none'; bar.style.width = (RM ? Math.max(2, rate) : Math.max(a ? 2 : 0, a)) + '%'; void bar.offsetWidth; bar.style.transition = '';
      if (RM) { v.textContent = rate; bn.textContent = label || ''; return; }
      bar.style.width = Math.max(2, rate) + '%';
      num(v, a, rate, 700);
      later(function () { box.className = 'hu-m ' + side + ' ' + end; bn.textContent = label || ''; }, 420);
    }
    function catsHtml(n, cats, note) {   // 바꾼 곳 수와 갈래만(무엇을 무엇으로 바꿨는지는 결과 화면에서). 갈래는 셋까지, 나머지는 '그 밖'
      var top = cats.slice(0, 3), more = cats.slice(3).reduce(function (a, c) { return a + (c[1] || 1); }, 0);
      return '<div class="hu-cats"><b>바꾼 곳 ' + n + '곳</b>' + top.map(function (c) { return '<span>' + esc(c[0]) + (c[1] ? ' <em>' + c[1] + '</em>' : '') + '</span>'; }).join('') + (more ? '<span>그 밖 <em>' + more + '</em></span>' : '') + '</div>' +
        '<p class="hu-lockn">' + ICO_LOCK + '<span>' + esc(note || '바꾼 이유와 다른 버전은 글 전체 휴머나이징 결과에서 보여 드려요.') + '</span></p>';
    }

    /* 자동 예시 */
    var DEMO = null;
    try { DEMO = JSON.parse(($('#huDemo') || {}).textContent || 'null'); } catch (e) { DEMO = null; }
    if (DEMO && !DEMO.sents) DEMO = null;   // 예전 모양의 예시 데이터는 쓰지 않음
    function afterCls() { return DEMO.after.rate >= 40 ? 'bad' : DEMO.after.n > 0 || DEMO.after.rate >= 20 ? 'mid' : 'ok'; }   // 남은 AI 문장이 있으면 판정 기준대로 '일부 검출'(호박색)
    function leftNote() { var k = (DEMO.aiAfter || []).length; return k ? '남은 AI 패턴 문장 ' + k + '개는 다른 버전으로 다시 다듬거나 직접 고칩니다. 바꾼 이유는 토큰 결과에서 보여 드려요.' : '바꾼 이유와 다른 버전은 글 전체 휴머나이징 결과에서 보여 드려요.'; }
    /* 상태 줄 · 판정 배지 문구(예시가 돌 때와 높이를 미리 잴 때 같이 씀) */
    function aiIdx() { return DEMO.ai || DEMO.sents.map(function (x, i) { return i; }); }
    function msgType() { return 'AI가 작성한 ' + DEMO.label.replace(/^예시 · /, '') + ' · 붙여 넣는 중'; }
    function msgFlag() { return DEMO.before.band + ' · AI 패턴 문장 ' + aiIdx().length + '/' + DEMO.sents.length; }
    function msgRun(n, all) { return '의미는 그대로, AI 패턴만 다듬는 중 · 문장 ' + n + '/' + all; }
    function msgDone() { return '휴머나이징 완료 · ' + DEMO.after.band + ' · 바꾼 곳 ' + DEMO.n + '곳'; }
    function badBadge() { return 'AI 작성률 ' + DEMO.before.rate + '% · 검사기 필터링 대상'; }
    function okBadge() { return 'AI 작성률 ' + DEMO.before.rate + '% → ' + DEMO.after.rate + '% · 의미와 문맥은 그대로'; }
    function shtop(grow) {   // 13.13 위 칸(상태 줄 + 판정 배지)도 가장 높은 모양만큼 미리 잡아 둠: 휴대폰에서 배지가 나오고 들어가거나 두 줄이 돼도 창 높이가 그대로. grow: 지금보다 줄이지 않음(예시가 시작될 때)
      if (!DEMO || !TOP || !badge || !TOP.offsetParent) return;   // 예시 창이 숨어 있으면(검사 결과가 나와 한 단일 때) 재지 않음
      var keep = st.innerHTML, k0 = st.getAttribute('data-k'), b0 = badge.className, h = grow ? TOP.getBoundingClientRect().height : 0, all = DEMO.sents.length;
      TOP.style.minHeight = '';
      [['', msgType()], ['run', 'AI 패턴 검사 중'], ['warn', msgFlag(), 'bad', DEMO.before.band, badBadge()], ['run', msgRun(all, all)], ['ok', msgDone(), 'ok', DEMO.after.band, okBadge()]].forEach(function (c) {
        st.innerHTML = stHtml(c[0], c[1]);
        if (c[2]) { badge.className = 'hz15-badge ' + c[2]; badge.querySelector('b').textContent = c[3]; badge.querySelector('span').textContent = c[4]; badge.hidden = false; } else badge.hidden = true;
        h = Math.max(h, TOP.getBoundingClientRect().height);
      });
      st.innerHTML = keep; if (k0 == null) st.removeAttribute('data-k'); else st.setAttribute('data-k', k0);
      badge.className = b0; badge.hidden = !badge.classList.contains('on');
      TOP.style.minHeight = Math.ceil(h) + 'px';
      [[MF, DEMO.before.band], [MT, DEMO.after.band]].forEach(function (c) {   // AI 작성률 칸: 아주 좁은 화면에서 판정 이름이 두 줄로 접혀도 칸 높이가 그대로
        var bn = c[0] && $('.bn', c[0]); if (!bn) return;
        var t0 = bn.textContent, hb = grow ? bn.getBoundingClientRect().height : 0;
        bn.style.minHeight = ''; bn.textContent = c[1]; hb = Math.max(hb, bn.getBoundingClientRect().height); bn.textContent = t0;
        bn.style.minHeight = hb + 'px';
      });
    }
    function demoEnd(P) {
      var left = DEMO.aiAfter || [];
      say('ok', msgDone());
      setM(MT, DEMO.after.rate, DEMO.after.band, DEMO.before.rate, afterCls());
      why.innerHTML = '';   // 13.4b 갈래 칩 · 잠금 안내는 예시 창에 넣지 않음(사용자 10.24 11:53: 글이 많아 가독성이 떨어짐). 바꾼 곳 · 갈래는 결과 화면에서
      left.forEach(function (i) { if (P.S[i]) P.S[i].el.classList.add('ai2'); });
      badgeShow(left.length ? 'mid' : 'ok', DEMO.after.band, okBadge());
      replay.hidden = false;
      stage.classList.remove('scanning'); stage.classList.add('done'); scene('done');
      if (!RM && plays < LOOPS) {
        later(function () { if (plays < LOOPS) stage.classList.add('exit'); }, 5620);   // 13.13 다시 돌기 직전: 결과가 부드럽게 흐려짐(그사이 들여다보면 다시 또렷하게)
        later(function () { if (plays < LOOPS) demo(); else stage.classList.remove('exit'); }, 6000);
      }
      P.S.forEach(function (x) { x.el.classList.remove('now', 'in'); });
      live.textContent = '예시: ' + DEMO.label.replace(/^예시 · /, '') + '. AI 패턴 문장 ' + (DEMO.ai || []).length + '개 가운데 ' + ((DEMO.ai || []).length - left.length) + '개를 의미는 그대로 두고 다듬어 ' + DEMO.n + '곳을 바꿨습니다. AI 작성률(추정)은 ' + DEMO.before.rate + '%에서 ' + DEMO.after.rate + '%가 되었습니다.';
    }
    function demoBase() {
      stop(); played = true; plays++;
      var pre = paper.offsetHeight, g = !!$('.hu-ghost', paper);   // 지금 종이 높이(처음에는 HTML 의 흐린 원문 자리). 이보다 줄이지 않음
      badgeHide(); stage.classList.remove('done', 'scanning'); scene('type');
      replay.hidden = true; meter.hidden = false; why.innerHTML = ''; if (foot) foot.innerHTML = FOOT0;
      stage.classList.remove('is-user'); stage.classList.add('is-demo');
      setM(MF, null); setM(MT, null);
      var P = sbuild(DEMO.sents); P.g = g;
      shold(P, pre); shtop(true); return P;
    }
    function still() {   // 움직이지 않는 예시(끝 모양)
      if (!DEMO) return;
      var P = demoBase(); sfinish(P);
      st.innerHTML = '';
      var keep = RM; RM = true; setM(MF, DEMO.before.rate, DEMO.before.band); demoEnd(P); RM = keep;
    }
    function demo() {
      if (!DEMO) return;
      if (RM) { still(); return; }
      var P = demoBase(), ai = aiIdx();
      say('', msgType());
      sreveal(P, function () {
        later(function () {
          stage.classList.add('scanning'); scene('scan'); say('run', 'AI 패턴 검사 중');
          later(function () {
            scene('flag');
            setM(MF, DEMO.before.rate, DEMO.before.band, 0);
            say('warn', msgFlag());
            sflag(P, ai, 240, function () {
              stage.classList.remove('scanning');
              badgeShow('bad', DEMO.before.band, badBadge());
              later(function () {
                badgeHide(true); scene('rewrite'); say('run', '의미와 문맥은 그대로, AI 패턴만 다듬는 중');
                srewrite(P, 700, function (n, all) { say('run', msgRun(n, all)); }, function () { later(function () { demoEnd(P); }, 260); });
              }, 1700);
            });
          }, 950);
        }, 380);
      });
    }
    replay.addEventListener('click', function () {   // 끝 모양이 살짝 흐려진 뒤 처음부터
      plays = 0; if (RM) { demo(); return; }
      stop(); stage.classList.add('exit'); later(demo, 300);
    });
    stage.addEventListener('pointerenter', function () { plays = LOOPS; }, { passive: true });   // 들여다보면 되풀이를 멈춤(끝 모양에서)
    var lastW = window.innerWidth;
    window.addEventListener('resize', function () {   // 창 폭이 바뀌면 잡아 둔 높이를 다시: 시작 전이면 새로 재고, 끝나서 쉬는 동안이면 풀어 둠(도는 중에는 그대로). 휴대폰 주소창이 접히며 높이만 바뀔 때는 그대로
      if (window.innerWidth === lastW) return; lastW = window.innerWidth;
      if (!played) { shtop(); return; }
      if (T.length) return; paper.style.minHeight = '';
      if (TOP) TOP.style.minHeight = ''; $$('.bn', meter).forEach(function (x) { x.style.minHeight = ''; });
    });
    if (DEMO) {
      shtop();   // 예시가 시작되기 전에(휴대폰에서는 보통 화면 밖일 때) 위 칸 · AI 작성률 칸 자리를 잡아 둠
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (!played) shtop(); });   // 웹 글꼴이 들어와 줄이 바뀌면 다시
      if (!('IntersectionObserver' in window)) demo();
      else {
        var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.disconnect(); later(function () { if (!played) demo(); }, 400); } }); }, { threshold: 0.35 });
        io.observe(stage);
      }
    }

    if (foot) foot.addEventListener('click', function (e) { if (e.target.closest('[data-hu]')) focusTool(); });
    /* 검사 결과가 나오면 예시는 멈추고, 첫 화면 두 단(도구 | 예시)은 한 단으로(결과 화면이 넓게). '새 글'로 비우면 다시 두 단 */
    var hz = document.getElementById('hz');
    function syncHero() { if (!hero || !hz) return; var on = hz.classList.contains('has-out'); hero.classList.toggle('has-out', on); if (on) stop(); }
    window.addEventListener('am:hz-out', function () { stop(); syncHero(); });
    if (hz && hero && 'MutationObserver' in window) { new MutationObserver(syncHero).observe(hz, { attributes: true, attributeFilter: ['class'] }); syncHero(); }
  })();

  /* 13.0 움직임 멈추기: 방문자가 AI 마크 근거 창 · 안내 창에서 멈추면(m.js, 이 브라우저에 기억) 이 사이트의 떠 있는 그림도 함께 멈춤 */
  (function () {
    function apply(on) { document.documentElement.classList.toggle('am-still', !on); }
    try { apply(localStorage.getItem('aimarker-motion') !== 'off'); } catch (e) { /* 저장소를 못 쓰면 그대로 */ }
    window.addEventListener('aimarker:motion', function (e) { apply(!!(e.detail && e.detail.on)); });
  })();

  /* 13.0 주소의 #위치: 글꼴이 늦게 들어와 줄이 바뀌면 다시 맞춤(그사이 방문자가 움직이지 않았을 때만) */
  (function () {
    var h = location.hash;
    if (!h || h.length < 2 || !document.fonts || !document.fonts.ready) return;
    var el = null;
    try { el = document.getElementById(decodeURIComponent(h.slice(1))); } catch (e) { return; }
    if (!el) return;
    var moved = false;
    ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (ev) { window.addEventListener(ev, function () { moved = true; }, { passive: true, once: true }); });
    document.fonts.ready.then(function () { setTimeout(function () { if (!moved && location.hash === h) el.scrollIntoView(); }, 60); });
  })();
})();
/* 13.10 앱 설치(설치형 웹 앱, PWA): 크롬 · 엣지 · 삼성 인터넷은 설치 창, 아이폰 · 아이패드 사파리와 그 밖의 브라우저는 '홈 화면에 추가' 안내.
   이미 앱으로 열었으면(standalone) 설치 단추를 숨기고 html.is-app. 설치 창은 사용자가 단추를 누를 때만 엽니다. */
(function () {
  var standalone = (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || window.navigator.standalone === true;
  if (standalone) { document.documentElement.classList.add('is-app'); return; }
  var ua = navigator.userAgent || '', ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var inApp = /KAKAOTALK|NAVER\(inapp|Instagram|FBAN|FBAV|Line\//i.test(ua), deferred = null, last = null, dlg = null;
  function btns() { return Array.prototype.slice.call(document.querySelectorAll('[data-install]')); }
  function show(on) { btns().forEach(function (b) { b.hidden = !on; }); }
  function track(ev) { try { if (window.gtag) window.gtag('event', ev); } catch (e) { /* 무시 */ } }
  window.addEventListener('beforeinstallprompt', function (e) { deferred = e; show(true); });
  window.addEventListener('appinstalled', function () { deferred = null; show(false); track('app_installed'); close(); });
  if (ios || inApp) show(true);
  function steps() {
    if (inApp) return ['오른쪽 위(또는 아래) 메뉴에서 <b>다른 브라우저로 열기</b>를 누르세요.', '크롬이나 사파리에서 열린 aimarker.kr 에서 다시 <b>앱 설치</b>를 누르세요.'];
    if (ios) return ['사파리 아래(아이패드는 위)의 <b>공유</b> 단추(네모에 위 화살표)를 누르세요.', '목록을 내려 <b>홈 화면에 추가</b>를 누르세요.', '오른쪽 위 <b>추가</b>를 누르면 홈 화면에 AIMarker 앱이 생깁니다.'];
    return ['브라우저 주소창 오른쪽의 <b>설치</b> 아이콘이나 메뉴(⋮)의 <b>앱 설치</b> · <b>홈 화면에 추가</b>를 누르세요.', '설치하면 홈 화면 · 시작 메뉴에서 AIMarker 를 앱처럼 바로 엽니다.'];
  }
  function close() { if (!dlg) return; dlg.remove(); dlg = null; document.removeEventListener('keydown', onKey, true); if (last && last.focus) last.focus(); }
  function onKey(e) { if (e.key === 'Escape') { e.preventDefault(); close(); } }
  function guide(from) {
    last = from; close(); last = from;
    dlg = document.createElement('div');
    dlg.className = 'k-inst'; dlg.setAttribute('role', 'dialog'); dlg.setAttribute('aria-modal', 'true'); dlg.setAttribute('aria-labelledby', 'kInstT');
    dlg.innerHTML = '<div class="k-inst-in"><button type="button" class="k-inst-x" aria-label="닫기">×</button>' +
      '<img src="' + (document.body.getAttribute('data-root') || '') + 'assets/icon-192.png" width="56" height="56" alt="">' +
      '<h2 id="kInstT">AIMarker 앱 설치</h2><p class="k-inst-l">홈 화면에서 바로 열고, 전체 화면으로 씁니다. 따로 내려받을 파일은 없고 용량도 거의 차지하지 않습니다.</p>' +
      '<ol>' + steps().map(function (t) { return '<li>' + t + '</li>'; }).join('') + '</ol>' +
      '<button type="button" class="k-btn k-btn-p k-inst-ok">알겠어요</button></div>';
    document.body.appendChild(dlg);
    document.addEventListener('keydown', onKey, true);
    dlg.addEventListener('click', function (e) { if (e.target === dlg || e.target.closest('.k-inst-x, .k-inst-ok')) close(); });
    var ok = dlg.querySelector('.k-inst-ok'); if (ok) ok.focus();
    track('app_install_guide');
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-install]');
    if (!b) return;
    e.preventDefault();
    if (deferred) {
      var d = deferred; deferred = null;
      d.prompt();
      if (d.userChoice) d.userChoice.then(function (c) { track(c && c.outcome === 'accepted' ? 'app_install_ok' : 'app_install_no'); if (!c || c.outcome !== 'accepted') show(false); }).catch(function () { /* 무시 */ });
      return;
    }
    guide(b);
  });
})();

/* 13.11 플레이 스토어 앱(TWA) 안: 결제와 토큰 충전을 열지 않음(구글 플레이 결제 정책: 앱 안에서 다른 결제로 이끌지 않기).
   머리 인라인 스크립트가 html.is-twa 를 붙이면 v13.css 14장이 결제 단추 · 결제 페이지 링크 · 충전 주소(#buy · #credits · #charge · #price)를 숨기고,
   여기서는 남은 길(주소 · 단축키 · 스크립트)로 눌러도 열리지 않게 막고 짧게 알림. 토큰 코드 넣기와 무료 기능은 그대로 */
(function () {
  if (!document.documentElement.classList.contains('is-twa')) return;
  var SEL = '[data-buy], a[href*="skkc.co.kr"]:not([href^="mailto:"]), a[href*="#buy"], a[href*="#credits"], a[href*="#charge"], a[href*="#price"]';   // 문의 메일(mailto)은 그대로
  var MSG = '앱에서는 결제와 토큰 충전을 하지 않습니다. 토큰 코드가 있으면 넣어서 이어서 쓰세요.', tm = 0;
  function note() {
    var t = document.getElementById('kTwaToast');
    if (!t) { t = document.createElement('p'); t.id = 'kTwaToast'; t.className = 'k-twa-toast'; t.setAttribute('role', 'status'); document.body.appendChild(t); }
    t.textContent = MSG; t.classList.add('on'); clearTimeout(tm); tm = setTimeout(function () { t.classList.remove('on'); }, 4200);
  }
  window.AMTwaNote = note;
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest(SEL); if (!a) return;
    e.preventDefault(); e.stopImmediatePropagation(); note();
  }, true);
  var wo = window.open;
  window.open = function (u) { if (/^https?:\/\/([a-z0-9-]+\.)?skkc\.co\.kr(\/|$)/i.test(String(u || ''))) { note(); return null; } return wo.apply(window, arguments); };
  var seen = [];
  Array.prototype.forEach.call(document.querySelectorAll('.k-plans, .cr13-packs, .cr13-rates'), function (el) {   // 요금 칸 · 충전 칸 · 가격표가 있는 구획마다 맨 앞에 한 줄(탭으로 나뉜 칸도 한 번만)
    var box = el.closest('section') || el.parentNode;
    if (seen.indexOf(box) >= 0) return; seen.push(box);
    var p = document.createElement('p'); p.className = 'k-twa-note'; p.textContent = MSG; el.parentNode.insertBefore(p, el);
  });
})();

/* 휴대폰 공유하기로 이미지 받기(웹 앱 공유 대상) · 13.10 앱 화면(오프라인 화면 · 자주 쓰는 파일 저장): 서비스 워커 aimarker-sw.js */
(function () {
  if (!('serviceWorker' in navigator)) return;
  if (location.protocol !== 'https:' && !/^(127\.0\.0\.1|localhost)$/.test(location.hostname)) return;
  var root = document.body.getAttribute('data-root') || '';
  window.addEventListener('load', function () { setTimeout(function () { navigator.serviceWorker.register(root + 'aimarker-sw.js', { scope: root || './' }).catch(function () { /* 무시 */ }); }, 1200); });
})();

/* 13.8 검색 수요 안내 칩: 지금 페이지 칩은 어둡게 */
(function () {
  var cur = location.pathname.replace(/index\.html$/, '');
  document.querySelectorAll('.lp-chips a').forEach(function (a) {
    if (a.pathname.replace(/index\.html$/, '') === cur) a.setAttribute('aria-current', 'page');
  });
})();

/* 13.12 프롬프트 예시 복사(/prompt/): 단추를 누르면 바로 위 칸의 글을 클립보드로, 안 되면 글을 골라 둠 */
(function () {
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-copy]'); if (!b) return;
    var box = b.closest('li'), pre = box && box.querySelector('pre'); if (!pre) return;
    var txt = pre.textContent.replace(/\s+$/, '');
    var done = function (ok) {
      b.classList.toggle('ok', ok); b.textContent = ok ? '복사했습니다' : '글을 골라 두었습니다';
      if (window.gtag) try { window.gtag('event', 'prompt_copy', { item: b.getAttribute('data-copy') || '' }); } catch (eG) { /* 무시 */ }
      setTimeout(function () { b.classList.remove('ok'); b.textContent = '복사'; }, 2200);
    };
    var pick = function () { try { var r = document.createRange(); r.selectNodeContents(pre); var s = window.getSelection(); s.removeAllRanges(); s.addRange(r); } catch (eS) { /* 무시 */ } done(false); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(function () { done(true); }, pick); else pick();
  });
})();

/* 13.39(2026.11.24 22:09 대표 '토큰 충전 누르면 위에 쓸데없이 공간이 남는 화면으로 가서 밑에 잘림'): 요금 쪽 #credits(· #credit · #personal)로 오면
   칸 위 여백을 건너뛰어 '토큰 충전' 제목을 머리 · 차례 바로 아래에 두고, 화면이 낮으면 충전 칸 아래 끝까지 보이게 맞춤('개인 · 학생' 탭은 화면 안에).
   방문자가 먼저 움직였으면(굴림 · 터치 · 키) 처음 맞춤은 하지 않음 */
(function () {
  var sec = document.getElementById('credits'); if (!sec) return;
  var IDS = { credits: 1, credit: 1, personal: 1 }, moved = false, t = 0;
  function hid() { try { return decodeURIComponent((location.hash || '').slice(1)); } catch (e) { return ''; } }
  function fit() {
    if (!IDS[hid()]) return;
    var pk = sec.querySelector('.tk17-packs'), eb = sec.querySelector('.k-eyebrow'), seg = sec.querySelector('.tk-seg'), top = 0;
    ['.k-hd', '.k-toc'].forEach(function (s) { var e = document.querySelector(s); if (!e) return; var cs = getComputedStyle(e); if (cs.position !== 'sticky' && cs.position !== 'fixed') return; var r = e.getBoundingClientRect(); if (r.height && r.top < 160) top = Math.max(top, r.bottom); });
    var y = window.pageYOffset, want = (eb || sec).getBoundingClientRect().top + y - top - 16;
    if (pk && pk.offsetParent) {   // 탭부터 충전 칸 끝까지가 한 화면에 들어갈 때만 칸 끝에 맞춤(휴대폰처럼 칸이 세로로 길면 제목부터 보이게)
      var pr = pk.getBoundingClientRect(), sr = (seg || pk).getBoundingClientRect(), need = pr.bottom + y - window.innerHeight + 16;
      if (pr.bottom - sr.top <= window.innerHeight - top - 28 && need > want) want = Math.min(need, sr.top + y - top - 12);
    }
    var de = document.documentElement, sb = de.style.scrollBehavior; de.style.scrollBehavior = 'auto';
    window.scrollTo(0, Math.max(0, Math.round(want)));
    de.style.scrollBehavior = sb;
  }
  function later(ms) { clearTimeout(t); t = setTimeout(fit, ms); }
  ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (ev) { window.addEventListener(ev, function () { moved = true; }, { passive: true, once: true }); });
  if (IDS[hid()]) { later(180); if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (!moved) later(240); }); }
  window.addEventListener('hashchange', function () { later(40); });
  document.addEventListener('click', function (e) {   // 이미 #credits 인 채로 '토큰 충전'을 다시 누르면 hashchange 가 없으므로 여기서 맞춤
    var a = e.target && e.target.closest && e.target.closest('a[href]'); if (!a) return;
    var u; try { u = new URL(a.getAttribute('href'), location.href); } catch (x) { return; }
    if (u.pathname !== location.pathname || !IDS[decodeURIComponent(u.hash.slice(1))]) return;
    if (u.hash === location.hash) { e.preventDefault(); fit(); }
  });
})();

/* 13.41(2026.11.25 대표 '충전하기 단추를 누르지 않아도 큰 칸 안 아무 데나 눌러도 들어가지게'): 요금 칸(개인 넷 · 기업 묶음)은
   칸 안 어디를 눌러도 그 칸의 충전 단추를 누른 것과 같게. 충전 창 안의 고르기 칸은 지금처럼 고르기만(그 칸들은 label 이라 여기 걸리지 않음) */
(function () {
  var CARD = '.tk17-pack, .cr13-pack';
  document.addEventListener('click', function (e) {
    var t = e.target; if (!t || !t.closest) return;
    var card = t.closest(CARD); if (!card) return;
    if (t.closest('a[href], button, input, label, select, textarea, summary, [role=button], [data-buy]')) return;   // 단추 · 링크는 원래대로
    if (card.closest('dialog, [role=dialog], form')) return;   // 창 안은 건드리지 않음
    try { if (String(window.getSelection ? window.getSelection() : '').length) return; } catch (x) {}   // 글자를 끌어 고르는 중이면 그대로
    var go = card.querySelector('a.k-btn[href], button.k-btn, [data-buy]'); if (!go) return;
    e.preventDefault(); go.click();
  });
})();

/* 2026.12.04 앱 안 브라우저 안내 1.1(R4)
   네이버 · 카카오톡 같은 앱 안 브라우저에서 열면 파일 올리기 · 받기가 막힐 수 있어서:
   1) 파일 칸이 있는 쪽 맨 위에 한 줄 안내와 '크롬으로 열기'(아이폰은 'Safari로 열기') 단추. 닫으면 이 창에서는 다시 안 보임
      머리글이 화면 위에 고정된 쪽(카피클린 아임웹)은 머리글을 가리지 않게 머리글 바로 아래에 둠(1.1)
   2) 파일을 받을 때 짧은 알림(받기는 막지 않고, 잠시 뒤 저절로 사라짐)
   대표(19:49) '좀 번거롭게 하는건 싫은데': 손님 흐름을 막는 창은 두지 않음. 단추를 누른 사람에게만 열리지 않을 때의 방법을 보여 줌.
   저절로 옮기지 않음(결제 뒤 돌아오는 주소를 건드리지 않게). 휴대폰의 앱 안 브라우저에서만 움직임.
   확인용: 주소 끝에 #iabtest=naver · #iabtest=kakao · #iabtest=ios 를 붙이면 컴퓨터에서도 같은 화면이 나옴(실제로 옮기지는 않음) */
(function () {
  'use strict';
  if (window.__iabOn) return;
  window.__iabOn = 1;
  var d = document, ua = navigator.userAgent || '';
  var T = /iabtest=(naver|kakao|ios)/.exec(location.hash || '');
  var test = T ? T[1] : '';
  var android = test ? test !== 'ios' : /Android/i.test(ua);
  var ios = test ? test === 'ios' : (/iPhone|iPad|iPod/i.test(ua));
  if (!android && !ios) return;
  try { if (window.top !== window.self) return; } catch (e0) { return; }
  try { if (!test && ((window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true)) return; } catch (e1) { /* 그대로 */ }
  if (/^\/(live|admin)(\/|$)/.test(location.pathname)) return;
  var APPS = [
    [/KAKAOTALK/i, '카카오톡', 'kakao'], [/NAVER\(inapp/i, '네이버 앱'], [/DaumApps/i, '다음 앱'], [/everytimeApp/i, '에브리타임'],
    [/BAND\//, '밴드'], [/KAKAOSTORY/i, '카카오스토리'], [/Instagram/i, '인스타그램'], [/FBAN|FBAV|FB_IAB|FBIOS/, '페이스북'],
    [/Barcelona/, '스레드'], [/\bLine\//, '라인', 'line'], [/musical_ly|BytedanceWebview|TikTok/i, '틱톡']
  ];
  var app = '', kind = '', i;
  if (test) { app = test === 'kakao' ? '카카오톡' : '네이버 앱'; kind = test === 'kakao' ? 'kakao' : ''; }
  else {
    for (i = 0; i < APPS.length; i++) { if (APPS[i][0].test(ua)) { app = APPS[i][1]; kind = APPS[i][2] || ''; break; } }
    if (!app) {
      if (android && /; ?wv\)/.test(ua)) app = '이 앱';
      else if (ios && !/Safari\//.test(ua) && !/CriOS|FxiOS|EdgiOS|OPiOS|Whale|DuckDuckGo/.test(ua)) app = '이 앱';
    }
  }
  if (!app) return;
  try { if (d.documentElement.className.indexOf('is-twa') >= 0) return; } catch (e2) { /* 그대로 */ }

  var BR = android ? (kind ? '다른 브라우저' : '크롬') : 'Safari';
  var GO = android && !kind ? '크롬으로 열기' : BR + '로 열기';
  var canOpen = android || !!kind;
  var mem = {}, barEl = null, ov = null, lastFocus = null, dlShown = false, toastEl = null, toastT = 0;

  function seen(k) { try { return window.sessionStorage.getItem(k) === '1'; } catch (e) { return !!mem[k]; } }
  function mark(k) { try { window.sessionStorage.setItem(k, '1'); } catch (e) { mem[k] = 1; } }
  function ev(n) { try { if (typeof window.gtag === 'function') window.gtag('event', n, { iab_app: app }); } catch (e) { /* 무시 */ } }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function here() { return location.href.split('#')[0]; }
  function hasFile() { return !!d.querySelector('input[type=file]'); }

  function css() {
    if (d.getElementById('iab-css')) return;
    var s = d.createElement('style');
    s.id = 'iab-css';
    s.textContent =
      '.iab-bar{display:flex!important;align-items:center!important;gap:8px!important;box-sizing:border-box!important;width:100%!important;margin:0!important;padding:9px 10px 9px 14px!important;' +
      'background:#FFF5E5!important;border:0!important;border-bottom:1px solid #F1D29C!important;color:#5C3B00!important;font-family:inherit!important;font-size:14px!important;font-weight:500!important;line-height:1.45!important;' +
      'text-align:left!important;letter-spacing:0!important;position:relative!important;z-index:2147482000!important;float:none!important}' +
      '.iab-bar.iab-ab{position:absolute!important;left:0!important;right:0!important;box-shadow:0 4px 12px rgba(0,0,0,.08)!important}' +
      '.iab-t{flex:1 1 auto!important;min-width:0!important;margin:0!important;padding:0!important;color:inherit!important;font:inherit!important;word-break:keep-all!important;overflow-wrap:break-word!important}' +
      '.iab-t b,.iab-dlg b,.iab-toast b{font-weight:700!important;color:inherit!important}' +
      '.iab-go,.iab-x,.iab-b,.iab-dx,.iab-tx{-webkit-appearance:none!important;appearance:none!important;box-sizing:border-box!important;margin:0!important;font-family:inherit!important;cursor:pointer!important;text-transform:none!important;letter-spacing:0!important;box-shadow:none!important;text-decoration:none!important;width:auto!important;float:none!important}' +
      '.iab-go{flex:none!important;border:0!important;border-radius:8px!important;background:#1F2937!important;color:#fff!important;font-size:13px!important;font-weight:700!important;line-height:1!important;padding:0 12px!important;height:36px!important;min-height:36px!important;white-space:nowrap!important}' +
      '.iab-x{flex:none!important;border:0!important;background:transparent!important;color:#8A6A2E!important;font-size:22px!important;font-weight:400!important;line-height:1!important;padding:0!important;width:32px!important;height:36px!important;min-width:32px!important}' +
      '.iab-ov{position:fixed!important;top:0!important;right:0!important;bottom:0!important;left:0!important;z-index:2147483000!important;background:rgba(15,23,42,.5)!important;display:flex!important;align-items:flex-end!important;justify-content:center!important;margin:0!important;padding:0!important}' +
      '.iab-dlg{position:relative!important;box-sizing:border-box!important;width:100%!important;max-width:480px!important;margin:0!important;background:#fff!important;color:#1F2937!important;border-radius:16px 16px 0 0!important;' +
      'padding:22px 20px 18px!important;padding-bottom:calc(18px + env(safe-area-inset-bottom))!important;box-shadow:0 -8px 28px rgba(0,0,0,.2)!important;text-align:left!important;font-family:inherit!important;font-size:15px!important;line-height:1.6!important;letter-spacing:0!important}' +
      '.iab-dlg h2{margin:0 36px 10px 0!important;padding:0!important;font-family:inherit!important;font-size:18px!important;font-weight:700!important;line-height:1.4!important;color:#111827!important;letter-spacing:-.01em!important;text-align:left!important}' +
      '.iab-dlg p{margin:0 0 8px!important;padding:0!important;font-family:inherit!important;font-size:14.5px!important;font-weight:400!important;line-height:1.65!important;color:#374151!important;word-break:keep-all!important;text-align:left!important}' +
      '.iab-row{display:flex!important;flex-direction:column!important;gap:8px!important;margin:16px 0 0!important;padding:0!important}' +
      '.iab-b{display:block!important;width:100%!important;height:48px!important;min-height:48px!important;border-radius:10px!important;font-size:15.5px!important;font-weight:700!important;line-height:1!important;padding:0 16px!important;text-align:center!important}' +
      '.iab-p{border:0!important;background:#1F2937!important;color:#fff!important}' +
      '.iab-s{border:1px solid #D1D5DB!important;background:#fff!important;color:#374151!important}' +
      '.iab-dx{position:absolute!important;top:12px!important;right:10px!important;width:40px!important;height:40px!important;border:0!important;background:transparent!important;color:#6B7280!important;font-size:24px!important;line-height:1!important;padding:0!important}' +
      '.iab-toast{position:fixed!important;left:12px!important;right:12px!important;top:12px!important;top:calc(12px + env(safe-area-inset-top))!important;z-index:2147483001!important;box-sizing:border-box!important;max-width:520px!important;margin:0 auto!important;' +
      'background:#111827!important;color:#fff!important;border-radius:12px!important;padding:12px 44px 12px 14px!important;font-family:inherit!important;font-size:14px!important;font-weight:400!important;line-height:1.55!important;text-align:left!important;word-break:keep-all!important;overflow-wrap:anywhere!important;box-shadow:0 8px 24px rgba(0,0,0,.25)!important}' +
      '.iab-tx{position:absolute!important;top:6px!important;right:6px!important;width:34px!important;height:34px!important;border:0!important;background:transparent!important;color:#D1D5DB!important;font-size:20px!important;line-height:1!important;padding:0!important}' +
      '.iab-go:focus-visible,.iab-x:focus-visible,.iab-b:focus-visible,.iab-dx:focus-visible,.iab-tx:focus-visible{outline:3px solid #2563EB!important;outline-offset:2px!important}';
    (d.head || d.documentElement).appendChild(s);
  }

  function toast(html, ms) {
    if (!d.body) return;
    if (toastEl && toastEl.parentNode) toastEl.parentNode.removeChild(toastEl);
    clearTimeout(toastT);
    toastEl = d.createElement('div');
    toastEl.className = 'iab-toast';
    toastEl.setAttribute('role', 'status');
    toastEl.innerHTML = html + '<button type="button" class="iab-tx" aria-label="알림 닫기">×</button>';
    d.body.appendChild(toastEl);
    var el = toastEl;
    el.querySelector('.iab-tx').addEventListener('click', function () { if (el.parentNode) el.parentNode.removeChild(el); });
    toastT = setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, ms || 6000);
  }

  function legacyCopy(u) {
    try {
      var ta = d.createElement('textarea');
      ta.value = u; ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;';
      d.body.appendChild(ta); ta.select(); ta.setSelectionRange(0, u.length);
      var ok = d.execCommand('copy');
      d.body.removeChild(ta);
      return !!ok;
    } catch (e) { return false; }
  }
  function copyUrl() {
    var u = here();
    var done = function (ok) {
      ev('iab_copy');
      toast(ok ? '주소를 복사했어요. ' + BR + ' 주소창에 붙여 넣어 주세요.' : '아래 주소를 길게 눌러 복사해 주세요.<br>' + esc(u), ok ? 5000 : 15000);
    };
    try {
      if (navigator.clipboard && navigator.clipboard.writeText && window.isSecureContext) {
        navigator.clipboard.writeText(u).then(function () { done(true); }, function () { done(legacyCopy(u)); });
        return;
      }
    } catch (e) { /* 아래로 */ }
    done(legacyCopy(u));
  }

  function closeDlg() {
    if (!ov) return;
    if (ov.parentNode) ov.parentNode.removeChild(ov);
    ov = null;
    d.removeEventListener('keydown', onKey, true);
    try { if (lastFocus && lastFocus.focus) lastFocus.focus(); } catch (e) { /* 그대로 */ }
  }
  function onKey(e) { if (e.key === 'Escape' || e.keyCode === 27) { e.preventDefault(); closeDlg(); } }
  function dlg(title, body, btns) {
    closeDlg();
    lastFocus = d.activeElement;
    ov = d.createElement('div');
    ov.className = 'iab-ov';
    var h = '<div class="iab-dlg" role="dialog" aria-modal="true" aria-labelledby="iabT"><button type="button" class="iab-dx" aria-label="닫기">×</button><h2 id="iabT">' + title + '</h2>' + body + '<div class="iab-row">';
    for (var k = 0; k < btns.length; k++) h += '<button type="button" class="iab-b ' + (btns[k].p ? 'iab-p' : 'iab-s') + '" data-iab="' + k + '">' + btns[k].t + '</button>';
    ov.innerHTML = h + '</div></div>';
    d.body.appendChild(ov);
    ov.addEventListener('click', function (e) {
      var t = e.target;
      if (t === ov || (t.closest && t.closest('.iab-dx'))) { closeDlg(); return; }
      var b = t.closest ? t.closest('[data-iab]') : null;
      if (b) btns[+b.getAttribute('data-iab')].f();
    });
    d.addEventListener('keydown', onKey, true);
    var p = ov.querySelector('.iab-p');
    if (p) { try { p.focus(); } catch (e) { /* 그대로 */ } }
  }

  function steps(failed) {
    var how = android ? '화면의 <b>⋮</b> 또는 <b>⋯</b> 메뉴에서 <b>다른 브라우저로 열기</b>를 눌러 주세요.'
      : '화면의 <b>⋯</b> 메뉴나 <b>공유</b> 단추에서 <b>Safari로 열기</b>를 눌러 주세요.';
    dlg(failed ? '바로 열리지 않았나요?' : BR + '에서 열어 주세요',
      (failed ? '' : '<p><b>' + app + '</b> 안에서는 파일을 올리거나 결과 파일을 받을 때 막힐 수 있어요.</p>') +
      '<p>' + how + '</p><p>메뉴가 없으면 주소를 복사해 ' + BR + ' 주소창에 붙여 넣어 주세요.</p>',
      [{ t: '주소 복사', p: 1, f: copyUrl }, { t: '닫기', f: closeDlg }]);
  }
  function openOut() {
    if (test) return true;   // 확인용: 옮기지 않고 '바로 열리지 않았나요?' 쪽을 보여 줌
    var u = here();
    if (kind === 'kakao') location.href = 'kakaotalk://web/openExternal?url=' + encodeURIComponent(u);
    else if (kind === 'line') location.href = u + (u.indexOf('?') < 0 ? '?' : '&') + 'openExternalBrowser=1';
    else if (android) location.href = 'intent://' + u.replace(/^https?:\/\//i, '') + '#Intent;scheme=https;package=com.android.chrome;end';
    else return false;
    return true;
  }
  function go() {
    ev('iab_open');
    closeDlg();
    if (!canOpen || !openOut()) { steps(false); return; }
    var left = false;
    var onVis = function () { if (d.visibilityState === 'hidden') left = true; };
    var onHide = function () { left = true; };
    d.addEventListener('visibilitychange', onVis);
    window.addEventListener('pagehide', onHide);
    setTimeout(function () {
      d.removeEventListener('visibilitychange', onVis);
      window.removeEventListener('pagehide', onHide);
      if (!left && d.visibilityState !== 'hidden') steps(true);
    }, 2200);
  }
  function covering(el) {   // 이 안내 줄을 덮고 있는, 화면 위에 고정된 넓은 머리글(없으면 null)
    var r = el.getBoundingClientRect();
    if (!r.height || !d.elementsFromPoint) return null;
    var xs = [r.left + 12, r.left + r.width / 2, r.right - 12], ys = [r.top + 4, r.bottom - 4], a, b, k, list, e, fr;
    for (a = 0; a < xs.length; a++) {
      for (b = 0; b < ys.length; b++) {
        list = d.elementsFromPoint(xs[a], ys[b]);
        for (k = 0; k < list.length; k++) {
          e = list[k];
          if (e === el || el.contains(e) || e === d.body || e === d.documentElement) continue;
          if (window.getComputedStyle(e).position !== 'fixed') continue;
          fr = e.getBoundingClientRect();
          if (fr.width >= window.innerWidth * 0.5 && fr.top <= r.top + 4 && fr.bottom < window.innerHeight * 0.5) return e;
        }
      }
    }
    return null;
  }
  function place() {   // 1.1: 맨 위에 두되, 고정 머리글에 가려지면 머리글 높이만큼 비워 둔 칸 바로 뒤(없으면 머리글 바로 아래에 겹쳐)
    if (barEl.parentNode) barEl.parentNode.removeChild(barEl);
    barEl.className = 'iab-bar';
    barEl.style.removeProperty('top');
    d.body.insertBefore(barEl, d.body.firstChild);
    var F = covering(barEl);
    if (!F) return;
    var hb = Math.round(F.getBoundingClientRect().bottom), sp = null, e, er, pos, old, oldP;
    d.body.removeChild(barEl);
    if ((window.pageYOffset || 0) < 2) {
      old = F.style.getPropertyValue('visibility'); oldP = F.style.getPropertyPriority('visibility');
      try {
        F.style.setProperty('visibility', 'hidden', 'important');
        e = d.elementFromPoint(window.innerWidth / 2, Math.max(1, hb - 2));
      } catch (x) { e = null; } finally {
        if (old) F.style.setProperty('visibility', old, oldP); else F.style.removeProperty('visibility');
      }
      while (e && e !== d.body && e !== d.documentElement) {
        er = e.getBoundingClientRect(); pos = window.getComputedStyle(e).position;
        if (pos === 'fixed' || pos === 'absolute') break;
        if (er.top <= 1 && Math.abs(er.bottom - hb) <= 3 && er.width >= window.innerWidth * 0.5) { sp = e; break; }
        e = e.parentElement;
      }
    }
    if (sp && sp.parentNode) {
      sp.parentNode.insertBefore(barEl, sp.nextSibling);
      if (!covering(barEl)) return;
      sp.parentNode.removeChild(barEl);
    }
    barEl.className = 'iab-bar iab-ab';
    barEl.style.setProperty('top', hb + 'px', 'important');
    d.body.appendChild(barEl);
  }
  function bar() {
    if (barEl) {   // 나중에 생긴 고정 머리글이 덮으면 다시 자리 잡기(쪽 맨 위에 있을 때만)
      if (barEl.parentNode && (window.pageYOffset || 0) < 2 && covering(barEl)) place();
      return true;
    }
    if (seen('iab_x') || !d.body || !hasFile()) return false;
    barEl = d.createElement('div');
    barEl.setAttribute('role', 'region');
    barEl.setAttribute('aria-label', '앱 안 브라우저 안내');
    barEl.innerHTML = '<p class="iab-t"><b>' + app + '</b> 안에서는 파일 올리기 · 받기가 안 될 수 있어요.</p>' +
      '<button type="button" class="iab-go">' + GO + '</button><button type="button" class="iab-x" aria-label="안내 닫기">×</button>';
    barEl.addEventListener('click', function (e) {
      var t = e.target;
      if (!t.closest) return;
      if (t.closest('.iab-x')) { mark('iab_x'); if (barEl.parentNode) barEl.parentNode.removeChild(barEl); ev('iab_x'); }
      else if (t.closest('.iab-go')) go();
    });
    place();
    ev('iab_show');
    return true;
  }
  function tryBar() { try { bar(); } catch (e) { /* 그대로 */ } }

  css();
  d.addEventListener('click', function (e) {   // 파일을 받을 때(내려받기 링크를 누르거나 스크립트가 누를 때): 받기는 그대로 두고 알림만
    var t = e.target;
    if (dlShown || !t || t.nodeType !== 1 || !t.closest || t.closest('.iab-ov,.iab-bar,.iab-toast')) return;
    if (!t.closest('a[download]')) return;
    dlShown = true;
    ev('iab_dl');
    setTimeout(function () { toast('<b>' + app + '</b> 안에서는 파일이 안 받아질 수 있어요. 안 받아지면 결과를 복사해 두고, 다음부터는 ' + BR + '에서 열어 주세요.', 12000); }, 400);
  }, true);
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', tryBar); else tryBar();
  if (d.readyState === 'complete') setTimeout(tryBar, 1500);
  else window.addEventListener('load', function () { tryBar(); setTimeout(tryBar, 1500); });
})();
