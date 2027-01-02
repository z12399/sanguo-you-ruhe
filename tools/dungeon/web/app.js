'use strict';
/* 探地牢助手的畫面。卡和銘文在程式裡用設定檔的簡體名當鍵，顯示一律繁體（D.cards[鍵].t）。所有文字都用 textContent 放進頁面。 */
let D = null, S = null, sigMain = '', sigSide = '', sigTop = '', polling = 0;
const U = { key: '', sel: [], q: '', chip: '', other: false, oi: '', oc: '', practice: localStorage.practice === '1', editor: false, table: false };
const $ = (s, r = document) => r.querySelector(s);

function h(tag, a, ...kids) {
  const e = document.createElement(tag);
  for (const k in a || {}) {
    if (k === 'on') for (const n in a.on) e.addEventListener(n, a.on[n]);
    else if (k === 'cls') e.className = a.cls; else if (k === 'style') e.style.cssText = a.style;
    else if (a[k] === true) e.setAttribute(k, ''); else if (a[k] !== false && a[k] != null) e.setAttribute(k, a[k]);
  }
  for (const k of kids.flat(3)) if (k != null && k !== false) e.append(k);
  return e;
}
const btn = (t, fn, cls = '', a = {}) => h('button', { type: 'button', cls: 'btn ' + cls, on: { click: fn }, ...a }, t);
const nm = c => D.cards[c]?.t || c, im = i => i ? (D.ins[i]?.t || i) : '';
const num2 = v => (Math.abs(v) < .005 ? 0 : v).toFixed(2);      /* 不要出現「-0.00」 */
const pct = (p, d = 0) => (100 * p).toFixed(p > .995 && p < 1 ? 1 : d) + '%';
const clsP = p => p >= .9 ? 'hi' : p >= .6 ? 'mid' : 'lo';

let tt = 0;
function toast(m) { const t = $('#toast'); t.textContent = m; t.className = 'on'; clearTimeout(tt); tt = setTimeout(() => t.className = '', 4200); }
async function get(p) { const r = await fetch(p); if (!r.ok) throw Error((await r.json()).error); return r.json(); }
async function act(o, quiet) {
  try {
    const r = await fetch('/api/do', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(o) }), j = await r.json();
    if (!r.ok) { if (!quiet) toast(j.error || '沒有成功'); return false; }
    S = j;
  } catch (e) { toast('程式沒有回應，請看黑色視窗是不是關掉了'); return false; }
  try { render(); } catch (e) { broken(e); }
  return true;
}
function broken(e) {                                            /* 資料拿到了、但畫不出來：和「連不上」分開說 */
  console.error(e); sigMain = ''; $('#main').querySelector('.lost') || $('#main').prepend(h('p', { cls: 'note lost' }, '畫面有一塊顯示不出來。請關掉黑色視窗、重新雙擊「探地牢助手.bat」，進度不會不見。'));
}
async function poll() {
  clearTimeout(polling);
  let ok = false;
  try {
    S = await get('/api/state'); ok = true; if (D.ver && S.ver && S.ver !== D.ver) return location.reload();      /* 程式重開過（可能更新了）：整頁重新載入 */
    if (S.job?.state === 'error' && S.job.error !== U.err) { U.err = S.job.error; toast(S.job.error); } render(); $('#top').classList.remove('off');
  } catch (e) { if (ok) broken(e); else  $('#main').querySelector('.lost') || $('#main').prepend(h('p', { cls: 'note lost' }, '連不上程式。請確認黑色視窗還開著，或重新雙擊「探地牢助手.bat」。')); sigMain = ''; }
  polling = setTimeout(poll, S?.job ? 900 : 2500);
}

/* ------------------------------------------------ 上方 */
function top_() {
  const p = S.phone, w = $('#top');
  w.replaceChildren(...[
    h('h1', {}, '探地牢助手'),
    S.phase === 'open20' ? h('span', { cls: 'stage' }, '開局選牌') : h('span', { cls: 'stage' }, `第 ${S.stage} 關`),
    h('span', { cls: 'fact' }, '重置剩 ', h('b', {}, S.left.reset), '　刷新剩 ', h('b', {}, S.left.refresh)),
    S.phase !== 'open20' && h('span', { cls: 'fact muted small' }, `我方 ${S.me} 級／敵方 ${S.foelv} 級／統率 ${S.cap}`),
    h('span', { cls: 'small ' + (p.ok === false || p.hard ? 'bad' : 'muted') }, p.ok === false ? p.why : p.level == null ? '手機連線中…' : `手機 ${p.level}%${p.plug ? '（充電中）' : '（沒插電）'}${p.why ? '　' + p.why : ''}`),
    h('span', { cls: 'right' }, btn('上一步', () => act({ act: 'undo' }), 's', { disabled: !S.undo || !!S.job }), btn('改持牌／關數', () => { U.editor = !U.editor; render(true); }, 's'),
      btn(U.practice ? '練習出題：開' : '練習出題：關', () => { U.practice = !U.practice; localStorage.practice = U.practice ? '1' : '0'; render(true); }, 's', { title: '照遊戲的規則隨機出題，先熟悉操作用' }),
      btn('新的一輪', () => { if (confirm('要清空這一輪、從開局 20 張重新開始嗎？舊的會另外留一份檔案。')) act({ act: 'new' }); }, 's'))].filter(Boolean));
}

