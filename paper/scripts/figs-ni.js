// Figures of the software article that figs.js does not make: the H-reflex recruitment curve before
// and after the correction of coincident events, the Hill muscle before and after its correction,
// the dependence on the step and on the seed, the force variability, and the timings.
// Each figure reads measured data from a folder given below and writes SVG + HTML (pdf.js prints
// the HTML to PDF). Run from the root of the repository that holds the data:
//
//   node paper/scripts/figs-ni.js <output folder> [hreflex] [hill] [step] [forcevar] [timing]
//
// With no figure named, it makes every figure whose data are present.
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const S = require('./svg.js');
const { Panel, text, legend, svg, html, BLACK, BLUE, VERM, GREY, f } = S;

const OUT = process.argv[2];
if (!OUT) { console.error('usage: node figs-ni.js <output folder> [hreflex] [hill] [step] [forcevar] [timing]'); process.exit(2); }
const WANT = process.argv.slice(3);
fs.mkdirSync(OUT, { recursive: true });

// Where each figure reads its data, relative to the current folder.
const DATA = {
  hreflex: 'paper/simulations/coincident-h-reflex/sweeps/step-0.05',
  hill: 'paper/simulations/hill-muscle',
  step: 'paper/simulations/engine-4.8.0',
  forcevar: 'paper/simulations/variability/results/complement/records',
  timing: 'paper/simulations/timing/timings.csv',
};

function emit(name, w, h, body) {
  const s = svg(w, h, body);
  fs.writeFileSync(path.join(OUT, name + '.svg'), s);
  fs.writeFileSync(path.join(OUT, name + '.html'), html(w, h, s));
  console.log(name, w + 'x' + h + ' mm', (s.length / 1024).toFixed(0) + ' kB');
}
const mean = a => a.reduce((s, x) => s + x, 0) / a.length;
const sd = a => { const m = mean(a); return Math.sqrt(a.reduce((s, x) => s + (x - m) * (x - m), 0) / (a.length - 1)); };
// 97.5% quantile of Student's t, by degrees of freedom.
const T975 = { 1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201, 14: 2.145, 19: 2.093 };
const ci95 = a => T975[a.length - 1] * sd(a) / Math.sqrt(a.length);

function csv(file) {
  let buf = fs.readFileSync(file);
  if (file.endsWith('.gz')) buf = zlib.gunzipSync(buf);
  const lines = buf.toString('utf8').split(/\r?\n/).filter(l => l.length);
  return { header: lines[0].split(','), rows: lines.slice(1).map(l => l.split(',')) };
}
/** Filled band between two curves, in panel coordinates. */
function band(p, x, lo, hi, fill) {
  let d = '';
  for (let i = 0; i < x.length; i++) d += (i ? 'L' : 'M') + f(p.X(x[i])) + ',' + f(p.Y(hi[i]));
  for (let i = x.length - 1; i >= 0; i--) d += 'L' + f(p.X(x[i])) + ',' + f(p.Y(lo[i]));
  return `<path d="${d}Z" fill="${fill}" fill-opacity="0.22" stroke="none"/>`;
}
function dot(p, x, y, o = {}) {
  return `<circle cx="${f(p.X(x))}" cy="${f(p.Y(y))}" r="${o.r || 0.55}" fill="${o.fill || BLACK}" stroke="${o.stroke || 'none'}" stroke-width="0.2"/>`;
}
function vbar(p, x, lo, hi, o = {}) {
  return `<path d="M${f(p.X(x))},${f(p.Y(lo))}V${f(p.Y(hi))}" stroke="${o.stroke || BLACK}" stroke-width="${o.width || 0.25}" fill="none"/>`;
}

const FIGS = {};

