import { Chess } from './lib/chess.js';

/* ---------------- Stockfish (WASM, in a Web Worker) ---------------- */
class Engine {
  constructor() {
    const mt = self.crossOriginIsolated && typeof SharedArrayBuffer !== 'undefined';
    this.flavor = mt ? 'multi-threaded' : 'single-threaded';
    this.worker = new Worker(mt ? 'engine/stockfish-19-lite.js' : 'engine/stockfish-19-lite-single.js');
    this.listeners = new Set();
    this.worker.onmessage = (e) => { const l = typeof e.data === 'string' ? e.data : String(e.data); this.listeners.forEach(f => f(l)); };
    this.busy = Promise.resolve();
    this.threads = mt ? Math.max(1, Math.min(8, (navigator.hardwareConcurrency || 2) - 1)) : 1;
  }
  send(c) { this.worker.postMessage(c); }
  waitFor(pred) {
    return new Promise(res => { const f = (l) => { if (pred(l)) { this.listeners.delete(f); res(l); } }; this.listeners.add(f); });
  }
  async init() {
    this.send('uci'); await this.waitFor(l => l === 'uciok');
    this.send(`setoption name Threads value ${this.threads}`);
    this.send('setoption name Hash value 64');
    this.send('isready'); await this.waitFor(l => l === 'readyok');
  }
  // Serialized search. Resolves with {lines:[{multipv,depth,score:{cp|mate},pv:[uci]}], bestmove}
  analyse(fen, { depth = 18, multipv = 1, onInfo, isStale } = {}) {
    const run = async () => {
      this.cancelled = false;
      this.send(`setoption name MultiPV value ${multipv}`);
      this.send('isready'); await this.waitFor(l => l === 'readyok');
      if (isStale && isStale()) return { lines: [], bestmove: null, stale: true };
      const lines = [];
      const onLine = (l) => {
        if (!l.startsWith('info') || !l.includes(' pv ')) return;
        const info = parseInfo(l); if (!info) return;
        lines[info.multipv - 1] = info;
        onInfo && onInfo(lines.filter(Boolean), fen);
      };
      this.listeners.add(onLine);
      this.send(`position fen ${fen}`);
      this.send(`go depth ${depth}`);
      const bm = await this.waitFor(l => l.startsWith('bestmove'));
      this.listeners.delete(onLine);
      return { lines: lines.filter(Boolean), bestmove: bm.split(' ')[1] };
    };
    const p = this.busy.then(run, run);
    this.busy = p.catch(() => {});
    return p;
  }
  stop() { this.cancelled = true; this.send('stop'); }
}

function parseInfo(l) {
  const t = l.split(' '); const o = { multipv: 1 };
  for (let i = 0; i < t.length; i++) {
    if (t[i] === 'depth') o.depth = +t[++i];
    else if (t[i] === 'multipv') o.multipv = +t[++i];
    else if (t[i] === 'score') { const k = t[++i]; o.score = { [k]: +t[++i] }; }
    else if (t[i] === 'nodes') o.nodes = +t[++i];
    else if (t[i] === 'nps') o.nps = +t[++i];
    else if (t[i] === 'pv') { o.pv = t.slice(i + 1); break; }
  }
  return o.score && o.pv ? o : null;
}

