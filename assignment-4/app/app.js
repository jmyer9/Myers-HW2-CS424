// Final interface for Assignment 4. One shared state object, and every view redraws from it.
// Views: session grid (overview + selection), group comparison with bootstrap, usage bars (Q2/Q3), street strips (detail).
const {sessions, events} = window.TRAFFIC;

const SLOTS = ["08:00", "15:00", "18:30", "21:00"];
const SLOTLAB = {"08:00": "8 am", "15:00": "3 pm", "18:30": "6:30 pm", "21:00": "9 pm"};
const ROWS = [["A", "weekday"], ["A", "weekend"], ["B", "weekday"], ["B", "weekend"], ["C", "weekday"], ["C", "weekend"]];
const LOCLAB = {A: "A inside", B: "B barrier", C: "C outside"};
const GCOL = {1: "#0b0b0b", 2: "#7b4fd6"};
const MODECOL = {car_van: "#2a78d6", gas_small: "#eb6834", pedestrian: "#1baf7a", e_scooter: "#eda100",
                 pedal: "#e87ba4", construction: "#8a8984", other: "#b9b8b2"};

// vehicle choices. ymax is fixed per choice so bar heights never rescale when the selection changes.
const VEHICLES = {
  gas:        {label: "Minibike · moped · motorcycle", modes: ["minibike", "moped", "motorcycle"], color: "#eb6834", ymax: 12},
  minibike:   {label: "Minibike only", modes: ["minibike"], color: "#eb6834", ymax: 12},
  motorcycle: {label: "Motorcycle only", modes: ["motorcycle"], color: "#c2410c", ymax: 12},
  esc:        {label: "E-scooter", modes: ["e_scooter"], color: "#eda100", ymax: 12},
  car:        {label: "Car · van", modes: ["car", "van_truck"], color: "#2a78d6", ymax: 36},
  ped:        {label: "Pedestrian", modes: ["pedestrian"], color: "#1baf7a", ymax: 36},
};

const state = {vehicle: "gas", count: "passes", active: 1, g: {1: new Set(), 2: new Set()},
               conf: 0.9, nboot: 2000, showhist: true, hover: null};

// ---------- data helpers
const evBySession = d3.group(events, e => e.session_id);
const sessById = new Map(sessions.map(s => [s.session_id, s]));
function counts(sid, veh = state.vehicle) {
  const modes = VEHICLES[veh].modes;
  let passes = 0, unique = 0;
  for (const e of evBySession.get(sid) || []) {
    if (e.is_empty_minute || !modes.includes(e.mode)) continue;
    passes += e.count; if (!e.is_repeat) unique += e.count;
  }
  return {passes, unique, laps: passes - unique};
}
const value = sid => counts(sid)[state.count === "unique" ? "unique" : "passes"];
const groupOf = sid => state.g[1].has(sid) ? 1 : state.g[2].has(sid) ? 2 : 0;
const groupSessions = k => sessions.filter(s => state.g[k].has(s.session_id));

// seeded random numbers so the bootstrap gives the same answer every time for the same selection
function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ---------- tooltip
const tip = d3.select("#tip");
function showTip(ev, html) {
  tip.html(html).style("opacity", 1);
  const w = tip.node().offsetWidth, h = tip.node().offsetHeight;
  let x = ev.clientX + 14, y = ev.clientY + 14;
  if (x + w > innerWidth - 8) x = ev.clientX - w - 14;
  if (y + h > innerHeight - 8) y = ev.clientY - h - 14;
  tip.style("left", x + "px").style("top", y + "px");
}
const hideTip = () => tip.style("opacity", 0);

// ---------- controls
d3.select("#vehicle").selectAll("button").data(Object.keys(VEHICLES)).join("button")
  .attr("data-v", d => d).text(d => VEHICLES[d].label)
  .on("click", (ev, d) => { state.vehicle = d; renderAll(); });
