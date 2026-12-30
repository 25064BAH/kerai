// Quiz interactif et images générées, directement dans la conversation.
(() => {
  const base = md, images = new Map(), live = new Map(), enc = encodeURIComponent;
  const load = id => { try { return JSON.parse(localStorage.getItem("kerai-quiz-" + id)); } catch { return null; } };
  const save = (id, s) => { try { localStorage.setItem("kerai-quiz-" + id, JSON.stringify(s)); } catch {} };
  const post = async (path, body) => {
    const r = await fetch(API + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }), d = await r.json().catch(() => ({}));
    if (!r.ok) throw Error(d.error || "Erreur serveur " + r.status);
    return d;
  };
  const view = c => {
    const s = live.get(c.id) || load(c.id) || { score: 0, done: [], level: 2, start: Date.now(), q: null };
    live.set(c.id, s);
    let h = `<progress max="${c.n}" value="${s.done.length}"></progress> `;
    if (s.done.length >= c.n && !s.q) {
      const pct = Math.round(100 * s.score / c.n), by = ok => [...new Set(s.done.filter(x => x.ok === ok).map(x => x.concept))];
      const weak = by(false), strong = by(true).filter(x => !weak.includes(x));
      return h + `<h3>Résultat : ${s.score}/${c.n} (${pct} %)</h3><p>Bonnes : ${s.score} · Mauvaises : ${c.n - s.score} · Temps : ${Math.round((s.end - s.start) / 60000)} min</p><p>Maîtrise estimée : ${pct >= 80 ? "bonne" : pct >= 50 ? "partielle" : "à consolider"}</p><p>Réussi : ${esc(strong.join(", ") || "aucune notion entière")}<br>À revoir : ${esc(weak.join(", ") || "rien")}</p>`;
    }
    const q = s.q;
    if (!q) return h + `<button type="button" data-qz="next">${s.done.length ? "Question suivante" : "Commencer le quiz de " + c.n + " questions"}</button><p class="qm">${esc(s.error || "")}</p>`;
    const answered = q.picked !== undefined;
    h += `<strong>Question ${s.done.length + (answered ? 0 : 1)}/${c.n}</strong>${base(q.question)}` + q.choices.map((t, i) => `<button type="button" class="ch1 ${answered && i === q.answer ? "good" : answered && i === q.picked ? "bad" : ""}" data-qz="${i}" ${answered ? "disabled" : ""}>${String.fromCharCode(65 + i)}. ${esc(t)}</button>`).join("");
    if (answered) h += `<p><strong>${q.picked === q.answer ? "Correct." : "Incorrect. Bonne réponse : " + String.fromCharCode(65 + q.answer) + "."}</strong></p>${base(q.explanation)}<button type="button" data-qz="next">${s.done.length >= c.n ? "Voir le résultat" : "Question suivante"}</button>`;
    return h;
  };
  const card = c => `<div class="qz" data-c="x" data-quiz="${enc(JSON.stringify(c))}">${view(c)}</div>`.replace(' data-c="x"', "");
  const picture = p => `<div class="gen" data-prompt="${enc(p)}">${images.has(p) ? `<img src="${images.get(p)}" alt="${esc(p)}"><br><a href="${images.get(p)}" download="kerai.jpg">Télécharger</a> ` : ""}<button type="button" data-gen>${images.has(p) ? "Refaire" : "🎨 Générer l’image"}</button> <span></span></div>`;
  md = text => {
    const blocks = [];
    const rest = text.replace(/```[ \t]*(quiz|image)\b[^\n]*\n([\s\S]*?)(?:```|$)/g, (m, kind, body) => {
      try { return "\u0004" + (blocks.push(kind === "quiz" ? card(JSON.parse(body)) : picture(body.trim())) - 1) + "\u0004"; } catch { return m; }
    });
    return base(rest).replace(/\u0004(\d+)\u0004/g, (m, i) => blocks[i]);
  };
  document.addEventListener("click", async e => {
    const gen = e.target.closest("[data-gen]");
    if (gen) {
      const box = gen.closest(".gen"), p = decodeURIComponent(box.dataset.prompt), msg = box.querySelector("span");
      gen.disabled = true; msg.textContent = "Génération...";
      try { images.set(p, (await post("/api/image", { prompt: p })).image); box.outerHTML = picture(p); } catch (x) { msg.textContent = x.message; gen.disabled = false; }
      return;
    }
    const b = e.target.closest("[data-qz]"); if (!b) return;
    const box = b.closest(".qz"), c = JSON.parse(decodeURIComponent(box.dataset.quiz)), s = live.get(c.id), show = () => { save(c.id, s); box.innerHTML = view(c); };
    if (b.dataset.qz === "next") {
      if (s.done.length >= c.n) { s.q = null; return show(); }
      b.disabled = true; b.textContent = "Préparation de la question...";
      try { s.q = await post("/api/quiz", { topic: c.sujet, material: c.cours, level: c.niveau, difficulty: s.level, asked: s.done.map(x => x.question) }); s.error = ""; }
      catch (x) { s.q = null; s.error = x.message; }
      return show();
    }
    if (!s.q || s.q.picked !== undefined) return;
    s.q.picked = +b.dataset.qz; const ok = s.q.picked === s.q.answer;
    s.score += ok; s.level = Math.max(1, Math.min(5, s.level + (ok ? 1 : -1)));
    s.done.push({ question: s.q.question, concept: s.q.concept, ok }); s.end = Date.now(); show();
  });
  const tried = new Set(), auto = () => {
    const last = [...document.querySelectorAll("#chat .a")].pop();
    last?.querySelectorAll(".gen").forEach(box => { const p = box.dataset.prompt; if (!tried.has(p) && !images.has(decodeURIComponent(p)) && !busy) { tried.add(p); box.querySelector("[data-gen]").click(); } });
  };
  new MutationObserver(auto).observe(document.getElementById("chat"), { childList: true, subtree: true });
  if (cur) chat();
})();