/* ---------------- Eval maths (lichess-style win % / accuracy) ---------------- */
// Score from side-to-move -> White's POV
const toWhite = (s, turn) => turn === 'w' ? s : (s.mate !== undefined ? { mate: -s.mate } : { cp: -s.cp });
const cpOf = (s) => s.mate !== undefined ? (s.mate > 0 ? 10000 - s.mate : -10000 - s.mate) : s.cp;
const winPct = (s) => { const cp = Math.max(-1000, Math.min(1000, cpOf(s))); return 50 + 50 * (2 / (1 + Math.exp(-0.00368208 * cp)) - 1); };
const fmtScore = (s) => s.mate !== undefined ? (s.mate === 0 ? '#' : `${s.mate > 0 ? '' : '-'}M${Math.abs(s.mate)}`) : `${s.cp > 0 ? '+' : ''}${(s.cp / 100).toFixed(2)}`;
const moveAccuracy = (drop) => Math.max(0, Math.min(100, 103.1668 * Math.exp(-0.04354 * drop) - 3.1669));
function baseClass(drop, isBest) {
  if (isBest) return 'best';
  if (drop < 2) return 'excellent';
  if (drop < 5) return 'good';
  if (drop < 10) return 'inaccuracy';
  if (drop < 20) return 'mistake';
  return 'blunder';
}
// Chess.com-style move ratings: icon, label, colour
const KINDS = {
  brilliant:  { sym: '!!', label: 'Brilliant',  color: '#1baca6' },
  great:      { sym: '!',  label: 'Great',      color: '#5c8bb0' },
  best:       { sym: '★',  label: 'Best',       color: '#81b64c' },
  excellent:  { sym: '👍', label: 'Excellent',  color: '#81b64c' },
  good:       { sym: '✓',  label: 'Good',       color: '#95b776' },
  book:       { sym: '📖', label: 'Book',       color: '#a88865' },
  inaccuracy: { sym: '?!', label: 'Inaccuracy', color: '#f7c631' },
  mistake:    { sym: '?',  label: 'Mistake',    color: '#ffa459' },
  miss:       { sym: '✗',  label: 'Miss',       color: '#ff7769' },
  blunder:    { sym: '??', label: 'Blunder',    color: '#fa412d' },
};
const KIND_ORDER = Object.keys(KINDS);
const badge = (k, cls = 'badge') => `<span class="${cls}" style="background:${KINDS[k].color}" title="${KINDS[k].label}">${KINDS[k].sym}</span>`;
const VAL = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 };
function material(c, color) {
  let s = 0;
  for (const row of c.board()) for (const p of row) if (p) s += (p.color === color ? 1 : -1) * VAL[p.type];
  return s;
}
// Estimated performance rating from accuracy (rough fit to Chess.com Game Review; an estimate only)
function estRating(acc) {
  const pts = [[0, 100], [40, 250], [50, 400], [60, 700], [70, 1000], [75, 1250], [80, 1500], [85, 1800], [90, 2150], [93, 2400], [96, 2700], [100, 3100]];
  for (let i = 1; i < pts.length; i++) if (acc <= pts[i][0]) {
    const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
    return Math.round((y0 + (acc - x0) / (x1 - x0) * (y1 - y0)) / 50) * 50;
  }
  return 3100;
}

/* ---------------- State ---------------- */
const $ = (id) => document.getElementById(id);
const state = {
  start: new Chess().fen(),
  main: [],          // [{san, uci, fenAfter}]
  fens: [],          // fens[i] = position after i plies (fens[0]=start)
  idx: 0,            // ply index into mainline
  vari: [],          // exploratory moves played from mainline[idx] (uci)
  evals: [],         // evals[i] = {score(white POV), best, pv} for fens[i]
  review: [],        // review[i] for move i+1 (ply) => {drop, cls, acc}
  flipped: false,
  sel: null,
  headers: {},
  reviewing: false,
};
let engine;
let liveToken = 0;

/* ---------------- Game loading ---------------- */
function loadGame(chess, startFen) {
  const hist = chess.history({ verbose: true });
  state.start = startFen || hist[0]?.before || chess.fen();
  state.headers = chess.getHeaders ? chess.getHeaders() : chess.header();
  state.main = hist.map(m => ({ san: m.san, uci: m.from + m.to + (m.promotion || ''), fenAfter: m.after }));
  state.fens = [state.start, ...state.main.map(m => m.fenAfter)];
  state.idx = 0; state.vari = []; state.evals = []; state.review = [];
  $('summary').innerHTML = headerLine();
  render(); drawGraph();
}
function headerLine() {
  const h = state.headers || {};
  if (!h.White || h.White === '?') return '';
  return `<div><b>${esc(h.White)}</b> (${esc(h.WhiteElo || '?')}) vs <b>${esc(h.Black)}</b> (${esc(h.BlackElo || '?')}) — ${esc(h.Result || '')} <span class="muted">${esc((h.Date || '').includes('?') ? '' : h.Date)}</span></div>`;
}
const esc = (s) => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function loadPgn(pgn) {
  const c = new Chess();
  try { c.loadPgn(pgn.trim()); } catch (e) { alert('Could not parse PGN: ' + e.message); return; }
  const h = c.getHeaders ? c.getHeaders() : c.header();
  let start = h.FEN;
  if (!start) start = new Chess().fen();
  loadGame(c, start);
}