/* ------------------------------------------------ 點選清單 */
const INI = {};
function match(n, q, D1) {
  if (!q) return true;
  const x = D1[n], py = x.py, a = (INI[n] ||= py.split(' ').map(s => s[0]).join('')); q = q.toLowerCase().replace(/\s/g, '');
  return x.t.includes(q) || n.includes(q) || py.replace(/ /g, '').startsWith(q) || a.startsWith(q);
}
function picker(title, tip, list, dict, max, go, min = max) {
  const isC = dict === D.cards, box = h('section', { cls: 'box' }), inp = h('input', { type: 'search', id: 'q', placeholder: isC ? '打卡名或拼音開頭，例：甘寧、gn，按 Enter 選第一個' : '打銘文名或拼音開頭，例：鬥魂、dh，按 Enter 選第一個', autocomplete: 'off' }), chips = h('div', { cls: 'row' }), pk = h('div', { cls: 'picked' }), body = h('div');
  const cs = isC ? ['魏', '蜀', '吳', '群'] : [...new Set(list.map(i => dict[i].tier))].sort().map(t => t + ' 階');
  const okc = n => !U.chip || (isC ? dict[n].c === U.chip : dict[n].tier + ' 階' === U.chip);
  const put = n => { U.sel = U.sel.includes(n) ? U.sel.filter(x => x !== n) : U.sel.length < max ? [...U.sel, n] : (toast(`最多 ${max} 個，先按掉一個`), U.sel); inp.value = U.q = ''; paint(); act({ act: 'opts', opts: U.sel }, true); inp.focus({ preventScroll: true }); };
  function paint() {
    const vis = list.filter(n => okc(n) && match(n, U.q, dict));
    pk.replaceChildren(h('b', {}, `已點 ${U.sel.length}／${max}`), ...U.sel.map(n => h('button', { type: 'button', title: '按一下取消', on: { click: () => put(n) } }, dict[n].t + ' ×')),
      btn('清除重點', () => { U.sel = []; paint(); act({ act: 'opts', opts: [] }, true); }, 's', { disabled: !U.sel.length }), btn('開始模擬', () => go(), 'go', { disabled: U.sel.length < min }));
    chips.replaceChildren(...cs.map(c => h('button', { type: 'button', cls: 'chip' + (U.chip === c ? ' on' : ''), 'aria-pressed': U.chip === c ? 'true' : 'false', on: { click: () => { U.chip = U.chip === c ? '' : c; paint(); } } }, c)));
    const g = {}; for (const n of vis) (g[isC ? dict[n].c || '其他' : dict[n].tier + ' 階'] ||= []).push(n);
    body.replaceChildren(...Object.keys(g).sort((a, b) => isC ? '魏蜀吳群其他'.indexOf(a) - '魏蜀吳群其他'.indexOf(b) : a < b ? -1 : 1).map(k => h('div', {}, h('div', { cls: 'grp' }, k), h('div', { cls: 'grid' }, g[k].sort((a, b) => isC ? 'SABCD'.indexOf(dict[a].r) - 'SABCD'.indexOf(dict[b].r) || (dict[a].py < dict[b].py ? -1 : 1) : 0).map(n =>
      h('button', { type: 'button', cls: 'it' + (U.sel.includes(n) ? ' on' : ''), 'aria-pressed': U.sel.includes(n) ? 'true' : 'false', title: isC ? dict[n].sk.map(s => `${s[0]}（${s[1]}）${s[2]}`).join('\n') : dict[n].tt, on: { click: () => put(n) } }, dict[n].t, h('small', {}, isC ? `${dict[n].r} 級・統率 ${dict[n].cost}` : dict[n].tt.replace(/^\[ (.+?) \]/, '$1・').slice(0, 16))))))));
    if (!vis.length) body.replaceChildren(h('p', { cls: 'muted' }, U.q ? `找不到「${U.q}」` : '沒有可以點的'));
  }
  inp.value = U.q; inp.addEventListener('input', () => { U.q = inp.value.trim(); paint(); });
  inp.addEventListener('keydown', e => {
    if (e.key === 'Enter') { e.preventDefault(); if (U.q) { const n = list.find(n => okc(n) && match(n, U.q, dict) && !U.sel.includes(n)); n ? put(n) : toast('找不到'); } else if (U.sel.length >= min) go(); }
    else if (e.key === 'Backspace' && !inp.value && U.sel.length) put(U.sel[U.sel.length - 1]);
  });
  box.append(h('h2', {}, title), h('p', { cls: 'muted small' }, tip), pk, h('div', { cls: 'find' }, inp, chips), U.practice ? btn('隨機出題（練習）', async () => { const r = await get('/api/practice'); U.sel = r.opts; paint(); act({ act: 'opts', opts: U.sel }, true); }, 's') : '', body); paint(); return box;
}

/* ------------------------------------------------ 計算中 */
function working(j) {
  const m = Math.floor(j.left / 60), s = j.left % 60;
  return h('section', { cls: 'box', id: 'job' }, h('h2', {}, j.title), h('p', { cls: 'small muted' }, S.phone.ok === false || S.phone.hard ? '等手機' : '手機正在模擬'), h('div', { cls: 'row', style: 'margin-top:10px' }, h('span', { cls: 'pct num' }, j.pct + '%'), h('span', {}, `第 ${j.step}／${j.steps} 步：${j.name}`)),
    h('div', { cls: 'bar', role: 'progressbar', 'aria-valuenow': j.pct, 'aria-valuemin': 0, 'aria-valuemax': 100 }, h('i', { style: `width:${j.pct}%` })),
    h('p', { cls: 'small muted num' }, `大約還要 ${m ? m + ' 分 ' : ''}${s} 秒　已經打了 ${(j.fights / 10000).toFixed(1)} 萬場`), S.phone.ok === false ? h('p', { cls: 'note' }, S.phone.why + '。計算停在這裡，接回去就會繼續。') : S.phone.hard && h('p', { cls: 'note' }, S.phone.why + '。'), j.best && h('p', { style: 'margin-top:8px' }, j.best),
    h('div', { cls: 'row end' }, btn(j.stopping ? '收尾中…' : '不等了，用目前最好的', () => act({ act: 'stop' }), '', { disabled: j.stopping })));
}

