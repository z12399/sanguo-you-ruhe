// 競技場頁：A 卡隊的出牌順序、其他模式的隊伍、分頁切換。
"use strict";
(function () {
  // [卡, 星級等級, 銘文, 要做的事]
  const DECK = [
    ["夏侯霸", "1★80", "不用銘文", "現在 70 級"],
    ["華雄", "4★80", "麒麟!", "現在 70 級、豪氣"],
    ["鍾會", "4★60", "重傷5", "現在 1 級"],
    ["王悅", "4★70", "城衛", "要用第二張"],
    ["曹沖", "4★70", "藍瞳!", ""],
    ["孔融", "4★60", "幻化!", "現在是自愈4"],
    ["漢獻帝", "4★60", "重傷4", "現在 1 級"],
    ["張讓", "4★50", "花魂", ""],
  ];
  document.getElementById("deck").innerHTML = DECK.map(([n, s, i, d]) =>
    `<li><span><a href="catalog.html#${encodeURIComponent(n)}">${n}</a><span class="st">${s}</span></span><span class="in"><b>${i}</b>${d ? `<span class="do">${d}</span>` : ""}</span></li>`).join("");

  const JIA = "于吉 5★70 豪氣|陳武 4★65 城主|沙摩柯 1★77 冥陣|鞠義 5★64 衛道!|董襲 5★60 神速|左慈 5★70 幻化!|徐庶 5★70 神速|甄姬 5★70 悟法!";
  const YI = "沙摩柯 1★77 冥陣|于吉 5★70 豪氣|鞠義 5★64 衛道!|董襲 5★60 神速|左慈 5★70 幻化!|王越 5★70 重生5|徐庶 5★70 神速";
  const MODES = {
    normal: { note: "無限制。對手是假設隊，還沒看過這個模式的榜。看到魔孟獲就跳過。", teams: [
      ["進攻", "復生 Lv60，第 3 回合起", JIA, "一般五星隊 91～95%；于吉、左慈、沙摩柯同類隊 72～92%"],
      ["防守", "復生 Lv60，第 4 回合起", YI, "一般五星隊守住 85～95%；同練度的同類隊 71%"]] },
    blood: { note: "雙方城牆約 99 萬，只能打光對方的卡。對手是假設隊。", teams: [
      ["對手沒有呂綺玲", "復生 Lv60，第 3 回合起", YI, "94～97%"],
      ["對手有呂綺玲", "復生 Lv60，第 3 回合起", JIA, "96% 以上"]] },
    camp: { note: "第一版，對手是假設隊，還沒調過。能自己選勢力就選魏。後面三個數字是對手 70、80、90 級。", teams: [
      ["魏", "復生 Lv60，第 5 回合起", "左慈 5★70 幻化!|張郃 5★70 神速|文鴦 5★70 七殺!|甄姬 5★70 悟法!|曹仁 5★60 冥陣|許褚 5★70 天罡|辛憲英 3★70 自愈5", "57／57／45%"],
      ["吳", "復生 Lv60，第 3 回合起", "于吉 5★70 豪氣|陳武 4★65 城主|董襲 5★60 神速|周瑜 5★70 爆破5|陸抗 5★70 悟法!|小喬 5★70 神速|孫尚香 5★70 明王!|諸葛恪 5★70 鬥魂!", "43／34／31%"],
      ["蜀", "復生 Lv60，第 5 回合起", "徐庶 5★70 神速|鮑三娘 4★70 緩速|諸葛果 1★80 推拿5|王平 5★70 補刀|法正 4★70 藍瞳!|司馬徽 5★60 城主|關索 5★70 假死3|夏侯涓 4★70 天罡", "49／32／18%"],
      ["群", "復生 Lv60，第 3 回合起", "沙摩柯 1★77 冥陣|童淵 5★80 貪狼!|龐德 1★80 幻化!|鞠義 5★64 衛道!|呂布 1★70 幻化!|南華 1★70 豪氣|華佗 5★70 冥陣", "40／35／21%"]] },
    women: { note: "只能用女性卡。第一版，對手是假設隊，還沒調過。後面三個數字是對手 70、80、90 級。", teams: [
      ["進攻與防守", "鼓舞 Lv60，第 3 回合起", "董白 5★70 明王!|貂蟬 5★70 悟法!|甄姬 5★70 悟法!|諸葛果 1★80 推拿5|孫尚香 5★70 明王!|小喬 5★70 神速|辛憲英 3★70 自愈5|鮑三娘 4★70 緩速", "72／48／40%"]] },
  };
  const cells = (t) => t.split("|").map((x) => { const [n, s, ...i] = x.split(" "); return `<li>${n}<small>${s} ${i.join(" ")}</small></li>`; }).join("");
  document.querySelectorAll("ol.row[data-t]").forEach((o) => { o.innerHTML = cells(o.dataset.t); });
  for (const [k, m] of Object.entries(MODES)) {
    document.querySelector(`[data-m="${k}"]`).innerHTML = `<p class="reminder">${m.note}</p>` + m.teams.map(([h, s, t, w]) =>
      `<section class="box"><h2>${h}</h2><ol class="row">${cells(t)}</ol><p><b>${s}</b></p><p class="sub">模擬：${w}</p></section>`).join("");
  }

  const tabs = [...document.querySelectorAll(".jump a")];
  function show() {
    const k = tabs.some((a) => a.hash === location.hash) ? location.hash.slice(1) : "acard";
    document.querySelectorAll("[data-m]").forEach((s) => { s.hidden = s.dataset.m !== k; });
    tabs.forEach((a) => { if (a.hash === "#" + k) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
  }
  show();
  window.addEventListener("hashchange", show);
})();
