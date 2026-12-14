// The figure of the coherence material (issue #95), in the style of paper/scripts/figs.js.
// Usage: node paper/coherence/fig_coherence.js <coherence.json from coherence_data.py> <out folder> [coherence_seeds.json]
// then: node paper/scripts/pdf.js <out folder>
// With coherence_seeds.json (seeds_data.py), panels e and f show the mean across seeds of the conditions
// that were run with several seeds, and e also each seed; panels a-d are seed 1.
const fs = require('fs'), path = require('path');
const S = require('../scripts/svg.js');
const { Panel, text, svg, html, BLACK, VERM, GREY, f } = S;

const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const OUT = process.argv[3];
fs.mkdirSync(OUT, { recursive: true });
const seeds = process.argv[4] ? JSON.parse(fs.readFileSync(process.argv[4], 'utf8')) : null;
const pad = d => String(Math.round(d * 100)).padStart(2, '0');
// the summary and the runs across seeds of a condition, if it was run with several seeds
const seedSum = (form, d) => (seeds && seeds.summary[`${form}-d${pad(d)}`]) || null;
const seedRuns = (form, d) => (seeds && seeds.runs[`${form}-d${pad(d)}`]) || null;

// one hue, light to dark, for the depth of the common modulation (a magnitude)
const DEPTH_COLOURS = ['#A9CCE6', '#6FA8D6', '#3B87C2', '#0072B2', '#003D63'];
const depths = Object.keys(data.model).map(Number).sort((a, b) => a - b);
const colourOf = d => DEPTH_COLOURS[depths.indexOf(d)];
const key = d => Object.keys(data.model).find(k => Number(k) === d);
const pct = d => Math.round(d * 100) + '%';
const log2 = Math.log2;

function dot(p, x, y, o = {}) {
  // a 0.2 mm white ring keeps overlapping dots apart
  p.raw(`<circle cx="${f(p.X(x))}" cy="${f(p.Y(y))}" r="${o.r || 0.75}" fill="${o.fill || VERM}" stroke="#FFFFFF" stroke-width="0.2"/>`);
}
function square(p, x, y, o = {}) {
  // open square: one tract per muscle
  const h = o.h || 0.8;
  p.raw(`<rect x="${f(p.X(x) - h)}" y="${f(p.Y(y) - h)}" width="${f(2 * h)}" height="${f(2 * h)}" fill="#FFFFFF" stroke="${o.stroke || BLACK}" stroke-width="0.3"/>`);
}
const perMuscle = data.model_per_muscle || {};
// the runs with one tract per muscle and a slow input of its own: the split (no modulation) is depth 0
const own = Object.assign({}, perMuscle.split || {}, perMuscle.own || {});
const ownDepths = Object.keys(own).map(Number).sort((a, b) => a - b);
function band(p, y0, y1, fill) {
  p.raw(`<rect x="${f(p.b.x)}" y="${f(p.Y(y1))}" width="${f(p.b.w)}" height="${f(p.Y(y0) - p.Y(y1))}" fill="${fill}" stroke="none"/>`);
}

const o = [];
// ------------------------------------------------ A-C: coherence 1-5 Hz against the units per group
const muscles = [['SOL', 'Soleus'], ['GM', 'Medial gastrocnemius'], ['GL', 'Lateral gastrocnemius']];
const top = { y: 8, h: 36, w: 42 };
muscles.forEach(([m, name], i) => {
  const x0 = 16 + i * 57;
  const p = new Panel({ x: x0, y: top.y, w: top.w, h: top.h }, [log2(2) - 0.2, log2(328) + 0.25], [0, 1],
    { id: 'c' + m, xticks: [1, 2, 3, 4, 5, 6, 7, 8], xfmt: v => (v % 2 ? String(2 ** v) : ''), yticks: [0, 0.25, 0.5, 0.75, 1],
      xlabel: 'Units per group', ylabel: i === 0 ? 'Coherence, 1–5 Hz' : '', tag: String.fromCharCode(97 + i) });
  p.hline(0.1);
  for (const d of depths) {
    const c = data.model[key(d)].muscles[m].curve;
    p.poly(c.map(r => log2(r.units_per_group)), c.map(r => r['1-5']), { stroke: colourOf(d), width: 0.4 });
  }
  const people = data.human.filter(h => h.muscle === m);
  people.forEach((h, j) => dot(p, log2(h.units_per_group) + ((j % 5) - 2) * 0.05, h.first_10s['1-5']));
  if (i === 2) p.label(log2(328) + 0.25, 0.035, 'chance, 10 windows', { anchor: 'end', fill: GREY, size: 2.4 });
  o.push(p.render());
  o.push(text(x0 + top.w / 2, top.y - 2.2, `${name} (${people.length} subjects)`, { anchor: 'middle' }));
});

