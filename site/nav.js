// 全站頂部頁籤：每頁載入此檔，在 <body> 最前面插入並排頁籤，並標出目前所在頁籤。
"use strict";
(function () {
  const TABS = [
    { key: "boss", label: "魔王與邪神", short: "魔王邪神", href: "index.html" },
    { key: "gd", label: "軍團副本", short: "軍團", href: "guild.html" },
    { key: "zf", label: "爭鋒", href: "levels.html#zhengfeng" },
    { key: "sm", label: "闖天關", href: "levels.html#smash" },
    { key: "dg", label: "探地牢", href: "dungeon.html" },
    { key: "ar", label: "競技場", href: "arena.html" },
    { key: "tw", label: "主線與通天塔", short: "主線通天", href: "tower.html" },
    { key: "vault", label: "寶庫", href: "vault.html" },
    { key: "cat", label: "圖鑑", href: "catalog.html" },
  ];

  function current() {
    const page = location.pathname.split("/").pop() || "index.html";
    if (page === "levels.html") return location.hash === "#smash" ? "sm" : "zf";
    if (page === "guild.html") return "gd";
    if (page === "dungeon.html") return "dg";
    if (page === "arena.html") return "ar";
    if (page === "vault.html") return "vault";
    if (page === "catalog.html") return "cat";
    if (page === "tower.html") return "tw";
    return "boss";
  }

  const nav = document.createElement("nav");
  nav.className = "site-nav";
  nav.setAttribute("aria-label", "遊戲模式");
  nav.innerHTML = `<div class="wrap"><a class="brand" href="index.html"><img src="icon-192.png" alt="" width="24" height="24">三國又如何</a><div class="site-tabs">${
    TABS.map((t) => `<a data-k="${t.key}" href="${t.href}">${
      t.short ? `<span class="full">${t.label}</span><span class="short">${t.short}</span>` : t.label}</a>`).join("")}</div></div>`;
  document.body.prepend(nav);

  function mark() {
    const k = current();
    nav.querySelectorAll(".site-tabs a").forEach((a) => {
      const on = a.dataset.k === k;
      a.classList.toggle("sel", on);
      if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
  }
  mark();
  window.addEventListener("hashchange", mark);
})();
