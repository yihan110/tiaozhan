#!/usr/bin/env node
/**
 * 学无止境 ENDLESS · MCP Server（stdio）
 * ------------------------------------------------------------
 * 同一套引擎，两种形态：
 *   浏览器里是产品（单文件 HTML，双击即跑）
 *   命令行里是 MCP 服务（把题库检索、五维评分、RAG 暴露给任意 MCP 客户端）
 *
 * 实现方式：直接加载 HTML 里的 <script>，用最小 DOM 桩跑起来，
 *          再通过 stdio JSON-RPC 暴露 5 个工具。零依赖、零构建。
 *
 * 用法（Claude Desktop / Cline / 任意 MCP 客户端）：
 *   { "mcpServers": { "kaikou": { "command": "node", "args": ["<绝对路径>/mcp-server.js"] } } }
 *
 * 自查：
 *   echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | node mcp-server.js
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const readline = require('readline');

/* ---------- 最小 DOM 桩 ---------- */
function El(id) {
  const cls = new Set();
  const el = {
    id, innerHTML: '', textContent: '', value: '', disabled: false,
    dataset: {}, style: {}, children: [], scrollTop: 0, className: '', title: '',
    classList: {
      add(...a) { a.forEach(x => cls.add(x)); }, remove(...a) { a.forEach(x => cls.delete(x)); },
      toggle(c, f) { if (f === undefined) f = !cls.has(c); f ? cls.add(c) : cls.delete(c); return f; },
      contains(c) { return cls.has(c); }
    },
    querySelectorAll() { return []; }, querySelector() { return null; },
    addEventListener() {}, removeEventListener() {},
    appendChild(c) { this.children.push(c); return c; },
    removeChild() {}, remove() {}, focus() {}, select() {}, click() {},
    insertAdjacentHTML() {}, setAttribute() {}, getAttribute() { return null; },
    getBoundingClientRect() { return { top: 0, left: 0, width: 0, height: 0 }; },
    play() { return Promise.resolve(); }, pause() {}
  };
  return el;
}
const store = {};
const doc = {
  getElementById(id) { return store[id] || (store[id] = El(id)); },
  createElement(tag) { return El(tag); },
  querySelectorAll() { return []; }, querySelector() { return null; },
  addEventListener() {}, body: El('body'), documentElement: El('html'),
  execCommand() { return true; }
};

const sandbox = {
  console,
  setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
  document: doc,
  fetch: () => Promise.reject(new Error('MCP server 不发起网络请求')),
  window: { scrollTo() {}, addEventListener() {}, speechSynthesis: null, print() {} },
  localStorage: {
    _d: {},
    getItem(k) { return this._d[k] || null; },
    setItem(k, v) { this._d[k] = String(v); },
    removeItem(k) { delete this._d[k]; }
  },
  navigator: { clipboard: null, userAgent: 'kaikou-mcp', mediaDevices: undefined },
  URL: { createObjectURL() { return ''; }, revokeObjectURL() {} },
  Blob: class { constructor(a) { this.parts = a; } },
  location: { search: '', href: 'file:///mcp' },
  performance: { now: () => Date.now() },
  requestAnimationFrame: () => 0,
  URLSearchParams, Math, JSON, Date, Number, String, Array, Object, RegExp, Set, Map,
  Promise, Error, isNaN, parseFloat, parseInt
};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);

/* ---------- 加载引擎 ---------- */
const HTML = path.join(__dirname, '学无止境-AI面试陪练官.html');
let API = null;
try {
  const html = fs.readFileSync(HTML, 'utf8');
  const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  const src = scripts[scripts.length - 1];
  const EXPORT = '\n;globalThis.__k={S,JDS,GRADS,GOVS,TRACKS,bankOf,trackOf,setTrack,selectJD,'
    + 'ragSearch,ragBuild,starDetect,countQuant,countFiller,matchTerms,scoreFluency,scoreRound,'
    + 'hintOf,personaOf,restructure};\n';
  vm.runInContext(src + EXPORT, sandbox, { filename: 'kaikou-engine.js' });
  API = sandbox.__k;
} catch (e) {
  process.stderr.write('引擎加载失败：' + e.message + '\n');
  process.exit(1);
}

