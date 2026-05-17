/* frontend/js/app.js */
const API = {
  base: "",
  async get(p) {
    const r = await fetch(this.base + p);
    if (!r.ok) throw new Error(await r.text());
    return r.json();
  },
  async post(p, b) {
    const r = await fetch(this.base + p, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(b),
    });
    if (!r.ok) throw new Error(await r.text());
    return r.json();
  },
  async put(p, b) {
    const r = await fetch(this.base + p, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(b),
    });
    return r.json();
  },
  async del(p) {
    const r = await fetch(this.base + p, { method: "DELETE" });
    return r.json();
  },
};
const AVATAR_COLORS = [
  "#00d4f0",
  "#8b5cf6",
  "#10e8a0",
  "#f59e0b",
  "#f43f5e",
  "#06b6d4",
  "#a855f7",
  "#ec4899",
];
function avatarColor(n) {
  return AVATAR_COLORS[(n.charCodeAt(0) || 0) % AVATAR_COLORS.length];
}
function initials(n) {
  return n
    .split(" ")
    .map((p) => p[0])
    .join("")
    .toUpperCase()
    .slice(0, 2);
}
let _lang = localStorage.getItem("mo_lang") || "en";
function isAr() {
  return _lang === "ar";
}
function t(en, ar) {
  return isAr() && ar ? ar : en;
}
function applyLang() {
  document.body.classList.toggle("rtl", isAr());
  document
    .querySelectorAll("[data-lang-btn]")
    .forEach((b) => (b.textContent = isAr() ? "🌐 English" : "🌐 العربية"));
  document.querySelectorAll("[data-en]").forEach((el) => {
    el.textContent = isAr() ? el.dataset.ar || el.dataset.en : el.dataset.en;
  });
}
function toggleLang() {
  _lang = _lang === "en" ? "ar" : "en";
  localStorage.setItem("mo_lang", _lang);
  location.reload();
}
function buildSidebar() {
  const cur = window.location.pathname || "/";
  const nav = [
    {
      sec: "CORE",
      sec_ar: "الرئيسية",
      items: [
        {
          href: "/",
          lbl: "Dashboard",
          lbl_ar: "لوحة التحكم",
          icon: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
        },
        {
          href: "/patients",
          lbl: "Patients",
          lbl_ar: "المرضى",
          icon: '<path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/>',
          badge: null,
        },
      ],
    },
    {
      sec: "AI ENGINES",
      sec_ar: "محركات الذكاء",
      items: [
        {
          href: "/checker",
          lbl: "Symptom Checker",
          lbl_ar: "فاحص الأعراض",
          icon: '<path d="M9 3H5a2 2 0 00-2 2v4m6-6h10a2 2 0 012 2v4M9 3v18m0 0h10a2 2 0 002-2V9M9 21H5a2 2 0 01-2-2V9m0 0h18"/>',
        },
        {
          href: "/analytics",
          lbl: "Analytics",
          lbl_ar: "التحليلات",
          icon: '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
        },
      ],
    },
    {
      sec: "SYSTEM",
      sec_ar: "النظام",
      items: [
        {
          href: "/settings",
          lbl: "Settings",
          lbl_ar: "الإعدادات",
          icon: '<circle cx="12" cy="12" r="3"/><path d="M12 2v2M12 20v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M2 12h2M20 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>',
        },
      ],
    },
  ];
  const html = `
  <div class="sidebar-logo">
    <div class="logo-mark"><svg viewBox="0 0 24 24"><circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/><path d="M12 7v4M9.5 13.5l-2.5 3.5M14.5 13.5l2.5 3.5"/></svg></div>
    <div><div class="logo-text">MedOptima</div><div class="logo-badge">AI · V4.0</div></div>
  </div>
  ${nav
    .map(
      (s) => `<div class="nav-section">
    <div class="nav-section-label">${isAr() ? s.sec_ar : s.sec}</div>
    ${s.items
      .map(
        (
          it,
        ) => `<a href="${it.href}" class="nav-item${cur === it.href || (it.href !== "/" && cur.startsWith(it.href)) ? " active" : ""}">
      <svg viewBox="0 0 24 24">${it.icon}</svg>
      <span>${isAr() ? it.lbl_ar : it.lbl}</span>
      ${it.badge ? `<span class="nav-badge">${it.badge}</span>` : ""}
    </a>`,
      )
      .join("")}
  </div>`,
    )
    .join("")}
  <div class="sidebar-footer">
    <div class="avatar" style="background:${avatarColor("Dr Admin")}22;color:${avatarColor("Dr Admin")}">DR</div>
    <div style="flex:1"><div class="footer-name">${t("Dr. Admin", "د. المسؤول")}</div><div class="footer-role">${t("Chief of Medicine", "رئيس الأطباء")}</div></div>
    <div class="online-dot"></div>
  </div>`;
  document.getElementById("sidebar").innerHTML = html;
}
function buildTopbar(title, sub) {
  document.getElementById("topbar").innerHTML = `
  <div><div class="page-title">${title}</div>${sub ? `<div class="page-subtitle">${sub}</div>` : ""}</div>
  <div class="topbar-right">
    <button class="lang-btn" data-lang-btn onclick="toggleLang()">${isAr() ? "🌐 English" : "🌐 العربية"}</button>
    <div class="topbar-btn"><svg viewBox="0 0 24 24"><path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9M13.73 21a2 2 0 01-3.46 0"/></svg></div>
    <div class="topbar-btn"><svg viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg></div>
  </div>`;
}
function showToast(msg, type = "", color = "") {
  const tc = document.getElementById("toast-container");
  if (!tc) return;
  const d = document.createElement("div");
  d.className = `toast ${type}`;
  const icons = { success: "✓", error: "✕", warn: "⚠" };
  d.innerHTML = `<span style="color:var(--${color || "cyan"})">${icons[type] || "ℹ"}</span> ${msg}`;
  tc.appendChild(d);
  setTimeout(() => d.remove(), 3500);
}
function openModal(id) {
  document.getElementById(id).classList.add("open");
}
function closeModal(id) {
  document.getElementById(id).classList.remove("open");
}
function riskBadge(r) {
  const m = { Low: "green", Medium: "amber", High: "red", Critical: "red" };
  return `<span class="badge badge-${m[r] || "gray"}">${r}</span>`;
}
function statusBadge(s) {
  const m = { Stable: "green", Active: "cyan", Critical: "red" };
  return `<span class="badge badge-${m[s] || "gray"}">${s}</span>`;
}
function diagBadge(d) {
  return `<span class="badge badge-gray" style="font-family:var(--mono);font-size:9px">${d.slice(0, 12)}</span>`;
}
function formatBP(v) {
  return `<div><div class="vital-line">${v.bp || "—"}</div><div class="vital-line">SpO₂ ${v.spo2 || "—"}</div></div>`;
}
document.addEventListener("DOMContentLoaded", () => {
  buildSidebar();
  applyLang();
  document.querySelectorAll(".modal-overlay").forEach((ov) =>
    ov.addEventListener("click", (e) => {
      if (e.target === ov) ov.classList.remove("open");
    }),
  );
});