/* ------------------------------------------------ 結果 */
const foeUp = u => u?.length ? u.map(x => `${nm(D.foes[x[0]].name)} ${pct(x[2])}→${pct(x[3])}`).join('、') : '—';
function resIns(r) {
  const b = r.rows[0], no = r.skip, mx = Math.max(.01, ...r.rows.map(x => x.gain)), box = h('section', { cls: 'box' }, h('h2', {}, `第 ${S.stage} 關前：${no ? '這次可以不選' : '選這個銘文'}`)), free = no && r.rows.find(x => x.to && !x.old);
  if (!b.to) box.append(h('p', { cls: 'ans' }, '這五個都沒有卡可以裝'), h('p', {}, '上場的卡裝了會超過統率，沒上場的又沒有能裝的。'));
  else if (no) box.append(h('p', { cls: 'ans' }, '不用選'), h('p', {}, b.why + '。'), free ? h('p', { cls: 'small' }, `想選也可以：${im(free.ins)}裝在還沒有銘文的${nm(free.to)}，不會蓋掉東西。`) : '');
  else box.append(h('p', { cls: 'ans' }, '選 ', h('em', {}, im(b.ins)), '，裝在 ', h('em', {}, nm(b.to)), b.old ? h('span', { cls: 'small muted' }, b.lift != null ? `（${im(b.old)}的升級版）` : `（會蓋掉${im(b.old)}）`) : ''), h('p', {}, b.why), h('p', { cls: 'eff' }, `${im(b.ins)}：${D.ins[b.ins].tt}`));
  if (no) box.append(h('p', { cls: 'small muted' }, '遊戲裡要放棄：隨便點一個按確定，再按左上角的返回，會問要不要放棄這個銘文。'));
  const best = no ? free : b;
  box.append(h('div', { cls: 'scroll' }, h('table', {}, h('tr', {}, ['銘文', '裝在', '少用幾次', '幫最多的敵陣'].map(t => h('th', {}, t))), r.rows.map((x, k) => h('tr', { cls: k || no ? '' : 'best' }, h('td', { cls: 'nw', title: D.ins[x.ins].tt }, im(x.ins)), h('td', { cls: 'nw' }, x.to ? nm(x.to) : '不能裝', x.old ? h('small', { cls: 'muted', style: 'display:block' }, x.lift != null ? `${im(x.old)}的升級版` : `蓋掉${im(x.old)}`) : ''), h('td', { cls: 'num' }, h('span', { cls: 'meter', style: `width:${Math.max(0, 60 * x.gain / mx)}px` }), num2(x.gain)), h('td', { cls: 'small' }, foeUp(x.up)))))),
    foot(r), h('div', { cls: 'row end' }, no && btn('這次不選', () => act({ act: 'noins' }), 'go big'), best && btn(no ? `還是裝：${im(best.ins)}給${nm(best.to)}` : '照這個做了', () => act({ act: 'takeins', ins: best.ins, to: best.to }), no ? '' : 'go big'), btn('我選了別的', () => { U.other = !U.other; U.oi = ''; U.oc = ''; render(true); }), !no && btn('這次不選', () => act({ act: 'noins' })), again()));
  if (U.other) {
    const ok = c => !(D.ban[c] || []).includes(U.oi), have = S.owned;
    box.append(h('div', { cls: 'sub' }, '你選了哪個銘文？'), h('div', { cls: 'row' }, r.opts.map(i => h('button', { type: 'button', cls: 'chip' + (U.oi === i ? ' on' : ''), on: { click: () => { U.oi = i; render(true); } } }, im(i)))));
    if (U.oi) box.append(h('div', { cls: 'sub' }, '裝在哪張卡？'), h('div', { cls: 'grid' }, have.map(([c, i]) => h('button', { type: 'button', cls: 'it' + (U.oc === c ? ' on' : ''), disabled: !ok(c), on: { click: () => { U.oc = c; render(true); } } }, nm(c), h('small', {}, ok(c) ? (i ? '現在 ' + im(i) : '還沒有銘文') : '不能裝這個')))),
      h('div', { cls: 'row end' }, btn('記下來', () => act({ act: 'takeins', ins: U.oi, to: U.oc }), 'go', { disabled: !U.oc }), btn('沒有裝（放棄）', () => act({ act: 'takeins', ins: U.oi, to: null }))));
  }
  return box;
}
/* 第 51 關起：手機已經把全部銘文對現在的牌試過，只列用得到的，其他當作沒出現（使用者 2027-01-01 的想法） */
function quick(q) {
  const cut = .05, mx = Math.max(.01, ...q.rows.map(x => x[2])), good = q.rows.filter(x => x[2] >= cut || x[5]), so = q.rows.filter(x => x[2] < cut && !x[5]), rest = S.cand.filter(i => !q.rows.some(x => x[0] === i));
  const put = x => async () => { if (await act({ act: 'takeins', ins: x[0], to: x[1] })) toast(`記下來了：${im(x[0])}裝在${nm(x[1])}。按錯可以按「上一步」`); }, none = () => act({ act: 'noins' });
  const tab = (L, c) => h('table', {}, L.map(x => h('tr', {}, h('td', { title: D.ins[x[0]].tt }, h('b', { cls: 'nw' }, im(x[0])), h('small', { cls: 'muted', style: 'display:block' }, D.ins[x[0]].tt.replace(/^\[ (.+?) \]/, '$1・').slice(0, 26).replace(/[（，、；][^（）]*$/, m => m.length > 14 ? m : ''))), h('td', { cls: 'nw' }, '裝在', h('b', {}, nm(x[1])), x[3] ? h('small', { cls: 'muted', style: 'display:block' }, x[5] ? `${im(x[3])}升級` : `蓋掉${im(x[3])}`) : ''), h('td', { cls: 'num nw' }, h('span', { cls: 'meter', style: `width:${Math.max(3, 60 * x[2] / mx)}px` }), x[2].toFixed(2), h('small', { cls: 'muted', style: 'display:block' }, x[5] && x[2] < cut ? '升級版，沒有壞處' : x[4] > x[2] * .6 ? '後段會用到' : '眼前就有用')), h('td', { style: 'text-align:right' }, btn('裝好了', put(x), c)))));
  const box = h('section', { cls: 'box' }, h('h2', {}, `第 ${S.stage} 關前：銘文`), h('p', { cls: 'ans' }, good.length ? `有這 ${good.length} 個才選，沒有就不用選` : '這一關的銘文都不用選'),
    h('p', {}, good.length ? `會出現的 ${q.total} 個銘文，手機都對你現在的牌試過了。由上往下找，第一個出現在遊戲畫面上的就選它；五個都不在裡面就按「這次不選」。` : `會出現的 ${q.total} 個銘文，手機都對你現在的牌試過了，沒有一個明顯有用。`));
  if (q.wait.length) box.append(h('p', { cls: 'note' }, `${q.wait.map(nm).join('、')}剛換過，還在試能裝什麼（大約再幾秒，好了會自己補上來）。`));
  if (good.length) box.append(h('div', { cls: 'scroll' }, tab(good, 'go'))); box.append(h('div', { cls: 'row end' }, btn(good.length ? '五個都不在裡面，這次不選' : '這次不選', none, 'go big')));
  if (so.length) box.append(h('div', { cls: 'sub' }, `差一點點的 ${so.length} 個（想省事就當沒看到）`), h('div', { cls: 'scroll' }, tab(so, '')));
  box.append(h('p', { cls: 'small muted', style: 'margin-top:10px' }, '數字越大越有用：眼前這段路平均少用幾次重置或刷新，加上後段（第 120 關後）常不常這樣配。遊戲裡要放棄：隨便點一個按確定，再按左上角的返回，會問要不要放棄這個銘文。'),
    h('details', {}, h('summary', {}, `其他 ${rest.length} 個現在用不到，當作沒出現`), h('p', { cls: 'small' }, rest.map(im).join('、'))),
    h('div', { cls: 'row end' }, btn('我選了別的，或想點出來重算', () => { U.full = true; render(true); }, 's')));
  return box;
}
const scanning = q => h('p', { cls: 'note', id: 'scan' }, `手機正在把 ${q.total} 個銘文都試一遍，還剩 ${q.left} 個${S.bg.on && !S.bg.pause ? `（大約 ${Math.max(10, Math.round(q.left * 1.3 / 10) * 10)} 秒）` : '，但背景計算現在是停的'}。試完這裡會直接列出用得到的，不用點、也不用等。`);
const again = () => btn('再算一次', () => act({ act: 'calc' }), 's');
const foot = (r, own) => h('p', { cls: 'small muted', style: 'margin-top:8px' }, `算了 ${r.secs} 秒${r.early ? '（提早停）' : ''}；看第 ${r.span[0]}～${r.span[1]} 關，現有的牌平均勝率 ${pct(r.avg, 1)}。${own ? '' : '「少用幾次」是這段路平均少用掉的重置或刷新次數。'}`);
function chooser(opts, n, done) {                             /* 自己點 n 張 */
  const g = h('div', { cls: 'grid' }), b = h('div', { cls: 'row end' }), p = () => { g.replaceChildren(...opts.map(c => h('button', { type: 'button', cls: 'it' + (U.pick.includes(c) ? ' on' : ''), on: { click: () => { U.pick = U.pick.includes(c) ? U.pick.filter(x => x !== c) : U.pick.length < n ? [...U.pick, c] : U.pick; p(); } } }, nm(c), h('small', {}, `${D.cards[c].r} 級・統率 ${D.cards[c].cost}`)))); b.replaceChildren(btn(`記下來（${U.pick.length}／${n}）`, () => done(U.pick), 'go', { disabled: U.pick.length !== n })); };
  U.pick ||= []; p(); return h('div', {}, h('div', { cls: 'sub' }, `你拿了哪 ${n} 張？`), g, b);
}
function resCards(r) {
  const n = S.need[1], b = r.rows[0], mx = Math.max(.01, ...r.solo.map(x => x.near + x.late)), sq = r.rows.some(x => x.pool > 0), box = h('section', { cls: 'box' }, h('h2', {}, `第 ${S.stage} 關前：拿這 ${n} 張`), h('p', { cls: 'ans' }, '拿 ', b.cards.map((c, i) => [i ? '、' : '', h('em', {}, nm(c))])), h('p', {}, b.why));
  box.append(h('div', { cls: 'sub' }, n > 1 ? '兩張一起比' : `${r.opts.length} 張比較`), h('table', {}, h('tr', {}, ['', '少用幾次', '眼前', '後段', ...(sq ? ['擠卡池'] : []), '幫最多的敵陣'].map(t => h('th', {}, t))), r.rows.map((x, k) => h('tr', { cls: k ? '' : 'best' }, h('td', {}, x.cards.map(nm).join('、')), h('td', { cls: 'num' }, num2(x.gain)), h('td', { cls: 'num' }, num2(x.near)), h('td', { cls: 'num' }, num2(x.late)), sq && h('td', { cls: 'num' }, x.pool.toFixed(2)), h('td', { cls: 'small' }, foeUp(x.up))))), h('p', { cls: 'small muted', style: 'margin-top:8px' }, '「少用幾次」＝平均少用掉的重置或刷新次數：眼前這段路＋更後段' + (sq ? '＋擠卡池。拿過的卡不會再跳出來，所以戰力夠了就先拿走後面卡池也有的卡，池子變小，諸葛果、于吉這些要等的卡會早一點出現。' : '。')), foot(r, true),
    h('div', { cls: 'row end' }, btn('照這個拿了', () => act({ act: 'takecards', cards: b.cards }), 'go big'), btn('我拿了別的', () => { U.other = !U.other; U.pick = []; render(true); }), again()));
  if (U.other) box.append(chooser(r.opts, n, c => act({ act: 'takecards', cards: c }))); return box;
}
function resOpen(r) {
  const b = r.rows[0], box = h('section', { cls: 'box' }, h('h2', {}, '開局拿這 8 張'), h('p', { cls: 'ans' }, b.cards.map((c, i) => [i ? '、' : '', h('em', {}, nm(c))])), h('p', {}, b.why));
  box.append(h('p', { cls: 'small muted', style: 'margin-top:6px' }, '第 1 關前沒有銘文、也不知道會遇到誰，所以是對前 10 關可能出現的 10 組敵陣全部打過；「之後」是這些卡在第 11 關以後大約能省幾次重置或刷新；「擠卡池」是後面卡池也有的卡先拿走，要等的卡會早一點出現，大約再省幾次。'), h('div', { cls: 'sub' }, '前幾名比較'),
    h('table', {}, h('tr', {}, ['8 張', '前 10 關用掉', '之後省下', '擠卡池', '最難的敵陣'].map(t => h('th', {}, t))), r.rows.map((x, k) => h('tr', { cls: k ? '' : 'best' }, h('td', {}, x.cards.map(nm).join('、')), h('td', { cls: 'num' }, x.early.toFixed(2)), h('td', { cls: 'num' }, x.later.toFixed(2)), h('td', { cls: 'num' }, (x.pool ?? 0).toFixed(2)), h('td', { cls: 'small' }, x.foes.slice(0, 3).map(f => nm(D.foes[f[0]].name) + ' ' + pct(f[1])).join('、'))))),
    h('p', { cls: 'small muted', style: 'margin-top:8px' }, `算了 ${r.secs} 秒${r.early ? '（提早停）' : ''}`), h('div', { cls: 'row end' }, btn('照這個拿了', () => act({ act: 'take8', cards: b.cards }), 'go big'), btn('我拿了別的', () => { U.other = !U.other; U.pick = []; render(true); }), again()));
  if (U.other) box.append(chooser(r.opts, 8, c => act({ act: 'take8', cards: c }))); return box;
}