// ------------------------------------------------- H-reflex recruitment curve, before and after
// Data: one sweep.csv per seed and engine, written by `remoto sweep --protocol hm` (stimulus
// intensity, M and H peak-to-peak amplitude, motoneurons in the M wave and in the H reflex).
FIGS.hreflex = function () {
  const root = DATA.hreflex;
  const load = cond => {
    const dir = path.join(root, cond);
    const seeds = fs.readdirSync(dir).filter(d => /^s\d+$/.test(d)).sort((a, b) => +a.slice(1) - +b.slice(1));
    return seeds.map(s => csv(path.join(dir, s, 'sweep.csv')).rows.map(r => r.map(Number)));
  };
  const before = load('before'), after = load('after');
  const n = before.length, I = before[0].map(r => r[0]);
  if (after.length !== n) throw new Error('the two engines have different numbers of seeds');
  const col = (runs, c) => I.map((_, k) => runs.map(r => r[k][c]));
  const stat = (runs, c) => { const v = col(runs, c); return { m: v.map(mean), lo: v.map(a => Math.min(...a)), hi: v.map(a => Math.max(...a)) }; };
  const Hb = stat(before, 2), Ha = stat(after, 2), Mb = stat(before, 1), Ma = stat(after, 1);
  // paired difference of the motoneurons recruited in the H reflex
  const dN = I.map((_, k) => before.map((r, s) => after[s][k][4] - r[k][4]));
  const dm = dN.map(mean), dc = dN.map(ci95);
  const hmaxB = before.map(r => Math.max(...r.map(x => x[2]))), hmaxA = after.map(r => Math.max(...r.map(x => x[2])));
  const dH = hmaxA.map((x, s) => x - hmaxB[s]);
  console.log(`  hreflex: ${n} seeds; Hmax ${mean(hmaxB).toFixed(3)} -> ${mean(hmaxA).toFixed(3)} mV, paired difference ${mean(dH).toFixed(3)} +- ${ci95(dH).toFixed(3)} mV (95% CI)`);
  console.log(`  hreflex: largest difference between the two M curves ${Math.max(...I.map((_, k) => Math.abs(Ma.m[k] - Mb.m[k]))).toFixed(4)} mV`);

  const W = 174, H = 64, o = [];
  const a = new Panel({ x: 14, y: 7, w: 68, h: 43 }, [10, 20], [0, 8], { id: 'hra', tag: 'a', xlabel: 'Stimulus intensity (mA)', ylabel: 'Peak-to-peak amplitude (mV)', xticks: [10, 12, 14, 16, 18, 20], yticks: [0, 2, 4, 6, 8], yoff: 8 });
  a.raw(band(a, I, Hb.lo, Hb.hi, VERM)).raw(band(a, I, Ha.lo, Ha.hi, BLACK));
  a.poly(I, Ma.m, { stroke: GREY, width: 0.35 });
  a.poly(I, Hb.m, { stroke: VERM, width: 0.4, dash: '1.2 0.6' }).poly(I, Ha.m, { width: 0.4 });
  a.label(19.8, 6.2, 'M wave', { anchor: 'end', fill: GREY });
  o.push(a.render());
  o.push(legend(17, 11, [{ label: 'H reflex, corrected', stroke: BLACK }, { label: 'H reflex, before', stroke: VERM, dash: '1.2 0.6' }]));
  const b = new Panel({ x: 104, y: 7, w: 68, h: 43 }, [10, 20], [-20, 120], { id: 'hrb', tag: 'b', xlabel: 'Stimulus intensity (mA)', ylabel: '\u0394 motoneurons in the H reflex', xticks: [10, 12, 14, 16, 18, 20], yticks: [0, 40, 80, 120], yoff: 9.5 });
  b.hline(0);
  b.poly(I, dm, { width: 0.3 });
  I.forEach((x, k) => { b.raw(vbar(b, x, dm[k] - dc[k], dm[k] + dc[k])); b.raw(dot(b, x, dm[k])); });
  o.push(b.render());
  emit('Fig-hreflex', W, H, o.join('\n'));
};

