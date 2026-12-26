// Réseau neuronal animé, dessiné derrière l'interface.
(() => {
  const canvas = document.getElementById("bg"), ctx = canvas.getContext("2d");
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let w, h, dots, colors, last = 0, mouse = { x: -999, y: -999 };

  function paint() {
    const css = getComputedStyle(document.documentElement);
    colors = [css.getPropertyValue("--p"), css.getPropertyValue("--s")];
  }
  function resize() {
    const ratio = Math.min(devicePixelRatio || 1, 1.5);
    w = innerWidth; h = innerHeight;
    canvas.width = w * ratio; canvas.height = h * ratio;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    dots = Array.from({ length: Math.min(70, Math.round(w * h / 20000)) }, () => ({
      x: Math.random() * w, y: Math.random() * h,
      dx: (Math.random() - .5) * .5, dy: (Math.random() - .5) * .5,
    }));
    draw();
  }
  function line(a, b, max, color) {
    const d = Math.hypot(a.x - b.x, a.y - b.y);
    if (d > max) return;
    ctx.globalAlpha = (1 - d / max) * .35;
    ctx.strokeStyle = color;
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
  }
  function draw() {
    ctx.clearRect(0, 0, w, h);
    dots.forEach((a, i) => {
      for (let j = i + 1; j < dots.length; j++) line(a, dots[j], 130, colors[0]);
      line(a, mouse, 180, colors[1]);
      ctx.globalAlpha = .7;
      ctx.fillStyle = colors[i % 2];
      ctx.beginPath(); ctx.arc(a.x, a.y, 1.8, 0, 7); ctx.fill();
    });
  }
  function tick(time) {
    requestAnimationFrame(tick);
    if (time - last < 33) return; // 30 images par seconde
    last = time;
    for (const d of dots) {
      d.x += d.dx; d.y += d.dy;
      if (d.x < 0 || d.x > w) d.dx *= -1;
      if (d.y < 0 || d.y > h) d.dy *= -1;
    }
    draw();
  }
  paint(); resize();
  new MutationObserver(() => { paint(); draw(); })
    .observe(document.documentElement, { attributeFilter: ["data-theme"] });
  addEventListener("resize", resize);
  addEventListener("pointermove", e => { mouse = { x: e.clientX, y: e.clientY }; });
  if (!still) requestAnimationFrame(tick);
})();
