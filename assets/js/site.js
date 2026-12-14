/* Theophilus (Web3theo) site script. Keep apostrophes out of strings and comments. */
(function () {
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Email: built here so it never sits in the page as a plain address */
  var u = "Sodiipoabayomi2003", d = "gmail.com", addr = u + "@" + d, m = "mailto:" + addr;
  document.querySelectorAll(".js-email").forEach(function (a) { a.href = m; });
  document.querySelectorAll(".js-copy-email").forEach(function (b) {
    b.addEventListener("click", function () {
      var done = function () { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy"; }, 1800); };
      if (navigator.clipboard) { navigator.clipboard.writeText(addr).then(done, function () { window.prompt("Copy the address", addr); }); }
      else { window.prompt("Copy the address", addr); }
    });
  });

  /* Fade in */
  var fades = document.querySelectorAll(".fade");
  if ("IntersectionObserver" in window && !reduce) {
    var fio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); fio.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -6% 0px" });
    fades.forEach(function (el) { fio.observe(el); });
  } else { fades.forEach(function (el) { el.classList.add("in"); }); }

  /* Roles: the active one turns bold in turn */
  var roles = document.querySelectorAll("[data-roles] li");
  if (roles.length && !reduce) {
    var ri = 0;
    setInterval(function () {
      roles[ri].classList.remove("on"); ri = (ri + 1) % roles.length; roles[ri].classList.add("on");
    }, 2200);
  }

  /* Quote: words light up one by one */
  var q = document.querySelector("[data-words]");
  if (q) {
    var words = q.querySelectorAll(".w");
    var light = function () {
      if (reduce) { words.forEach(function (w) { w.classList.add("lit"); }); return; }
      var i = 0, t = setInterval(function () { if (i >= words.length) { clearInterval(t); return; } words[i].classList.add("lit"); i++; }, 110);
    };
    if ("IntersectionObserver" in window) {
      var qio = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { light(); qio.disconnect(); } }, { threshold: .5 });
      qio.observe(q);
    } else { light(); }
  }

  /* Deck of cards */
  document.querySelectorAll("[data-deck]").forEach(function (deck) {
    var tabs = deck.querySelectorAll("[role=tab]");
    var pick = function (t) {
      tabs.forEach(function (x) {
        var on = x === t; x.setAttribute("aria-selected", on ? "true" : "false"); x.tabIndex = on ? 0 : -1;
        document.getElementById(x.getAttribute("aria-controls")).hidden = !on;
      });
    };
    tabs.forEach(function (t, i) {
      t.tabIndex = i === 0 ? 0 : -1;
      t.addEventListener("click", function () { pick(t); });
      t.addEventListener("keydown", function (e) {
        var n = null;
        if (e.key === "ArrowDown" || e.key === "ArrowRight") { n = tabs[(i + 1) % tabs.length]; }
        if (e.key === "ArrowUp" || e.key === "ArrowLeft") { n = tabs[(i - 1 + tabs.length) % tabs.length]; }
        if (n) { e.preventDefault(); pick(n); n.focus(); }
      });
    });
  });

  /* Timeline: one chapter at a time */
  document.querySelectorAll("[data-tl]").forEach(function (tl) {
    var stops = tl.querySelectorAll(".stop"), chaps = tl.querySelectorAll(".chap");
    var rail = tl.querySelector(".rail"), n = stops.length, cur = 0;
    var count = tl.parentNode.querySelector("[data-count]");
    var pad = function (x) { return (x < 10 ? "0" : "") + x; };
    var show = function (i) {
      cur = (i + n) % n;
      stops.forEach(function (s, k) { s.classList.toggle("on", k === cur); s.setAttribute("aria-current", k === cur ? "step" : "false"); });
      chaps.forEach(function (c, k) {
        var on = k === cur; c.classList.toggle("on", on);
        c.querySelectorAll("video").forEach(function (v) {
          if (on && !v.getAttribute("src") && v.dataset.src) { v.setAttribute("src", v.dataset.src); }
          if (!on && !v.paused) { v.pause(); }
        });
      });
      if (count) { count.textContent = pad(cur + 1) + " / " + pad(n); }
      var s = stops[cur];
      if (rail && s) { rail.scrollTo({ left: Math.max(0, s.offsetLeft - rail.clientWidth / 2 + s.offsetWidth / 2), behavior: reduce ? "auto" : "smooth" }); }
    };
    stops.forEach(function (s, k) { s.addEventListener("click", function () { show(k); }); });
    var prev = tl.querySelector(".tl-prev"), next = tl.querySelector(".tl-next");
    if (prev) { prev.addEventListener("click", function () { show(cur - 1); }); }
    if (next) { next.addEventListener("click", function () { show(cur + 1); }); }
    show(0);
  });

  /* Featured film: muted autoplay, tap for sound */
  document.querySelectorAll("[data-feature]").forEach(function (f) {
    var v = f.querySelector("video"), b = f.querySelector(".unmute");
    if (!v || !b) { return; }
    if (reduce) { v.removeAttribute("autoplay"); v.pause(); v.controls = true; }
    b.addEventListener("click", function () {
      v.muted = !v.muted;
      if (!v.muted) { v.currentTime = 0; var p = v.play(); if (p && p.catch) { p.catch(function () {}); } }
      b.textContent = v.muted ? "Tap for sound" : "Mute";
      b.setAttribute("aria-pressed", v.muted ? "false" : "true");
    });
  });


  /* Only one film plays at a time */
  document.addEventListener("play", function (e) {
    document.querySelectorAll("video").forEach(function (v) { if (v !== e.target && !v.paused && !v.muted) { v.pause(); } });
  }, true);


  /* Film archive: open a tile in the player with sound */
  var dlg = document.getElementById("player"), pv = document.getElementById("player-video"), pt = document.getElementById("player-title");
  var shut = function () { if (pv) { pv.pause(); pv.removeAttribute("src"); pv.load(); } if (dlg && dlg.open) { dlg.close(); } };
  document.querySelectorAll(".atile[data-src]").forEach(function (t) {
    t.addEventListener("click", function () {
      var src = t.getAttribute("data-src");
      if (!dlg || !dlg.showModal) { window.location.href = src; return; }
      pt.textContent = t.getAttribute("data-title");
      pv.src = src; dlg.showModal();
      var p = pv.play(); if (p && p.catch) { p.catch(function () {}); }
    });
  });
  if (dlg) {
    document.getElementById("player-close").addEventListener("click", shut);
    dlg.addEventListener("close", function () { if (pv) { pv.pause(); } });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) { shut(); } });
  }

  /* Heading that settles from random characters */
  document.querySelectorAll("[data-scramble]").forEach(function (h) {
    var final = h.textContent, pool = "#%&*+=?@$!/<>", n = 0, steps = 18;
    if (reduce) { return; }
    var t = setInterval(function () {
      n++;
      var out = "";
      for (var k = 0; k < final.length; k++) {
        var ch = final.charAt(k);
        out += (ch === " " || k < (n / steps) * final.length) ? ch : pool.charAt(Math.floor(Math.random() * pool.length));
      }
      h.textContent = out;
      if (n >= steps) { clearInterval(t); h.textContent = final; }
    }, 55);
  });

  /* Contact form: Formspree when an ID is set, email otherwise */
  var form = document.getElementById("contact-form");
  if (form) {
    var note = form.querySelector(".form-note");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var el = form.elements, name = el.namedItem("name").value.trim(), email = el.namedItem("email").value.trim(), msg = el.namedItem("message").value.trim();
      if (!name || !email || !msg) { note.textContent = "Please fill in all three fields."; return; }
      var id = form.getAttribute("data-formspree");
      if (!id) {
        window.location.href = m + "?subject=" + encodeURIComponent("Hello from " + name) + "&body=" + encodeURIComponent(msg + "\n\n" + name + " (" + email + ")");
        note.textContent = "Opening your email app.";
        return;
      }
      note.textContent = "Sending...";
      fetch("https://formspree.io/f/" + id, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } })
        .then(function (r) { if (!r.ok) { throw new Error("fail"); } form.reset(); note.textContent = "Thanks. Your message is on its way."; })
        .catch(function () { note.textContent = "That did not send. Please use the email link above."; });
    });
  }

  /* The line that travels down the page with you */
  var svg = document.getElementById("line"), path = document.getElementById("line-path"), dot = document.getElementById("line-dot");
  if (!svg || !path || !path.getTotalLength) { return; }
  var total = 0, ys = [], step = 24, startY = 0;
  var build = function () {
    svg.style.height = "0px";
    var W = document.documentElement.clientWidth, H = document.documentElement.scrollHeight;
    var foot = document.querySelector(".foot"), endY = H - (foot ? foot.offsetHeight : 0) - 40;
    var first = document.querySelector(".hero, .ptitle");
    startY = first ? first.offsetTop + first.offsetHeight * .82 : 200;
    svg.style.height = H + "px";
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    var xs = [.05, .93, .1, .88, .06, .95], seg = Math.max(560, window.innerHeight * .9), y = startY, x = W * .05, k = 1;
    var dd = "M " + x + " " + y;
    while (y < endY) {
      var ny = Math.min(endY, y + seg), nx = W * xs[k % xs.length];
      dd += " C " + x + " " + (y + seg * .55) + ", " + nx + " " + (ny - seg * .55) + ", " + nx + " " + ny;
      x = nx; y = ny; k++;
    }
    path.setAttribute("d", dd);
    total = path.getTotalLength();
    path.style.strokeDasharray = total;
    ys = [];
    for (var l = 0; l <= total; l += step) { ys.push(path.getPointAtLength(l).y); }
    draw();
  };
  var draw = function () {
    if (!total) { return; }
    var target = window.scrollY + window.innerHeight * .6;
    var lo = 0, hi = ys.length - 1;
    while (lo < hi) { var mid = (lo + hi) >> 1; if (ys[mid] < target) { lo = mid + 1; } else { hi = mid; } }
    var len = reduce ? total : Math.min(total, lo * step);
    path.style.strokeDashoffset = total - len;
    var p = path.getPointAtLength(reduce ? Math.min(total, lo * step) : len);
    dot.setAttribute("cx", p.x); dot.setAttribute("cy", p.y);
    dot.style.opacity = window.scrollY + window.innerHeight * .6 < startY ? 0 : 1;
  };
  var ticking = false;
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(function () { draw(); ticking = false; }); } }, { passive: true });
  var rt;
  var rebuild = function () { clearTimeout(rt); rt = setTimeout(build, 150); };
  window.addEventListener("resize", rebuild);
  window.addEventListener("load", build);
  if ("ResizeObserver" in window) { new ResizeObserver(rebuild).observe(document.body); }
  build();
})();