// --------------------------------------------------- Hill-type muscle, before and after its fix
// Data: two runs of the same scenario and seed (triceps surae at a maximal descending command,
// 800 ms, step of 0.05 ms), one with the program of the commit that completed the Runge-Kutta
// step of the muscle and one with that of its parent. Each run keeps its manifest, its scenario,
// the hashes of every output and the outputs read here.
FIGS.hill = function () {
  const root = path.join(DATA.hill, 'runs');
  const ser = (run, name) => {
    const r = csv(path.join(root, run, 'results', name + '.csv.gz')).rows;
    return { t: r.map(x => +x[0]), v: r.map(x => +x[1]) };
  };
  const engine = run => JSON.parse(fs.readFileSync(path.join(root, run, 'manifest.json'), 'utf8')).engineVersion;
  const F = { before: ser('before', 'forca-SOL'), after: ser('after', 'forca-SOL') };
  const A = { before: ser('before', 'musculo-aceleracao-SOL'), after: ser('after', 'musculo-aceleracao-SOL') };
  const S = { before: ser('before', 'musculo-ativacao-s-SOL'), after: ser('after', 'musculo-ativacao-s-SOL') };
  const IA = { before: ser('before', 'fuso-ia-SOL'), after: ser('after', 'fuso-ia-SOL') };
  // the measures of the test of the repository, over the last 200 ms
  const win = s => s.v.filter((_, i) => s.t[i] >= 600);
  for (const run of ['before', 'after']) {
    const fw = win(F[run]); let alt = 0;
    for (let i = 0; i + 1 < fw.length; i++) alt += Math.abs(fw[i + 1] - fw[i]);
    alt /= (fw.length - 1) * mean(fw);
    const acc = Math.max(...win(A[run]).map(Math.abs));
    const first = F[run].t.find((t, i) => t > 100 && Math.abs(A[run].v[i]) > 10);
    console.log(`  hill: ${run} (${engine(run).replace('remoto-legacy-2b5-rng1-', '')}): from 600 ms, force ${mean(fw).toFixed(0)} N, change between samples ${(100 * alt).toPrecision(3)}% of the mean, acceleration up to ${acc.toPrecision(4)} m/s2, activation ${mean(win(S[run])).toFixed(3)}; Ia rate up to ${Math.max(...IA[run].v.filter((_, i) => IA[run].t[i] >= 200)).toFixed(0)} Hz after 200 ms; |acceleration| > 10 m/s2 first at ${first === undefined ? 'never' : first.toFixed(2) + ' ms'} after 100 ms`);
  }
  const t43 = S.before.t[S.before.v.findIndex(v => v > 0.43)];
  console.log(`  hill: activation of the slow units passes 0.43 at ${t43.toFixed(1)} ms (before)`);

  const W = 174, H = 62, o = [], tt = [0, 200, 400, 600, 800];
  const a = new Panel({ x: 15, y: 7, w: 40, h: 41 }, [0, 800], [0, 3600], { id: 'hia', tag: 'a', xlabel: 'Time (ms)', ylabel: 'Soleus force (N)', xticks: tt, yticks: [0, 1200, 2400, 3600], yoff: 10.5 });
  a.line(F.before.t, F.before.v, { stroke: VERM, width: 0.2 }).line(F.after.t, F.after.v, { width: 0.35 });
  o.push(a.render());
  o.push(legend(26, 39.5, [{ label: 'corrected', stroke: BLACK }, { label: 'before', stroke: VERM }]));
  // b: twenty-one consecutive samples
  const z0 = 700, z1 = 701, cut = s => { const t = [], v = []; s.t.forEach((x, i) => { if (x >= z0 - 1e-9 && x <= z1 + 1e-9) { t.push(x); v.push(s.v[i]); } }); return { t, v }; };
  const zb = cut(F.before), za = cut(F.after);
  const b = new Panel({ x: 73, y: 7, w: 40, h: 41 }, [z0 - 0.03, z1 + 0.03], [0, 3600], { id: 'hib', tag: 'b', xlabel: 'Time (ms)', ylabel: 'Soleus force (N)', xticks: [700, 700.5, 701], yticks: [0, 1200, 2400, 3600], yoff: 10.5 });
  b.poly(zb.t, zb.v, { stroke: VERM, width: 0.25 }).poly(za.t, za.v, { width: 0.35 });
  zb.t.forEach((x, i) => b.raw(dot(b, x, zb.v[i], { fill: VERM, r: 0.5 })));
  za.t.forEach((x, i) => b.raw(dot(b, x, za.v[i], { r: 0.5 })));
  o.push(b.render());
  // c: firing rate of the Ia afferents of the soleus spindles
  const c = new Panel({ x: 131, y: 7, w: 40, h: 41 }, [0, 800], [0, 2000], { id: 'hic', tag: 'c', xlabel: 'Time (ms)', ylabel: 'Ia rate of the soleus spindle (Hz)', xticks: tt, yticks: [0, 500, 1000, 1500, 2000], yoff: 10.5 });
  c.line(IA.before.t, IA.before.v, { stroke: VERM, width: 0.25 }).line(IA.after.t, IA.after.v, { width: 0.35 });
  o.push(c.render());
  emit('Fig-hill', W, H, o.join('\n'));
};

