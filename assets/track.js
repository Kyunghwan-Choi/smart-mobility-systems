// Moves the car on the home page track. Drag along the speed graph, use the arrow keys, or run a lap.
(async () => {
  const src = document.currentScript.dataset.src;
  const car = document.getElementById("track-car");
  const cursor = document.getElementById("track-cursor");
  const trace = document.getElementById("track-trace");
  const now = document.getElementById("track-now");
  const run = document.getElementById("track-run");
  const data = await (await fetch(src)).json();
  const [x0, x1, y0, y1, vMax] = data.plot;
  const lap = data.t.at(-1), length = data.d.at(-1);
  let pos = 0, frame = 0;

  // Position in the arrays where `values` reaches `target`, with a fraction.
  const locate = (values, target) => {
    let lo = 0, hi = values.length - 1;
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if (values[mid] <= target) lo = mid; else hi = mid;
    }
    return lo + Math.min(1, Math.max(0, (target - values[lo]) / (values[hi] - values[lo])));
  };
  const at = (values, i) => {
    const k = Math.min(Math.floor(i), values.length - 2);
    return values[k] + (values[k + 1] - values[k]) * (i - k);
  };
  const show = (i, label = true) => {
    const v = at(data.v, i);
    pos = at(data.d, i);
    car.setAttribute("transform", `translate(${at(data.x, i)} ${at(data.y, i)}) rotate(${at(data.a, i)})`);
    cursor.setAttribute("transform", `translate(${x0 + (x1 - x0) * pos / length} 0)`);
    cursor.querySelector("circle").setAttribute("cy", y0 - (y0 - y1) * v / vMax);
    if (!label) return;
    const text = `${v.toFixed(1)} m/s at ${pos.toFixed(0)} m, ${at(data.t, i).toFixed(1)} s`;
    now.textContent = text;
    trace.setAttribute("aria-valuenow", pos.toFixed(0));
    trace.setAttribute("aria-valuetext", text);
  };
  const stop = () => { cancelAnimationFrame(frame); frame = 0; run.textContent = "Run a lap"; };
  const start = () => {
    stop();
    run.textContent = "Stop";
    const t0 = performance.now();
    const step = (t) => {
      const s = Math.max(0, (t - t0) / 1000);
      if (s >= lap) { show(data.t.length - 1); stop(); return; }
      show(locate(data.t, s));
      frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
  };
  const goTo = (d) => { stop(); show(locate(data.d, Math.min(length, Math.max(0, d)))); };

  trace.addEventListener("pointermove", (e) => {
    if (e.pointerType === "mouse" && frame && !e.buttons) return;
    const box = trace.getBoundingClientRect();
    const x = (e.clientX - box.left) * trace.viewBox.baseVal.width / box.width;
    goTo((x - x0) / (x1 - x0) * length);
  });
  trace.addEventListener("keydown", (e) => {
    const move = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key];
    if (move) goTo(pos + move);
    else if (e.key === "Home") goTo(0);
    else if (e.key === "End") goTo(length);
    else return;
    e.preventDefault();
  });
  run.addEventListener("click", () => (frame ? stop() : start()));
  run.hidden = false;
  show(0, false);
})();
