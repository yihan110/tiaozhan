/**
 * 学无止境 ENDLESS · 冒烟测试
 * 用法：node tests/smoke.js
 *
 * 做法：从单文件 HTML 中抽出 <script>，在最小 DOM 桩里跑一遍核心链路
 *      （岗位识别 → 完整面试 → 评分 → Markdown/HTML 导出 → 再来一场）。
 * 目的：改了引擎或数据后，30 秒内知道有没有把主流程改坏。
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const htmlPath = path.join(__dirname, '..', '学无止境-AI面试陪练官.html');
const html = fs.readFileSync(htmlPath, 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
if (!scripts.length) { console.error('没找到 <script>'); process.exit(1); }
const src = scripts[scripts.length - 1];

/* ---------- 最小 DOM 桩 ---------- */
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
    getBoundingClientRect() { return { top: 0, left: 0, width: 100, height: 100 }; }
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
  console, setTimeout, clearTimeout, setInterval, clearInterval,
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

const exportLine = '\n;globalThis.__api={JDS,CATS,S,pickJD,matchJD,makeCustomJD,sampleJDOf,'
  + 'startInterview,submitAnswer,buildMarkdown,buildReportHTML,doDownload,openExport,closeExport,'
  + 'loadRuns,runsOf,restartInterview,fixAsr,sealSeg,scoreFluency,renderJobBar,camSummary,renderPerf,summarize,extractJdTerms,'
  + 'CAM,camOn,camAlive,camSummary,startCam,stopCam,finishCam,pauseCam,resumeCam,renderReplay,playReplay,'
  + 'ensureMic,ensureCam,micLive,camLive,stopMicMeter,releaseMic,releaseCam,DEV,renderDevChips,probeDevices,localUrl,grantDevices,'
  + 'renderHome,renderBank,renderArchive,renderSettings,statsOf,dimAvg,streakDays,allRuns,todayQ,caps,DIMK,'
  + 'practiceThis,quickStart,exportAllRuns,doImport,doClearRuns,pickBankJd,toggleBankQ,bankState,setHistFilter,go,SCREENS,PERSONAS,PERSONA_ORDER,personaOf,avatarHTML,hintFor,skeletonOf,starOf,loadWeak,addWeak,weakOf,weakTop,clearWeak,heroCardHTML,buildShareCanvas,practiceWeak,SKEL,ivVerdictHTML,miniBust,renderIvRow,IV_ORDER,TRACKS,GRADS,GOVS,TRACK_CATS,bankOf,bank,catsOf,setTrack,trackOf,roleOf,openOf,commonOf,typeTagOf,QH,pickOpener,renderFrameBar,hintOf,probeOf,pickAutoAnswer,updateStarBoxes,restructure,segHtml,verdictOf,EN_WORDS,EN,enDeckNew,enDeckFlip,enDeckMark,enDeckPrev,enDeckRetry,enDeckScore,enWordHtml,enLoad_records,EN_CONFUSE,enDeckChips,enDeckJump,enSpeak,enConfuseHtml};';
vm.runInContext(src + exportLine, sandbox, { filename: 'kaikou.js' });
const g = sandbox.__api;

let pass = 0, fail = 0;
function ok(name, cond, extra) {
  if (cond) { pass++; console.log('  \u2713 ' + name); }
  else { fail++; console.log('  \u2717 ' + name + (extra !== undefined ? (' -> ' + extra) : '')); }
}

console.log('\n[1] 岗位库');
ok('岗位数 >= 24', g.JDS.length >= 24, g.JDS.length);
ok('每个岗位都有分类', g.JDS.every(j => j.cat && j.cat !== 'undefined'));
ok('每个岗位 >= 8 题', g.JDS.every(j => j.seeds.length >= 8), g.JDS.map(j => j.id + ':' + j.seeds.length).join(' '));
ok('每个岗位 5 维', g.JDS.every(j => j.dims.length === 5));
ok('每题有 dim / tag', g.JDS.every(j => j.seeds.every(s => s.q && s.dim && s.tag)));
ok('每个岗位都有搜索别名', g.JDS.every(j => j.alias.length > 0));

console.log('\n[2] 岗位识别');
ok('后端 JD -> be', g.pickJD('熟悉 Java、Spring、MySQL 索引与 Redis 缓存').id === 'be');
ok('游戏策划 -> game', g.pickJD('负责玩法设计、数值平衡与关卡体验').id === 'game');
ok('财务 -> fin', g.pickJD('负责预算编制、成本分析与毛利拆解').id === 'fin');
ok('空文本有回退', !!g.pickJD('').id);
ok('自定义岗位可创建', g.makeCustomJD('宠物殡葬师').seeds.length >= 8);

console.log('\n[3] 搜索匹配');
ok('搜"测试"命中 qa', g.JDS.filter(j => g.matchJD(j, '测试')).some(j => j.id === 'qa'));
ok('搜"算法"命中 algo', g.JDS.filter(j => g.matchJD(j, '算法')).some(j => j.id === 'algo'));
ok('搜"k8s"命中 sre', g.JDS.filter(j => g.matchJD(j, 'k8s')).some(j => j.id === 'sre'));
ok('搜不存在的词返回空', g.JDS.filter(j => g.matchJD(j, '占星师')).length === 0);

