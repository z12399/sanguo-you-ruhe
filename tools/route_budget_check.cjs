// 從專案根目錄執行 node tools/route_budget_check.cjs
const assert = require("node:assert/strict");
const { planBudget, routeInputs } = require("../site/route-budget.js");
const { routes } = require("../site/data/levels-zhengfeng.json");
const plans = require("../site/data/zhengfeng-plan.json");
const fs = require("node:fs");
const xml = fs.readFileSync("evidence/client-resources/runtime-cache-google-20261031/assets/config/ExpeditionInfo.xml", "utf8");
const input = routeInputs(routes, plans);
for (const [i, row] of input.entries()) {
  assert.equal(row.length, 35);
  row.forEach((s, k) => {
    const level = xml.split(`<Level id="${100*i + k}"`)[1].split("</Level>")[0];
    assert.ok(level.includes(`star="${s.stars}" pp="1"`) && level.includes(`<Money value="${s.money}"`) && level.includes('<Token value="1"'));
    assert.ok(s.clean >= 0 && s.clean <= 100);
  });
}
const one = [[{stars: 3, money: 4, clean: 50}], [], []];
assert.deepEqual(planBudget(one, [0,0,0], 2), {stars:2.25, money:3, wins:0.75, first:0, path:[{i:0,start:1,end:1}]});
assert.equal(planBudget(input, [17,0,11], 7, "stars", 35, true).stars,21);
const recent = structuredClone(input);
recent[0][17].clean = 95.7;
recent[2][11].clean = 99.6;
for (let i = 0; i < 3; i++) {
  const solo = planBudget(recent.map((row,j) => i === j ? row : []), [17,0,11], 7);
  console.log("12/23", "魏蜀吳"[i], solo.stars.toFixed(2), solo.money.toFixed(2));
}
for (const [start, n] of [[[17,0,11],7], [[17,0,11],14], [[0,0,0],79], [[33,20,26],7]]) {
  for (const [metric, cap, ideal] of [["stars",35,true],["stars",35,false],["money",35,false],["stars",33,false]]) {
    const result = planBudget(input, start, n, metric, cap, ideal);
    console.log(start.join("/"),n,metric,cap,ideal?"全過":"試算", "魏蜀吳"[result.first],result.path.map(t=>"魏蜀吳"[t.i]+t.start+"-"+t.end).join(","),...[result.stars,result.money,result.wins].map(v=>v.toFixed(2)));
  }
}
