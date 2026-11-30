/* 新模块功能自测：申论 / 考研英语 / 动态出题（不进入正式 tests，只用于本次验收） */
const fs = require('fs');
const vm = require('vm');

const htmlPath = process.argv[2];
const html = fs.readFileSync(htmlPath, 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const src = scripts[scripts.length - 1];

function El(id) {
  const cls = new Set();
  return {
    id, innerHTML: '', textContent: '', value: '', disabled: false,
    dataset: {}, style: {}, children: [], scrollTop: 0,
    classList: {
      add(...a) { a.forEach(x => cls.add(x)); },
      remove(...a) { a.forEach(x => cls.delete(x)); },
      toggle(c, f) { if (f === undefined) f = !cls.has(c); f ? cls.add(c) : cls.delete(c); return f; },
      contains(c) { return cls.has(c); }
    },
    _cls: cls,
    querySelectorAll() { return []; },
    querySelector() { return null; },
    addEventListener() {}, removeEventListener() {},
    appendChild(c) { this.children.push(c); return c; },
    removeChild() {}, remove() {}, focus() {}, select() {}, click() {},
    insertAdjacentHTML() {}, setAttribute() {},
    getAttribute() { return null; },
    getBoundingClientRect() { return { top: 0, left: 0, width: 100, height: 100 }; },
    scrollIntoView() {}
  };
}
const store = {};
const doc = {
  getElementById(id) { return store[id] || (store[id] = El(id)); },
  createElement(tag) { return El(tag); },
  querySelectorAll() { return []; },
  addEventListener() {},
  body: El('body'),
  documentElement: El('html'),
  execCommand() { return true; }
};
const sandbox = {
  console, setTimeout, clearTimeout, setInterval: () => 0, clearInterval() {},
  document: doc,
  window: { scrollTo() {}, addEventListener() {}, speechSynthesis: null, print() {} },
  localStorage: {
    _d: {},
    getItem(k) { return this._d[k] || null; },
    setItem(k, v) { this._d[k] = String(v); },
    removeItem(k) { delete this._d[k]; }
  },
  navigator: { clipboard: null },
  URL: { createObjectURL() { return 'blob:test'; }, revokeObjectURL() {} },
  Blob: class { constructor(a, o) { this.parts = a; this.opts = o; } },
  location: { search: '', href: 'file:///test.html' },
  performance: { now: () => Date.now() },
  requestAnimationFrame: f => setTimeout(f, 0),
  URLSearchParams,
  Math, JSON, Date, Number, String, Array, Object, RegExp, Set, Map, Promise, Error
};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);

const exportLine = '\n;globalThis.__x={GS_ITEMS,GS,gsGrade,gsFillDemo,gsSubmit,gsRenderResult,gsLoad_records,'
  + 'EN,EN_READ,EN_TRANS,EN_WRITE,EN_WORDS,renderEn,enTab,enPick,enReadSubmit,enReadScore,enDeckNew,enDeckFlip,enDeckMark,enDeckScore,enDeckRetry,'
  + 'enWriteSubmit,enWriteChecks,enTransSubmit,enLoad_records,'
  + 'pickOpener,roleVariants,buildCustomSeeds,QH,xbandHtml,injectCrossBands,JDS,makeCustomJD,renderGs};';
vm.runInContext(src + exportLine, sandbox, { filename: 'v3.js' });
const g = sandbox.__x;

let pass = 0, fail = 0;
function ok(name, cond, extra) {
  if (cond) { pass++; console.log('  \u2713 ' + name); }
  else { fail++; console.log('  \u2717 ' + name + (extra !== undefined ? (' -> ' + extra) : '')); }
}

console.log('\n[1] 申论页');
g.renderGs();
ok('渲染出标题', String(store['gsTitle'].textContent || '').length > 3, store['gsTitle'].textContent);
ok('渲染出材料', store['gsMat'].innerHTML.length > 300, store['gsMat'].innerHTML.length);
ok('渲染出题干', store['gsAsk'].innerHTML.indexOf('不超过') >= 0);
ok('侧栏套题 >= 6', (store['gsList'].innerHTML.match(/gsitem/g) || []).length >= 6);
ok('评分口径有四项', ['要点覆盖', '结构', '字数', '语言'].every(k => store['gsRubric'].innerHTML.indexOf(k) >= 0));
const it = g.GS_ITEMS[0];
const demo = '一是权责不清，事项下沉但权限没有同步下放，街道成了中转站。二是事项过多，一年承接一百六十多项。'
  + '三是人手不足，七个人服务一点二万人。四是台账重复，同一组数据要报三次。五是考核留痕，检查前集中补台账。'
  + '综上，基层负担重、群众办事慢。';