(async () => {
  console.log('\n[4] 完整面试链路');
  await g.startInterview();
  ok('开局有第一题', !!g.S.current);
  const ans = '当时我在实习团队负责校园二手小程序，目标是把首屏压到 1.5 秒以内。我先用 Performance 抓了一遍，'
    + '发现三个没用到的组件库和 6 张大图，于是做了三步：图片转 webp 加懒加载、组件库按需引入、三个接口合并。'
    + '最后首屏从 3.2 秒降到 1.1 秒，转化率提升 12%。';
  for (let i = 0; i < 5; i++) {
    if (!g.S.current || g.S.rounds.length >= g.S.count) break;
    g.S.current.startAt = Date.now() - 40000;
    store['ansBox'].value = ans;
    await g.submitAnswer();
    await new Promise(r => setTimeout(r, 900));
  }
  await new Promise(r => setTimeout(r, 700));
  ok('产生了轮次', g.S.rounds.length > 0, g.S.rounds.length);
  ok('得分是数字', typeof g.S.finalScore === 'number', g.S.finalScore);
  ok('五维已算出', !!g.S.dims);

  console.log('\n[5] 复盘导出');
  const md = g.buildMarkdown();
  ok('Markdown 非空', md.length > 500, md.length);
  ok('含岗位名', md.indexOf(g.S.jd.name) >= 0);
  ok('含五维', md.indexOf('结构完整') >= 0 && md.indexOf('思考深度') >= 0);
  ok('无 undefined', md.indexOf('undefined') < 0);
  const h = g.buildReportHTML();
  ok('HTML 报告完整', h.indexOf('<!DOCTYPE html>') === 0 && h.indexOf('</html>') > 0);
  ok('HTML 无 undefined / NaN', h.indexOf('undefined') < 0 && h.indexOf('NaN') < 0);

  let clicked = null, downloaded = null;
  const create = doc.createElement.bind(doc);
  doc.createElement = tag => {
    const el = create(tag);
    if (tag === 'a') el.click = () => { clicked = true; downloaded = el.download; };
    return el;
  };
  g.doDownload('md');
  ok('触发 .md 下载', clicked === true && /\.md$/.test(downloaded || ''), downloaded);
  clicked = null; downloaded = null;
  g.doDownload('html');
  ok('触发 .html 下载', clicked === true && /\.html$/.test(downloaded || ''), downloaded);
  ok('文件名无非法字符', !/[\\/:*?"<>|]/.test(downloaded || ''));
  g.openExport();
  ok('导出面板有内容', store['expPre'].textContent.length > 500);
  ok('导出面板可打开', store['expMask']._cls.has('on'));
  g.closeExport();
  ok('导出面板可关闭', !store['expMask']._cls.has('on'));

  console.log('\n[6] 再来一场');
  g.S.jd = g.JDS.find(j => j.id === 'be');
  g.S.jdText = g.sampleJDOf(g.S.jd);
  g.S.count = 3;
  await g.startInterview();
  ok('轮次清零', g.S.rounds.length === 0);
  ok('分数清零', g.S.finalScore === 0);
  ok('重新有第一题', !!g.S.current);
  ok('题量按配置', g.S.count === 3);
  ok('历史已落盘', g.loadRuns().length >= 1, g.loadRuns().length);

  console.log('\n[7] JD 模板');
  const bad = g.JDS.filter(j => { const t = g.sampleJDOf(j); return !t || t.length < 40 || t.indexOf('undefined') >= 0; });
  ok('全部岗位都能生成 JD', bad.length === 0, bad.map(j => j.id).join(','));

  console.log('\n[8] 语音识别后处理');
  const fixed = g.fixAsr('我们这个季度的指表提升了很多，然后然后刘存也涨了');
  ok('纠正常见同音错字', /指标/.test(fixed) && /留存/.test(fixed), fixed);
  ok('去掉叠加重复词', fixed.indexOf('然后然后') < 0, fixed);
  ok('中文之间无空格', !/[\u4e00-\u9fa5] [\u4e00-\u9fa5]/.test(fixed), fixed);
  const s1 = g.sealSeg('我们做了一件事');
  ok('短句补逗号', /，$/.test(s1), s1);
  const s2 = g.sealSeg('这是一段很长的回答我们需要把它断成句子因为面试官听不下去这么长的一段话');
  ok('长句补句号', /。$/.test(s2), s2);
  ok('已有标点不重复加', g.sealSeg('结束了。') === '结束了。');

  console.log('\n[9] 流畅度模型');
  const good = g.scoreFluency(220, 60, { pauses: 0, longPauses: 0, voiceChars: 220 }, 0,
    '首先我当时负责这个项目，因为时间只有两周，所以我先做了三件事，最后结果是把首屏从 3.2 秒降到 1.1 秒。');
  ok('好答案流畅度高', good.fluency >= 80 && good.cpm > 150, JSON.stringify(good));
  ok('识别为语音作答', good.mode === 'voice', good.mode);
  const badFl = g.scoreFluency(120, 60, { pauses: 6, longPauses: 2, voiceChars: 120 }, 6,
    '就是那个然后就是其实');
  ok('差答案流畅度更低', badFl.fluency < good.fluency, badFl.fluency + ' < ' + good.fluency);
  ok('扣分原因有解释', badFl.why.length >= 2, badFl.why.join(' / '));
  const textMode = g.scoreFluency(180, 60, { pauses: 1, longPauses: 0, voiceChars: 0 }, 1,
    '因为要做这个功能，所以我先做了调研，最后上线了。');
  ok('文字作答不判语速', textMode.mode === 'text', textMode.mode);

  console.log('\n[10] 面试间岗位条');
  g.S.jd = g.JDS.find(j => j.id === 'algo');
  g.S.count = 5;
  g.S.rounds = [];
  g.S.current = { q: '测试题', dim: '技术深度', tag: '技术', cause: null, chain: 0 };
  g.renderJobBar();
  ok('岗位条显示岗位名', store['jbName'].textContent.indexOf('算法') >= 0, store['jbName'].textContent);
  ok('岗位条显示进度', /第 1 \/ 5 题/.test(store['jbMeta'].textContent), store['jbMeta'].textContent);
  ok('岗位条显示关键词', store['jbKw'].innerHTML.indexOf('<i>') >= 0);

  console.log('\n[11] 表达与状态');
  ok('未开镜头时无采集结果', g.camSummary() === null);
  g.S.rounds = [{
    durSec: 40, chars: 150, filler: { n: 1 }, score: { total: 70 },
    perf: { pauses: 1, longPauses: 0 }, fluency: { fluency: 82, cpm: 225, mode: 'text', connect: 2, why: [] }
  }];
  g.S.fluency = 82; g.S.cam = null;
  const perfHtml = g.renderPerf();
  ok('表达卡有流畅度', perfHtml.indexOf('表达流畅') >= 0);
  ok('表达卡有语速落点', perfHtml.indexOf('语速落点') >= 0);
  ok('未开镜头有提示', perfHtml.indexOf('没有开启镜头') >= 0);
  ok('表达卡无 undefined', perfHtml.indexOf('undefined') < 0);
  const sm = g.summarize();
  ok('无镜头时给临场状态估算', typeof sm.stateProxy === 'number' && sm.stateProxy > 0 && sm.stateProxy <= 100, sm.stateProxy);
  g.S.stateProxy = 76;
  ok('临场状态进入表达卡', g.renderPerf().indexOf('临场状态') >= 0);

  console.log('\n[12] JD 术语抽取质量');
  const t1 = g.extractJdTerms('职位描述：\n1. 负责公司核心业务系统的前端开发与维护；\n2. 精通 React / TypeScript，熟悉前端工程化；\n3. 有性能优化、组件库建设经验者优先；\n4. 良好的沟通能力与团队协作意识。');
  ok('不含序号噪声', !t1.some(x => /^\d+[.、)）]?$/.test(x)), t1.join(','));
  ok('不含 JD 套话', !t1.some(x => /岗位职责|任职要求|良好|优先|熟悉|精通/.test(x)), t1.join(','));
  ok('抓到英文技术词', t1.indexOf('react') >= 0 && t1.indexOf('typescript') >= 0, t1.join(','));
  ok('抓到中文技能词', t1.indexOf('性能优化') >= 0 && t1.indexOf('组件') >= 0, t1.join(','));
  const t2 = g.extractJdTerms('岗位职责：1、负责用户增长相关的数据分析与指标体系搭建；2、熟练使用 SQL、Python 完成数据清洗与可视化；3、有 AB 实验、漏斗与留存分析经验优先。');
  ok('抓到 AB 实验 / 漏斗 / 留存', t2.indexOf('ab 实验') >= 0 && t2.indexOf('漏斗') >= 0 && t2.indexOf('留存') >= 0, t2.join(','));
  ok('中文词不超 5 字', t2.every(x => !/^[\u4e00-\u9fa5]+$/.test(x) || x.length <= 5), t2.join(','));

  console.log('\n[13] 镜头模块');
  const A = g.CAM.a;
  A.frames = 60; A.face = 52; A.motion = 60 * 2.2; A.lum = 60 * 120;
  A.lowHead = 6; A.gazeSum = 60 * 0.06; A.gazeJit = 60 * 0.012; A.gazeN = 60;
  A.areaSum = 60 * 0.18; A.areaN = 60;
  A.volSum = 60 * 62; A.volN = 60; A.silent = 0; A.speech = 60; A.volPeak = 88;
  g.CAM.steady = 78; g.CAM.gaze = 71; g.CAM.face = 87; g.CAM.light = 80; g.CAM.head = 92;
  const cs = g.camSummary();
  ok('镜头汇总有数据', !!cs, cs ? 'ok' : 'null');
  if (cs) {
    ['presence', 'face', 'steady', 'light', 'head', 'gaze', 'vol', 'silentRatio', 'secs', 'frames'].forEach(k => {
      ok('镜头字段 ' + k, cs[k] !== undefined && cs[k] !== null, cs[k]);
    });
    const nums = [cs.presence, cs.face, cs.steady, cs.light, cs.head, cs.gaze];
    ok('镜头各分在 0-100', nums.every(v => v >= 0 && v <= 100), nums.join('/'));
    ok('镜头点评非空', Array.isArray(cs.notes) && cs.notes.length > 0, cs.notes.length);
    ok('镜头点评无 undefined', cs.notes.join('').indexOf('undefined') < 0);
    ok('静音比是百分数', cs.silentRatio >= 0 && cs.silentRatio <= 100, cs.silentRatio);
  }
  A.frames = 0;
  ok('帧数不足返回 null', g.camSummary() === null);
  ok('暂停态 camOn=false', g.camOn() === false);
  ok('回放渲染可用', typeof g.renderReplay === 'function');
  ok('回放播放可用', typeof g.playReplay === 'function');

  console.log('\n[14] 逐题镜头快照');
  g.S.rounds = [{
    i: 0, durSec: 38, chars: 150, filler: { n: 1 }, score: { total: 70 },
    camSnap: { face: 91, steady: 80, gaze: 74 },
    perf: { pauses: 1 }, fluency: { fluency: 82, cpm: 225, mode: 'text', connect: 2, why: [] }
  }, {
    i: 1, durSec: 41, chars: 160, filler: { n: 0 }, score: { total: 76 },
    camSnap: { face: 64, steady: 55, gaze: 41 },
    perf: { pauses: 2 }, fluency: { fluency: 88, cpm: 210, mode: 'text', connect: 3, why: [] }
  }];
  g.S.fluency = 85;
  g.S.cam = { presence: 76, face: 78, steady: 68, light: 80, head: 88, gaze: 58, vol: 62, silentRatio: 38,
    secs: 79, frames: 121, reconnects: 0, notes: ['画面抖动偏多，说明小动作频繁'], snaps: [] };
  const ph = g.renderPerf();
  ok('逐题行带视线分', ph.indexOf('👁74') >= 0, 'y74');
  ok('低视线题目标红/橙', ph.indexOf('#d64545') >= 0 || ph.indexOf('#d4831f') >= 0);
  ok('表达卡含四个镜头小格', ph.indexOf('视线集中') >= 0 && ph.indexOf('说话音量') >= 0);
  ok('采集时长与帧数展示', ph.indexOf('121 帧') >= 0);
  ok('未断流有文案', ph.indexOf('全程未断流') >= 0);
  ok('表达卡整体无 undefined', ph.indexOf('undefined') < 0);
  ok('表达卡无 NaN', ph.indexOf('NaN') < 0);

  console.log('\n[15] 设备授权只申请一次（不重复弹窗）');
  // 统计 getUserMedia 被调用几次：每调一次，浏览器就可能弹一次权限窗
  let micCalls = 0, camCalls = 0;
  const fakeStream = kind => {
    const track = { kind, readyState: 'live', stop() { this.readyState = 'ended' }, addEventListener() {}, getSettings() { return {} } };
    return {
      getAudioTracks: () => (kind === 'audio' ? [track] : []),
      getVideoTracks: () => (kind === 'video' ? [track] : []),
      getTracks: () => [track],
      _track: track
    };
  };
  sandbox.navigator.mediaDevices = {
    getUserMedia(c) {
      if (c.audio && !c.video) { micCalls++; return Promise.resolve(fakeStream('audio')); }
      camCalls++; return Promise.resolve(fakeStream('video'));
    },
    enumerateDevices() { return Promise.resolve([{ kind: 'audioinput' }, { kind: 'videoinput' }]); }
  };
  ok('一开始没有麦克风流', g.micLive() === false);
  const m1 = await g.ensureMic();
  ok('首次申请拿到麦克风', !!m1 && g.micLive() === true);
  await g.ensureMic(); await g.ensureMic();
  ok('连续三次 ensureMic 只申请一次', micCalls === 1, micCalls);
  ok('授权后 DEV.mic=ok', g.DEV.mic === 'ok', g.DEV.mic);
  const c1 = await g.ensureCam();
  await g.ensureCam();
  ok('摄像头同样只申请一次', camCalls === 1, camCalls);
  ok('摄像头流可用', !!c1 && g.camLive() === true);
  g.stopMicMeter(false);
  ok('软停止后麦克风轨道仍活着', g.micLive() === true);
  await g.ensureMic();
  ok('软停止后再取流不重新申请', micCalls === 1, micCalls);
  g.stopMicMeter(true);
  ok('硬停止后麦克风才释放', g.micLive() === false);
  await g.ensureMic();
  ok('释放后再取流才重新申请一次', micCalls === 2, micCalls);
  ok('本地地址指向 127.0.0.1:8777', g.localUrl().indexOf('http://127.0.0.1:8777') === 0, g.localUrl());
  let chipsOK = true;
  try { g.renderDevChips(); } catch (e) { chipsOK = false; }
  ok('设备卡渲染不报错', chipsOK);
  ok('设备卡无 undefined', ((store['dcMicEm'] || {}).textContent || '') + ((store['setDevTip'] || {}).textContent || '') === '' ||
    (((store['dcMicEm'] || {}).textContent || '') + ((store['setDevTip'] || {}).textContent || '')).indexOf('undefined') < 0);
  ok('设备卡文案已写入', ((store['dcMicEm'] || {}).textContent || '').length > 0, (store['dcMicEm'] || {}).textContent);
  await g.probeDevices();
  ok('权限探测不抛错', true);
  ok('授权入口存在', typeof g.grantDevices === 'function');

  console.log('\n[16] 工作台 / 题库 / 档案 / 设置');
  const D = 86400000, now = Date.now();
  const mk = (days, score, dims, name) => ({ jd: 'fe', name: name || '前端开发工程师', score, n: 5, type: '行为面', ts: now - days * D, dims });
  const runs = [mk(2, 58, { struct: 54, quant: 48, match: 62, express: 66, depth: 52 }),
    mk(1, 74, { struct: 78, quant: 66, match: 74, express: 76, depth: 68 })];
  sandbox.localStorage.setItem('kaikou.history.v1', JSON.stringify(runs));
  const st = g.statsOf(g.allRuns());
  ok('统计场次正确', st.n === 2, st.n);
  ok('统计平均分正确', st.avg === 66, st.avg);
  ok('统计最高分正确', st.best === 74, st.best);
  ok('与上一场分差正确', st.delta === 16, st.delta);
  ok('连续天数含今天为止', g.streakDays(g.allRuns()) === 2, g.streakDays(g.allRuns()));
  const dm = g.dimAvg(g.allRuns());
  ok('五维均值可取', dm && typeof dm.struct === 'number' && dm.struct === Math.round((54 + 78) / 2), dm && dm.struct);
  ok('无 dims 时返回 null', g.dimAvg([{ jd: 'fe', score: 60, ts: now }]) === null);
  const tq = g.todayQ();
  ok('每日一题可用', !!tq && !!tq.q && !!tq.dim && !!tq.tag, tq && tq.q && tq.q.slice(0, 12));

  g.renderHome();
  const homeHtml = store['homeStats'].innerHTML + store['homeRadar'].innerHTML + store['homeWeak'].innerHTML + store['homeRecent'].innerHTML + store['homeToday'].innerHTML;
  ok('工作台渲染出统计卡', store['homeStats'].innerHTML.indexOf('累计练习') >= 0);
  ok('工作台雷达含五维标签', store['homeRadar'].innerHTML.indexOf('结构完整') >= 0);
  ok('工作台最近练习含分数', store['homeRecent'].innerHTML.indexOf('74') >= 0);
  ok('工作台今日一题有按钮', store['homeToday'].innerHTML.indexOf('就练这一题') >= 0);
  ok('工作台无 undefined', homeHtml.indexOf('undefined') < 0);
  ok('工作台无 NaN', homeHtml.indexOf('NaN') < 0);

  g.renderBank();
  const qn = (store['bankQList'].innerHTML.match(/class="qcard/g) || []).length;
  ok('题库列出当前岗位全部题', qn === g.JDS[0].seeds.length, qn + '/' + g.JDS[0].seeds.length);
  ok('题库含答题要点', store['bankQList'].innerHTML.indexOf('面试官想听什么') >= 0);
  ok('题库含维度分组', store['bankQList'].innerHTML.indexOf('常见失分点') >= 0);
  g.toggleBankQ(2);
  ok('点开题目后带 open 类', store['bankQList'].innerHTML.indexOf('qcard open') >= 0);
  g.toggleBankQ(2);
  ok('再点一次收起', store['bankQList'].innerHTML.indexOf('qcard open') < 0);
  const beforeJd = g.bankState().jd;
  g.pickBankJd('da');
  ok('切换题库岗位生效', g.bankState().jd === 'da' && g.bankState().jd !== beforeJd, g.bankState().jd);

  g.renderArchive();
  ok('档案列表渲染两行', (store['histList'].innerHTML.match(/class="hrow"/g) || []).length >= 2);
  ok('档案含五维色块', store['histList'].innerHTML.indexOf('border-radius:4px') >= 0);
  ok('档案走势有柱子', (store['histSpark'].innerHTML.match(/<i /g) || []).length === 2);
  ok('档案无 undefined', (store['histList'].innerHTML + store['histDims'].innerHTML).indexOf('undefined') < 0);
  g.setHistFilter('7');
  ok('近 7 天筛选仍含两天前的记录', (store['histList'].innerHTML.match(/class="hrow"/g) || []).length >= 2);
  g.setHistFilter('all');

  g.renderSettings();
  ok('设置展示评分权重', store['setRules'].innerHTML.indexOf('30%') >= 0 && store['setRules'].innerHTML.indexOf('15%') >= 0);
  ok('设置展示快捷键', store['setKeys'].innerHTML.indexOf('Alt') >= 0 && store['setKeys'].innerHTML.indexOf('Ctrl') >= 0);
  ok('设置展示记录数', store['setRunCount'].textContent === 2, store['setRunCount'].textContent);
  ok('能力自检有六项', (store['capList'].innerHTML.match(/border-bottom:1px solid var\(--line-2\)/g) || []).length === 6);
  ok('能力自检无 undefined', store['capList'].innerHTML.indexOf('undefined') < 0);

  ok('切页函数存在', typeof g.go === 'function' && g.SCREENS.length >= 7, g.SCREENS.length);
  g.go('scrBank');
  ok('go 切到题库页', store['scrBank'].classList.contains('on') && !store['scrHome'].classList.contains('on'));

  const exported = [];
  sandbox.URL.createObjectURL = () => { exported.push(1); return 'blob:x'; };
  let expOK = true;
  try { g.exportAllRuns(); } catch (e) { expOK = false; }
  ok('导出记录不报错', expOK && exported.length === 1);

  g.doImport ? null : null;
  const before = g.allRuns().length;
  store['impBox'] = store['impBox'] || { value: '' };
  store['impBox'].value = JSON.stringify({ runs: [mk(3, 61, null, '前端开发工程师')] });
  let impOK = true;
  try { g.doImport(); } catch (e) { impOK = false; }
  ok('导入 JSON 增加记录', impOK && g.allRuns().length === before + 1, g.allRuns().length);
  let clearOK = true;
  try { g.doClearRuns(); } catch (e) { clearOK = false; }
  ok('清空记录后为空', clearOK && g.allRuns().length === 0);

  const target = g.JDS[0].seeds[3];
  await g.practiceThis('fe', 3);
  ok('题库单题开练用上指定第一题', !!g.S.current && g.S.current.q === target.q, g.S.current && g.S.current.q);
  ok('单题开练后进入面试间', store['scrRoom'].classList.contains('on') && !store['scrSetup'].classList.contains('on'));
  ok('开练后 firstQ 已消费', g.S.firstQ === null);

  console.log('\n[17] 面试官人格');
  ok('五位面试官齐全', g.PERSONA_ORDER.length === 5 && g.PERSONA_ORDER.every(k => !!g.PERSONAS[k]), g.PERSONA_ORDER.join('/'));
  const needP = ['key','name','role','letter','c1','c2','desc','tone','open','probe','pressure'];
  ok('每个人格字段完整', g.PERSONA_ORDER.every(k => needP.every(f => g.PERSONAS[k][f] !== undefined && g.PERSONAS[k][f] !== '')),
    g.PERSONA_ORDER.filter(k => needP.some(f => g.PERSONAS[k][f] === undefined)).join(',') || 'all ok');
  ok('未知人格回退到标准', g.personaOf('不存在').key === '标准');
  ok('头像带姓氏首字', g.avatarHTML('犀利', 40).indexOf('陆') > 0 && g.avatarHTML('标准', 40).indexOf('陈') > 0);
  ok('外企人格用英文字母头像', g.avatarHTML('外企', 40).indexOf('>D<') > 0);
  ok('不同人格颜色不同', new Set(g.PERSONA_ORDER.map(k => g.PERSONAS[k].c1)).size === 5);
  ok('犀利追问强度最高', g.PERSONAS['犀利'].pressure > g.PERSONAS['亲和'].pressure);

  console.log('\n[18] 提示与高分骨架');
  ok('空回答提示缺背景', /处境/.test(g.hintFor('').t), g.hintFor('').t);
  const fullAns = '当时我在一家创业公司实习，目标是把首屏压到1.5秒，我做了三步，最后从3.2秒降到1.1秒，提升了12%。';
  ok('完整回答只提示压缩', g.hintFor(fullAns).k === 'ok', g.hintFor(fullAns).t);
  ok('五种题型都有骨架', ['行为','技术','压力','动机','反问'].every(k => !!g.SKEL[k]));
  ok('骨架四步齐全', ['行为','技术','压力'].every(k =>
    ['s','t','a','r','must','q'].every(f => !!g.SKEL[k][f])));
  const sk = g.skeletonOf({ tag: '技术', dim: '专业能力' }, 0);
  ok('骨架 HTML 含四步与追问', sk.indexOf('T</span>') > 0 && sk.indexOf('最可能的追问') > 0);
  ok('骨架有 id 供展开', sk.indexOf('id="sk0"') > 0);

  console.log('\n[19] 待攻克清单');
  g.clearWeak();
  ok('清空后为空', g.loadWeak().length === 0);
  g.addWeak([
    { q: '低分题 A', dim: '专业能力', tag: '技术', score: { total: 52 } },
    { q: '高分题 B', dim: '专业能力', tag: '技术', score: { total: 88 } }
  ], { id: 'fe', name: '前端开发工程师' });
  ok('低于 70 进册、高于 70 不进', g.loadWeak().length === 1 && g.loadWeak()[0].q === '低分题 A', g.loadWeak().length);
  g.addWeak([{ q: '低分题 A', dim: '专业能力', tag: '技术', score: { total: 59 } }], { id: 'fe', name: '前端开发工程师' });
  ok('同题再错只更新时间与分数', g.loadWeak().length === 1 && g.loadWeak()[0].score === 59);
  g.addWeak([{ q: '低分题 A', dim: '专业能力', tag: '技术', score: { total: 82 } }], { id: 'fe', name: '前端开发工程师' });
  ok('答好后自动出册', g.loadWeak().length === 0);
  g.addWeak([
    { q: 'C', dim: 'x', tag: '行为', score: { total: 40 } },
    { q: 'D', dim: 'x', tag: '行为', score: { total: 66 } }
  ], { id: 'fe', name: '前端开发工程师' });
  ok('按分数升序取最该补的', g.weakTop(1)[0].q === 'C', g.weakTop(1).map(x => x.score).join(','));
  ok('按岗位筛选', g.weakOf('fe').length === 2 && g.weakOf('pm').length === 0);

  console.log('\n[20] 首页成绩卡与分享卡');
  const hc = g.heroCardHTML({ demo: true, score: 76, delta: 8, name: '产品经理 · 行为面', date: '示例',
    dims: { struct: 78, quant: 66, express: 74, depth: 70 }, meta: '追问 3 次' });
  ok('成绩卡含分数与四条横条', hc.indexOf('76') > 0 && (hc.match(/hcb/g) || []).length >= 4);
  ok('成绩卡无 undefined', hc.indexOf('undefined') < 0);
  ok('示例卡标注清楚', hc.indexOf('示例数据') > 0);
  const cv = g.buildShareCanvas();
  ok('分享卡按 1080×1350 出图', cv.width === 1080 && cv.height === 1350, cv.width + 'x' + cv.height);

  console.log('\n[21] 「学无止境」人像与面试官评语');
  const bust = g.miniBust('t1');
  ok('人像是一段 SVG 剪影', bust.indexOf('<svg') === 0 && bust.indexOf('M50 18') > 0);
  ok('人像渐变 id 带后缀，多实例不冲突', bust.indexOf('id="mbt1"') > 0 && bust.indexOf('url(#mbt1)') > 0);
  ok('人像轮廓光跟随人格色', bust.indexOf('stroke="currentColor"') > 0);
  ok('阵容固定五位面试官', g.IV_ORDER.length === 5);

  g.renderIvRow();
  const rowHtml = sandbox.document.getElementById('ivRow').innerHTML;
  ok('首页阵容渲染 5 张卡', (rowHtml.match(/class="ivd/g) || []).length === 5);
  ok('阵容卡带人像与姓名', rowHtml.indexOf('周敏') > 0 && rowHtml.indexOf('David Chen') > 0);

  ok('没有作答记录时不出评语', (g.S.rounds = [], g.ivVerdictHTML() === ''));

  g.S.style = '标准';
  g.S.finalScore = 64;
  g.S.dims = { struct: 70, quant: 60, match: 51, express: 73, depth: 62 };
  g.S.rounds = [
    { cause: null, chars: 120, quant: ['3.2秒'], star: { has: { S: 1, T: 1, A: 1, R: 1 } }, score: { total: 70 } },
    { cause: '缺目标', chars: 40, quant: [], star: { has: { S: 1, T: 0, A: 1, R: 0 } }, score: { total: 50 } },
    { cause: null, chars: 90, quant: ['20%'], star: { has: { S: 1, T: 1, A: 1, R: 0 } }, score: { total: 60 } }
  ];
  const vd = g.ivVerdictHTML();
  ok('评语署名本场面试官', vd.indexOf('陈立') > 0 && vd.indexOf('业务负责人') > 0);
  ok('评语无 undefined/NaN', vd.indexOf('undefined') < 0 && vd.indexOf('NaN') < 0);
  ok('评语引用本场题数与数字', vd.indexOf('3</b> 题') > 0 && vd.indexOf('2</b> 处') > 0);
  ok('评语点出最薄一维', vd.indexOf('关键词没讲进回答里') > 0 && vd.indexOf('岗位的关键词') > 0);
  g.S.track = 'grad';
  ok('复试赛道的评语说"专业"不说"岗位"', g.ivVerdictHTML().indexOf('专业的关键词') > 0);
  g.S.track = 'job';
  ok('评语分两段（诊断 / 建议）', (vd.match(/<p>/g) || []).length === 2);
  ok('评语用面试官自己的颜色', vd.indexOf('--ic:#4b5bd6') > 0);

  console.log('\n[22] 三赛道：求职 / 考研复试 / 考公申论');
  ok('三条赛道', g.TRACKS.length === 3 && g.TRACKS.map(t => t.k).join(',') === 'job,grad,gov');
  ok('考研 8 个学科', g.GRADS.length === 8, g.GRADS.length);
  ok('考公 6 类岗位', g.GOVS.length === 6, g.GOVS.length);
  const allTrack = g.GRADS.concat(g.GOVS);
  ok('每个方向都有 5 个维度', allTrack.every(j => j.dims && j.dims.length === 5));
  ok('每个方向至少 9 道题（够一场 5 题不重复）', allTrack.every(j => j.seeds.length >= 9),
    allTrack.filter(j => j.seeds.length < 9).map(j => j.name).join(','));
  ok('题目字段齐全', allTrack.every(j => j.seeds.every(x => x.q && x.dim && x.tag)));
  ok('题目不重复', allTrack.every(j => new Set(j.seeds.map(x => x.q)).size === j.seeds.length));

  g.S.track = 'grad';
  ok('考研题库不串岗', g.bankOf('grad').every(j => j.id.indexOf('g_') === 0));
  ok('考公题库不串岗', g.bankOf('gov').every(j => j.id.indexOf('v_') === 0));
  ok('求职仍是 27 岗', g.bankOf('job').length === 27, g.bankOf('job').length);
  ok('考研分类不含"技术"', g.catsOf('grad').indexOf('技术') < 0 && g.catsOf('grad').indexOf('工科') > 0);
  ok('同一个人换个赛道换称呼', g.roleOf('标准') === '复试导师', g.roleOf('标准'));
  g.S.track = 'gov';
  ok('考公里叫主考官', g.roleOf('标准') === '主考官', g.roleOf('标准'));
  g.S.track = 'job';
  ok('求职里回到业务负责人', g.roleOf('标准') === '业务负责人', g.roleOf('标准'));

  g.S.track = 'grad';
  ok('开场白随赛道换', g.openOf('标准').indexOf('专业课') > 0, g.openOf('标准'));
  ok('专业课按技术题偏好排序', g.typeTagOf('专业课') === '技术');
  ok('结构化按技术题偏好排序', g.typeTagOf('结构化') === '技术');
  ok('考研通用题问规划', g.commonOf().some(x => /读研|研究生/.test(x.q)));
  g.S.track = 'gov';
  ok('考公通用题问报考动机', g.commonOf().some(x => /公务员|没考上/.test(x.q)));

  // 连开多场，开场题不应总是同一道
  g.S.track = 'grad';
  const seen = new Set();
  for (let i = 0; i < 5; i++) {
    const s0 = g.pickOpener(g.GRADS[0]);
    seen.add(s0.q);
    g.QH.note(g.GRADS[0].id, [s0.q]);
  }
  ok('连开 5 场开场题不重样', seen.size >= 4, seen.size + ' 种');

  // 真的走一遍点击路径：切赛道 → 题库/类型/当前方向都要跟着换
  g.setTrack('grad');
  ok('点考研：当前方向变成计算机', g.S.jd && g.S.jd.id === 'g_cs', g.S.jd && g.S.jd.id);
  ok('点考研：类型变专业课', g.S.type === '专业课', g.S.type);
  ok('点考研：题库换成 8 个学科', g.bank().length === 8, g.bank().length);
  g.setTrack('gov');
  ok('点考公：当前方向变成综合管理岗', g.S.jd && g.S.jd.id === 'v_zh', g.S.jd && g.S.jd.id);
  ok('点考公：类型变结构化', g.S.type === '结构化', g.S.type);
  g.setTrack('job');
  ok('点回求职：类型回到行为面', g.S.type === '行为面', g.S.type);
  ok('点回求职：题库回到 27 岗', g.bank().length === 27, g.bank().length);
  g.S.track = 'job';

  // 面试间底部框架条 / 题干下方提示，都要跟着赛道换
  const frameOf = t => { g.S.track = t; g.renderFrameBar(); return doc.getElementById('frameBar').innerHTML; };
  const fJob = frameOf('job'), fGrad = frameOf('grad'), fGov = frameOf('gov');
  ok('框架条求职用 STAR', /什么处境/.test(fJob) && /结果与影响/.test(fJob));
  ok('框架条考研用结论-依据', /先说结论/.test(fGrad) && !/什么处境/.test(fGrad));
  ok('框架条考公用态度-措施', /先表态度/.test(fGov) && !/什么处境/.test(fGov));
  ok('框架条三条赛道文案互不相同', new Set([fJob, fGrad, fGov]).size === 3);
  ok('框架条有收尾提示语', /导师要听的是你的思路/.test(fGrad) && /我会怎么做/.test(fGov));
  g.S.track = 'job';
  const hJob = g.hintOf('技术');
  g.S.track = 'grad';
  const hGrad = g.hintOf('技术');
  g.S.track = 'gov';
  const hGov = g.hintOf('技术');
  ok('考研提示语讲结论与推导', /结论/.test(hGrad) && /推导/.test(hGrad), hGrad);
  ok('考公提示语讲是什么-为什么-怎么办', /为什么/.test(hGov) && /怎么办/.test(hGov), hGov);
  ok('三条赛道提示语互不相同', new Set([hJob, hGrad, hGov]).size === 3);
  g.S.track = 'job';

  // 面试官反应句 / 结构探针标签 / 演示例题答案，也都要分赛道
  g.S.track = 'job';  const pJob = g.probeOf('标准')[1];
  g.S.track = 'grad'; const pGrad = g.probeOf('标准')[1];
  g.S.track = 'gov';  const pGov = g.probeOf('标准')[1];
  ok('反应句三条赛道互不相同', new Set([pJob, pGrad, pGov]).size === 3, [pJob, pGrad, pGov].join(' | '));
  ok('考研反应句问推导', /推|依据|实验/.test(pGrad), pGrad);
  ok('考公反应句问落地', /措施|预算|动作/.test(pGov), pGov);

  g.S.track = 'gov'; g.updateStarBoxes({ S: 1, T: 1, A: 1, R: 1 });
  const sbGov = doc.getElementById('starBox').innerHTML;
  g.S.track = 'grad'; g.updateStarBoxes({ S: 1, T: 0, A: 0, R: 0 });
  const sbGrad = doc.getElementById('starBox').innerHTML;
  g.S.track = 'job'; g.updateStarBoxes({ S: 1, T: 0, A: 0, R: 0 });
  const sbJob = doc.getElementById('starBox').innerHTML;
  ok('考公探针用背景-措施-效果', /措施/.test(sbGov) && /效果/.test(sbGov) && !/行动/.test(sbGov));
  ok('考研探针用背景-方法-结论', /方法/.test(sbGrad) && /结论/.test(sbGrad));
  ok('求职探针回到情境-行动-结果', /情境/.test(sbJob) && /行动/.test(sbJob));

  g.S.track = 'gov';
  const aGov = g.pickAutoAnswer('单位要开展一次优化营商环境的调研，交给你负责，你怎么组织？');
  ok('考公演示答案是结构化答法', /第一/.test(aGov) && !/首屏/.test(aGov), aGov.slice(0, 24));
  g.S.track = 'grad';
  const aGrad = g.pickAutoAnswer('你项目里最慢的一次查询或接口是多少毫秒？怎么定位到瓶颈的？');
  ok('考研演示答案不套前端项目', !/首屏 3\.2|Taro|小程序/.test(aGrad), aGrad.slice(0, 24));
  g.S.track = 'job';
  const aJob = g.pickAutoAnswer('你最有代表性的项目是什么？');
  ok('求职演示答案仍是岗位口径', /小程序|组件/.test(aJob), aJob.slice(0, 24));

  // 真的进一次面试间：框架条 / 结构探针必须在 renderRoom 里就被渲染出来
  g.setTrack('gov');
  await g.startInterview();
  const fbRoom = doc.getElementById('frameBar').innerHTML;
  ok('进考公面试间框架条自动渲染', /先表态度/.test(fbRoom), fbRoom.slice(0, 40));
  ok('进考公面试间探针换成措施', /措施/.test(doc.getElementById('starBox').innerHTML));
  ok('进考公面试间称呼是主考官', /主考官/.test(doc.getElementById('ivRole').textContent), doc.getElementById('ivRole').textContent);

  // 复盘里的重排标签与评语，也要跟着赛道换
  const sample = '当时单位要开展一次调研，交给我负责。我的目标是把问题摸清楚。我先按企业规模分三档抽样，再分两组实地走访，最后形成问题清单和对策清单，覆盖 60 家企业。';
  g.S.track = 'gov';
  const rsGov = g.restructure(sample);
  ok('考公重排标签用措施', /【A 措施】/.test(rsGov.text) && !/【A 行动】/.test(rsGov.text), rsGov.text.slice(0, 20));
  ok('考公重排标签用效果', /【R 效果】/.test(rsGov.text));
  ok('考公重排标签能着色', /class="seg-a"/.test(g.segHtml(rsGov.text)));
  const vGov = g.verdictOf(55);
  ok('考公评语讲态度与措施', /态度|措施/.test(vGov.d), vGov.d.slice(0, 24));
  g.S.track = 'grad';
  const rsGrad = g.restructure(sample);
  ok('考研重排标签用方法', /【A 方法】/.test(rsGrad.text), rsGrad.text.slice(0, 20));
  ok('考研评语讲推导', /推导|复试/.test(g.verdictOf(55).d), g.verdictOf(55).d.slice(0, 24));
  g.S.track = 'job';
  const rsJob = g.restructure(sample);
  ok('求职重排标签回到行动', /【A 行动】/.test(rsJob.text) && /【R 结果】/.test(rsJob.text));
  ok('求职评语回到 STAR', /STAR|证据/.test(g.verdictOf(55).d), g.verdictOf(55).d.slice(0, 24));
  g.setTrack('job');

  console.log('\n[23] 词汇闪卡');
  ok('词库 40 词', g.EN_WORDS.length === 40, g.EN_WORDS.length);
  ok('每词都有例句、译文与记忆钩子', g.EN_WORDS.every(w => w.ex && w.exCn && w.mem));
  ok('例句里出现该词词干', g.EN_WORDS.every(w => new RegExp(w.w.slice(0, Math.min(5, w.w.length - 2)), 'i').test(w.ex)));
  ok('释义不重复', new Set(g.EN_WORDS.map(w => w.cn)).size === 40);
  g.enDeckNew(12);
  ok('发牌 12 张且不重复', g.EN.deck.q.length === 12 && new Set(g.EN.deck.q.map(x => x.w)).size === 12);
  const cardHtml = g.enWordHtml();
  ok('卡面分正反两面', /vface vfront/.test(cardHtml) && /vface vback/.test(cardHtml));
  ok('正面是单词', cardHtml.indexOf('>'.concat(g.EN.deck.q[0].w, '<')) > 0);
  ok('背面是这个单词的释义', cardHtml.indexOf(g.EN.deck.q[0].cn) > 0 && cardHtml.indexOf(g.EN.deck.q[0].ex) > 0);
  ok('提示能翻面', /点卡片翻面看释义/.test(cardHtml));
  g.enDeckFlip();
  ok('翻面后状态为背面', g.EN.deck.flip === true);
  g.enDeckFlip();
  ok('再点一次翻回正面', g.EN.deck.flip === false);
  g.enDeckMark(false);
  ok('不认识进待复习堆', g.EN.deck.unknown.length === 1 && g.EN.deck.i === 1);
  ok('进位后仍翻开状态', g.EN.deck.flip === false);
  g.enDeckPrev();
  ok('上一张能撤回判定', g.EN.deck.i === 0 && g.EN.deck.unknown.length === 0 && g.EN.deck.known.length === 0);
  g.enDeckMark(true);
  g.EN.deck.q.slice(1).forEach(() => g.enDeckMark(false));
  ok('走完一组自动结算', g.EN.deck.done === true);
  ok('结算正确率 8%', g.enDeckScore() === 8, g.enDeckScore());
  ok('结算页列出待复习词', g.enWordHtml().indexOf(g.EN.deck.q[1].w) > 0);
  ok('落盘一条词汇记录', g.enLoad_records().some(r => r.mode === 'word'));
  g.enDeckRetry();
  ok('只练待复习重建卡组', g.EN.deck.q.length === 11 && g.EN.deck.round === 2 && g.EN.deck.done === false);
  ok('第二轮从第一张开始', g.EN.deck.i === 0 && g.enDeckScore() === 0);

  console.log('\n[24] 发音与词条索引');
  const card2 = g.enWordHtml();
  ok('卡面有朗读按钮（正反各一）', (card2.match(/class="vspk"/g) || []).length >= 2);
  ok('提示写了 P 键发音', /P 发音/.test(card2));
  ok('有自动发音开关', /自动发音/.test(card2) && /enToggleAuto/.test(card2));
  const chips = g.enDeckChips();
  ok('本轮索引张数与卡组一致', (chips.match(/class="vch /g) || []).length === g.EN.deck.q.length, (chips.match(/class="vch /g) || []).length + '/' + g.EN.deck.q.length);
  ok('当前卡在索引里高亮', /class="vch  cur"|class="vch cur/.test(chips));
  g.enDeckJump(5);
  ok('点索引跳到第 6 张', g.EN.deck.i === 5 && g.EN.deck.flip === false);
  g.enDeckJump(0);
  ok('跳回第 1 张', g.EN.deck.i === 0);
  ok('发音函数不会抛错', (function () { try { g.enSpeak('withstand'); return true } catch (e) { return false } })());
  ok('易混词 4 组', g.EN_CONFUSE.length === 4);
  ok('易混词每组两个词 + 一句区分', g.EN_CONFUSE.every(r => r[0] && r[1] && r[2].length > 10));
  ok('易混词块可点读', /enSpeakOne/.test(g.enConfuseHtml()));

  console.log('\n结果：' + pass + ' 通过 / ' + fail + ' 失败\n');
  process.exit(fail ? 1 : 0);
})();