d3.selectAll("#countmode button").on("click", function () { state.count = this.dataset.v; renderAll(); });
d3.selectAll("#active button").on("click", function () { state.active = +this.dataset.v; renderAll(); });
d3.select("#clear").on("click", () => { state.g[1].clear(); state.g[2].clear(); state.active = 1; renderAll(); });
d3.select("#conf").on("input", function () { state.conf = this.value / 100; renderCompare(); });
d3.select("#nboot").on("change", function () { state.nboot = +this.value; renderCompare(); });
d3.select("#showhist").on("change", function () { state.showhist = this.checked; renderCompare(); });

const ids = f => sessions.filter(f).map(s => s.session_id);
const PRESETS = [
  {label: "pick a preset...", none: true},
  {label: "F1: inside closure, weekday daytime vs weekday evening", vehicle: "gas",
   g1: ids(s => s.location === "A" && s.day_type === "weekday" && ["08:00", "15:00"].includes(s.slot)),
   g2: ids(s => s.location === "A" && s.day_type === "weekday" && ["18:30", "21:00"].includes(s.slot))},
  {label: "F1: inside closure, weekend vs weekday", vehicle: "gas",
   g1: ids(s => s.location === "A" && s.day_type === "weekend"), g2: ids(s => s.location === "A" && s.day_type === "weekday")},
  {label: "F1: minibikes, inside closure vs barrier + outside", vehicle: "minibike",
   g1: ids(s => s.location === "A"), g2: ids(s => s.location !== "A")},
  {label: "F2: cars, barrier vs inside closure", vehicle: "car",
   g1: ids(s => s.location === "B"), g2: ids(s => s.location === "A")},
  {label: "F3: pedestrians, closed road (A + B) vs outside (C)", vehicle: "ped",
   g1: ids(s => s.location !== "C"), g2: ids(s => s.location === "C")},
  {label: "Unresolved: crew working vs other weekday daytime", vehicle: "gas",
   g1: ids(s => s.crew_active === "Y"), g2: ids(s => s.crew_active === "N" && s.day_type === "weekday" && ["08:00", "15:00"].includes(s.slot))},
];
d3.select("#preset").selectAll("option").data(PRESETS).join("option").attr("value", (d, i) => i).text(d => d.label);
d3.select("#preset").on("change", function () {
  const p = PRESETS[+this.value]; if (p.none) return;
  state.vehicle = p.vehicle; state.g[1] = new Set(p.g1); state.g[2] = new Set(p.g2); state.count = "passes";
  renderAll();
});
// presets can also be opened from the URL, e.g. index.html?preset=2 (used for the README screenshots)
const qp = new URLSearchParams(location.search).get("preset");

function setGroup(sidList) {           // replace the active group with these sessions
  const other = state.active === 1 ? 2 : 1;
  state.g[state.active] = new Set(sidList);
  sidList.forEach(id => state.g[other].delete(id));
}
function toggleSession(id) {
  const other = state.active === 1 ? 2 : 1;
  if (state.g[state.active].has(id)) state.g[state.active].delete(id);
  else { state.g[state.active].add(id); state.g[other].delete(id); }
}