/* ------------------------------------------------ 敵陣 */
const foeCards = l => D.foes[l].slots.map(s => s.length === 1 ? nm(s[0]) : '隨機');
function foes() {
  const same = {}, box = h('section', { cls: 'box' }, h('h2', {}, `第 ${S.stage} 關：對面是誰？`), h('p', { cls: 'muted small' }, '進到關卡畫面，看上面的名字點一下就開始算。同名的看紅字那幾張卡分辨。', S.foes.some(l => D.foes[l].slots.some(s => s.length > 1)) ? '寫「隨機」的格子，遊戲裡是「？」，看不到是誰，助手會把可能的都算進去。' : '')), known = {};
  for (const s of S.route?.sections || []) for (const r of s.rows) known[r.lid] ??= r.at[0][1];
  for (const l of S.foes) (same[D.foes[l].name] ||= []).push(l);
  const q = h('input', { type: 'search', id: 'fq', placeholder: '打名字或拼音開頭', autocomplete: 'off', style: 'width:100%;max-width:320px' }), g = h('div', { cls: 'foes', style: 'margin-top:10px' });
  const pick = l => act({ act: 'foe', lid: l });
  const paint = () => g.replaceChildren(...S.foes.filter(l => { const n = D.foes[l].name, v = q.value.trim(); return !v || nm(n).includes(v) || (D.cards[n] && match(n, v, D.cards)); }).sort((a, b) => D.cards[D.foes[a].name]?.py < D.cards[D.foes[b].name]?.py ? -1 : 1).map(l => { const n = D.foes[l].name, tw = same[n].filter(x => x !== l), own = foeCards(l); return h('button', { type: 'button', cls: 'foe', on: { click: () => pick(l) } }, known[l] != null && h('span', { cls: 'p' }, `現有的牌約 ${pct(known[l])}`), h('b', {}, nm(n)), h('small', {}, own.map((c, i) => [i ? '、' : '', tw.length && c !== '隨機' && !tw.every(x => foeCards(x).includes(c)) ? h('mark', {}, c) : c]))); }));
  q.addEventListener('input', paint); q.addEventListener('keydown', e => { if (e.key === 'Enter') g.querySelector('button')?.click(); }); paint();
  box.append(h('div', { cls: 'row', style: 'margin-top:10px' }, q, U.practice && btn('隨機出題（練習）', async () => pick((await get('/api/practice')).lid), 's')), g); return box;
}