const gr = g.gsGrade(it, demo);
ok('评分给出总分', gr.total > 0 && gr.total <= 100, gr.total);
ok('命中 >=3 个采分点', gr.hit.length >= 3, gr.hit.join('/'));
ok('漏点被列出', gr.miss.length >= 1, gr.miss.join('/'));
g.gsFillDemo(); g.gsSubmit();
ok('提交后落盘记录', g.gsLoad_records().length === 1, g.gsLoad_records().length);
ok('结果卡有分数', store['gsRes'].innerHTML.indexOf('分') >= 0 && store['gsRes'].innerHTML.indexOf('undefined') < 0);

console.log('\n[2] 考研英语页');
g.renderEn();
ok('默认阅读页有正文', store['enMain'].innerHTML.indexOf('office workers') >= 0);
ok('侧栏生词 >= 6', (store['enGloss'].innerHTML.match(/Georgia/g) || []).length >= 6);
['trans', 'write', 'word'].forEach(t => {
  g.enTab(t);
  ok('切到 ' + t + ' 有内容', store['enMain'].innerHTML.length > 400, store['enMain'].innerHTML.length);
});
g.enTab('read');
const p = g.EN_READ[0];
p.qs.forEach((q, i) => g.enPick(i, q.a));
ok('全对得 100', g.enReadScore() === 100, g.enReadScore());
g.enReadSubmit();
ok('阅读记录落盘', g.enLoad_records().some(r => r.mode === 'read' && r.score === 100));
ok('解析已展开', store['enMain'].innerHTML.indexOf('定位：') >= 0);
g.enTab('trans');
g.EN.trText = '把学习视为人生的一个阶段，而不是贯穿一生的活动。在知识变化缓慢的年代，一次培训足以支撑四十年职业生涯。但这一假设已不再成立。';
g.enTransSubmit();
ok('翻译给要点命中', store['enMain'].innerHTML.indexOf('要点命中') >= 0);
g.enTab('word');
ok('闪卡正面是单词', store['enMain'].innerHTML.indexOf('class="vface vfront"') >= 0 && store['enMain'].innerHTML.indexOf('点卡片翻面看释义') >= 0);
ok('闪卡背面有释义与例句', store['enMain'].innerHTML.indexOf('class="vface vback"') >= 0 && store['enMain'].innerHTML.indexOf('class="ex"') >= 0);
g.enDeckFlip();
ok('翻面后卡片带 on', /class="vcard on"/.test(store['enMain'].innerHTML) || g.EN.deck.flip === true);
g.EN.deck.q.slice().forEach(() => g.enDeckMark(true));
ok('全认识 100', g.enLoad_records().some(r => r.mode === 'word' && r.score === 100));
ok('结算页出现只练待复习以外的按钮', store['enMain'].innerHTML.indexOf('换一组 12 张') >= 0);

console.log('\n[3] 动态出题');
const fe = g.JDS.find(j => j.id === 'fe');
const vars = g.roleVariants(fe);
ok('前端变体 >= 6 题', vars.length >= 6, vars.length);
ok('变体无占位符', vars.every(v => v.q.indexOf('{K}') < 0));
ok('变体都带维度', vars.every(v => v.dim && v.tag));
const fin = g.JDS.find(j => j.id === 'fin');
ok('财务变体走业务模板', g.roleVariants(fin).some(v => /结果|指标|部门/.test(v.q)));
ok('技术岗变体走技术模板', vars.some(v => /排查|指标|新人/.test(v.q)));
const o1 = g.pickOpener(fe), o2 = g.pickOpener(fe);
ok('开场题存在', !!o1.q && o1.tag !== '反问');
g.QH.note('fe', [o1.q]);
ok('问过的题被记住', g.QH.has('fe', o1.q) === true);
ok('跨场去重表可用', typeof g.QH.count('fe') === 'number');

console.log('\n[4] 自定义岗位按 JD 出题');
const jdText = '岗位职责：负责预算编制、成本分析与毛利拆解；熟练使用 Excel 与 ERP，输出经营分析报告。任职要求：财务、会计相关专业，三年以上制造业成本经验。';
const cj = g.makeCustomJD('成本会计', jdText);
ok('题量 >= 8', cj.seeds.length >= 8, cj.seeds.length);
ok('题目含 JD 关键词', cj.seeds.some(s => /预算|成本|ERP|报表|分析/.test(s.q)), cj.seeds.map(s => s.q).slice(0, 3).join(' | '));
ok('没有通用题占满', cj.seeds.filter(s => /预算|成本|ERP|报表|分析/.test(s.q)).length >= 3);
const cj2 = g.makeCustomJD('宠物殡葬师');
ok('无 JD 时仍 >= 8 题', cj2.seeds.length >= 8, cj2.seeds.length);

console.log('\n[5] 页脚带');
const band = g.xbandHtml('iv');
ok('三个入口', (band.match(/xcard/g) || []).length === 3, band.length);
ok('不含当前赛道', band.indexOf('模拟面试') < 0);
try { g.injectCrossBands(); ok('注入不报错', true) } catch (e) { ok('注入不报错', false, e.message) }

console.log('\n结果：' + pass + ' 通过 / ' + fail + ' 失败');
process.exit(fail ? 1 : 0);