/* ---------- 工具实现 ---------- */
function trackIds() { return ['job', 'grad', 'gov']; }
function resolveJD(arg) {
  const all = API.bankOf('job').concat(API.bankOf('grad'), API.bankOf('gov'));
  if (!arg) return API.bankOf(API.trackOf())[0];
  const hit = all.filter(j => j.id === arg || j.name === arg || (j.name && j.name.indexOf(arg) >= 0))[0];
  return hit || API.bankOf(API.trackOf())[0];
}

const TOOLS = [
  {
    name: 'search_bank',
    description: '检索「学无止境 ENDLESS」内置面试题库（求职 27 类岗位 / 考研 8 个学科 / 考公 6 类岗位）。按关键词或能力维度返回题干、考察维度与题型。',
    inputSchema: {
      type: 'object',
      properties: {
        keyword: { type: 'string', description: '关键词，如「性能」「冲突」「规划」' },
        role: { type: 'string', description: '岗位 id 或名称，如 fe / 前端开发工程师 / 计算机' },
        track: { type: 'string', enum: ['job', 'grad', 'gov'], description: '赛道，默认 job' },
        limit: { type: 'integer', description: '返回条数，默认 8' }
      },
      required: ['keyword']
    }
  },
  {
    name: 'score_answer',
    description: '用与网页端完全相同的规则引擎给一段面试回答打五维分（结构完整 / 量化证据 / 岗位匹配 / 表达清晰 / 思考深度），返回总分、各维度分数与缺口。',
    inputSchema: {
      type: 'object',
      properties: {
        answer: { type: 'string', description: '学生回答原文' },
        role: { type: 'string', description: '岗位 id 或名称，用于匹配关键词' },
        is_followup: { type: 'boolean', description: '是否属于追问轮次' },
        cause: { type: 'string', description: '追问理由，is_followup 为真时有效' }
      },
      required: ['answer']
    }
  },
  {
    name: 'star_check',
    description: '检测一段回答的 STAR 结构覆盖情况（背景 / 目标 / 行动 / 结果），返回缺失项，并按候选人原话重排成 STAR 结构（不编造事实）。',
    inputSchema: {
      type: 'object',
      properties: { answer: { type: 'string', description: '回答原文' } },
      required: ['answer']
    }
  },
  {
    name: 'rag_retrieve',
    description: '在给定语料（简历 / JD / 自定文档）上做 BM25 检索，返回最相关的原文片段。可用于给候选人做「本题依据」溯源。',
    inputSchema: {
      type: 'object',
      properties: {
        query: { type: 'string', description: '检索意图' },
        documents: { type: 'array', items: { type: 'string' }, description: '语料，每项一段文本' },
        top_k: { type: 'integer', description: '返回条数，默认 4' }
      },
      required: ['query', 'documents']
    }
  },
  {
    name: 'list_roles',
    description: '列出内置题库覆盖的全部岗位 / 学科 / 岗位类别，可按赛道过滤。',
    inputSchema: {
      type: 'object',
      properties: { track: { type: 'string', enum: ['job', 'grad', 'gov'], description: '赛道，默认全部' } }
    }
  }
];