/* ------------------------------------------------ 陣容 */
function team(t) {
  const d = Object.fromEntries((t.diff || []).map(x => [x[0], x])), g = h('div', { cls: 'team' });
  for (let i = 0; i < 8; i++) {
    const c = t.team[i]; if (!c) { g.append(h('div', { cls: 'slot empty' }, h('div', { cls: 'no' }, i + 1), h('span', { cls: 'small muted' }, '不放'))); continue; }
    const k = d[i + 1] || []; g.append(h('div', { cls: 'slot ' + (S.last ? k[1] : '') }, h('div', { cls: 'no' }, h('span', {}, i + 1), S.last && k[1] !== 'same' ? h('span', { cls: 'tag' }, k[1] === 'new' ? '換上' : `從 ${k[2]} 移來`) : ''), h('b', {}, nm(c[0])), h('span', { cls: 'ins', title: c[1] ? D.ins[c[1]]?.tt : '' }, im(c[1]) || '　')));
  }
  return g;
}
function fight() {
  const r = S.rec && ['foe', 'fight', 'lost'].includes(S.rec.phase) ? S.rec : null, t = S.team, l = S.foe, box = h('section', { cls: 'box' });
  const off = (S.last?.team || []).map(x => x[0]).filter(c => !t.team.some(y => y[0] === c));
  box.append(h('h2', {}, `第 ${S.stage} 關 對 ${nm(D.foes[l].name)}`), h('p', { cls: 'small muted' }, '敵方：' + D.foes[l].slots.map((s, i) => s.length === 1 ? nm(s[0]) : S.slots?.[i] ? nm(s[D.foes[l].ids[i].indexOf(S.slots[i])]) : '隨機').join('、')),
    h('div', { cls: 'facts', style: 'margin-top:10px' }, h('span', {}, h('span', { cls: 'win num ' + clsP(t.p) }, pct(t.p, 1)), h('span', { cls: 'small muted' }, ' 勝率')), h('span', {}, '兵法 ', h('b', { style: 'font-size:20px' }, D.sid[t.sid]), h('span', { cls: 'small muted' }, '　按「智能施放」')), h('span', { cls: 'muted small num' }, `統率 ${t.cost}／${S.cap}`)), team(t), off.length ? h('p', { cls: 'small' }, '換下：' + off.map(nm).join('、')) : '');
  if (r?.why) box.append(h('p', { cls: 'small muted' }, '為什麼：' + r.why));
  const adv = advice(t.p); if (adv) box.append(h('p', { cls: 'note' }, adv));
  if (S.phase === 'lost') {
    const re = S.left.reset;
    box.append(h('div', { cls: 'note' }, h('b', {}, '輸了。'), re ? '遊戲規定輸了要先按「重置」才能再打，對手還是同一組。重置之後如果覺得太難，還可以在開打前按「刷新」換一組。' : h('b', { cls: 'bad' }, '免費重置用完了。遊戲的按鈕會變成「重玩」，要花金券，先停下來想一下。'),
      h('div', { cls: 'row', style: 'margin-top:8px' }, btn(`按了重置（剩 ${re}）`, () => act({ act: 'reset' }), 'go', { disabled: !re }))));
  } else box.append(h('div', { cls: 'row end' }, btn('打贏了', () => act({ act: 'win' }), 'go big'), btn('打輸了', () => act({ act: 'lose' }), 'big'), btn('再找 60 秒', () => act({ act: 'calc', more: 60 }), 's'), btn('不打，直接刷新', () => { if (confirm('刷新會用掉 1 次，換一組敵陣。確定在遊戲裡按了嗎？')) act({ act: 'refresh' }); }, 's', { disabled: !S.left.refresh })));
  if (r?.alt?.length) box.append(h('details', { style: 'margin-top:12px' }, h('summary', {}, '別的排法'), r.alt.map((a, k) => h('div', {}, h('div', { cls: 'row', style: 'margin-top:8px' }, h('b', { cls: 'num' }, pct(a.p, 1)), `兵法 ${D.sid[a.sid]}`, btn('改用這隊', () => act({ act: 'useteam', k: k + 1 }), 's')), h('p', { cls: 'small' }, a.team.map((x, i) => `${i + 1} ${nm(x[0])}${x[1] ? '［' + im(x[1]) + '］' : ''}`).join('　'))))));
  return box;
}
function advice(p) {                                          /* 後端照剩下的次數和之後每一關的勝率算好的：打、刷新各期望還能再過幾關 */
  const a = S.adv; if (!a || a.do !== 'refresh') return '';
  return `這組只有 ${pct(p)}，建議先不打、直接按「刷新」換一組` + (a.refresh - a.fight >= .1 ? `：刷新期望還能再過 ${a.refresh.toFixed(1)} 關，硬打是 ${a.fight.toFixed(1)} 關。` : '（兩種差不多，刷新稍好一點）。');
}

