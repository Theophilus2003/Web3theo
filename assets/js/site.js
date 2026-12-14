/* Theophilus (Web3Theo) site script. Keep apostrophes out of string literals. */
(function () {
  /* Email: built here so it never sits in the page as a plain address */
  var u = "Sodiipoabayomi2003", d = "gmail.com", m = "mailto:" + u + "@" + d;
  document.querySelectorAll(".js-email").forEach(function (a) { a.href = m; });

  /* Mobile menu */
  var nav = document.getElementById("nav"), menu = document.getElementById("menu");
  if (nav && menu) {
    menu.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      menu.setAttribute("aria-expanded", open ? "true" : "false");
      menu.textContent = open ? "Close" : "Menu";
    });
  }

  /* Gentle fade in */
  var fades = document.querySelectorAll(".fade");
  if ("IntersectionObserver" in window) {
    var fio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); fio.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    fades.forEach(function (el) { fio.observe(el); });
  } else { fades.forEach(function (el) { el.classList.add("in"); }); }

  /* Writing filters */
  var chips = document.querySelectorAll(".chip[data-filter]");
  chips.forEach(function (c) {
    c.addEventListener("click", function () {
      var f = c.getAttribute("data-filter");
      chips.forEach(function (x) { x.classList.toggle("on", x === c); });
      document.querySelectorAll("#wlist .wrow").forEach(function (r) {
        r.hidden = !(f === "all" || r.getAttribute("data-cat") === f);
      });
    });
  });

  /* Copy link */
  document.querySelectorAll(".js-copy").forEach(function (b) {
    b.addEventListener("click", function () {
      var url = b.getAttribute("data-url");
      var done = function () { b.textContent = "Link copied"; setTimeout(function () { b.textContent = "Copy link"; }, 2000); };
      if (navigator.clipboard) { navigator.clipboard.writeText(url).then(done, function () { window.prompt("Copy this link", url); }); }
      else { window.prompt("Copy this link", url); }
    });
  });

  /* Film player */
  var dlg = document.getElementById("player"), pv = document.getElementById("player-video"), pt = document.getElementById("player-title");
  document.querySelectorAll(".film-play").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var src = btn.getAttribute("data-src");
      if (!dlg || !dlg.showModal) { window.location.href = src; return; }
      pt.textContent = btn.getAttribute("data-title");
      pv.src = src;
      dlg.showModal();
      var p = pv.play(); if (p && p.catch) { p.catch(function () {}); }
    });
  });
  if (dlg) {
    var close = function () { pv.pause(); pv.removeAttribute("src"); pv.load(); if (dlg.open) { dlg.close(); } };
    document.getElementById("player-x").addEventListener("click", close);
    dlg.addEventListener("click", function (e) { if (e.target === dlg) { close(); } });
    dlg.addEventListener("cancel", function () { pv.pause(); });
    dlg.addEventListener("close", function () { pv.pause(); });
  }

  /* Contact form: Formspree when an ID is set, else the visitor email app */
  var form = document.getElementById("cform");
  if (form) {
    var btn = document.getElementById("fsub"), note = document.getElementById("fnote"), idle = note.textContent;
    var say = function (t, cls) { note.textContent = t; note.className = "fnote" + (cls ? " " + cls : ""); };
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var fd = new FormData(form), id = form.getAttribute("data-formspree");
      var name = (fd.get("name") || "").trim(), email = (fd.get("email") || "").trim(), msg = (fd.get("message") || "").trim();
      if (fd.get("_gotcha")) { return; }
      if (!name || !msg || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { say("Please add your name, a valid email and a short message.", "err"); return; }
      if (!id) {
        var body = "From: " + name + " (" + email + ")\n" + "Company: " + (fd.get("company") || "-") + "\n" + "Service: " + (fd.get("service") || "-") + "\n\n" + msg;
        window.location.href = m + "?subject=" + encodeURIComponent("Project enquiry from " + name) + "&body=" + encodeURIComponent(body);
        say("Opening your email app. If nothing opens, email me directly.", "");
        return;
      }
      btn.disabled = true; btn.textContent = "Sending...";
      fd.append("_subject", "Portfolio enquiry from " + name);
      fetch("https://formspree.io/f/" + encodeURIComponent(id), { method: "POST", body: fd, headers: { "Accept": "application/json" } })
        .then(function (r) {
          if (!r.ok) { throw new Error("bad status"); }
          form.reset(); say("Thanks, your message is in. I will reply within 24 hours.", "ok");
          setTimeout(function () { say(idle, ""); }, 8000);
        })
        .catch(function () { say("That did not go through. Please email me directly instead.", "err"); })
        .then(function () { btn.disabled = false; btn.textContent = "Send message"; });
    });
  }
})();