/* count up the proof numbers when they scroll into view */
(function () {
  var nums = document.querySelectorAll(".pc-n[data-count]");
  if (!nums.length) return;
  var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (still || !("IntersectionObserver" in window)) return;
  function run(el) {
    var end = parseInt(el.getAttribute("data-count"), 10) || 0;
    var suf = el.getAttribute("data-suffix") || "";
    var t0 = null;
    function step(ts) {
      if (!t0) t0 = ts;
      var k = Math.min((ts - t0) / 1100, 1);
      var e = 1 - Math.pow(1 - k, 3);
      el.textContent = Math.round(end * e) + (k === 1 ? suf : "");
      if (k < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (x) { if (x.isIntersecting) { run(x.target); io.unobserve(x.target); } });
  }, { threshold: .5 });
  nums.forEach(function (el) { io.observe(el); });
})();

/* Hover glitch: letters shuffle through random characters and settle back */
(function () {
  var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var hover = window.matchMedia && window.matchMedia("(hover: hover)").matches;
  if (still || !hover) return;
  var pool = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#%&*+=?@$/<>";
  function texts(el) {
    var out = [], w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null);
    while (w.nextNode()) { if (w.currentNode.nodeValue.trim()) out.push(w.currentNode); }
    return out;
  }
  function run(el) {
    if (el.getAttribute("data-busy")) return;
    var nodes = texts(el);
    if (!nodes.length) return;
    var orig = nodes.map(function (n) { return n.nodeValue; });
    el.setAttribute("data-busy", "1");
    el.classList.add("is-glitch");
    var t0 = null, dur = 520;
    function frame(ts) {
      if (!t0) t0 = ts;
      var k = Math.min((ts - t0) / dur, 1);
      nodes.forEach(function (n, j) {
        var o = orig[j], s = "";
        for (var i = 0; i < o.length; i++) {
          var c = o.charAt(i);
          s += (c === " " || i < k * o.length) ? c : pool.charAt(Math.floor(Math.random() * pool.length));
        }
        n.nodeValue = s;
      });
      if (k < 1) { requestAnimationFrame(frame); }
      else {
        nodes.forEach(function (n, j) { n.nodeValue = orig[j]; });
        el.classList.remove("is-glitch");
        el.removeAttribute("data-busy");
      }
    }
    requestAnimationFrame(frame);
  }
  document.querySelectorAll("h1, .bl, .bname, .sec-h, .pc-n, .tab-n, .pill-name, .wcard h2 a").forEach(function (el) {
    el.addEventListener("mouseenter", function () { run(el); });
  });
})();