/* ---------------- Position helpers ---------------- */
function currentChess() {
  const c = new Chess(state.fens[state.idx]);
  for (const u of state.vari) c.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] });
  return c;
}
function lastMoveSquares() {
  if (state.vari.length) { const u = state.vari.at(-1); return [u.slice(0, 2), u.slice(2, 4)]; }
  if (state.idx > 0) { const u = state.main[state.idx - 1].uci; return [u.slice(0, 2), u.slice(2, 4)]; }
  return [];
}

/* ---------------- Board rendering ---------------- */
const FILES = 'abcdefgh';
function render() {
  const c = currentChess();
  const board = $('board');
  board.innerHTML = '';
  const last = lastMoveSquares();
  const targets = state.sel ? c.moves({ square: state.sel, verbose: true }).map(m => m.to) : [];
  for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) {
    const rank = state.flipped ? r + 1 : 8 - r, file = state.flipped ? 7 - f : f;
    const sq = FILES[file] + rank;
    const d = document.createElement('div');
    d.className = 'sq ' + ((file + rank) % 2 ? 'l' : 'd');
    if (last.includes(sq)) d.classList.add('last');
    if (state.sel === sq) d.classList.add('sel');
    if (targets.includes(sq)) d.classList.add('tgt');
    const p = c.get(sq);
    if (p) d.innerHTML = `<span class="pc ${p.color}${p.type}"></span>`;
    if (r === 7) d.innerHTML += `<span class="coord f">${FILES[file]}</span>`;
    if (f === 0) d.innerHTML += `<span class="coord r">${rank}</span>`;
    d.onclick = () => onSquare(sq, c);
    board.appendChild(d);
  }
  board.insertAdjacentHTML('beforeend', '<svg id="arrows" viewBox="0 0 800 800"></svg>');
  renderMoves();
  const ev = state.vari.length ? null : state.evals[state.idx];
  if (ev) { setEvalBar(ev.score); drawArrow(ev.best); }
  const rv = !state.vari.length && state.idx > 0 ? state.review[state.idx - 1] : null;
  if (rv) {
    const to = state.main[state.idx - 1].uci.slice(2, 4);
    const [x, y] = sqXY(to);
    board.insertAdjacentHTML('beforeend', `<div class="sqbadge" style="left:${(x + 50) / 8}%;top:${(y - 50) / 8}%">${badge(rv.cls, 'badge big')}</div>`);
  }
  $('comment').innerHTML = rv ? commentFor(state.idx - 1, rv) : '';
  if (!state.reviewing) startLive();
}

function sqXY(sq) {
  let f = FILES.indexOf(sq[0]), r = 8 - +sq[1];
  if (state.flipped) { f = 7 - f; r = 7 - r; }
  return [f * 100 + 50, r * 100 + 50];
}
function drawArrow(uci, color = 'rgba(40,160,80,0.8)') {
  const svg = $('arrows'); if (!svg || !uci) return;
  const [x1, y1] = sqXY(uci.slice(0, 2)), [x2, y2] = sqXY(uci.slice(2, 4));
  const a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1) - 30;
  const ex = x1 + Math.cos(a) * L, ey = y1 + Math.sin(a) * L;
  svg.innerHTML = `<defs><marker id="ah" markerWidth="4" markerHeight="4" refX="2" refY="2" orient="auto"><path d="M0,0 L4,2 L0,4 z" fill="${color}"/></marker></defs>
    <line x1="${x1}" y1="${y1}" x2="${ex}" y2="${ey}" stroke="${color}" stroke-width="16" stroke-linecap="round" marker-end="url(#ah)"/>`;
}
function setEvalBar(s) {
  const w = winPct(s);
  $('evalfill').style.height = (state.flipped ? 100 - w : w) + '%';
  $('evaltext').textContent = fmtScore(s);
}

