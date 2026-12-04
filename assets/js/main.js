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