// ---------- view 1: session grid
function renderGrid() {
  const veh = VEHICLES[state.vehicle];
  const W = 600, left = 82, right = 70, top = 26, bottomM = 34, cw = (W - left - right) / 4, ch = 74;
  const H = top + ch * ROWS.length + bottomM;
  const svg = d3.select("#grid").attr("viewBox", `0 0 ${W} ${H}`);
  svg.selectAll("*").remove();
  svg.append("defs").append("pattern").attr("id", "hatch").attr("width", 7).attr("height", 7)
    .attr("patternUnits", "userSpaceOnUse").attr("patternTransform", "rotate(45)")
    .append("line").attr("y2", 7).attr("stroke", "#e6e5e1").attr("stroke-width", 2);
  const y = d3.scaleLinear([0, veh.ymax], [0, ch - 36]).clamp(true);
  const avg = list => list.length ? d3.mean(list, s => value(s.session_id)) : null;

  SLOTS.forEach((sl, j) => {
    const colSess = sessions.filter(s => s.slot === sl);
    svg.append("text").attr("x", left + cw * j + cw / 2).attr("y", 14).attr("text-anchor", "middle")
      .attr("class", "axis-label lbl-btn").text(SLOTLAB[sl])
      .on("click", () => { setGroup(colSess.map(s => s.session_id)); renderAll(); });
    const a = avg(colSess);
    const yb = top + ch * ROWS.length + 14;
    svg.append("text").attr("class", "margin-txt").attr("x", left + cw * j + cw / 2).attr("y", yb)
      .attr("text-anchor", "middle").text(`${a.toFixed(1)} per session`);
    svg.append("text").attr("class", "margin-sub").attr("x", left + cw * j + cw / 2).attr("y", yb + 12)
      .attr("text-anchor", "middle").text(`${colSess.length} sessions`);
  });

  ROWS.forEach(([loc, day], i) => {
    const rowSess = sessions.filter(s => s.location === loc && s.day_type === day);
    const y0r = top + ch * i;
    const rb = svg.append("g").attr("class", "lbl-btn").attr("transform", `translate(0,${y0r})`)
      .on("click", () => { setGroup(rowSess.map(s => s.session_id)); renderAll(); });
    rb.append("text").attr("x", 0).attr("y", ch / 2 - 2).attr("class", "axis-label").style("font-weight", 600).text(LOCLAB[loc]);
    rb.append("text").attr("x", 0).attr("y", ch / 2 + 12).attr("class", "axis-label").text(day);
    const a = avg(rowSess);
    svg.append("text").attr("class", "margin-txt").attr("x", W - right + 8).attr("y", y0r + ch / 2 - 2).text(`${a.toFixed(1)} /sess`);
    svg.append("text").attr("class", "margin-sub").attr("x", W - right + 8).attr("y", y0r + ch / 2 + 11).text(`${rowSess.length} sessions`);

    SLOTS.forEach((sl, j) => {
      const x0 = left + cw * j;
      const cs = rowSess.filter(s => s.slot === sl);
      svg.append("rect").attr("x", x0).attr("y", y0r).attr("width", cw).attr("height", ch)
        .attr("class", cs.length ? "cell-bg" : "cell-empty");
      if (!cs.length) {
        svg.append("text").attr("x", x0 + cw / 2).attr("y", y0r + ch / 2 + 4).attr("text-anchor", "middle")
          .attr("class", "nodata").text("0 sessions");
        return;
      }
      const bw = Math.min(24, (cw - 16) / cs.length - 6), span = cs.length * (bw + 6) - 6;
      cs.forEach((s, k) => {
        const bx = x0 + cw / 2 - span / 2 + k * (bw + 6), base = y0r + ch - 16;
        const c = counts(s.session_id), gk = groupOf(s.session_id);
        const g = svg.append("g").attr("class", "sess" + (s.crew_active === "Y" ? " crew" : "")).attr("data-sid", s.session_id);
        const hu = y(c.unique), hl = state.count === "unique" ? 0 : y(c.passes) - y(c.unique);
        if (hu > 0) g.append("rect").attr("x", bx).attr("y", base - hu).attr("width", bw).attr("height", Math.max(hu - 1, 1))
          .attr("rx", 2).attr("fill", veh.color);
        if (hl > 0) g.append("rect").attr("x", bx + 0.75).attr("y", base - hu - hl).attr("width", bw - 1.5)
          .attr("height", Math.max(hl - 1.5, 1)).attr("rx", 2).attr("fill", "none").attr("stroke", veh.color).attr("stroke-width", 1.5);
        const topY = base - hu - hl;
        g.append("text").attr("class", "val").attr("x", bx + bw / 2).attr("y", topY - 3).attr("text-anchor", "middle")
          .text(state.count === "unique" || !c.laps ? c[state.count === "unique" ? "unique" : "passes"] : `${c.unique}+${c.laps}`);
        g.append("text").attr("class", "id").attr("x", bx + bw / 2).attr("y", base + 12).attr("text-anchor", "middle").text(s.session_id);
        if (gk) {
          g.append("rect").attr("x", bx - 3).attr("y", y0r + 4).attr("width", bw + 6).attr("height", ch - 6).attr("rx", 4)
            .attr("fill", "none").attr("stroke", GCOL[gk]).attr("stroke-width", 2);
          g.append("text").attr("x", bx - 1).attr("y", y0r + 14).attr("class", "tag").style("fill", GCOL[gk]).text(gk);
        }
        g.append("rect").attr("class", "hit").attr("x", bx - 3).attr("y", y0r + 2).attr("width", bw + 6).attr("height", ch - 4)
          .on("click", () => { toggleSession(s.session_id); renderAll(); })
          .on("mousemove", ev => {
            if (state.hover !== s.session_id) { state.hover = s.session_id; highlightStrip(); }
            showTip(ev, `<b>${s.session_id}</b> · ${s.date} · ${s.start_time}-${s.end_time}<br>${LOCLAB[s.location]}, ${s.day_type}` +
              `<br>${s.weather}, ${s.temp_f}°F · crew ${s.crew_active === "Y" ? "working" : "not working"}` +
              `<br>${veh.label}: <b>${c.unique}</b> rider group${c.unique === 1 ? "" : "s"}, <b>${c.laps}</b> repeat lap${c.laps === 1 ? "" : "s"}` +
              ` (${c.passes} passes)` + (s.notes ? `<br><i>${s.notes}</i>` : ""));
          })
          .on("mouseleave", () => { state.hover = null; highlightStrip(); hideTip(); });
      });
    });
  });
}

