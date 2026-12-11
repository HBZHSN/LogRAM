(function () {
  "use strict";

  var root = document.documentElement;
  var isZh = root.lang && root.lang.toLowerCase().indexOf("zh") === 0;

  /* ===== 1. Theme Toggle ===== */
  var themeBtn = document.getElementById("theme-toggle");
  function setTheme(theme) {
    root.setAttribute("data-theme", theme);
    try { localStorage.setItem("logram-theme", theme); } catch (e) {}
    if (themeBtn) {
      themeBtn.setAttribute("aria-label", theme === "dark" ? (isZh ? "切换到浅色主题" : "Switch to light theme") : (isZh ? "切换到深色主题" : "Switch to dark theme"));
    }
  }
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var cur = root.getAttribute("data-theme") === "light" ? "light" : "dark";
      setTheme(cur === "dark" ? "light" : "dark");
    });
  }

  /* ===== 2. Mobile Menu Drawer ===== */
  var menuBtn = document.getElementById("mobile-menu-btn");
  var drawer = document.getElementById("mobile-drawer");
  if (menuBtn && drawer) {
    menuBtn.addEventListener("click", function () {
      var open = drawer.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
  }

  /* ===== 3. Generic Segmented / Tab Controls ===== */
  document.querySelectorAll("[data-tabs]").forEach(function (group) {
    var btns = group.querySelectorAll("[data-tab-target]");
    btns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var target = btn.getAttribute("data-tab-target");
        btns.forEach(function (b) {
          var active = b === btn;
          b.classList.toggle("active", active);
          b.setAttribute("aria-selected", String(active));
        });
        group.querySelectorAll("[data-tab-panel]").forEach(function (panel) {
          panel.classList.toggle("active", panel.getAttribute("data-tab-panel") === target);
        });
      });
    });
  });

  /* ===== 4. Copy Buttons on Code Blocks ===== */
  document.querySelectorAll(".code-block").forEach(function (wrap) {
    var btn = wrap.querySelector(".copy-btn");
    var code = wrap.querySelector("pre code");
    if (!btn || !code) return;
    btn.addEventListener("click", function () {
      var text = code.textContent || "";
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          var orig = btn.textContent;
          btn.textContent = isZh ? "已复制" : "Copied";
          btn.classList.add("copied");
          setTimeout(function () {
            btn.textContent = orig;
            btn.classList.remove("copied");
          }, 1500);
        });
      }
    });
  });

  /* ===== 5. Interactive Benchmark Speed Race ===== */
  var arena = document.getElementById("speed-race");
  var dataEl = document.getElementById("race-data");
  if (arena && dataEl) {
    var dataset = [];
    try { dataset = JSON.parse(dataEl.textContent || "[]"); } catch (e) {}
    var byLabel = {};
    dataset.forEach(function (d) { byLabel[d.label] = d; });

    var barLr = arena.querySelector("[data-race-bar='logram']");
    var barRg = arena.querySelector("[data-race-bar='rg']");
    var timeLr = arena.querySelector("[data-race-time='logram']");
    var timeRg = arena.querySelector("[data-race-time='rg']");
    var tagLr = arena.querySelector("[data-race-tag='logram']");
    var statusEl = arena.querySelector("[data-race-status]");
    var mLoad = arena.querySelector("[data-m='load']");
    var mMed = arena.querySelector("[data-m='median']");
    var mTput = arena.querySelector("[data-m='throughput']");
    var mRss = arena.querySelector("[data-m='rss']");
    var replayBtn = arena.querySelector("[data-race-replay]");

    var currentLabel = arena.getAttribute("data-default-size") || "1 GB";
    var rafId = 0;

    function fmtSec(ms) { return (ms / 1000).toFixed(2) + " s"; }
    function fmtRss(mib) { return mib >= 1024 ? (mib / 1024).toFixed(2) + " GiB" : Math.round(mib) + " MiB"; }

    function renderStatic(label) {
      var d = byLabel[label];
      if (!d) return;
      currentLabel = label;
      if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
      arena.classList.remove("racing");

      var lrPct = Math.max(3, (d.lrTotalMs / d.rgTotalMs) * 100);
      barLr.style.width = lrPct.toFixed(1) + "%";
      barRg.style.width = "100%";
      timeLr.textContent = fmtSec(d.lrTotalMs);
      timeRg.textContent = "~" + fmtSec(d.rgTotalMs);
      tagLr.textContent = isZh ? ("快 " + d.speedup.toFixed(1) + "×") : (d.speedup.toFixed(1) + "× faster");
      if (statusEl) {
        statusEl.textContent = isZh
          ? (d.label + " · " + d.lines.toLocaleString() + " 行 · 100 次检索（含首次加载）")
          : (d.label + " · " + d.lines.toLocaleString() + " lines · 100 queries (incl. 1× load)");
      }
      if (mLoad) mLoad.textContent = d.loadMs >= 1000 ? (d.loadMs / 1000).toFixed(2) + " s" : d.loadMs.toFixed(1) + " ms";
      if (mMed) mMed.textContent = d.lrMedianMs.toFixed(1) + " ms";
      if (mTput) mTput.textContent = d.throughput.toFixed(1) + " GB/s";
      if (mRss) mRss.textContent = fmtRss(d.rssMiB);
    }

    function runRace() {
      var d = byLabel[currentLabel];
      if (!d) return;
      if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }

      var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (reduce) { renderStatic(currentLabel); return; }

      // Proportional playback: total race spans 3.2s (or 2.0s for 100 MB) so ratio is visually exact
      var animDurationMs = d.label === "100 MB" ? 2000 : 3200;
      var lrFinishFrac = d.lrTotalMs / d.rgTotalMs;
      var start = performance.now();
      arena.classList.add("racing");
      barLr.style.width = "0%";
      barRg.style.width = "0%";
      tagLr.textContent = isZh ? "检索中..." : "Running...";

      function tick(now) {
        var frac = Math.min(1, (now - start) / animDurationMs);
        var simMs = frac * d.rgTotalMs;

        var lrProg = Math.min(1, frac / lrFinishFrac);
        var lrBarPct = lrProg * Math.max(3, lrFinishFrac * 100);
        barLr.style.width = lrBarPct.toFixed(2) + "%";
        barRg.style.width = (frac * 100).toFixed(2) + "%";

        if (simMs >= d.lrTotalMs) {
          timeLr.textContent = fmtSec(d.lrTotalMs);
          tagLr.textContent = isZh ? ("已完成 · 快 " + d.speedup.toFixed(1) + "×") : ("DONE · " + d.speedup.toFixed(1) + "× faster");
        } else {
          timeLr.textContent = fmtSec(simMs);
        }
        timeRg.textContent = (frac < 1 ? "" : "~") + fmtSec(Math.min(simMs, d.rgTotalMs));

        if (frac < 1) {
          rafId = requestAnimationFrame(tick);
        } else {
          rafId = 0;
          arena.classList.remove("racing");
        }
      }
      rafId = requestAnimationFrame(tick);
    }

    arena.querySelectorAll("[data-race-size]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var sz = btn.getAttribute("data-race-size");
        arena.querySelectorAll("[data-race-size]").forEach(function (b) {
          b.classList.toggle("active", b === btn);
        });
        renderStatic(sz);
        runRace();
      });
    });

    if (replayBtn) {
      replayBtn.addEventListener("click", runRace);
    }

    renderStatic(currentLabel);
  }
})();