/* ------------------------------------------------ 後續規劃 */
function chart(R) {
  const C = R.curve; if (C.length < 3) return h('p', { cls: 'small muted' }, '後面的關卡手機還在背景算，等一下就會出現。');
  const box = h('div', { cls: 'viz', style: 'position:relative' }), W = 366, H = 170, L = 34, B = 24, T = 10, a = C[0][0], b = C[C.length - 1][0], lo = Math.min(.9, Math.floor(Math.min(...C.map(c => c[2])) * 10) / 10), x = s => L + (s - a) / Math.max(1, b - a) * (W - L - 10), y = p => T + (1 - p) / (1 - lo) * (H - T - B), NS = 'http://www.w3.org/2000/svg';
  const s = (t, o, tx) => { const e = document.createElementNS(NS, t); for (const k in o) e.setAttribute(k, o[k]); if (tx != null) e.textContent = tx; return e; }, v = s('svg', { viewBox: `0 0 ${W} ${H}`, width: '100%', role: 'img', 'aria-label': `第 ${a} 到 ${b} 關，現有的牌對每一關可能遇到的敵陣：平均勝率和最難那組的勝率`, tabindex: 0 });
  for (let i = 0; i <= 4; i++) { const p = lo + (1 - lo) * i / 4; v.append(s('line', { x1: L, x2: W - 10, y1: y(p), y2: y(p), stroke: 'var(--line)' }), s('text', { x: L - 5, y: y(p) + 4, 'text-anchor': 'end' }, Math.round(100 * p) + '%')); }
  for (const q of R.sections.slice(1)) if (q.a <= b) v.append(s('line', { x1: x(q.a), x2: x(q.a), y1: T, y2: H - B, stroke: 'var(--muted)', 'stroke-dasharray': '2 4' }));
  [...new Set([a, b, ...R.sections.slice(1).map(q => q.a)])].filter(q => q <= b).reduce((A, q) => A.every(z => Math.abs(x(q) - x(z)) > 26) ? [...A, q] : A, []).forEach(q => v.append(s('text', { x: x(q), y: H - 7, 'text-anchor': 'middle' }, q)));
  [[2, 'var(--s2)'], [1, 'var(--s1)']].forEach(([k, c]) => v.append(s('path', { d: C.map((r, i) => (i ? 'L' : 'M') + x(r[0]).toFixed(1) + ' ' + y(Math.max(lo, r[k])).toFixed(1)).join(''), fill: 'none', stroke: c, 'stroke-width': 2, 'stroke-linejoin': 'round' })));
  const cur = s('line', { y1: T, y2: H - B, stroke: 'var(--ink)', opacity: 0 }), tip = h('div', { cls: 'tip', hidden: true }); v.append(cur); let at = 0;
  const show = i => { at = Math.max(0, Math.min(C.length - 1, i)); const r = C[at]; cur.setAttribute('x1', x(r[0])); cur.setAttribute('x2', x(r[0])); cur.setAttribute('opacity', .5); tip.hidden = false; tip.replaceChildren(h('div', {}, `第 ${r[0]} 關`), h('div', {}, h('i', { style: 'background:var(--s1)' }), h('b', {}, pct(r[1], 1)), ' 平均'), h('div', {}, h('i', { style: 'background:var(--s2)' }), h('b', {}, pct(r[2])), ' 最難那組')); tip.style.left = Math.min(72, 100 * x(r[0]) / W) + '%'; };
  v.addEventListener('pointermove', e => { const q = v.getBoundingClientRect(); show(Math.round(((e.clientX - q.left) / q.width * W - L) / (W - L - 10) * (C.length - 1))); }); v.addEventListener('pointerleave', () => { cur.setAttribute('opacity', 0); tip.hidden = true; }); v.addEventListener('keydown', e => { if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); }); v.addEventListener('blur', () => tip.hidden = true);
  box.append(h('div', { cls: 'row small', style: 'gap:4px 14px' }, h('span', {}, h('i', { cls: 'key', style: 'background:var(--s1)' }), '平均勝率'), h('span', {}, h('i', { cls: 'key', style: 'background:var(--s2)' }), '最難那組敵陣')), v, tip); return box;
}
/* 第 101 關起每次選卡都從後段名單（pool 有 4 的那 106 張）拿，拿完遊戲就沒有牌可選、會卡住（使用者 2027-01-02 在第 406 關前遇到）。
   回傳 [名單還剩幾張, 最多打到第幾關]；第 101 關前還不知道會拿到什麼，第二個數字是「最少能打到」 */