// ---------- view 2: group comparison with bootstrap
function bootstrap(v1, v2) {
  const rnd = mulberry32(424 + v1.length * 31 + v2.length * 7 + Math.round(d3.sum(v1) * 13 + d3.sum(v2)));
  const pick = v => { let t = 0; for (let i = 0; i < v.length; i++) t += v[Math.floor(rnd() * v.length)]; return t / v.length; };
  const m1 = [], m2 = [], d = [];
  for (let b = 0; b < state.nboot; b++) { const a = pick(v1), c = pick(v2); m1.push(a); m2.push(c); d.push(a - c); }
  const lo = (1 - state.conf) / 2, hi = 1 - lo, q = (arr, p) => d3.quantile(arr.sort(d3.ascending), p);
  return {ci1: [q(m1, lo), q(m1, hi)], ci2: [q(m2, lo), q(m2, hi)], diff: d, dci: [q(d, lo), q(d, hi)],
          pgt: d.filter(x => x > 0).length / d.length};
}

function renderCompare() {
  d3.select("#confv").text(Math.round(state.conf * 100) + "%");
  const veh = VEHICLES[state.vehicle], unit = state.count === "unique" ? "unique groups" : "passes";
  const G = [1, 2].map(k => ({k, s: groupSessions(k), v: groupSessions(k).map(s => value(s.session_id))}));
  const txt = d3.select("#cmp-text"), svg = d3.select("#cmp"), hist = d3.select("#hist");
  svg.selectAll("*").remove(); hist.selectAll("*").remove();
  const lines = G.map(g => `<div><span class="gnum" style="background:${GCOL[g.k]}">${g.k}</span>` +
    (g.s.length ? `${g.s.length} session${g.s.length > 1 ? "s" : ""}: ${g.s.map(s => s.session_id).join(", ")}<br>` +
      `<b>${d3.sum(g.v)}</b> ${unit} in total, <b>${d3.mean(g.v).toFixed(2)}</b> per session`
      : `<span style="color:#8a8984">empty. ${state.active === g.k ? "Click bars or labels in the grid." : "Switch \"Clicks add to\" to Group " + g.k + "."}</span>`) + `</div>`);
  if (!G[0].s.length || !G[1].s.length) { txt.html(`<p style="margin:0 0 4px">${veh.label}, ${unit}</p>` + lines.join("")); svg.attr("viewBox", "0 0 10 1"); hist.attr("viewBox", "0 0 10 1"); return; }

  const bs = bootstrap(G[0].v, G[1].v), mean = G.map(g => d3.mean(g.v)), diff = mean[0] - mean[1];
  const few = G.filter(g => g.s.length < 3).map(g => g.k);
  let verdict;
  if (bs.dci[0] > 0 || bs.dci[1] < 0)
    verdict = `Group ${diff > 0 ? 1 : 2} is higher by <b>${Math.abs(diff).toFixed(2)}</b> ${unit} per session, and the ${Math.round(state.conf * 100)}% interval of the difference (${bs.dci[0].toFixed(2)} to ${bs.dci[1].toFixed(2)}) doesn't cross 0.`;
  else verdict = `Difference is <b>${diff.toFixed(2)}</b> ${unit} per session, but the ${Math.round(state.conf * 100)}% interval (${bs.dci[0].toFixed(2)} to ${bs.dci[1].toFixed(2)}) crosses 0, so these sessions can't tell the groups apart.`;
  verdict += ` Group 1 came out higher in ${Math.round(bs.pgt * 100)}% of resamples.`;
  if (few.length) verdict += `<br><span class="warn">Group ${few.join(" and ")} has fewer than 3 sessions, so the interval is too narrow to trust. Resampling 1 or 2 sessions can't show how much a new session would vary.</span>`;
  txt.html(`<p style="margin:0 0 4px">${veh.label}, ${unit}</p>` + lines.join("") + `<div class="verdict">${verdict}</div>`);

  const W = 640, left = 30, right = 20, rowH = 58, H = 2 * rowH + 30;
  const xmax = Math.max(3, d3.max(G.flatMap(g => g.v)), bs.ci1[1], bs.ci2[1]);
  const x = d3.scaleLinear([0, xmax], [left, W - right]).nice();
  svg.attr("viewBox", `0 0 ${W} ${H + 16}`);
  svg.append("g").attr("transform", `translate(0,${2 * rowH + 6})`).call(d3.axisBottom(x).ticks(8)).call(g => g.select(".domain").remove());
  svg.append("text").attr("x", W - right).attr("y", H + 12).attr("text-anchor", "end").text(`${unit} per session`);
  G.forEach((g, i) => {
    const yy = i * rowH + rowH / 2, ci = i ? bs.ci2 : bs.ci1;
    svg.append("text").attr("x", 0).attr("y", yy + 4).attr("class", "tag").style("fill", GCOL[g.k]).text(g.k);
    svg.append("rect").attr("x", x(ci[0])).attr("y", yy - 5).attr("width", Math.max(x(ci[1]) - x(ci[0]), 1)).attr("height", 10)
      .attr("fill", GCOL[g.k]).attr("opacity", .18);
    svg.append("line").attr("x1", x(mean[i])).attr("x2", x(mean[i])).attr("y1", yy - 12).attr("y2", yy + 12).attr("stroke", GCOL[g.k]).attr("stroke-width", 3);
    const stack = {};
    g.s.forEach((s, j) => {
      const v = g.v[j], n = stack[v] = (stack[v] || 0) + 1;
      // sessions with the same value sit side by side instead of on top of each other
      svg.append("circle").attr("cx", x(v) + (n % 2 ? 1 : -1) * Math.floor(n / 2) * 8).attr("cy", yy - 19).attr("r", 3.5)
        .attr("fill", "#fcfcfb").attr("stroke", GCOL[g.k]).attr("stroke-width", 1.5)
        .on("mousemove", ev => showTip(ev, `<b>${s.session_id}</b>: ${v} ${unit}`)).on("mouseleave", hideTip);
    });
  });

  if (!state.showhist) { hist.attr("viewBox", "0 0 10 1"); return; }
  const HW = 640, HH = 110, hx = d3.scaleLinear(d3.extent([...bs.diff, 0]), [30, HW - 20]).nice();
  const bins = d3.bin().domain(hx.domain()).thresholds(hx.ticks(30))(bs.diff);
  const hy = d3.scaleLinear([0, d3.max(bins, b => b.length)], [HH - 24, 6]);
  hist.attr("viewBox", `0 0 ${HW} ${HH}`);
  hist.selectAll("rect").data(bins).join("rect").attr("x", b => hx(b.x0) + 0.5).attr("width", b => Math.max(hx(b.x1) - hx(b.x0) - 1, 0.5))
    .attr("y", b => hy(b.length)).attr("height", b => hy(0) - hy(b.length))
    .attr("fill", b => (b.x0 + b.x1) / 2 >= bs.dci[0] && (b.x0 + b.x1) / 2 <= bs.dci[1] ? "#7b4fd6" : "#d9d1f3");
  hist.append("line").attr("x1", hx(0)).attr("x2", hx(0)).attr("y1", 0).attr("y2", HH - 24).attr("stroke", "#0b0b0b").attr("stroke-dasharray", "3 3");
  hist.append("g").attr("transform", `translate(0,${HH - 22})`).call(d3.axisBottom(hx).ticks(8)).call(g => g.select(".domain").remove());
  hist.append("text").attr("x", 30).attr("y", 10).text(`resampled difference, Group 1 minus Group 2 (dark = middle ${Math.round(state.conf * 100)}%)`);
}

