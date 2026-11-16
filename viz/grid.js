// Shared session-grid drawing code. Both static.html and interactive.html call
// drawGrid() so the layout, colors, bar scale and labels are identical in the
// two conditions. The only difference between the pages is what is around it.

const SLOTS = ["08:00", "15:00", "18:30", "21:00"];
const SLOTLAB = {"08:00": "8 am", "15:00": "3 pm", "18:30": "6:30 pm", "21:00": "9 pm"};
const ROWS = [["A", "weekday"], ["A", "weekend"], ["B", "weekday"], ["B", "weekend"], ["C", "weekday"], ["C", "weekend"]];
const LOCLAB = {A: "A inside", B: "B barrier", C: "C outside"};
const COLOR = {gas: "#eb6834", esc: "#eda100"};
const GLABEL = {gas: "Minibike / moped / motorcycle", esc: "E-scooter"};
const YMAX = 12;   // fixed for every panel and every state so bar heights are always comparable

function sessionValue(s, group, count) {
  return s[`${group}_${count === "unique" ? "unique" : "passes"}`];
}

// opts: {groups: ["gas"] | ["esc"] | ["gas","esc"], count: "passes"|"unique",
//        selected: Set, onBar(s, ev), onRow(rowSessions), onHover(ev, s), onLeave()}
function drawGrid(svgEl, sessions, opts) {
  const W = 470, left = 82, top = 26, cw = (W - left) / 4, ch = 74, H = top + ch * ROWS.length + 6;
  const svg = d3.select(svgEl).attr("viewBox", `0 0 ${W} ${H}`);
  svg.selectAll("*").remove();
  svg.append("defs").append("pattern").attr("id", "hatch").attr("width", 7).attr("height", 7)
    .attr("patternUnits", "userSpaceOnUse").attr("patternTransform", "rotate(45)")
    .append("line").attr("y2", 7).attr("stroke", "#e6e5e1").attr("stroke-width", 2);
  const y = d3.scaleLinear([0, YMAX], [0, ch - 36]);
  const sel = opts.selected || new Set();

  SLOTS.forEach((sl, j) => {
    const t = svg.append("text").attr("x", left + cw * j + cw / 2).attr("y", 14)
      .attr("text-anchor", "middle").attr("class", "axis-label" + (opts.onCol ? " col-btn" : "")).text(SLOTLAB[sl]);
    if (opts.onCol) t.on("click", () => opts.onCol(sessions.filter(s => s.slot === sl)));
  });

  ROWS.forEach(([loc, day], i) => {
    const rowSess = sessions.filter(s => s.location === loc && s.day_type === day);
    const rb = svg.append("g").attr("class", opts.onRow ? "row-btn" : "")
      .attr("transform", `translate(0,${top + ch * i})`);
    if (opts.onRow) rb.on("click", () => opts.onRow(rowSess));
    rb.append("text").attr("x", 0).attr("y", ch / 2 - 2).attr("class", "axis-label")
      .style("font-weight", 600).text(LOCLAB[loc]);
    rb.append("text").attr("x", 0).attr("y", ch / 2 + 12).attr("class", "axis-label").text(day);

    SLOTS.forEach((sl, j) => {
      const x0 = left + cw * j, y0 = top + ch * i;
      const cs = rowSess.filter(s => s.slot === sl);
      svg.append("rect").attr("x", x0).attr("y", y0).attr("width", cw).attr("height", ch)
        .attr("class", cs.length ? "cell-bg" : "cell-empty");
      if (!cs.length) {
        svg.append("text").attr("x", x0 + cw / 2).attr("y", y0 + ch / 2 + 4).attr("text-anchor", "middle")
          .attr("class", "nodata").text("no data");
        return;
      }
      const bw = Math.min(26, (cw - 16) / cs.length - 6);
      const span = cs.length * (bw + 6) - 6;
      cs.forEach((s, k) => {
        const bx = x0 + cw / 2 - span / 2 + k * (bw + 6), base = y0 + ch - 16;
        const g = svg.append("g").attr("class", "sess" + (s.crew_active === "Y" ? " crew" : "") +
          (sel.has(s.session_id) ? " selected" : ""));
        let yy = base;
        opts.groups.forEach(gr => {
          const h = y(sessionValue(s, gr, opts.count));
          if (h <= 0) return;
          g.append("rect").attr("x", bx).attr("y", yy - h).attr("width", bw).attr("height", Math.max(h - 1.5, 1))
            .attr("rx", 2).attr("fill", COLOR[gr]);
          yy -= h;
        });
        const tot = d3.sum(opts.groups, gr => sessionValue(s, gr, opts.count));
        g.append("text").attr("x", bx + bw / 2).attr("y", Math.min(yy, base) - 3).attr("text-anchor", "middle")
          .attr("class", "val").text(tot);
        g.append("text").attr("class", "id").attr("x", bx + bw / 2).attr("y", base + 12)
          .attr("text-anchor", "middle").text(s.session_id);
        g.append("rect").attr("class", "frame").attr("x", bx - 3).attr("y", y0 + 4).attr("width", bw + 6)
          .attr("height", ch - 6).attr("rx", 4);
        const hit = g.append("rect").attr("class", "hit").attr("x", bx - 3).attr("y", y0 + 2)
          .attr("width", bw + 6).attr("height", ch - 4);
        if (opts.onBar) { g.style("cursor", "pointer"); hit.on("click", ev => opts.onBar(s, ev)); }
        if (opts.onHover) hit.on("mousemove", ev => opts.onHover(ev, s)).on("mouseleave", opts.onLeave);
      });
    });
  });
}