// ------------------------------------------------ d: the spectrum of the medial gastrocnemius
const bot = { y: 60, h: 30 };
const gmPeople = data.human.filter(h => h.muscle === 'GM');
const nGM = data.human_median_units_per_group.GM;
{
  const p = new Panel({ x: 16, y: bot.y, w: 44, h: bot.h }, [0, 40], [0, 1],
    { id: 'spec', xticks: [0, 10, 20, 30, 40], yticks: [0, 0.25, 0.5, 0.75, 1], xlabel: 'Frequency (Hz)',
      ylabel: 'Coherence', tag: 'd' });
  p.hline(0.1);
  const freqs = Array.from({ length: 41 }, (_, k) => k);
  for (const d of depths) {
    const s = data.model[key(d)].muscles.GM.at_human_n.spectrum;
    p.poly(freqs.slice(1), freqs.slice(1).map(k => s[k]), { stroke: colourOf(d), width: 0.4 });
  }
  const median = freqs.map(k => {
    const v = gmPeople.map(h => h.spectrum_10s[k]).sort((a, b) => a - b);
    return v[Math.floor(v.length / 2)];
  });
  p.poly(freqs.slice(1), freqs.slice(1).map(k => median[k]), { stroke: VERM, width: 0.5 });
  o.push(p.render());
  o.push(text(16 + 22, bot.y - 2.2, `Medial gastrocnemius, ${nGM} per group`, { anchor: 'middle' }));
}

// ------------------------------------------------ e: the fluctuation of the torque against the depth
{
  // the depths are equally spaced on the axis (they are 0, 1, 2, 5 and 10%)
  const sdOf = (form, d, rec) => { const s = seedSum(form, d); return s ? s.torque_sd_pct_mvc.mean : rec.torque.sd_pct_mvc; };
  const xs = depths.map((d, i) => i), sd = depths.map(d => sdOf('one-tract', d, data.model[key(d)]));
  const everySeed = [].concat(...depths.map(d => Object.values(seedRuns('one-tract', d) || {}).map(r => r.torque_sd_pct_mvc)),
    ...ownDepths.map(d => Object.values(seedRuns('per-muscle-own', d) || {}).map(r => r.torque_sd_pct_mvc)));
  const L = Math.log10, all = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50];
  const top = all.find(v => v >= Math.max(...sd, ...everySeed) * 1.05), ticks = all.filter(v => v <= top);
  const p = new Panel({ x: 76, y: bot.y, w: 36, h: bot.h }, [-0.5, xs.length - 0.5], [L(0.1), L(ticks[ticks.length - 1])],
    { id: 'tq', xticks: xs, xfmt: i => pct(depths[i]), yticks: ticks.map(L), yfmt: v => String(+(10 ** v).toPrecision(1)),
      xlabel: 'Depth of the modulation', ylabel: 'Torque SD (% MVC)', tag: 'e', yoff: 9.5 });
  // Watanabe et al. (2013), Table 3: the level of 50% MVC, 46.6% MVC mean torque, SD 0.46 (0.18 across subjects)
  band(p, L(0.46 - 0.18), L(0.46 + 0.18), '#F6D7C3');
  p.hline(L(0.46), { stroke: VERM, dash: '1.2 0.8', width: 0.25 });
  p.poly(xs, sd.map(L), { stroke: GREY, width: 0.25 });
  // each seed, small, under the mean
  depths.forEach((d, i) => Object.values(seedRuns('one-tract', d) || {}).forEach(r =>
    dot(p, xs[i] - 0.22, L(r.torque_sd_pct_mvc), { fill: colourOf(d), r: 0.45 })));
  depths.forEach((d, i) => dot(p, xs[i], L(sd[i]), { fill: colourOf(d), r: 0.9 }));
  const ownAt = ownDepths.filter(d => depths.includes(d));
  if (ownAt.length) {
    const ox = ownAt.map(d => depths.indexOf(d) + 0.22);
    const oy = ownAt.map(d => L(sdOf('per-muscle-own', d, own[Object.keys(own).find(k => Number(k) === d)])));
    p.poly(ox, oy, { stroke: GREY, width: 0.25, dash: '0.8 0.6' });
    ownAt.forEach((d, i) => Object.values(seedRuns('per-muscle-own', d) || {}).forEach(r =>
      square(p, ox[i] + 0.22, L(r.torque_sd_pct_mvc), { stroke: colourOf(d), h: 0.4 })));
    ownAt.forEach((d, i) => square(p, ox[i], oy[i], { stroke: colourOf(d) }));
  }
  o.push(p.render());
  const means = depths.map(d => data.model[key(d)].torque.mean_pct_mvc)
    .concat(Object.values(own).map(r => r.torque.mean_pct_mvc));
  o.push(text(76 + 18, bot.y - 2.2, `Torque, ${Math.min(...means).toFixed(0)} to ${Math.max(...means).toFixed(0)}% MVC`, { anchor: 'middle' }));
  o.push(text(p.b.x + p.b.w - 1, p.Y(L(0.46 - 0.18)) + 3, 'Watanabe et al. (2013)', { anchor: 'end', fill: VERM, size: 2.4 }));
}