function poolEnd() {
  const has = new Set(S.owned.map(o => o[0])), all = Object.keys(D.cards).filter(c => D.cards[c].pool?.includes(4)), left = all.filter(c => !has.has(c)).length, s = S.phase === 'card' ? S.stage : S.nextcard;
  return [left, s > 100 ? s + 5 * left - 1 : 400 + 5 * (has.size - all.length + left)];
}
function plan() {
  const R = S.route, box = h('section', { cls: 'box' }, h('h2', {}, '後續規劃'));
  if (!R) return box.append(h('p', { cls: 'small muted' }, '選完開局 8 張以後，這裡會列出後面每一段會遇到誰、現在打不打得過、還缺什麼。')), box;
  const A = R.sections[0], N = R.sections[1], rg = q => q.a === q.b ? `第 ${q.a} 關` : `第 ${q.a}${q.b > 9999 ? ' 關起' : `～${q.b} 關`}`, li2 = q => h('li', { cls: 'row', style: 'justify-content:space-between' }, h('b', {}, nm(q.name)), h('span', { cls: 'num' }, q.at.map(a => `第 ${a[0]} 關 ${pct(a[1])}`).join('　')));
  if (R.curve.length) {
    const c = R.curve[R.curve.length - 1], g = R.gift.map(x => [`過第 ${x[0]} 關（有獎勵）的機會約 `, h('b', { cls: 'num' }, pct(x[1])), '。']), m = R.miss.length;
    box.append(h('p', {}, `用現在的牌、剩 ${S.left.reset} 次重置和 ${S.left.refresh} 次刷新：`, R.mid ? ['大約一半的機會能撐過', h('b', {}, `第 ${R.mid} 關`), '。'] : [`過第 ${c[0]} 關的機會約 `, h('b', { cls: 'num' }, pct(c[3])), '。'], g),
      h('p', { cls: 'small muted' }, m ? `還有 ${m} 組敵陣沒算完（${R.miss.slice(0, 4).map(l => nm(D.foes[l].name)).join('、')}${m > 4 ? '…' : ''}），這個機會先不要太相信。` : '', S.stage <= 60 ? '前面牌會一直變強，實際會更好。' : ''));
  }
  const far = R.sections[2], see = far && R.curve.length && R.curve[R.curve.length - 1][0] >= far.a ? far : null;
  for (const [q, t] of [[A, '這一段'], [N, '下一段'], [see, '再下一段']]) if (q) {
    const [c, i] = q.more; box.append(h('h3', { cls: 'sub' }, `${t}：${rg(q)}，會遇到 ${q.n} 組敵陣`), h('p', { cls: 'small' }, !q.known ? '手機正在背景算。' : [q.known < q.n ? `已經算了 ${q.known} 組，` : '', `現在的牌平均 `, h('b', {}, pct(q.avg)), q.rows[0].p < .97 ? '，最難的是：' : '，每一組都很穩。', q !== A && (c || i) ? h('span', { cls: 'muted' }, `（打到那裡之前還會再拿 ${[c && c + ' 張卡', i && i + ' 個銘文'].filter(Boolean).join('、')}）`) : '']));
    if (q.known && q.rows[0].p < .97) box.append(h('ul', { cls: 'lst' }, q.rows.filter(r => r.p < .97).slice(0, q === A ? 5 : q === N ? 4 : 3).map(li2)));
  }
  box.append(h('h3', { cls: 'sub' }, '用現在的牌，往後每一關的勝率'), h('p', { cls: 'small muted' }, '只算手上現有的牌。之後還會再拿卡和銘文，實際會比這條線好；看哪一段先掉下來，就知道該先補什麼。'), chart(R));
  const [pl, pe] = poolEnd(); box.append(h('p', { cls: 'small muted' }, '卡池拿完以後，遊戲的選卡畫面沒有牌可以選，會卡住。', S.stage > 100 ? [`現在還剩 ${pl} 張，最多打到 `, h('b', {}, `第 ${pe} 關`), '。'] : ['照手上的牌，最少能打到 ', h('b', {}, `第 ${pe} 關`), '；第 100 關前每多拿一張後段不會再出現的卡，就多 5 關。']));
  const w = S.want || {}, row = (t, v, small) => h('li', { cls: 'row', style: 'justify-content:space-between;flex-wrap:nowrap' }, h('span', {}, t, h('small', { cls: 'muted' }, small)), h('b', { cls: 'num' }, v.toFixed(2)));      /* 和左邊選卡、選銘文同一套算法 */
  if (w.cards?.length) box.append(h('h3', { cls: 'sub' }, '選卡時最想要的'), h('p', { cls: 'small muted' }, '數字是大約能少用幾次重置或刷新。'), h('ul', { cls: 'lst' }, w.cards.map(([c, v, a, z]) => row(h('b', {}, nm(c)), v, a >= .005 ? `　眼前 ${a.toFixed(2)}、後段 ${z.toFixed(2)}` : '　後段才用到'))));
  if (w.ins?.length && S.phase !== 'ins') box.append(h('h3', { cls: 'sub' }, '下次選銘文最想要的'), h('ul', { cls: 'lst' }, w.ins.map(([i, c, g, old, , up]) => row([h('b', {}, im(i)), ' 給 ', h('b', {}, nm(c))], g, old ? (up ? `　${im(old)}升級` : `　蓋掉${im(old)}`) : ''))));
  const has = c => S.owned.some(o => o[0] === c);
  box.append(h('h3', { cls: 'sub' }, '第 120 關以後的主力卡'), h('p', { cls: 'small muted' }, '看到就優先考慮；綠底是已經有的。'), h('div', { cls: 'own' }, (D.key || []).map(([c, t]) => h('span', { cls: has(c) ? 'use' : '', title: t }, nm(c)))));
  box.append(h('p', { cls: 'small muted', style: 'margin-top:10px' }, S.bg.on ? (S.bg.pause ? '背景計算暫停：手機要先充電。' : '背景：' + (S.bg.doing || '待命')) : '背景計算已關掉。', ' ', btn(S.bg.on ? '關掉背景計算' : '打開背景計算', () => act({ act: 'bg', on: !S.bg.on }), 's'))); return box;
}
function side() {
  const used = new Set((S.team?.team || S.last?.team || []).map(x => x[0])), L = [...S.owned].sort((a, b) => used.has(b[0]) - used.has(a[0]) || (D.late[b[0]] || 0) - (D.late[a[0]] || 0)), K = { open: '開局', card: '選卡', ins: '銘文', fight: '打', reset: '重置', refresh: '刷新', skip: '略過' };
  $('#side').replaceChildren(plan(), S.owned.length ? h('section', { cls: 'box' }, h('h2', {}, `持牌 ${S.owned.length} 張`), h('p', { cls: 'small muted' }, '綠底是上場的。'), h('div', { cls: 'own' }, L.map(([c, i]) => h('span', { cls: used.has(c) ? 'use' : '', title: i ? D.ins[i]?.tt : '' }, nm(c), i ? h('i', {}, '［' + im(i) + '］') : '')))) : '',
    S.log.length ? h('section', { cls: 'box' }, h('h2', {}, `紀錄（贏了 ${S.wins} 關）`), h('ul', { cls: 'lst' }, [...S.log].reverse().map(e => h('li', {}, `${e.stage ? '第 ' + e.stage + ' 關 ' : ''}${K[e.kind]}：`, e.kind === 'fight' ? `${nm(D.foes[e.lid].name)} ${pct(e.p)} ${e.win ? '贏' : '輸'}` : e.cards ? e.cards.map(nm).join('、') : e.kind === 'ins' ? e.ins ? `${im(e.ins)}${e.to ? ' 給 ' + nm(e.to) : '（沒裝）'}` : '不選' : e.lid ? nm(D.foes[e.lid].name) : '')))) : '');
}

/* ------------------------------------------------ 改持牌 */
function editor() {
  const E = U.ed ||= { owned: S.owned.map(x => [...x]), stage: S.stage, reset: S.left.reset, refresh: S.left.refresh }, box = h('section', { cls: 'box' }, h('h2', {}, '改持牌／關數'), h('p', { cls: 'small muted' }, '點錯了、或中途才開始用，在這裡改。'));
  const num = (k, t) => h('label', {}, t + ' ', h('input', { type: 'number', id: 'e' + k, value: E[k], min: 0, style: 'width:90px', on: { input: e => E[k] = +e.target.value } })), dl = (id, o) => h('datalist', { id }, Object.keys(o).map(k => h('option', { value: o[k].t }))), back = (o, t) => Object.keys(o).find(k => o[k].t === t || k === t), rows = h('div', { cls: 'grid', style: 'grid-template-columns:repeat(auto-fill,minmax(250px,1fr))' });
  const paint = () => rows.replaceChildren(...E.owned.map((x, i) => h('div', { cls: 'row', style: 'flex-wrap:nowrap' }, h('b', { style: 'flex:0 0 74px' }, nm(x[0])), h('input', { list: 'dli', value: im(x[1]), placeholder: '沒有銘文', 'aria-label': nm(x[0]) + '的銘文', style: 'width:110px', on: { change: e => { const v = e.target.value.trim(), k = back(D.ins, v); if (v && !k) { toast('沒有這個銘文'); e.target.value = im(x[1]); } else x[1] = k || ''; } } }), btn('拿掉', () => { E.owned.splice(i, 1); paint(); }, 's'))));
  const add = h('input', { list: 'dlc', id: 'eadd', placeholder: '加一張卡：打名字按 Enter', on: { keydown: e => { if (e.key !== 'Enter') return; const k = back(D.cards, e.target.value.trim()); if (!k) return toast('沒有這張卡'); if (E.owned.some(x => x[0] === k)) return toast('已經有了'); E.owned.push([k, '']); e.target.value = ''; paint(); } } });
  paint(); box.append(h('div', { cls: 'row', style: 'margin:10px 0' }, num('stage', '現在第幾關'), num('reset', '重置剩'), num('refresh', '刷新剩')), rows, h('div', { cls: 'row', style: 'margin-top:8px' }, add), dl('dlc', D.cards), dl('dli', D.ins), h('div', { cls: 'row end' }, btn('存起來', async () => { const o = { act: 'edit', owned: E.owned, left: { reset: E.reset, refresh: E.refresh } }; if (E.stage !== S.stage) o.stage = E.stage; if (await act(o)) { U.editor = false; U.ed = null; render(true); } }, 'go'), btn('不改了', () => { U.editor = false; U.ed = null; render(true); }))); return box;
}

