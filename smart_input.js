// SmartInputBar : brouillon par conversation, glisser-déposer, collage d'images, compteur, connexion.
(() => {
  const form = document.getElementById("form"), input = document.getElementById("input"), box = form.querySelector(".box");
  const info = box.appendChild(Object.assign(document.createElement("div"), { className: "info" }));
  const count = info.appendChild(document.createElement("span"));
  const clear = info.appendChild(Object.assign(document.createElement("button"), { type: "button", textContent: "Retirer les fichiers" }));
  const key = id => "kerai-draft-" + (id || "new");
  let conv = cur?.id;
  const save = () => { try { input.value ? localStorage.setItem(key(conv), input.value) : localStorage.removeItem(key(conv)); } catch {} };
  const update = () => {
    const n = input.value.length;
    count.textContent = (navigator.onLine ? "" : "Hors connexion · ") + (n > 200 ? n + " caractères" : "") + (n > 8000 ? " (très long : risque d’être coupé)" : "");
    clear.hidden = files.length < 2;
  };
  const restore = () => { try { input.value = localStorage.getItem(key(conv)) || ""; } catch {} sync(); update(); };
  input.addEventListener("input", () => { save(); update(); });
  document.addEventListener("submit", e => { if (e.target === form && !busy) try { localStorage.removeItem(key(conv)); } catch {} }, true);
  new MutationObserver(() => { if (cur?.id !== conv) { conv = cur?.id; restore(); } }).observe(document.getElementById("chat"), { childList: true });
  new MutationObserver(update).observe(document.getElementById("chips"), { childList: true });
  clear.onclick = () => { files.length = 0; sync(); };
  const receive = list => {
    const all = [...list], images = all.filter(f => f.type.startsWith("image/")), docs = all.filter(f => !f.type.startsWith("image/"));
    if (docs.length) addFiles(docs);
    if (images.length) addImage(images[0]);
    if (images.length > 1) alert("Une image à la fois : seule la première est analysée.");
  };
  box.addEventListener("dragover", e => { e.preventDefault(); box.classList.add("drop"); });
  box.addEventListener("dragleave", () => box.classList.remove("drop"));
  box.addEventListener("drop", e => { e.preventDefault(); box.classList.remove("drop"); receive(e.dataTransfer.files); });
  input.addEventListener("paste", e => { if (e.clipboardData.files.length) { e.preventDefault(); receive(e.clipboardData.files); } });
  addEventListener("online", update); addEventListener("offline", update);
  input.title = "Entrée : envoyer · Maj+Entrée : nouvelle ligne";
  restore();
})();