function call(name, a) {
  a = a || {};
  if (name === 'list_roles') {
    const want = a.track ? [a.track] : trackIds();
    const out = {};
    want.forEach(t => { out[t] = API.bankOf(t).map(j => ({ id: j.id, name: j.name, seeds: j.seeds.length, dims: j.dims })); });
    return out;
  }
  if (name === 'search_bank') {
    if (!a.track) API.setTrack('job');
    const jd = resolveJD(a.role);
    const kw = String(a.keyword || '');
    let list = (jd.seeds || []).filter(s => s.q.indexOf(kw) >= 0 || (s.dim || '').indexOf(kw) >= 0 || (s.tag || '').indexOf(kw) >= 0);
    if (!list.length) list = (jd.seeds || []).filter(s => (s.dim || '').indexOf(kw) >= 0);
    return {
      role: jd.name, track: API.trackOf(), total: list.length,
      items: list.slice(0, Math.min(30, a.limit || 8)).map(s => ({ q: s.q, dim: s.dim, tag: s.tag }))
    };
  }
  if (name === 'score_answer') {
    const txt = String(a.answer || '').slice(0, 4000);
    const jd = resolveJD(a.role);
    const terms = (jd.must || []).slice(0, 60);
    const st = API.starDetect(txt);
    const durSec = Math.max(10, Math.round(txt.length / 3.6));
    const fake = {
      i: 0, q: '', dim: '', tag: '', cause: a.is_followup ? (a.cause || '回答过短 · 需要展开') : null,
      chain: a.is_followup ? 1 : 0, answer: txt, chars: txt.length, durSec,
      star: st, quant: API.countQuant(txt), filler: API.countFiller(txt),
      matchHits: API.matchTerms(txt, terms), prevChars: 0,
      quantExplained: /(口径|统计|算出来|定义|怎么算|来源)/.test(txt),
      perf: { pauses: 0, longPauses: 0, maxPause: 0, voiceChars: 0, typedChars: txt.length, asrSegs: 0, speedSamples: [] }
    };
    fake.fluency = API.scoreFluency(txt.length, durSec, fake.perf, fake.filler.n, txt);
    const sc = API.scoreRound(fake, terms);
    return {
      role: jd.name, total: sc.total,
      dims: { struct: sc.struct, quant: sc.quant, match: sc.match, express: sc.express, depth: sc.depth },
      gaps: ['S', 'T', 'A', 'R'].filter(k => !st.has[k]),
      quant_found: fake.quant.slice(0, 6),
      verdict: sc.total >= 80 ? '好回答' : sc.total >= 65 ? '及格线附近' : '需要重写'
    };
  }
  if (name === 'star_check') {
    const txt = String(a.answer || '').slice(0, 4000);
    const st = API.starDetect(txt);
    const r = API.restructure(txt);
    return {
      has: { S: !!st.has.S, T: !!st.has.T, A: !!st.has.A, R: !!st.has.R },
      missing: r.missing,
      restructured: r.text
    };
  }
  if (name === 'rag_retrieve') {
    /* 用网页端同一套 BM25：把传入语料临时灌进 S，再检索 */
    API.S.resume = (a.documents || []).join('\n');
    API.S.jdText = '';
    API.ragBuild(true);
    const hits = API.ragSearch(String(a.query || ''), Math.min(8, a.top_k || 4));
    return { query: a.query, chunks: API.S && 0, hits };
  }
  throw new Error('未知工具：' + name);
}

/* ---------- JSON-RPC over stdio ---------- */
function send(obj) { process.stdout.write(JSON.stringify(obj) + '\n'); }
function ok(id, result) { send({ jsonrpc: '2.0', id, result }); }
function err(id, code, message) { send({ jsonrpc: '2.0', id, error: { code, message } }); }

const rl = readline.createInterface({ input: process.stdin });
rl.on('line', line => {
  const t = line.trim();
  if (!t) return;
  let msg;
  try { msg = JSON.parse(t); } catch (e) { return err(null, -32700, '解析失败'); }
  const id = msg.id;
  const m = msg.method;

  if (m === 'initialize') {
    return ok(id, {
      protocolVersion: (msg.params && msg.params.protocolVersion) || '2024-11-05',
      capabilities: { tools: {} },
      serverInfo: { name: 'kaikou', version: '1.0.0' }
    });
  }
  if (m === 'notifications/initialized' || m === 'initialized') return;
  if (m === 'ping') return ok(id, {});
  if (m === 'tools/list') return ok(id, { tools: TOOLS });
  if (m === 'tools/call') {
    const name = msg.params && msg.params.name;
    const args = (msg.params && msg.params.arguments) || {};
    try {
      const out = call(name, args);
      return ok(id, { content: [{ type: 'text', text: JSON.stringify(out, null, 2) }] });
    } catch (e) {
      return ok(id, { content: [{ type: 'text', text: '执行失败：' + e.message }], isError: true });
    }
  }
  err(id, -32601, '未实现的方法：' + m);
});
rl.on('close', () => process.exit(0));
