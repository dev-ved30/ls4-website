(function () {
  "use strict";
  document.documentElement.classList.add("js");

  // Mobile navigation toggle
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    var setOpen = function (open) {
      toggle.setAttribute("aria-expanded", String(open));
      nav.classList.toggle("is-open", open);
      document.body.classList.toggle("nav-open", open);
    };
    toggle.addEventListener("click", function () {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) { setOpen(false); toggle.focus(); }
    });
    window.matchMedia("(min-width: 961px)").addEventListener("change", function (mq) {
      if (mq.matches) setOpen(false);
    });
  }

  // Focal-plane legend: highlight one band's detectors
  document.querySelectorAll("[data-fp-legend]").forEach(function (legend) {
    var svg = document.getElementById(legend.getAttribute("data-fp-legend"));
    if (!svg) return;
    var buttons = legend.querySelectorAll("button[data-band]");
    var pinned = null;
    var show = function (band) {
      if (band) svg.setAttribute("data-active", band); else svg.removeAttribute("data-active");
    };
    buttons.forEach(function (btn) {
      var band = btn.getAttribute("data-band");
      btn.addEventListener("mouseenter", function () { show(band); });
      btn.addEventListener("mouseleave", function () { show(pinned); });
      btn.addEventListener("click", function () {
        pinned = pinned === band ? null : band;
        buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-band") === pinned)); });
        show(pinned);
      });
    });
  });

  // Copy-to-clipboard
  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    var target = document.getElementById(btn.getAttribute("data-copy"));
    if (!target || !navigator.clipboard) { btn.hidden = true; return; }
    btn.addEventListener("click", function () {
      var text = target.innerText.replace(/\s+/g, " ").trim();
      navigator.clipboard.writeText(text).then(function () {
        btn.classList.add("is-done");
        setTimeout(function () { btn.classList.remove("is-done"); }, 1600);
      });
    });
  });

  // Night sky: twinkling stars, with an occasional transient that brightens
  // quickly and fades slowly, like a supernova light curve.
  var sky = document.querySelector(".hero-sky");
  if (sky && sky.getContext) {
    var ctx = sky.getContext("2d");
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var stars = [], W = 0, H = 0, running = true, visible = true;
    var transient = null, nextAt = performance.now() + 1800;

    var seed = function () {
      var n = Math.round((W * H) / 2300);
      stars = [];
      for (var k = 0; k < n; k++) {
        var big = Math.random() < 0.08;
        stars.push({
          x: Math.random() * W,
          y: Math.random() * H * 0.9,
          r: big ? 1.1 + Math.random() * 0.9 : 0.35 + Math.random() * 0.7,
          a: big ? 0.75 + Math.random() * 0.25 : 0.25 + Math.random() * 0.5,
          ph: Math.random() * Math.PI * 2,
          sp: 0.4 + Math.random() * 1.4,
          warm: Math.random() < 0.25
        });
      }
    };

    var draw = function (t) {
      ctx.clearRect(0, 0, W, H);
      for (var k = 0; k < stars.length; k++) {
        var s = stars[k];
        var tw = reduce ? 1 : 0.7 + 0.3 * Math.sin(t / 1000 * s.sp + s.ph);
        ctx.fillStyle = s.warm ? "rgba(233,178,113," + (s.a * tw) + ")" : "rgba(244,234,212," + (s.a * tw) + ")";
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
      }
      if (reduce) return;
      if (!transient && t > nextAt && stars.length) {
        transient = { s: stars[Math.floor(Math.random() * stars.length)], t0: t, dur: 3200 };
      }
      if (transient) {
        var p = (t - transient.t0) / transient.dur;
        if (p >= 1) {
          transient = null;
          nextAt = t + 2500 + Math.random() * 4500;
        } else {
          var b = p < 0.12 ? p / 0.12 : Math.exp(-(p - 0.12) * 4.2);
          var st = transient.s, R = 2 + 7 * b;
          var g = ctx.createRadialGradient(st.x, st.y, 0, st.x, st.y, R * 4);
          g.addColorStop(0, "rgba(255,236,200," + (0.9 * b) + ")");
          g.addColorStop(0.25, "rgba(233,150,80," + (0.45 * b) + ")");
          g.addColorStop(1, "rgba(180,90,41,0)");
          ctx.fillStyle = g;
          ctx.beginPath();
          ctx.arc(st.x, st.y, R * 4, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "rgba(255,240,215," + (0.5 * b) + ")";
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(st.x - R * 3, st.y); ctx.lineTo(st.x + R * 3, st.y);
          ctx.moveTo(st.x, st.y - R * 3); ctx.lineTo(st.x, st.y + R * 3);
          ctx.stroke();
        }
      }
    };

    var resize = function () {
      var rect = sky.getBoundingClientRect();
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = rect.width; H = rect.height;
      sky.width = Math.round(W * dpr); sky.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      seed();
      draw(performance.now());
    };

    var loop = function (t) {
      if (!running) return;
      draw(t);
      requestAnimationFrame(loop);
    };
    var setRunning = function () {
      var should = visible && !document.hidden && !reduce;
      if (should && !running) { running = true; requestAnimationFrame(loop); }
      else if (!should) running = false;
    };

    resize();
    var rt;
    window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(resize, 150); });
    if (reduce) { running = false; }
    else {
      requestAnimationFrame(loop);
      document.addEventListener("visibilitychange", setRunning);
      if ("IntersectionObserver" in window) {
        new IntersectionObserver(function (e) { visible = e[0].isIntersecting; setRunning(); }).observe(sky);
      }
    }
  }

  // Gentle reveal on scroll
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && items.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add("is-in"); io.unobserve(entry.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.05 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("is-in"); });
  }
})();