function onSquare(sq, c) {
  if (state.reviewing) return;
  if (state.sel) {
    const mv = c.moves({ square: state.sel, verbose: true }).find(m => m.to === sq);
    if (mv) {
      const uci = mv.from + mv.to + (mv.promotion ? 'q' : '');
      // If the move matches the mainline continuation, just step forward
      if (!state.vari.length && state.main[state.idx]?.uci === uci) state.idx++;
      else state.vari.push(uci);
      state.sel = null; render(); return;
    }
  }
  const p = c.get(sq);
  state.sel = p && p.color === c.turn() ? sq : null;
  render();
}

/* ---------------- Move list ---------------- */
function renderMoves() {
  const el = $('moves'); let h = '';
  for (let i = 0; i < state.main.length; i++) {
    if (i % 2 === 0) h += `<span class="no">${Math.floor(i / 2) + 1}.</span>`;
    const rv = state.review[i];
    const cls = rv ? badge(rv.cls) : '';
    h += `<span class="mv ${state.idx === i + 1 && !state.vari.length ? 'cur' : ''}" data-i="${i + 1}">${cls}${state.main[i].san}</span>`;
  }
  if (state.main.length % 2 === 1) h += '<span></span>';
  if (state.vari.length) h += `<span></span><span class="muted" style="grid-column:span 2">Exploring variation (${state.vari.length} moves) — ◀ to go back</span>`;
  el.innerHTML = h;
  el.querySelectorAll('.mv').forEach(m => m.onclick = () => goto(+m.dataset.i));
  const cur = el.querySelector('.cur');
  if (cur) { // scroll only the move list, never the page
    const t = cur.offsetTop - el.offsetTop;
    if (t < el.scrollTop || t > el.scrollTop + el.clientHeight - cur.offsetHeight) el.scrollTop = t - el.clientHeight / 2;
  }
}
function goto(i) { state.vari = []; state.sel = null; state.idx = Math.max(0, Math.min(state.main.length, i)); render(); }

/* ---------------- Live multi-PV analysis of current position ---------------- */
async function startLive() {
  if (!engine) return;
  const token = ++liveToken;
  engine.stop();
  const c = currentChess();
  const fen = c.fen(), turn = c.turn();
  if (c.isGameOver()) { $('lines').innerHTML = `<div class="muted">${c.isCheckmate() ? 'Checkmate' : 'Draw'}</div>`; return; }
  const depth = +$('depth').value + 4, multipv = +$('multipv').value;
  await engine.analyse(fen, {
    depth, multipv,
    isStale: () => token !== liveToken,
    onInfo: (lines) => {
      if (token !== liveToken) return;
      showLines(lines, fen, turn);
      const top = lines[0]; if (!top) return;
      setEvalBar(toWhite(top.score, turn));
      drawArrow(top.pv[0]);
    },
  });
}
function showLines(lines, fen, turn) {
  const d = lines[0]?.depth ?? 0;
  $('lines').innerHTML = `<div class="muted">Stockfish 19 · depth ${d} · ${engine.flavor}</div>` + lines.map(l => {
    const s = toWhite(l.score, turn);
    return `<div class="line"><span class="score">${fmtScore(s)}</span>${pvToSan(fen, l.pv.slice(0, 12))}</div>`;
  }).join('');
}
function pvToSan(fen, pv) {
  const c = new Chess(fen); const out = [];
  for (const u of pv) {
    const n = c.moveNumber(), t = c.turn();
    let m; try { m = c.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }); } catch { break; }
    out.push((t === 'w' ? n + '. ' : (out.length === 0 ? n + '… ' : '')) + m.san);
  }
  return out.join(' ');
}