// ---------- view 3: usage bars (Q2 / Q3), rows are the two groups plus each location
function renderUsage() {
  const keep = e => !e.is_empty_minute && !(state.count === "unique" && e.is_repeat);
  const panels = [
    {title: "Pedestrians: where they walk", f: e => e.mode === "pedestrian", key: "path",
     cats: ["roadway", "both", "sidewalk"], fill: ["#2a78d6", "#86b6ef", "#e6e5e1"]},
    {title: "Bikes & scooters: where they ride", f: e => ["e_scooter", "gas_small", "pedal"].includes(e.mode_group), key: "path",
     cats: ["roadway", "both", "sidewalk"], fill: ["#2a78d6", "#86b6ef", "#e6e5e1"]},
    {title: "Cars & vans: why they're there", f: e => e.mode_group === "car_van", key: "purpose",
     cats: ["through", "unclear", "stops_or_parks"], fill: ["#0b6e4f", "#e6e5e1", "#eb6834"]},
  ];
  const rows = [
    {label: "Group 1", ids: state.g[1], col: GCOL[1]}, {label: "Group 2", ids: state.g[2], col: GCOL[2]},
    ...["A", "B", "C"].map(l => ({label: LOCLAB[l], ids: new Set(ids(s => s.location === l)), col: "#52514e"})),
  ];
  const W = 1280, pw = W / 3, left = 70, rh = 22, top = 28, H = top + rows.length * (rh + 7) + 30;
  const svg = d3.select("#usage").attr("viewBox", `0 0 ${W} ${H}`);
  svg.selectAll("*").remove();
  panels.forEach((p, pi) => {
    const g = svg.append("g").attr("transform", `translate(${pi * pw},0)`);
    const x = d3.scaleLinear([0, 1], [left, pw - 90]);
    g.append("text").attr("x", left).attr("y", 14).style("font-weight", 600).style("fill", "#0b0b0b").text(p.title);
    rows.forEach((r, ri) => {
      const ev = events.filter(e => r.ids.has(e.session_id) && keep(e) && p.f(e));
      const n = d3.sum(ev, e => e.count), yy = top + ri * (rh + 7);
      g.append("text").attr("x", 0).attr("y", yy + rh / 2 + 4).style("fill", r.col).style("font-weight", ri < 2 ? 700 : 400).text(r.label);
      if (!n) { g.append("text").attr("x", left).attr("y", yy + rh / 2 + 4).style("font-style", "italic").text(r.ids.size ? "none" : "no sessions picked"); return; }
      let acc = 0;
      p.cats.forEach((c, ci) => {
        const v = d3.sum(ev.filter(e => e[p.key] === c), e => e.count) / n;
        if (v > 0) {
          g.append("rect").attr("x", x(acc)).attr("y", yy).attr("width", Math.max(x(acc + v) - x(acc) - 2, 0.5)).attr("height", rh)
            .attr("rx", 3).attr("fill", p.fill[ci])
            .on("mousemove", m => showTip(m, `${r.label} · ${c.replace(/_/g, " ")}: <b>${Math.round(v * 100)}%</b>`)).on("mouseleave", hideTip);
          if (v >= 0.1) g.append("text").attr("x", x(acc + v / 2)).attr("y", yy + rh / 2 + 4).attr("text-anchor", "middle")
            .style("fill", ci === 0 || (ci === 2 && p.key === "purpose") ? "#fff" : "#0b0b0b").style("pointer-events", "none").text(Math.round(v * 100) + "%");
        }
        acc += v;
      });
      let extra = `n=${n}`;
      if (p.key === "purpose") { const u = d3.sum(ev.filter(e => /U-turn/i.test(e.notes)), e => e.count); if (u) extra += `, ${u} U-turns`; }
      g.append("text").attr("x", pw - 84).attr("y", yy + rh / 2 + 4).style("font-size", "10.5px").text(extra);
    });
    let lx = left;
    p.cats.forEach((c, ci) => {
      const yy = top + rows.length * (rh + 7) + 8;
      g.append("rect").attr("x", lx).attr("y", yy).attr("width", 11).attr("height", 11).attr("rx", 2).attr("fill", p.fill[ci]).attr("stroke", "#dcdbd6");
      const t = g.append("text").attr("x", lx + 15).attr("y", yy + 9.5).text(c.replace(/_/g, " "));
      lx += 15 + t.node().getComputedTextLength() + 14;
    });
  });
}