// ------------------------------------------------ f: between muscles against within, at one group size
if (data.human_between) {
  const p = new Panel({ x: 132, y: bot.y, w: 32, h: bot.h }, [0, 1], [0, 1],
    { id: 'bw', xticks: [0, 0.5, 1], yticks: [0, 0.5, 1], xlabel: 'Within muscles', ylabel: 'Between muscles',
      tag: 'f', yoff: 7 });
  p.raw(`<path d="M${f(p.X(0))},${f(p.Y(0))}L${f(p.X(1))},${f(p.Y(1))}" stroke="${GREY}" stroke-width="0.2" stroke-dasharray="1 0.8" fill="none"/>`);
  p.hline(0.1);
  const within = (m, pair) => { const [a, b] = pair.split('-'); return (m['within_' + a]['1-5'] + m['within_' + b]['1-5']) / 2; };
  for (const h of data.human_between) {
    const m = h.first_10s.matched;
    if (m) dot(p, within(m, h.pair), m.between['1-5'], { r: 0.6 });
  }
  // the mean across seeds where there are several, else seed 1
  const xy = (form, d, pair, v) => {
    const s = seedSum(form, d);
    return s ? [s[`within_matched_${pair}`].mean, s[`between_${pair}`].mean] : [within(v.matched, pair), v.matched.between['1-5']];
  };
  for (const d of depths)
    for (const [pair, v] of Object.entries(data.model[key(d)].pairs_at_human_n))
      dot(p, ...xy('one-tract', d, pair, v), { fill: colourOf(d), r: 0.6 });
  for (const d of ownDepths)
    for (const [pair, v] of Object.entries(own[Object.keys(own).find(k => Number(k) === d)].pairs_at_human_n))
      square(p, ...xy(d === 0 ? 'per-muscle-split' : 'per-muscle-own', d, pair, v), { stroke: colourOf(d), h: 0.65 });
  o.push(p.render());
  o.push(text(132 + 16, bot.y - 2.2, 'Two muscles, 1\u20135 Hz', { anchor: 'middle' }));
}

// ------------------------------------------------ legend
{
  const lx = 16, ly = 104;
  const parts = [`<circle cx="${f(lx + 2.5)}" cy="${f(ly - 1)}" r="0.75" fill="${VERM}"/>`,
    text(lx + 6, ly, 'People, standing heel raise (Hug et al. 2021): one subject (in f, one subject and pair of muscles); in d, the median')];
  const y2 = ly + 4.5;
  parts.push(text(lx, y2, 'ReMoto, depth of the slow common modulation:'));
  let x = lx + 64;
  for (const d of depths) {
    parts.push(`<path d="M${f(x)},${f(y2 - 1)}h5" stroke="${colourOf(d)}" stroke-width="0.6" fill="none"/>`,
      text(x + 6, y2, pct(d)));
    x += 12.5;
  }
  if (ownDepths.length) {
    const y3 = y2 + 4.5;
    parts.push(`<rect x="${f(lx + 1.7)}" y="${f(y3 - 1.8)}" width="1.6" height="1.6" fill="#FFFFFF" stroke="${GREY}" stroke-width="0.3"/>`,
      text(lx + 6, y3, 'ReMoto with one tract per muscle, each with a slow input of its own (e, f), same colours by depth'));
  }
  if (seeds) {
    const n = Math.max(...Object.values(seeds.summary).map(s => s.torque_sd_pct_mvc.n));
    parts.push(text(lx, ly + (ownDepths.length ? 13.5 : 9),
      `In e and f, where there are ${n} seeds, the mean across them; in e, each seed beside it in small; elsewhere, seed 1`));
  }
  o.push(parts.join(''));
}

const W = 174, H = (ownDepths.length ? 116 : 112) + (seeds ? 4.5 : 0);
const s = svg(W, H, o.join('\n'));
fs.writeFileSync(path.join(OUT, 'Fig7.svg'), s);
fs.writeFileSync(path.join(OUT, 'Fig7.html'), html(W, H, s));
console.log('Fig7', W + 'x' + H + ' mm', (s.length / 1024).toFixed(0) + ' kB');