/* ---------------- Full game review ---------------- */
async function analyzeGame() {
  if (!state.main.length) { alert('Load a game first.'); return; }
  state.reviewing = true; liveToken++; engine.stop();
  const depth = +$('depth').value;
  const prog = $('progress'); prog.classList.remove('hidden'); prog.max = state.fens.length; prog.value = 0;
  state.evals = []; state.review = [];
  for (let i = 0; i < state.fens.length; i++) {
    if (!state.reviewing) break;
    const c = new Chess(state.fens[i]), turn = c.turn();
    if (c.isCheckmate()) state.evals[i] = { score: { cp: turn === 'w' ? -10000 : 10000 } };
    else if (c.isGameOver()) state.evals[i] = { score: { cp: 0 } };
    else {
      const r = await engine.analyse(state.fens[i], { depth, multipv: 2 });
      if (!state.reviewing) break;
      const top = r.lines[0], second = r.lines[1];
      state.evals[i] = { score: toWhite(top.score, turn), best: r.bestmove, pv: top.pv, second: second && toWhite(second.score, turn) };
    }
    prog.value = i + 1;
    if (i > 0) computeReview(i - 1);
    if (i % 4 === 0) { renderMoves(); drawGraph(); }
  }
  state.reviewing = false; prog.classList.add('hidden');
  summarize(); render(); drawGraph();
}
function computeReview(i) {
  const before = state.evals[i], after = state.evals[i + 1];
  if (!before || !after) return;
  const pos = new Chess(state.fens[i]), color = pos.turn(), white = color === 'w';
  const mine = (s) => white ? winPct(s) : 100 - winPct(s);   // win % for the side that moved
  const wBefore = mine(before.score), wAfter = mine(after.score);
  const drop = Math.max(0, wBefore - wAfter);
  const isBest = before.best === state.main[i].uci;
  let cls = baseClass(drop, isBest);

  // Book: early, sound opening moves (no opening database; heuristic)
  if (i < 10 && drop < 3) cls = 'book';

  // Brilliant: a sound piece sacrifice. Near-best move that still leaves material
  // down after the opponent's best reply, without leaving you worse.
  if (drop < 2 && after.pv?.length && wAfter >= 45 && wBefore < 97) {
    const c = new Chess(state.fens[i + 1]);
    const matBefore = material(pos, color);
    try { const u = after.pv[0]; c.move({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] }); } catch {}
    const matAfterReply = material(c, color);
    if (matBefore - matAfterReply >= 2 && cls !== 'book') cls = 'brilliant';
  }

  // Great: the only good move (the second-best move was much worse)
  if (cls === 'best' && before.second && mine(before.score) - mine(before.second) >= 15 && wBefore < 97) cls = 'great';

  // Miss: opponent just erred and you didn't punish it (but didn't lose the game either)
  const prev = state.review[i - 1];
  if (prev && ['mistake', 'blunder'].includes(prev.cls) && ['mistake', 'blunder'].includes(cls) && wAfter >= 35) cls = 'miss';

  state.review[i] = { drop, cls, acc: moveAccuracy(drop), white, wBefore, wAfter };
}
function summarize() {
  const side = (w) => state.review.filter(r => r && r.white === w);
  const acc = (arr) => {
    if (!arr.length) return 0;
    const mean = arr.reduce((a, r) => a + r.acc, 0) / arr.length;
    const harm = arr.length / arr.reduce((a, r) => a + 1 / Math.max(r.acc, 1), 0);
    return (mean + harm) / 2;
  };
  const count = (arr, k) => arr.filter(r => r.cls === k).length;
  const W = side(true), B = side(false), aW = acc(W), aB = acc(B);
  const h = state.headers || {};
  const name = (n, d) => esc(n && n !== '?' ? n : d);
  $('summary').innerHTML = headerLine() + `<table class="review">
    <tr><th></th><th>${name(h.White, 'White')}</th><th>${name(h.Black, 'Black')}</th></tr>
    <tr><td>Accuracy</td><td><span class="accbox w">${aW.toFixed(1)}</span></td><td><span class="accbox b">${aB.toFixed(1)}</span></td></tr>
    <tr><td title="Estimated from accuracy, like Chess.com's Game Rating. A rough guide, not an official number.">Game rating (est.)</td><td><b>${estRating(aW)}</b></td><td><b>${estRating(aB)}</b></td></tr>
    ${KIND_ORDER.map(k => `<tr><td class="kind" style="color:${KINDS[k].color}">${badge(k)} ${KINDS[k].label}</td><td>${count(W, k)}</td><td>${count(B, k)}</td></tr>`).join('')}
  </table>`;
}
function commentFor(i, rv) {
  const m = state.main[i], ev = state.evals[i];
  const text = {
    brilliant: 'is brilliant!', great: 'is a great move!', best: 'is the best move', excellent: 'is excellent',
    good: 'is good', book: 'is a book move', inaccuracy: 'is an inaccuracy', mistake: 'is a mistake',
    miss: 'is a miss: your opponent slipped and you didn\'t punish it', blunder: 'is a blunder',
  }[rv.cls];
  let s = `${badge(rv.cls, 'badge big')} <b>${m.san}</b> ${text}`;
  const after = state.evals[i + 1];
  if (after) s += ` <span class="muted">(${fmtScore(after.score)})</span>`;
  if (!['best', 'brilliant', 'great', 'book'].includes(rv.cls) && ev?.best) {
    s += `<div class="muted">Best was <b>${pvToSan(state.fens[i], [ev.best]).replace(/^\d+\.+(…)? ?/, '')}</b> (${fmtScore(ev.score)})</div>`;
  }
  return s;
}