// ------------------------------------------------------------ integration step and seed
// Data: the tidy tables that paper/simulations/engine-4.8.0/collect.py writes from the outputs of
// `remoto converge` (a variant of the default scenario whose input is the same at every step,
// five steps, three seeds) and of `remoto sweep` (the stretch-reflex scenario, 5 s, ten seeds, at
// the default step and at half of it).
FIGS.step = function () {
  const root = DATA.step, o = [], W = 174, H = 62;
  const fixed = csv(path.join(root, 'fixed-realization.csv')).rows.map(r => ({ seed: +r[0], step: +r[1], force: +r[2], change: r[4] === '' ? null : +r[4] }));
  const seeds = [...new Set(fixed.map(r => r.seed))];
  const L2 = Math.log2, xt = [0.05, 0.025, 0.0125, 0.00625, 0.003125], yt = [0.005, 0.01, 0.02, 0.05, 0.1, 0.2];
  const a = new Panel({ x: 15, y: 7, w: 60, h: 41 }, [L2(0.0026), L2(0.06)], [Math.log10(0.004), Math.log10(0.4)], { id: 'sta', tag: 'a', xlabel: 'Integration step (ms)', ylabel: 'Error of the mean force (%)', xticks: xt.map(L2), yticks: yt.map(Math.log10), xfmt: v => String(+Math.pow(2, v).toPrecision(3)), yfmt: v => String(+Math.pow(10, v).toPrecision(1)), yoff: 10.5 });
  const marks = [{ fill: BLACK, stroke: BLACK }, { fill: '#FFFFFF', stroke: BLACK }, { fill: VERM, stroke: VERM }];
  const ratios = [], atDefault = [], atDefaultOwn = [];
  seeds.forEach((s, k) => {
    const rows = fixed.filter(r => r.seed === s).sort((p, q) => q.step - p.step);
    const d = rows.slice(1).map(r => r.change);            // changes from each step to its half, in %
    for (let i = 0; i + 1 < d.length; i++) ratios.push(d[i] / d[i + 1]);
    // error against the limit extrapolated from the two finest steps, assuming first order
    const tail = d[d.length - 1], err = rows.map((_, i) => Math.abs(d.slice(i).reduce((p, q) => p + q, 0) + tail));
    atDefault.push(err[0]);
    // the same error with the remainder extrapolated by the last ratio of the seed itself (a geometric
    // series); it is ill-conditioned when that ratio is near 1
    const r = d[d.length - 2] / tail, own = Math.abs(d.reduce((p, q) => p + q, 0) + tail / (r - 1));
    atDefaultOwn.push(own);
    a.poly(rows.map(r => L2(r.step)), err.map(Math.log10), { stroke: marks[k % 3].stroke, width: 0.25 });
    rows.forEach((r, i) => a.raw(dot(a, L2(r.step), Math.log10(err[i]), { ...marks[k % 3], r: 0.75 })));
    console.log(`  step: fixed realization, seed ${s}: changes ${d.join(', ')} %; error at ${rows[0].step} ms ${err[0].toFixed(3)} % (first-order remainder), ${own.toFixed(3)} % (remainder by its own last ratio, ${r.toFixed(2)})`);
  });
  if (ratios.length) console.log(`  step: order of convergence ${mean(ratios.map(L2)).toFixed(2)} over ${ratios.length} ratios; error at the default step ${Math.min(...atDefault).toFixed(2)} to ${Math.max(...atDefault).toFixed(2)} % (first-order remainder), ${Math.min(...atDefaultOwn).toFixed(2)} to ${Math.max(...atDefaultOwn).toFixed(2)} % (own ratio)`);
  const first = seeds.map(s => fixed.filter(r => r.seed === s).sort((p, q) => q.step - p.step)[1].change);
  if (first.length > 1) console.log(`  step: first halving with the realization fixed: ${mean(first).toFixed(3)} +- ${sd(first).toFixed(3)} % (mean and SD over ${first.length} seeds)`);
  // guide of slope 1, through the mean error at the default step
  const e0 = mean(atDefault) * 1.9;
  a.poly([L2(0.05), L2(0.003125)], [Math.log10(e0), Math.log10(e0 / 16)], { stroke: GREY, width: 0.2, dash: '0.8 0.8' });
  a.label(L2(0.05), Math.log10(e0 * 1.18), 'first order', { fill: GREY, anchor: 'end' });
  o.push(a.render());
  o.push(seeds.map((s, k) => `<circle cx="20" cy="${f(10 + 4 * k)}" r="0.75" fill="${marks[k % 3].fill}" stroke="${marks[k % 3].stroke}" stroke-width="0.2"/>` + text(22.5, 11 + 4 * k, 'seed ' + s)).join(''));

  const file = path.join(root, 'seeds-and-step.csv');
  if (fs.existsSync(file)) {
    const rows = csv(file).rows.map(r => ({ seed: +r[0], step: +r[1], force: +r[2] }));
    const at = st => rows.filter(r => r.step === st).sort((p, q) => p.seed - q.seed);
    const coarse = at(0.05), fine = at(0.025);
    const fc = coarse.map(r => r.force), m = mean(fc), s = sd(fc);
    console.log(`  step: ${coarse.length} seeds at 0.05 ms: mean soleus force ${m.toFixed(1)} N, SD ${s.toFixed(1)} N (${(100 * s / m).toFixed(2)} %)`);
    const pairs = fine.map(r => ({ seed: r.seed, fine: r.force, coarse: (coarse.find(q => q.seed === r.seed) || {}).force })).filter(p => p.coarse !== undefined);
    if (pairs.length > 1) {
      const ch = pairs.map(p => 100 * (p.fine - p.coarse) / p.coarse);
      const half = (T975[ch.length - 1] || tq(0.975, ch.length - 1)) * sd(ch) / Math.sqrt(ch.length);
      console.log(`  step: halving the step, ${pairs.length} seeds paired: change ${mean(ch).toFixed(2)} % (SD ${sd(ch).toFixed(2)} %; 95% CI ${(mean(ch) - half).toFixed(2)} to ${(mean(ch) + half).toFixed(2)} %); largest |change| ${Math.max(...ch.map(Math.abs)).toFixed(2)} %`);
    }
    const all = rows.map(r => r.force), lo = Math.floor(Math.min(...all) / 20) * 20, hi = Math.ceil(Math.max(...all) / 20) * 20;
    const sx = coarse.map(r => r.seed), b = new Panel({ x: 106, y: 7, w: 65, h: 41 }, [sx[0] - 0.6, sx[sx.length - 1] + 0.6], [lo, hi], { id: 'stb', tag: 'b', xlabel: 'Seed', ylabel: 'Mean soleus force (N)', xticks: sx.length > 12 ? sx.filter(v => v % 5 === 0) : sx, yoff: 10.5, ny: 4 });
    const rr = sx.length > 12 ? 0.6 : 0.75;
    b.hline(m, { dash: '0', stroke: GREY }).hline(m - s).hline(m + s);
    pairs.forEach(p => b.raw(vbar(b, p.seed, p.coarse, p.fine, { stroke: GREY, width: 0.2 })));
    fine.forEach(r => b.raw(dot(b, r.seed, r.force, { fill: '#FFFFFF', stroke: BLACK, r: rr })));
    coarse.forEach(r => b.raw(dot(b, r.seed, r.force, { r: rr })));
    o.push(b.render());
    // the legend sits above the panel: inside it, a seed near the top of the range would fall under the text
    o.push(`<circle cx="113" cy="3.6" r="0.75" fill="${BLACK}"/>` + text(115.5, 4.6, 'step of 0.05 ms') + (fine.length ? `<circle cx="143" cy="3.6" r="0.75" fill="#FFFFFF" stroke="${BLACK}" stroke-width="0.2"/>` + text(145.5, 4.6, 'step of 0.025 ms') : ''));
  }
  emit('Fig-step', W, H, o.join('\n'));
};

