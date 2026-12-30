// Champs de réponse, images SVG et catalogue des filières.
(() => {
  const state = new Map(), base = md, enc = encodeURIComponent;
  const field = q => {
    const s = state.get(q) || {};
    return `<div class="quiz" data-q="${enc(q)}">${base(q)}<textarea rows="2" placeholder="Écris ta réponse ici..." aria-label="Ta réponse">${esc(s.answer || "")}</textarea><button type="button" data-check>Valider ma réponse</button><div class="fb">${s.feedback ? md(s.feedback) : ""}</div></div>`;
  };
  const picture = svg => {
    if (!svg.includes("xmlns=")) svg = svg.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"');
    // affichée comme image : aucun script du SVG ne peut s'exécuter
    return `<figure class="pic"><img src="data:image/svg+xml;charset=utf-8,${enc(svg)}" alt="Illustration"><br><button type="button" data-img-dl="svg">Télécharger SVG</button> <button type="button" data-img-dl="png">PNG</button></figure>`;
  };
  md = text => {
    const blocks = [];
    const rest = text.replace(/```verif\n([\s\S]*?)```/g, (m, v) => "\u0003" + (blocks.push(`<details class="verif"><summary>Comment cette réponse a été préparée</summary>${v.trim().split("\n").map(esc).join("<br>")}</details>`) - 1) + "\u0003").replace(/```question[^\n]*\n([\s\S]*?)```|```(?:svg|xml|html)?[^\n]*\n(\s*<svg[\s\S]*?<\/svg>)\s*```/g,
      (m, q, svg) => "\u0003" + (blocks.push(q ? field(q.trim()) : picture(svg.trim())) - 1) + "\u0003");
    return base(rest).replace(/\u0003(\d+)\u0003/g, (m, i) => blocks[i]);
  };
  document.addEventListener("input", e => {
    const quiz = e.target.closest(".quiz"); if (!quiz) return;
    const q = decodeURIComponent(quiz.dataset.q); state.set(q, { ...state.get(q), answer: e.target.value });
  });
  document.addEventListener("click", async e => {
    const dl = e.target.closest("[data-img-dl]");
    if (dl) {
      const img = dl.closest(".pic").querySelector("img"), save = href => Object.assign(document.createElement("a"), { href, download: "kerai-image." + dl.dataset.imgDl }).click();
      if (dl.dataset.imgDl === "svg") return save(img.src);
      const c = Object.assign(document.createElement("canvas"), { width: (img.naturalWidth || 800) * 2, height: (img.naturalHeight || 500) * 2 });
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height); return save(c.toDataURL());
    }
    const button = e.target.closest("[data-check]"); if (!button) return;
    const quiz = button.closest(".quiz"), q = decodeURIComponent(quiz.dataset.q), answer = quiz.querySelector("textarea").value.trim(), out = quiz.querySelector(".fb");
    if (!answer) return (out.textContent = "Écris d'abord ta réponse.");
    button.disabled = true; out.textContent = "Correction en cours...";
    try {
      let last = "";
      await stream([{ role: "user", content: `Tu corriges un élève. Question : ${q}\nSa réponse : ${answer}\nDonne une note sur 10, ce qui est juste, chaque erreur, puis la correction expliquée pas à pas. Termine par une nouvelle question adaptée à son niveau dans un bloc \`\`\`question, sans sa réponse.` }], t => { last = t; out.textContent = t; });
      state.set(q, { answer, feedback: last }); out.innerHTML = md(last);
    } catch (x) { out.textContent = "Correction impossible : " + x.message; }
    button.disabled = false;
  });
  // catalogue par filière et par année ou semestre
  const cat = document.querySelector("#subjects .cat");
  cat.innerHTML = Object.entries(PROGRAMMES).map(([f, years]) => `<details><summary>${esc(f)}</summary>` + Object.entries(years).map(([y, list]) =>
    `<h4>${y}</h4>` + list.split("|").map(m => `<button type="button" data-ctx="${esc(f.split(" · ")[0])}, ${y}">${esc(m)}</button>`).join("")).join("") + "</details>").join("")
    + `<details><summary>Autres domaines</summary>${cat.innerHTML}</details>`;
  cat.addEventListener("click", e => {
    const ctx = e.target.dataset.ctx; if (!ctx) return;
    setTimeout(() => { const t = document.getElementById("input"); t.value = `Apprends-moi « ${e.target.textContent} » (${ctx}), pas à pas depuis les bases.`; t.dispatchEvent(new Event("input")); });
  });
  document.getElementById("level").innerHTML = ["Auto", "Débutant absolu", "Collège", "Lycée", "L1", "L2", "L3", "M1", "M2", "Doctorat", "Enseignant", "Professionnel"].map(x => `<option>${x}</option>`).join("");
  if (cur) chat();
})();
