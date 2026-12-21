/* weibinlawyer.com — V2.0 interaction layer (2026-12-21)
   - homepage intro sequence (digits converge -> outline -> gold wordmark -> fade)
   - mobile menu, scroll reveal, practice tabs, method scenes, copy-to-clipboard */
(function () {
  'use strict';
  var doc = document;
  var root = doc.documentElement;

  /* ---------- helpers ---------- */
  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function reduced() { return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches; }

  /* ---------- mobile menu: close on outside click / Escape / link ---------- */
  $$('.v2-mnav').forEach(function (d) {
    doc.addEventListener('click', function (e) {
      if (d.open && !d.contains(e.target)) d.open = false;
    });
    d.addEventListener('click', function (e) {
      if (e.target.closest && e.target.closest('a')) d.open = false;
    });
    d.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { d.open = false; var s = $('summary', d); if (s) s.focus(); }
    });
  });
  $$('.v2-nav .more-nav').forEach(function (d) {
    doc.addEventListener('click', function (e) { if (d.open && !d.contains(e.target)) d.open = false; });
    d.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { d.open = false; var s = $('summary', d); if (s) s.focus(); }
    });
  });

  /* ---------- scroll reveal ---------- */
  var revealEls = $$('[data-reveal]');
  if (revealEls.length) {
    if (!('IntersectionObserver' in window) || reduced()) {
      revealEls.forEach(function (el) { el.classList.add('is-in'); });
    } else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
        });
      }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
      revealEls.forEach(function (el) { io.observe(el); });
    }
  }

  /* ---------- practice area tabs ---------- */
  $$('.v2-tabs').forEach(function (tabs) {
    var btns = $$('[role="tab"]', tabs);
    var panels = $$('[role="tabpanel"]', tabs);
    if (!btns.length || !panels.length) return;
    tabs.classList.add('is-ready');
    function activate(i, focus) {
      btns.forEach(function (b, k) {
        var on = k === i;
        b.setAttribute('aria-selected', on ? 'true' : 'false');
        b.tabIndex = on ? 0 : -1;
        if (on && focus) b.focus();
      });
      panels.forEach(function (p, k) { p.hidden = k !== i; });
    }
    btns.forEach(function (b, i) {
      b.addEventListener('click', function () { activate(i, false); });
      b.addEventListener('keydown', function (e) {
        var n = null;
        if (e.key === 'ArrowDown' || e.key === 'ArrowRight') n = (i + 1) % btns.length;
        if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') n = (i - 1 + btns.length) % btns.length;
        if (e.key === 'Home') n = 0;
        if (e.key === 'End') n = btns.length - 1;
        if (n !== null) { e.preventDefault(); activate(n, true); }
      });
    });
    activate(0, false);
  });

  /* ---------- method scenes ---------- */
  $$('.v2-method').forEach(function (m) {
    var btns = $$('.v2-step-btn', m);
    var scenes = $$('.v2-scene', m);
    var capTitle = $('.v2-stage-cap h3', m);
    var capText = $('.v2-stage-cap p', m);
    var capTags = $('.v2-stage-cap ul', m);
    var stageNo = $('.v2-stage-top b', m);
    if (!btns.length || !scenes.length) return;
    function activate(i) {
      btns.forEach(function (b, k) {
        b.setAttribute('aria-selected', k === i ? 'true' : 'false');
        b.tabIndex = k === i ? 0 : -1;
      });
      scenes.forEach(function (s, k) { s.classList.toggle('is-on', k === i); });
      var b = btns[i];
      if (capTitle) capTitle.textContent = b.getAttribute('data-title') || '';
      if (capText) capText.textContent = b.getAttribute('data-text') || '';
      if (capTags) {
        capTags.innerHTML = '';
        (b.getAttribute('data-tags') || '').split('|').forEach(function (t) {
          if (!t) return;
          var li = doc.createElement('li'); li.textContent = t; capTags.appendChild(li);
        });
      }
      if (stageNo) stageNo.textContent = 'STEP ' + b.getAttribute('data-no');
    }
    btns.forEach(function (b, i) {
      b.addEventListener('click', function () { activate(i); });
      b.addEventListener('keydown', function (e) {
        var n = null;
        if (e.key === 'ArrowDown' || e.key === 'ArrowRight') n = (i + 1) % btns.length;
        if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') n = (i - 1 + btns.length) % btns.length;
        if (e.key === 'Home') n = 0;
        if (e.key === 'End') n = btns.length - 1;
        if (n !== null) { e.preventDefault(); activate(n); btns[n].focus(); }
      });
    });
    activate(0);
  });

  /* ---------- copy to clipboard ---------- */
  $$('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy');
      var label = btn.getAttribute('data-label') || btn.textContent;
      function done(ok) {
        btn.textContent = ok ? '已复制' : '复制失败';
        btn.classList.toggle('is-done', ok);
        setTimeout(function () { btn.textContent = label; btn.classList.remove('is-done'); }, 1800);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { fallback(); });
      } else { fallback(); }
      function fallback() {
        try {
          var ta = doc.createElement('textarea');
          ta.value = text; ta.setAttribute('readonly', '');
          ta.style.position = 'fixed'; ta.style.opacity = '0';
          doc.body.appendChild(ta); ta.select();
          var ok = doc.execCommand('copy');
          doc.body.removeChild(ta); done(ok);
        } catch (e) { done(false); }
      }
    });
  });

  /* ---------- homepage intro ----------
     2026-12-21: 按卫律师意见，保留「先出字 → 淡出 → 正式网站」的开场流程，
     并换成原站首屏字标的效果：PingFang SC / Microsoft YaHei 800 字重，
     数字矩阵流 + 文字遮罩 + 扫描线揭示 + 播放头/时间码，金色渐变推进。 */
  function runIntro() {
    var KEY = 'v2_intro_seen_v1';
    if (!doc.body || !doc.body.classList.contains('home-v2')) return;
    if (reduced()) return;
    try { if (sessionStorage.getItem(KEY)) return; } catch (e) { /* storage blocked: still play once per page load */ }
    var cvs = doc.createElement('canvas');
    var ctx = cvs.getContext && cvs.getContext('2d');
    if (!ctx) return;
    try { sessionStorage.setItem(KEY, '1'); } catch (e) {}

    var overlay = doc.createElement('div');
    overlay.className = 'v2-intro';
    overlay.setAttribute('aria-hidden', 'true');
    var skip = doc.createElement('button');
    skip.type = 'button'; skip.className = 'v2-intro-skip'; skip.textContent = '跳过 SKIP';
    /* Overlay holds only the canvas; the skip button sits outside so the intro
       never becomes the Largest Contentful Paint element. */
    overlay.appendChild(cvs);
    doc.body.appendChild(overlay);
    doc.body.appendChild(skip);
    root.classList.add('v2-intro-lock');

    var DPR = Math.min(window.devicePixelRatio || 1, 2);
    var lowEnd = (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4) ||
                 (navigator.deviceMemory && navigator.deviceMemory <= 2);
    var FONT = '"PingFang SC","Microsoft YaHei",sans-serif';
    var MONO = 'ui-monospace,"SF Mono",Menlo,Consolas,monospace';
    var TEXT = '卫斌律师';
    var DUR = lowEnd ? 2000 : 2500;
    var W = 0, H = 0, fs = 1, rows = [], start = performance.now(), raf = 0, ended = false;
    var mask = doc.createElement('canvas'), mctx = mask.getContext('2d');
    var flow = doc.createElement('canvas'), fctx = flow.getContext('2d');
    var shine = doc.createElement('canvas'), sctx = shine.getContext('2d');

    function build() {
      var vw = Math.max(320, window.innerWidth), vh = Math.max(320, window.innerHeight);
      W = Math.round(vw * DPR); H = Math.round(vh * DPR);
      cvs.width = W; cvs.height = H;
      cvs.style.width = vw + 'px'; cvs.style.height = vh + 'px';
      [mask, flow, shine].forEach(function (c) { c.width = W; c.height = H; });
      mctx.font = '800 ' + Math.round(100 * DPR) + 'px ' + FONT;
      var tw = mctx.measureText(TEXT).width;
      fs = Math.min(H * 0.24, W * 0.88 / tw * 100 * DPR, 190 * DPR);
      mctx.clearRect(0, 0, W, H);
      mctx.font = '800 ' + fs + 'px ' + FONT;
      if ('letterSpacing' in mctx) mctx.letterSpacing = '-0.02em';
      mctx.textAlign = 'center'; mctx.textBaseline = 'middle';
      mctx.fillStyle = '#fff'; mctx.fillText(TEXT, W / 2, H / 2);
      rows = Array.from({ length: 40 }, function () {
        return Array.from({ length: 260 }, function () { return Math.random() > .5 ? '1' : '0'; }).join('');
      });
    }

    function ease(z) { return z < .5 ? 4 * z * z * z : 1 - Math.pow(-2 * z + 2, 3) / 2; }
    function clamp(z) { return z < 0 ? 0 : z > 1 ? 1 : z; }

    function draw(now) {
      var t = (now - start) / 1000;
      var p = ease(clamp((now - start) / (DUR * 0.72)));
      var x = W * (0.02 + 0.96 * p);
      var cy = H / 2;

      /* digital matrix stream, clipped by the glyph mask */
      fctx.clearRect(0, 0, W, H);
      var mfs = Math.max(5 * DPR, fs * 0.075);
      fctx.font = '500 ' + mfs + 'px ' + MONO;
      fctx.textBaseline = 'top';
      var lines = Math.ceil(H / (mfs * 1.15));
      for (var i = 0; i < lines; i++) {
        var offset = (t * (i % 2 ? 18 : -14) * DPR) % (mfs * 60);
        fctx.fillStyle = i % 4 === 0 ? 'rgba(201,169,106,.9)' : i % 5 === 0 ? 'rgba(216,190,134,.72)' : i % 7 === 0 ? 'rgba(201,169,106,.58)' : 'rgba(160,160,156,.5)';
        fctx.fillText(rows[i % rows.length], offset - mfs * 65, i * mfs * 1.15);
      }
      fctx.globalCompositeOperation = 'destination-in';
      fctx.drawImage(mask, 0, 0);
      fctx.globalCompositeOperation = 'source-over';

      /* gold gradient + highlights + scan lines, clipped by the same mask */
      sctx.clearRect(0, 0, W, H);
      var g = sctx.createLinearGradient(0, 0, W * (.85 + Math.sin(t * .32) * .15), H * (.28 + Math.cos(t * .27) * .12));
      g.addColorStop(0, '#F1E6CD');
      g.addColorStop(.16 + Math.sin(t * .55) * .045, '#E8CE92');
      g.addColorStop(.38 + Math.sin(t * .41 + 1.2) * .05, '#C9A96A');
      g.addColorStop(.58 + Math.cos(t * .48 + .6) * .05, '#A3854F');
      g.addColorStop(.79 + Math.sin(t * .37 + 2.1) * .04, '#D9BE86');
      g.addColorStop(1, '#EFE2C4');
      sctx.fillStyle = g; sctx.fillRect(0, 0, W, H);
      for (var j = 0; j < 4; j++) {
        var px = ((t * (.12 + j * .04) + j * .28) % 1.5 - .25) * W;
        var rg = sctx.createRadialGradient(px, H * .5, 0, px, H * .5, H * 1.8);
        var hue = j % 2 === 0 ? '238,215,160' : '219,190,130';
        rg.addColorStop(0, 'rgba(' + hue + ',.45)'); rg.addColorStop(1, 'rgba(' + hue + ',0)');
        sctx.fillStyle = rg; sctx.fillRect(0, 0, W, H);
      }
      sctx.fillStyle = 'rgba(28,29,31,.16)';
      for (var k = -8; k < 9; k++) sctx.fillRect(((k * .13 + t * .08) % 1) * W * 1.7 - W * .85, -H * 2, W * .025, H * 4);
      sctx.fillStyle = 'rgba(28,29,31,.14)';
      for (var y = 0; y < H; y += 3 * DPR) sctx.fillRect(0, y, W, DPR * .65);
      sctx.globalCompositeOperation = 'destination-in';
      sctx.drawImage(mask, 0, 0);
      sctx.globalCompositeOperation = 'source-over';

      /* playhead reveal: matrix ahead, gold behind */
      ctx.clearRect(0, 0, W, H);
      ctx.save(); ctx.beginPath(); ctx.rect(x, 0, W - x, H); ctx.clip(); ctx.drawImage(flow, 0, 0); ctx.restore();
      ctx.save(); ctx.beginPath(); ctx.rect(0, 0, x, H); ctx.clip(); ctx.drawImage(shine, 0, 0); ctx.restore();
      ctx.strokeStyle = 'rgba(242,239,233,.5)'; ctx.lineWidth = DPR * .65;
      ctx.font = '800 ' + fs + 'px ' + FONT;
      if ('letterSpacing' in ctx) ctx.letterSpacing = '-0.02em';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.strokeText(TEXT, W / 2, cy);

      if (p > 0 && p < 1) {
        ctx.save();
        ctx.strokeStyle = 'rgba(232,206,146,.75)'; ctx.lineWidth = DPR;
        ctx.beginPath(); ctx.moveTo(x, cy - fs * .75); ctx.lineTo(x, cy + fs * .75); ctx.stroke();
        ctx.fillStyle = '#E8CE92';
        ctx.beginPath();
        ctx.moveTo(x, cy - fs * .75 - 6 * DPR);
        ctx.lineTo(x + 4 * DPR, cy - fs * .75);
        ctx.lineTo(x, cy - fs * .75 + 4 * DPR);
        ctx.lineTo(x - 4 * DPR, cy - fs * .75);
        ctx.closePath(); ctx.fill();
        var frame = Math.round(p * 150);
        ctx.font = '400 ' + Math.round(10 * DPR) + 'px ' + MONO;
        ctx.textAlign = 'left'; ctx.textBaseline = 'top';
        ctx.fillText('00:00:' + String(Math.floor(frame / 30)).padStart(2, '0') + ':' + String(frame % 30).padStart(2, '0'), x + 8 * DPR, cy + fs * .72);
        ctx.restore();
      }
    }

    function loop(now) {
      if (ended) return;
      draw(now);
      if (now - start < DUR) { raf = requestAnimationFrame(loop); }
      else { finish(); }
    }
    function finish() {
      if (ended) return;
      ended = true;
      cancelAnimationFrame(raf);
      overlay.classList.add('is-leaving');
      skip.classList.add('is-leaving');
      root.classList.remove('v2-intro-lock');
      setTimeout(function () {
        if (overlay.parentNode) overlay.parentNode.removeChild(overlay);
        if (skip.parentNode) skip.parentNode.removeChild(skip);
      }, 620);
      doc.removeEventListener('keydown', onKey);
    }
    function onKey(e) { if (e.key === 'Escape' || e.key === ' ' || e.key === 'Enter') finish(); }
    skip.addEventListener('click', finish);
    doc.addEventListener('keydown', onKey);
    build();
    window.addEventListener('resize', function () { if (!ended) build(); });
    raf = requestAnimationFrame(loop);
  }

  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', runIntro);
  else runIntro();
})();