/* ---------------- Eval graph ---------------- */
function drawGraph() {
  const cv = $('graph'), ctx = cv.getContext('2d');
  cv.width = cv.clientWidth * devicePixelRatio; cv.height = 110 * devicePixelRatio;
  const W = cv.width, H = cv.height, n = Math.max(1, state.fens.length - 1);
  ctx.fillStyle = '#333'; ctx.fillRect(0, 0, W, H);
  const pts = state.evals.map((e, i) => e && [i / n * W, H - winPct(e.score) / 100 * H]).filter(Boolean);
  if (pts.length) {
    ctx.beginPath(); ctx.moveTo(0, H);
    pts.forEach(([x, y]) => ctx.lineTo(x, y));
    ctx.lineTo(pts.at(-1)[0], H); ctx.closePath(); ctx.fillStyle = '#eee'; ctx.fill();
  }
  ctx.strokeStyle = '#777'; ctx.beginPath(); ctx.moveTo(0, H / 2); ctx.lineTo(W, H / 2); ctx.stroke();
  state.review.forEach((r, i) => {
    if (!r || !['mistake', 'blunder', 'inaccuracy', 'miss', 'brilliant', 'great'].includes(r.cls)) return;
    const e = state.evals[i + 1]; if (!e) return;
    ctx.fillStyle = KINDS[r.cls].color;
    ctx.beginPath(); ctx.arc((i + 1) / n * W, H - winPct(e.score) / 100 * H, 4 * devicePixelRatio, 0, 7); ctx.fill();
  });
  ctx.strokeStyle = '#5aa0ff'; ctx.lineWidth = 2;
  const x = state.idx / n * W; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
}

