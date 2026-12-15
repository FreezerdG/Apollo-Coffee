/* ==========================================================
   Apollo Coffee — small enhancements only.
   All content (menu, hours, contact details) lives in the HTML,
   written by build.py, so search engines and AI tools can read it
   without running this script.
   ========================================================== */

/* Mobile menu toggle */
function setupNav() {
  const toggle = document.querySelector(".nav-toggle");
  const links = document.getElementById("nav-links");
  if (!toggle || !links) return;
  const burger = toggle.innerHTML;
  const close = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>';
  toggle.addEventListener("click", () => {
    const open = links.classList.toggle("open");
    toggle.setAttribute("aria-expanded", open);
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    toggle.innerHTML = open ? close : burger;
  });
}

/* Menu filter buttons */
function setupMenuFilter() {
  const buttons = document.querySelectorAll(".filters button");
  buttons.forEach(btn => btn.addEventListener("click", () => {
    buttons.forEach(b => b.setAttribute("aria-pressed", b === btn));
    const cat = btn.dataset.filter;
    document.querySelectorAll(".menu-section").forEach(sec => {
      sec.hidden = cat !== "all" && sec.dataset.category !== cat;
    });
  }));
}

/* "Open now" badge + highlight today, using the café's own timezone */
function setupHours() {
  const box = document.querySelector("[data-hours]");
  if (!box) return;
  const parts = new Intl.DateTimeFormat("en-US", {
    timeZone: box.dataset.tz || "Asia/Kuala_Lumpur",
    weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23",
  }).formatToParts(new Date());
  const get = t => parts.find(p => p.type === t).value;
  const day = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(get("weekday"));
  const now = Number(get("hour")) * 60 + Number(get("minute"));
  const toMin = t => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };

  let open = false;
  box.querySelectorAll(".hours-row").forEach(row => {
    if (Number(row.dataset.day) !== day) return;
    row.classList.add("today");
    if (row.dataset.open) open = now >= toMin(row.dataset.open) && now < toMin(row.dataset.close);
  });
  const badge = document.createElement("span");
  badge.className = `open-badge ${open ? "is-open" : "is-closed"}`;
  badge.textContent = open ? "● Open now" : "● Closed now";
  box.prepend(badge);
}

/* Contact form: validation + demo thank-you message.
   To receive messages, set the form's action to a service such as
   Formspree (https://formspree.io) and remove data-demo. */
function setupForms() {
  document.querySelectorAll("form[data-validate]").forEach(form => {
    form.addEventListener("submit", e => {
      let ok = true;
      form.querySelectorAll("[required]").forEach(input => {
        const err = form.querySelector(`[data-error-for="${input.name}"]`);
        let msg = "";
        if (!input.value.trim()) msg = "Please fill this in.";
        else if (input.type === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(input.value)) msg = "Please enter a valid email.";
        if (err) err.textContent = msg;
        if (msg) ok = false;
      });
      if (!ok) { e.preventDefault(); return; }
      if (form.hasAttribute("data-demo")) {
        e.preventDefault();
        const done = document.getElementById(form.dataset.success);
        if (done) done.classList.add("show");
        form.reset();
      }
    });
  });
}

/* Fade-in on scroll (content is visible without JS) */
function setupReveal() {
  const items = document.querySelectorAll(".reveal");
  if (!("IntersectionObserver" in window)) return;
  document.documentElement.classList.add("js-reveal");
  const io = new IntersectionObserver(entries => {
    entries.forEach(en => { if (en.isIntersecting) { en.target.classList.add("visible"); io.unobserve(en.target); } });
  }, { threshold: 0.12 });
  items.forEach(i => io.observe(i));
}

function setupToTop() {
  const btn = document.createElement("button");
  btn.className = "to-top";
  btn.setAttribute("aria-label", "Back to top");
  btn.textContent = "↑";
  btn.addEventListener("click", () => window.scrollTo({ top: 0 }));
  document.body.appendChild(btn);
  window.addEventListener("scroll", () => btn.classList.toggle("show", window.scrollY > 600), { passive: true });
}

document.addEventListener("DOMContentLoaded", () => {
  setupNav();
  setupMenuFilter();
  setupHours();
  setupForms();
  setupReveal();
  setupToTop();
});
