// 固定精力內，成功前進一關、重試回到原狀。只用網站既有勝且無陣亡率。
// 依期望星數或元寶排序，同分才看另一項。每個狀態都可重新選路。
function planBudget(plans, start, energy, priority = "stars", cap = 35, perfect = false) {
  const memo = new Map();
  const empty = { stars: 0, money: 0, wins: 0, first: -1 };
  const secondary = priority === "stars" ? "money" : "stars";
  function solve(a, b, c, n) {
    if (!n || Math.min(a, b, c) >= cap) return empty;
    const key = ((n * 36 + a) * 36 + b) * 36 + c;
    if (memo.has(key)) return memo.get(key);
    const done = [a, b, c];
    let best = empty;
    for (let i = 0; i < 3; i++) {
      const k = done[i];
      const step = plans[i][k];
      if (k >= cap || !step) continue;
      const p = perfect ? 1 : step.clean / 100;
      if (!(p > 0 && p <= 1)) continue;
      const miss = p === 1 ? empty : solve(a, b, c, n - 1);
      done[i]++;
      const pass = solve(...done, n - 1);
      done[i]--;
      const choice = { first: i };
      for (const metric of ["stars", "money", "wins"]) {
        const gain = metric === "wins" ? 1 : step[metric];
        choice[metric] = p * (gain + pass[metric]) + (1 - p) * miss[metric];
      }
      const d = choice[priority] - best[priority];
      if (d > 1e-9 || (Math.abs(d) <= 1e-9 && choice[secondary] > best[secondary] + 1e-9)) best = choice;
    }
    memo.set(key, best);
    return best;
  }
  const result = solve(...start, energy);
  const path = [];
  const done = [...start];
  for (let n = energy; n; n--) {
    const i = solve(...done, n).first;
    if (i < 0) break;
    const stage = ++done[i];
    const last = path[path.length - 1];
    if (last?.i === i) last.end = stage;
    else path.push({ i, start: stage, end: stage });
  }
  return { ...result, path };
}

function routeInputs(routes, plans) {
  return routes.map(r => {
    const plan = plans.find(p => p.route === r.name);
    return plan.stages.slice(0, 35).map(s => {
      const stage = r.stages[s.stage - 1];
      // ExpeditionInfo.xml，三線第 1～35 關的 Money 欄相同。
      const money = s.stage <= 10 ? 3 : s.stage <= 20 ? 4 : s.stage <= 30 ? 5 : s.stage <= 33 ? 10 : 20;
      return { stars: stage.star, money, clean: s.clean };
    });
  });
}

if (typeof module !== "undefined") module.exports = { planBudget, routeInputs };