/* ------------------------------------------------ 主畫面 */
function steps() {
  if (S.phase === 'open20') return ''; const L = [S.stage === 1 ? null : (S.stage - 1) % 5 ? '選銘文' : '選卡', '看對面是誰', '照隊形排、打'].filter(Boolean), at = { card: 0, ins: 0, foe: 1, fight: 2, lost: 2 }[S.phase] - (S.stage === 1);
  return h('div', { cls: 'steps' }, L.map((t, i) => h('span', { cls: i === at ? 'on' : i < at ? 'done' : '' }, t)), S.nextcard > S.stage && h('span', { style: 'background:none' }, `下次選卡在第 ${S.nextcard} 關前`));
}
function main(up) {
  const m = $('#main'), j = S.job, k = [], go = () => act({ act: 'calc' }), nc = S.need[0]; k.push(steps());
  if (S.warn) k.push(h('p', { cls: 'note' }, S.warn));
  if (U.editor && !j) k.push(editor());
  if (j && j.state === 'run') k.push(working(j)); else {
    if (j?.state === 'error') k.push(h('p', { cls: 'note' }, j.error));
    if (S.stage === 51 && ['card', 'ins'].includes(S.phase)) k.push(h('p', { cls: 'note' }, '第 50 關打完了。再往下要先在遊戲裡付 1 張金券的門票，要不要付由你決定。'));
    const r = S.rec; if (S.phase === 'fight' || S.phase === 'lost') k.push(fight());
    else if (r && S.phase === 'open20') k.push(resOpen(r)); else if (r && S.phase === 'ins') k.push(resIns(r)); else if (r && S.phase === 'card') k.push(resCards(r));
    if (S.phase === 'foe') k.push(foes());
    if (S.phase === 'open20') k.push(picker(r ? '重點 20 張' : '點出遊戲給的 20 張卡', '遊戲畫面上看到哪 20 張就點哪 20 張，順序沒關係。', S.cand, D.cards, 20, go));
    if (S.phase === 'card' && nc <= S.need[1]) k.push(h('section', { cls: 'box' }, h('h2', {}, `第 ${S.stage} 關前選卡`), h('p', { cls: 'ans' }, nc ? ['拿 ', S.cand.map((c, i) => [i ? '、' : '', h('em', {}, nm(c))])] : '卡池的卡都拿完了'), h('p', {}, nc ? '這一段卡池只剩這幾張，不用比。' : `遊戲這裡沒有牌可以選，會卡住，這一輪就到第 ${S.stage - 1} 關。`), h('div', { cls: 'row end' }, nc ? btn('拿了', () => act({ act: 'takecards', cards: S.cand }), 'go big') : btn('遊戲還能往下走，看對手', () => act({ act: 'skip' }), 's'))));
    else if (S.phase === 'card') k.push(picker(`第 ${S.stage} 關前選卡：點出 ${nc} 張候選`, `畫面上的 ${nc} 張都點完再開始。已經有的卡不會出現在這裡。${nc < 5 ? '卡池只剩這麼多，遊戲也只會給這幾張。' : ''}`, S.cand, D.cards, nc, go));
    if (S.phase === 'ins') {
      const q = S.scan; if (q?.left && !r) k.push(scanning(q)); if (q && !q.left && U.full && !r) k.push(h('div', { cls: 'row' }, btn('回到用得到的銘文清單', () => { U.full = false; U.sel = []; render(true); }, 's')));
      if (q && !q.left && !U.full && !r) k.push(quick(q)); else k.push(picker(`第 ${S.stage} 關前選銘文：點出 5 個候選`, q ? '確定沒用的可以不點，點 1 個以上就能開始。' : '畫面上的 5 個銘文都點完再開始。', S.cand, D.ins, 5, go, q ? 1 : 5));
    }
    if (['card', 'ins'].includes(S.phase) && !r && !(S.phase === 'card' && !nc) && !(S.phase === 'ins' && S.scan && !S.scan.left && !U.full)) k.push(h('p', { cls: 'small muted' }, S.phase === 'ins' ? '看了就知道用不到、不想選，或是已經在遊戲裡選完、不想補登？' : '這一步已經在遊戲裡選完、不想補登？', btn('略過這一步', () => act({ act: 'skip' }), 's')));
  }
  const y = up ? 0 : scrollY; m.replaceChildren(...k.filter(Boolean)); scrollTo(0, y); if (!j && $('#q') && !S.rec && matchMedia('(pointer:fine)').matches) $('#q').focus({ preventScroll: true });
}
function render(force) {
  if (!D || !S) return; const key = S.phase + S.stage; if (U.key !== key) { Object.assign(U, { key, sel: [...S.opts], q: '', chip: '', other: false, pick: [], full: false }); if (sigMain) scrollTo(0, 0); }
  if (!force && U.sel.length === 0 && S.opts.length) U.sel = [...S.opts];
  if (S.scan?.left && U.sel.length) U.full = true;      /* 還沒試完就已經開始點了：照點的算，不要中途換畫面 */
  const doing = S.job?.state === 'run' ? 'job' : S.scan && !S.scan.left && !U.full ? 'list' : '', up = U.doing != null && (doing !== U.doing && (doing === 'job' || U.doing === 'job' || doing === 'list')); U.doing = doing;      /* 開始算、算完、用得到的清單出來時，主要內容換了，把畫面帶回最上面（使用者 2027-01-01） */
  const j = S.job, a = JSON.stringify([S.phase, S.stage, S.rec && [S.rec.secs, S.rec.opts], S.team, S.left, S.owned.length, j?.state === 'run' ? [j.title] : j?.state, U.practice, S.cand.length, S.adv, S.warn, S.scan && [!S.scan.left, S.scan.rows, S.scan.wait, U.full]]), b = JSON.stringify([S.route, S.owned, S.log, S.bg.on, S.bg.pause, S.bg.doing, S.team?.team]), c = JSON.stringify([S.stage, S.left, S.phone, S.undo, !!j, U.practice, S.phase]);
  if (force || c !== sigTop) { sigTop = c; top_(); }
  if (force || a !== sigMain || up) { sigMain = a; main(up); } else if (j?.state === 'run') $('#job')?.replaceWith(working(j)); else if (S.scan?.left) $('#scan')?.replaceWith(scanning(S.scan));
  if (b !== sigSide) { sigSide = b; const o = [...document.querySelectorAll('#side details[open]')].length; side(); }
}
(async () => { for (;;) try { D = await get('/api/boot'); break; } catch (e) { $('#main').textContent = '等程式啟動…'; await new Promise(r => setTimeout(r, 1500)); } poll(); })();