// ------------------------------------------------------------ force variability (use case)
// Data: one JSON record per run, written by python/examples/force_variability.py of the ReMoto
// repository (mean and SD of the filtered torque from 2 to 5 s). The exponent is the slope of
// log(SD) against log(mean torque), both in % of the simulated MVC, with the runs as points.
function tq(p, df) { // quantile of Student's t (Cornish-Fisher), for df > 10
  const z = p === 0.975 ? 1.959964 : NaN, z3 = z * z * z, z5 = z3 * z * z;
  return z + (z3 + z) / (4 * df) + (5 * z5 + 16 * z3 + 3 * z) / (96 * df * df);
}
function powerFit(pts) { // pts: [x, y], both positive; returns the exponent and its 95% interval
  const n = pts.length, X = pts.map(q => Math.log(q[0])), Y = pts.map(q => Math.log(q[1]));
  const mx = mean(X), my = mean(Y);
  let sxx = 0, sxy = 0; for (let i = 0; i < n; i++) { sxx += (X[i] - mx) * (X[i] - mx); sxy += (X[i] - mx) * (Y[i] - my); }
  const b = sxy / sxx, a = my - b * mx;
  let sse = 0; for (let i = 0; i < n; i++) { const e = Y[i] - a - b * X[i]; sse += e * e; }
  const h = tq(0.975, n - 2) * Math.sqrt(sse / (n - 2) / sxx);
  return { b, a, lo: b - h, hi: b + h, n };
}
FIGS.forcevar = function () {
  const root = DATA.forcevar, CEIL = 75; // the experiment reached 74.3% of the MVC
  const runs = (dir, cond) => fs.readdirSync(path.join(dir, cond)).filter(x => x.endsWith('.json'))
    .map(x => JSON.parse(fs.readFileSync(path.join(dir, cond, x), 'utf8')));
  const group = (dir, prefix) => {
    const mvc = Math.abs(mean(runs(dir, 'mvc').map(r => r.torque.mean)));
    const levels = fs.readdirSync(dir).filter(d => d.startsWith(prefix + '-')).sort((a, b) => +a.split('-')[1] - +b.split('-')[1]);
    const pts = [], lev = [];
    for (const d of levels) {
      const rs = runs(dir, d).map(r => [100 * Math.abs(r.torque.mean) / mvc, 100 * r.torque.sd / mvc]);
      pts.push(...rs);
      lev.push({ x: mean(rs.map(q => q[0])), y: mean(rs.map(q => q[1])), sd: sd(rs.map(q => q[1])), n: rs.length });
    }
    return { mvc, pts, lev };
  };
  const g = group(root, 'gamma2013'), p = group(root, 'poisson2013');
  const cal = path.join(root, '..', '..', 'cal30', 'records');
  const c = fs.existsSync(cal) ? group(cal, 'calibrated') : null;
  const fits = {
    gAll: powerFit(g.pts), gCut: powerFit(g.pts.filter(q => q[0] <= CEIL)),
    pAll: powerFit(p.pts), pCut: powerFit(p.pts.filter(q => q[0] <= CEIL)),
    cAll: c ? powerFit(c.pts) : null,
  };
  const show = (k, s) => fits[k] && console.log(`  forcevar: ${s}: exponent ${fits[k].b.toFixed(2)} (${fits[k].lo.toFixed(2)} to ${fits[k].hi.toFixed(2)}), ${fits[k].n} runs`);
  console.log(`  forcevar: MVC ${g.mvc.toFixed(2)} N.m`);
  show('gAll', 'gamma, every level'); show('gCut', 'gamma, up to 75% MVC'); show('pAll', 'Poisson, every level'); show('pCut', 'Poisson, up to 75% MVC'); show('cAll', 'calibrated commands, every level');

  const W = 174, H = 66, o = [], L = Math.log10;
  const xt = [10, 20, 40, 80], yt = [0.1, 0.2, 0.4, 0.8, 1.6];
  const a = new Panel({ x: 14, y: 7, w: 60, h: 44 }, [L(8), L(100)], [L(0.08), L(1.8)], { id: 'fva', tag: 'a', xlabel: 'Mean torque (% MVC)', ylabel: 'SD of the torque (% MVC)', xticks: xt.map(L), yticks: yt.map(L), xfmt: v => String(Math.round(Math.pow(10, v))), yfmt: v => String(Math.round(Math.pow(10, v) * 10) / 10), yoff: 9 });
  const fitLine = (ft, stroke, dash) => {
    const x0 = 9, x1 = CEIL, y = x => Math.exp(ft.a) * Math.pow(x, ft.b);
    a.poly([L(x0), L(x1)], [L(y(x0)), L(y(x1))], { stroke, width: 0.3, dash });
  };
  fitLine(fits.gCut, BLACK); fitLine(fits.pCut, VERM, '1.2 0.6');
  a.raw(`<path d="M${f(a.X(L(CEIL)))},${f(a.b.y)}V${f(a.b.y + a.b.h)}" stroke="${GREY}" stroke-width="0.15" stroke-dasharray="0.8 0.8" fill="none"/>`);
  for (const [grp, col, open] of [[g, BLACK, false], [p, VERM, true]]) {
    for (const q of grp.lev) {
      a.raw(vbar(a, L(q.x), L(Math.max(0.081, q.y - q.sd)), L(q.y + q.sd), { stroke: col, width: 0.2 }));
      a.raw(dot(a, L(q.x), L(q.y), { fill: open ? '#FFFFFF' : col, stroke: col, r: 0.7 }));
    }
  }
  // the slope the experiment found, as a guide: its position on the plot is arbitrary
  const gx0 = 10, gx1 = 22, gy0 = 0.85;
  a.poly([L(gx0), L(gx1)], [L(gy0), L(gy0 * Math.pow(gx1 / gx0, 0.80))], { stroke: BLUE, width: 0.3, dash: '0.5 0.5' });
  a.label(L(24), L(1.38), 'experiment, slope 0.80', { fill: BLUE });
  a.label(L(CEIL * 1.03), L(0.086), '75%', { fill: GREY });
  o.push(a.render());
  o.push(legend(47, 43, [{ label: 'gamma', stroke: BLACK }, { label: 'Poisson', stroke: VERM, dash: '1.2 0.6' }]));

  // b: the exponents and their 95% intervals
  const rows = [
    { label: 'Experiment (Watanabe et al. 2013)', b: 0.80, lo: 0.63, hi: 0.97, col: BLUE },
    { label: 'Model of 2013, gamma', b: 0.74, lo: 0.62, hi: 0.80, col: GREY },
    { label: 'Model of 2013, Poisson', b: 0.45, lo: 0.16, hi: 0.64, col: GREY },
    { label: 'ReMoto 4, gamma, up to 75% MVC', ...fits.gCut, col: BLACK },
    { label: 'ReMoto 4, Poisson, up to 75% MVC', ...fits.pCut, col: VERM },
  ];
  if (fits.cAll) rows.push({ label: 'ReMoto 4, gamma, torque-matched', ...fits.cAll, col: BLACK });
  rows.push({ label: 'ReMoto 4, gamma, every level', ...fits.gAll, col: BLACK });
  const n = rows.length;
  const b = new Panel({ x: 128, y: 7, w: 44, h: 44 }, [0, 1.05], [0, n], { id: 'fvb', xlabel: 'Exponent', xticks: [0, 0.25, 0.5, 0.75, 1], yticks: [], xfmt: v => String(v) });
  b.raw(`<rect x="${f(b.X(0.63))}" y="${f(b.b.y)}" width="${f(b.X(0.97) - b.X(0.63))}" height="${f(b.b.h)}" fill="${BLUE}" fill-opacity="0.10" stroke="none"/>`);
  rows.forEach((r, i) => {
    const y = n - 0.5 - i;
    b.raw(`<path d="M${f(b.X(r.lo))},${f(b.Y(y))}H${f(b.X(r.hi))}" stroke="${r.col}" stroke-width="0.3" fill="none"/>`);
    b.raw(dot(b, r.b, y, { fill: r.col, r: 0.75 }));
    o.push(text(b.b.x - 1.5, b.Y(y) + 1, r.label, { anchor: 'end', size: 2.5 }));
  });
  o.push(b.render());
  o.push(text(80, 5.8, 'b', { bold: true, size: 3.5 }));
  emit('Fig-forcevar', W, H, o.join('\n'));
};

