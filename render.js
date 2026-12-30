// Rendu Markdown complet et sûr. Les formules et les graphiques sont déjà mis de côté par md().
(() => {
  if (!window.marked || !window.DOMPurify) return; // sinon l'ancien rendu reste actif
  const EXT = { python: "py", py: "py", javascript: "js", js: "js", typescript: "ts", java: "java", c: "c", cpp: "cpp", "c++": "cpp", bash: "sh", sh: "sh", shell: "sh", html: "html", css: "css", sql: "sql", php: "php", ruby: "rb", go: "go", rust: "rs", dart: "dart", powershell: "ps1" };
  const RUN = ["py", "js", "java", "c", "cpp", "sh", "html", "sql", "php", "rb", "go", "rs"];
  const renderer = new marked.Renderer();
  renderer.code = (code, info) => {
    const lang = ((info || "").trim().split(/\s+/)[0] || "").toLowerCase(), ext = EXT[lang] || "txt", raw = esc(code);
    return `<div class="code"><div class="ch"><span>${esc(lang || "texte")}</span><button type="button" data-copy="${raw}">Copier le code</button><button type="button" data-save="${ext}">Télécharger</button>${RUN.includes(ext) ? `<button type="button" data-studio="${ext}">Ouvrir dans Studio</button>` : ""}</div><pre><code>${hl(code)}</code></pre></div>`;
  };
  renderer.html = html => esc(typeof html === "string" ? html : html.text); // le HTML brut reste du texte
  marked.use({ renderer, gfm: true, breaks: true });
  DOMPurify.addHook("afterSanitizeAttributes", n => { if (n.tagName === "A") { n.target = "_blank"; n.rel = "noopener noreferrer"; } });
  md0 = text => DOMPurify.sanitize(marked.parse(text), { FORBID_TAGS: ["style", "form", "input"], FORBID_ATTR: ["style"] })
    .replace(/<table>/g, '<div class="tw"><table>').replace(/<\/table>/g, "</table></div>");
  document.addEventListener("click", e => {
    const b = e.target.closest("[data-save],[data-studio]");
    if (!b) return;
    const code = b.closest(".code").querySelector("[data-copy]").dataset.copy;
    if (b.dataset.save) {
      const url = URL.createObjectURL(new Blob([code], { type: "text/plain" }));
      Object.assign(document.createElement("a"), { href: url, download: "kerai." + b.dataset.save }).click();
      return;
    }
    try {
      localStorage.setItem("kerai-ide-code", JSON.stringify(code));
      localStorage.setItem("kerai-ide-file", JSON.stringify("kerai." + b.dataset.studio));
    } catch { return alert("Impossible de transférer le code vers Studio."); }
    document.querySelector('#tool iframe[data-url="ide.html"]')?.remove(); // recharge Studio avec ce code
    document.querySelector('a[href="ide.html"]').click();
  });
  const home = document.getElementById("landing");
  home?.append(Object.assign(document.createElement("p"), { className: "sign", textContent: "Développé par Aboubackry Ba" }));
  if (typeof cur !== "undefined" && cur) chat();
})();