// ---------- view 4: street strips for the selected sessions
function renderStrips() {
  const order = s => [groupOf(s.session_id), SLOTS.indexOf(s.slot), s.session_id];
  const sel = sessions.filter(s => groupOf(s.session_id)).sort((a, b) => d3.ascending(order(a).join(), order(b).join()));
  const MAX = 8, shown = sel.slice(0, MAX);
  const W = 1280, left = 40, right = 10, sq = 8, gap = 1.5, bandH = 140, top = 8;
  const x = d3.scaleLinear([0, 15], [left, W - right]);
  const H = top + Math.max(shown.length, 1) * bandH + (sel.length > MAX ? 16 : 0);
  const svg = d3.select("#strips").attr("viewBox", `0 0 ${W} ${H}`);
  svg.selectAll("*").remove();
  if (!sel.length) { svg.append("text").attr("x", 10).attr("y", 20).text("Pick sessions in the grid to replay them here."); return; }
  const modes = VEHICLES[state.vehicle].modes;
  shown.forEach((s, i) => {
    const gk = groupOf(s.session_id), mid = 72;
    const g = svg.append("g").attr("class", "strip").attr("data-sid", s.session_id).attr("transform", `translate(0,${top + i * bandH})`);
    g.append("rect").attr("class", "strip-hl").attr("x", 0).attr("y", 0).attr("width", W).attr("height", bandH - 8).attr("rx", 6).attr("fill", "transparent");
    g.append("text").attr("x", 4).attr("y", 13).attr("class", "tag").style("fill", GCOL[gk]).text(gk);
    const c = counts(s.session_id);
    g.append("text").attr("class", "strip-title").attr("x", left).attr("y", 13).text(`${s.session_id} · ${LOCLAB[s.location]} · ${s.day_type} ${SLOTLAB[s.slot]}`);
    g.append("text").attr("class", "strip-meta").attr("x", W - right).attr("y", 13).attr("text-anchor", "end")
      .text(`${s.date} · ${s.weather} ${s.temp_f}°F · crew ${s.crew_active} · ${VEHICLES[state.vehicle].label}: ${c.unique} group${c.unique === 1 ? "" : "s"}, ${c.laps} repeat lap${c.laps === 1 ? "" : "s"}`);
    g.append("rect").attr("class", "road").attr("x", left).attr("width", W - left - right).attr("y", mid - 48).attr("height", 96).attr("rx", 4);
    g.append("line").attr("class", "centerline").attr("x1", left).attr("x2", W - right).attr("y1", mid).attr("y2", mid);
    g.append("text").attr("x", left + 4).attr("y", mid - 36).style("font-size", "10px").text("E →");
    g.append("text").attr("x", left + 4).attr("y", mid + 44).style("font-size", "10px").text("← W");
    const st = {E: {}, W: {}, C: {}};
    for (const e of evBySession.get(s.session_id) || []) {
      const cx = x(e.minute + 0.5);
      if (e.is_empty_minute) { g.append("circle").attr("class", "empty-min").attr("cx", cx).attr("cy", mid).attr("r", 2); continue; }
      if (state.count === "unique" && e.is_repeat) continue;
      const side = e.direction === "E" ? "E" : e.direction === "W" ? "W" : "C", on = modes.includes(e.mode);
      for (let u = 0; u < e.count; u++) {
        const k = st[side][e.minute] = (st[side][e.minute] || 0) + 1;
        const ci = (k - 1) % 5, ri = Math.floor((k - 1) / 5), ux = cx - 2.5 * (sq + gap) + ci * (sq + gap);
        const uy = side === "E" ? mid - 4 - (ri + 1) * (sq + gap) : side === "W" ? mid + 4 + ri * (sq + gap)
          : mid - sq / 2 + (ri % 2 ? 1 : -1) * Math.ceil(ri / 2) * (sq + gap);
        const col = on ? VEHICLES[state.vehicle].color : "#c9c8c3";
        g.append("rect").attr("class", "unit" + (e.is_repeat ? " repeat" : "")).attr("x", ux).attr("y", uy).attr("width", sq).attr("height", sq)
          .attr("rx", 1.5).attr("fill", col).style("stroke", e.is_repeat ? col : null).style("opacity", on ? 1 : .55)
          .on("mousemove", m => showTip(m, `<b>${e.time}</b> · ${e.mode.replace("_", " ")} × ${e.count}<br>direction ${e.direction} · ${e.path} · ${e.purpose.replace(/_/g, " ")}` +
            (e.children_present === "Y" ? " · kids" : "") + (e.notes ? `<br><i>${e.notes}</i>` : "")))
          .on("mouseleave", hideTip);
      }
    }
    [0, 5, 10, 15].forEach(m => g.append("text").attr("x", x(m)).attr("y", mid + 60)
      .attr("text-anchor", m === 0 ? "start" : m === 15 ? "end" : "middle").style("font-size", "10px").text(m === 0 ? s.start_time : `+${m} min`));
  });
  if (sel.length > MAX) svg.append("text").attr("x", 10).attr("y", H - 4)
    .text(`Showing the first ${MAX} of ${sel.length} selected sessions (Group 1 first).`);
  highlightStrip();
}
function highlightStrip() {
  d3.selectAll("#strips .strip-hl").attr("fill", function () {
    return this.parentNode.dataset.sid === state.hover ? "rgba(123,79,214,.08)" : "transparent"; });
  d3.selectAll("#grid .sess").classed("hovered", function () { return this.dataset.sid === state.hover; });
}

function renderAll() {
  d3.selectAll("#vehicle button").attr("aria-pressed", function () { return this.dataset.v === state.vehicle; });
  d3.selectAll("#countmode button").attr("aria-pressed", function () { return this.dataset.v === state.count; });
  d3.selectAll("#active button").attr("aria-pressed", function () { return +this.dataset.v === state.active; });
  renderGrid(); renderCompare(); renderUsage(); renderStrips();
}
if (qp && PRESETS[+qp]) { d3.select("#preset").property("value", qp).dispatch("change"); } else renderAll();