// -------------------------------------------------------------------------- computing times
// Data: timings.csv, one row per run, written by paper/simulations/timing/collect.py from the
// records of the two measurements (the H-reflex protocol against the Fortran version, and a pool
// of 100 motoneurons against MyoGen). Each circle is one run and the bar is the median.
FIGS.timing = function () {
  const t = csv(DATA.timing), c = n => t.header.indexOf(n);
  const clock = h => { const [a, b, d] = h.split(':').map(Number); return a * 60 + b + d / 60; };
  const rows = t.rows.map(r => ({ which: r[c('case')], run: r[c('run')], program: r[c('program')], cond: r[c('condition')], start: clock(r[c('start')]), end: clock(r[c('start')]) + +r[c('wall_s')] / 60,
    perSim: +r[c('wall_per_simulation_s')], perS: +r[c('wall_per_simulated_s')], loopPerS: r[c('loop_s')] === '' ? NaN : +r[c('loop_s')] / +r[c('simulated_s')] }));
  const med = a => { const s = [...a].sort((x, y) => x - y), n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };
  const cats = (which, key, list) => list.map(q => ({ ...q, runs: rows.filter(r => r.which === which && r.program.startsWith(q.program) && r.cond.startsWith(q.cond)).map(r => ({ ...r, v: r[q.key || key] })).filter(r => !isNaN(r.v)) })).filter(q => q.runs.length);
  const hm = cats('hm', 'perSim', [
    { program: 'ReMoto 4', cond: '4 threads; 1 run ', label: 'ReMoto 4, 4 threads', fill: BLACK, stroke: BLACK },
    { program: 'ReMoto 4', cond: '1 thread; 1 run ', label: 'ReMoto 4, 1 thread', fill: '#FFFFFF', stroke: BLACK },
    { program: 'ReMoto in Fortran', cond: 'MKL threads: default', label: 'Fortran, MKL threads by default', leg: 'Fortran, as shipped', fill: VERM, stroke: VERM },
    { program: 'ReMoto in Fortran', cond: 'MKL threads: 1', label: 'Fortran, 1 MKL thread', fill: '#FFFFFF', stroke: VERM },
    { program: 'ReMoto 4', cond: '1 thread; 4 runs', label: 'ReMoto 4, 4 runs at a time', fill: GREY, stroke: GREY },
  ]);
  const pool = cats('pool', 'perS', [
    { program: 'ReMoto 4', cond: '4 threads', label: 'ReMoto 4, 4 threads', fill: BLACK, stroke: BLACK },
    { program: 'ReMoto 4', cond: '1 thread;', label: 'ReMoto 4, 1 thread', fill: '#FFFFFF', stroke: BLACK },
    { program: 'MyoGen', cond: '', label: 'MyoGen 0.13.0, whole example', leg: 'MyoGen, whole example', fill: BLUE, stroke: BLUE },
    { program: 'MyoGen', cond: '', label: 'MyoGen 0.13.0, simulation loop', leg: 'MyoGen, simulation loop', fill: '#FFFFFF', stroke: BLUE, key: 'loopPerS' },
  ]);
  const say = (name, list, unit) => list.forEach(q => { const v = q.runs.map(r => r.v); console.log(`  timing: ${name}: ${q.label}: median ${med(v).toFixed(2)} ${unit} (${Math.min(...v).toFixed(2)} to ${Math.max(...v).toFixed(2)}), ${v.length} run(s)`); });
  say('H reflex', hm, 's per simulation'); say('pool of 100', pool, 's per simulated second');
  // The load of the machine changed between runs, so a ratio is taken only between runs next to each
  // other: each run of the first program against the runs of the second that ended less than GAP
  // minutes before it started, or started less than GAP minutes after it ended.
  const GAP = 6, TOL = 0.2;   // minutes; the start of a run is recorded to the second, a little before the program starts
  const next = (list, a, b, name) => {
    const x = list.find(q => q.label === a), y = list.find(q => q.label === b), all = [];
    if (!x || !y) return;
    x.runs.forEach(r => {
      const near = y.runs.filter(q => (q.end <= r.start + TOL && r.start - q.end < GAP) || (q.start >= r.end - TOL && q.start - r.end < GAP));
      if (!near.length) { console.log(`  timing: ${name}: ${r.run}: no run of "${b}" within ${GAP} min`); return; }
      const each = near.map(q => r.v / q.v); all.push(...each);
      console.log(`  timing: ${name}: ${r.run} (${r.v.toFixed(2)}) over ${near.map(q => q.run + ' (' + q.v.toFixed(2) + ')').join(' and ')}: ${each.map(v => v.toFixed(2)).join(', ')}`);
    });
    if (all.length) console.log(`  timing: ${name}: ${a} over ${b}, runs next to each other: ${Math.min(...all).toFixed(1)} to ${Math.max(...all).toFixed(1)} (median ${med(all).toFixed(1)}; ${all.length} ratios)`);
  };
  next(hm, 'Fortran, MKL threads by default', 'ReMoto 4, 4 threads', 'H reflex');
  next(hm, 'Fortran, 1 MKL thread', 'ReMoto 4, 1 thread', 'H reflex');
  next(hm, 'ReMoto 4, 1 thread', 'ReMoto 4, 4 threads', 'H reflex');
  next(pool, 'ReMoto 4, 1 thread', 'MyoGen 0.13.0, whole example', 'pool of 100');
  next(pool, 'ReMoto 4, 1 thread', 'MyoGen 0.13.0, simulation loop', 'pool of 100');
  next(pool, 'ReMoto 4, 4 threads', 'ReMoto 4, 1 thread', 'pool of 100');

  // Each run at the time it started, on a logarithmic scale of time: the load of the machine moved
  // both programs together, and the distance between neighbors is the ratio.
  const W = 174, PH = 46, H = 7 + PH + 9 + 4 * 3 + 2, o = [], L = Math.log10;
  const hhmm = m => String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(Math.round(m % 60)).padStart(2, '0');
  const draw = (list, x, w, tag, ylabel, yt) => {
    const all = list.flatMap(q => q.runs), t0 = Math.min(...all.map(r => r.start)), t1 = Math.max(...all.map(r => r.start));
    const span = t1 - t0, st = span > 120 ? 30 : span > 45 ? 15 : 5, xt = [];
    for (let v = Math.floor(t0 / st) * st; v <= Math.ceil(t1 / st) * st + 1e-9; v += st) xt.push(v);
    const vs = all.map(r => r.v), ticks = yt.filter(v => v >= Math.min(...vs) / 2.4 && v <= Math.max(...vs) * 2.4);
    const p = new Panel({ x, y: 7, w, h: PH }, [xt[0] - st * 0.15, xt[xt.length - 1] + st * 0.15], [L(ticks[0]), L(ticks[ticks.length - 1])],
      { id: 'tm' + tag, tag, xlabel: 'Start of the run (clock time)', ylabel, xticks: xt, yticks: ticks.map(L), xfmt: hhmm, yfmt: v => String(+Math.pow(10, v).toPrecision(2)), yoff: 9 });
    list.forEach(q => q.runs.forEach(r => p.raw(dot(p, r.start, L(r.v), { fill: q.fill, stroke: q.stroke, r: 0.8 }))));
    o.push(p.render());
    list.forEach((q, i) => {
      const lx = x + (i % 2) * (w / 2 + 4), ly = 7 + PH + 12.5 + 4 * Math.floor(i / 2);
      o.push(`<circle cx="${f(lx)}" cy="${f(ly - 1)}" r="0.8" fill="${q.fill}" stroke="${q.stroke}" stroke-width="0.2"/>` + text(lx + 2.2, ly, q.leg || q.label, { size: 2.5 }));
    });
  };
  if (hm.length) draw(hm, 15, 66, 'a', 'Time per simulation (s)', [1, 2, 5, 10, 20, 50, 100]);
  if (pool.length) draw(pool, 108, 60, 'b', 'Time per simulated second (s)', [1, 2, 5, 10, 20, 50]);
  emit('Fig-timing', W, H, o.join('\n'));
};

// ------------------------------------------------------------------------------------ main
const order = ['hreflex', 'hill', 'step', 'forcevar', 'timing'];
for (const name of order) {
  if (WANT.length && !WANT.includes(name)) continue;
  if (!FIGS[name]) { if (WANT.includes(name)) console.log(name + ': not written yet'); continue; }
  if (!fs.existsSync(DATA[name])) { console.log(name + ': no data at ' + DATA[name] + ', skipped'); continue; }
  FIGS[name]();
}
