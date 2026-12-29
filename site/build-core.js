// Turns build-steps.json + the model's part list into a flat list of steps.
// Used by build.html (browser) and tools/check-build.mjs (node), so both see the same thing.
// parts: [{ i, label, group, min:[x,y,z], max:[x,y,z] }] in the CAD frame (mm, Z up).
export const centre = p => [0, 1, 2].map(k => (p.min[k] + p.max[k]) / 2);

export function expand(data, parts) {
  const errors = [], used = new Map(), chapters = [], steps = [];
  const byId = Object.fromEntries(data.chapters.map(c => [c.id, c]));
  const chapterParts = {};

  function pick(sel, ch, where) {
    const left = ch.side === 'L', group = sel.g || ch.group;
    const hit = parts.filter(p => {
      if (p.group !== group || !p.label.startsWith(sel.p)) return false;
      const c = centre(p);
      if (ch.side) { if (left ? c[1] > 0 : c[1] < 0) return false; if (left) c[1] = -c[1]; }
      return ['x', 'y', 'z'].every((a, k) => !sel[a] || (c[k] >= sel[a][0] && c[k] <= sel[a][1]));
    });
    if (!hit.length) errors.push(`${where}: no part matches ${JSON.stringify(sel)}`);
    return hit;
  }
  const flip = (v, ch) => ch.side === 'L' ? [v[0], -v[1], v[2]] : v;

  function vectorFor(entry, p, pool, ch, where) {
    const f = entry.from;
    if (!f) return [0, 0, 0];
    if (Array.isArray(f)) return flip(f, ch);
    // radial: straight out from the axis of a round part (axis 0/1/2 = x/y/z)
    const c = centre(p), hubs = pool.filter(q => q.label.startsWith(f.radial)).map(centre);
    if (!hubs.length) { errors.push(`${where}: radial part ${f.radial} not found`); return [0, 0, 0]; }
    const flat = h => c.map((v, k) => k === f.axis ? 0 : v - h[k]);
    const v = hubs.map(flat).sort((a, b) => Math.hypot(...a) - Math.hypot(...b))[0], l = Math.hypot(...v) || 1;
    return v.map(x => x / l * f.d);
  }

  for (const c0 of data.chapters) {
    const src = c0.repeat ? byId[c0.repeat] : c0;
    const ch = { ...c0, steps: src.steps };
    const pool = parts.filter(p => p.group === ch.group);
    const main = new Set(), subs = {}, subTitles = {};
    for (const b of ch.base || []) for (const i of chapterParts[b]) main.add(i);
    const first = steps.length, own = new Set();

    ch.steps.forEach((s0, n) => {
      const s = { ...s0, ...(ch.side === 'L' ? s0.sideL : ch.side === 'R' ? s0.sideR : null) };
      const id = ch.id + (n + 1), where = `${id} "${s.title}"`;
      if (s.sub) { subs[s.sub] ??= new Set(); if (s.subTitle) subTitles[s.sub] = s.subTitle; }
      const target = s.sub ? subs[s.sub] : main;
      const before = [...target], groups = [];
      for (const e of s.add || []) {
        let list, joined = false, name = null;
        if (e.sub) {
          if (!subs[e.sub]?.size) { errors.push(`${where}: sub-assembly ${e.sub} is empty`); continue; }
          list = [...subs[e.sub]].map(i => parts[i]); joined = true; name = subTitles[e.sub] || e.sub; delete subs[e.sub];
        } else if (e.chapter) {
          list = [...chapterParts[e.chapter]].map(i => parts[i]); joined = true; name = byId[e.chapter].title;
        } else {
          list = pick(e, ch, where);
          for (const p of list) {
            if (used.has(p.i)) errors.push(`${where}: "${p.label}" (${centre(p).map(v => v.toFixed(0))}) was already added in ${used.get(p.i)}`);
            used.set(p.i, id); own.add(p.i);
          }
        }
        const items = list.map(p => ({ i: p.i, from: vectorFor(e, p, pool, ch, where) }));
        groups.push({ items, at: e.at || 0, joined, name, flex: !!e.flex, ignore: e.ignore || [], tool: e.tool || null });
        for (const p of list) target.add(p.i);
      }
      const focus = (s.focus || []).flatMap(f => pick(f, ch, where)).map(p => p.i);
      steps.push({
        id, n: n + 1, chapter: ch.id, title: s.title, sub: s.sub || null, subTitle: s.sub ? subTitles[s.sub] : null,
        before, groups, focus, do: s.do || [], tools: s.tools || [], warn: s.warn, tip: s.tip, note: s.note, known: s.known || [], mark: (s.mark || []).map(m => flip(m, ch)),
        view: flip(s.view || [-0.6, -1, 0.7], ch), zoom: s.zoom || 0,
      });
    });
    for (const [k, v] of Object.entries(subs)) if (v.size) errors.push(`Chapter ${ch.id}: sub-assembly "${k}" is never joined`);
    chapterParts[ch.id] = own.size ? own : new Set();
    chapters.push({ id: ch.id, title: ch.title, intro: ch.intro, first, count: steps.length - first });
  }
  for (const p of parts) if (!used.has(p.i)) errors.push(`Not in any step: ${p.group} / ${p.label} at ${centre(p).map(v => v.toFixed(0))}`);
  return { chapters, steps, errors };
}