/* ---------------- Importers ---------------- */
async function fetchLichess(user) {
  const r = await fetch(`https://lichess.org/api/games/user/${encodeURIComponent(user)}?max=30&pgnInJson=true&opening=true`, { headers: { Accept: 'application/x-ndjson' } });
  if (!r.ok) throw new Error('Lichess: ' + r.status);
  const txt = await r.text();
  return txt.trim().split('\n').filter(Boolean).map(l => JSON.parse(l)).map(g => ({
    pgn: g.pgn,
    label: `${g.players.white.user?.name || 'AI'} vs ${g.players.black.user?.name || 'AI'} · ${g.speed} · ${g.winner || 'draw'} · ${new Date(g.createdAt).toLocaleDateString()}`,
  }));
}
async function fetchChesscom(user) {
  const a = await fetch(`https://api.chess.com/pub/player/${encodeURIComponent(user.toLowerCase())}/games/archives`);
  if (!a.ok) throw new Error('Chess.com: ' + a.status);
  const { archives } = await a.json();
  const games = [];
  for (const url of archives.slice(-2).reverse()) {
    const r = await fetch(url); if (!r.ok) continue;
    games.push(...(await r.json()).games.reverse());
  }
  return games.filter(g => g.pgn && g.rules === 'chess').slice(0, 40).map(g => ({
    pgn: g.pgn,
    label: `${g.white.username} (${g.white.result}) vs ${g.black.username} (${g.black.result}) · ${g.time_class} · ${new Date(g.end_time * 1000).toLocaleDateString()}`,
  }));
}
function showGameList(games) {
  const el = $('gameList');
  el.innerHTML = games.length ? '' : '<div class="muted">No games found.</div>';
  games.forEach(g => { const d = document.createElement('div'); d.textContent = g.label; d.onclick = () => loadPgn(g.pgn); el.appendChild(d); });
}

/* ---------------- Wiring ---------------- */
document.querySelectorAll('.tabs button').forEach(b => b.onclick = () => {
  document.querySelectorAll('.tabs button').forEach(x => x.classList.toggle('active', x === b));
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('hidden', t.id !== 'tab-' + b.dataset.tab));
});
$('loadPgn').onclick = () => loadPgn($('pgnInput').value);
$('loadFen').onclick = () => {
  try { const c = new Chess($('fenInput').value.trim()); state.headers = {}; loadGame(c, c.fen()); } catch (e) { alert('Invalid FEN: ' + e.message); }
};
const wrapFetch = (fn, input) => async () => {
  const u = $(input).value.trim(); if (!u) return;
  $('gameList').innerHTML = '<div class="muted">Loading…</div>';
  try { showGameList(await fn(u)); } catch (e) { $('gameList').innerHTML = `<div class="blunder">${esc(e.message)}</div>`; }
};
$('fetchLichess').onclick = wrapFetch(fetchLichess, 'lichessUser');
$('fetchChesscom').onclick = wrapFetch(fetchChesscom, 'chesscomUser');
$('analyze').onclick = analyzeGame;
$('stop').onclick = () => { state.reviewing = false; liveToken++; engine?.stop(); };
$('first').onclick = () => goto(0);
$('last').onclick = () => goto(state.main.length);
$('prev').onclick = () => { if (state.vari.length) { state.vari.pop(); render(); } else goto(state.idx - 1); };
$('next').onclick = () => { if (!state.vari.length) goto(state.idx + 1); };
$('flip').onclick = () => { state.flipped = !state.flipped; render(); };
$('multipv').onchange = () => render();
$('graph').onclick = (e) => { const r = e.target.getBoundingClientRect(); goto(Math.round((e.clientX - r.left) / r.width * (state.fens.length - 1))); };
document.addEventListener('keydown', (e) => {
  if (['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return;
  if (e.key === 'ArrowLeft') $('prev').click();
  else if (e.key === 'ArrowRight') $('next').click();
  else if (e.key === 'Home') $('first').click();
  else if (e.key === 'End') $('last').click();
  else if (e.key === 'f') $('flip').click();
});
window.addEventListener('resize', drawGraph);

loadGame(new Chess());
engine = new Engine();
engine.init().then(() => {
  $('engineStatus').textContent = `Stockfish 19 (NNUE, ${engine.flavor}, ${engine.threads} thread${engine.threads > 1 ? 's' : ''}) ready`;
  render();
}).catch(e => { $('engineStatus').textContent = 'Engine failed to load: ' + e; });
