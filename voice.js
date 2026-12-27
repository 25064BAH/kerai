// Voix du navigateur : lecture des réponses et dictée.
(() => {
  const $ = s => document.querySelector(s), row = $("#prefs"), synth = window.speechSynthesis;
  if (!row) return;
  const make = (tag, text, parent = row) => {
    const el = parent.appendChild(Object.assign(document.createElement(tag), { textContent: text }));
    if (tag === "button") el.type = "button";
    return el;
  };
  const get = k => { try { return localStorage.getItem(k); } catch { return null; } };
  const set = (k, v) => { try { localStorage.setItem(k, v); } catch {} };

  const link = make("a", "Memory Center"); link.href = "memory.html"; link.className = "btn";
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const lang = make("select", ""); lang.ariaLabel = "Langue de la voix";
  [["fr-FR", "Français"], ["en-US", "English"], ["ar-SA", "العربية"]].forEach(([v, t]) => make("option", t, lang).value = v);
  lang.value = get("kerai-vlang") || "fr-FR";

  if (Recognition) {
    const WAVE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="2" y="8.5" width="2.6" height="7" rx="1.3"/><rect x="6.4" y="4.5" width="2.6" height="15" rx="1.3"/><rect x="10.8" y="7.0" width="2.6" height="10" rx="1.3"/><rect x="15.2" y="3.0" width="2.6" height="18" rx="1.3"/><rect x="19.6" y="8.0" width="2.6" height="8" rx="1.3"/></svg>', mic = make("button", "", $("#micslot")), rec = new Recognition(), input = $("#input");
    mic.id = "mic"; rec.continuous = true; rec.interimResults = true;
    let base = "", timer, start, failed = "";
    const show = () => { sync(); mic.innerHTML = WAVE; mic.classList.toggle("on", !!window.listening); mic.title = window.listening ? `Arrêter la dictée (${Math.floor((Date.now() - start) / 1000)} s)` : "Dicter"; mic.setAttribute("aria-label", mic.title); };
    const end = () => { window.listening = false; clearInterval(timer); show(); mood(failed ? "error" : "idle"); if (failed) $("#state").textContent = "Dictée impossible : " + failed; };
    const listen = () => { base = input.value.trim(); rec.lang = lang.value; try { rec.start(); } catch (e) { failed = e.message; end(); } };
    mic.onclick = () => {
      if (window.listening) { window.listening = false; rec.stop(); return; }
      window.listening = true; failed = ""; start = Date.now(); timer = setInterval(show, 1000); show(); mood("listening"); listen();
    };
    rec.onresult = e => { const said = [...e.results].map(r => r[0].transcript.trim()).join(" "); input.value = (base + " " + said).trim(); sync(); };
    rec.onerror = e => { if (e.error !== "no-speech") { failed = e.error; window.listening = false; } };
    rec.onend = () => window.listening ? listen() : end(); // reprend après un silence, jusqu'à Stop
    $("#form").addEventListener("submit", () => { if (window.listening) { window.listening = false; rec.abort(); } });
    show();
  }
  if (!synth) return;

  const voice = make("select", ""), speed = make("select", "");
  voice.ariaLabel = "Voix"; speed.ariaLabel = "Vitesse";
  [0.8, 1, 1.2, 1.5].forEach(v => make("option", "Vitesse " + v, speed).value = v);
  speed.value = get("kerai-speed") || "1";
  const voices = () => {
    voice.replaceChildren();
    synth.getVoices().filter(v => v.lang.startsWith(lang.value.slice(0, 2))).forEach(v => make("option", v.name, voice).value = v.name);
    if (!voice.options.length) make("option", "Aucune voix installée", voice).value = "";
    voice.value = get("kerai-voice") || voice.options[0].value;
    if (!voice.value) voice.selectedIndex = 0;
  };
  synth.onvoiceschanged = voices; voices();
  lang.onchange = () => { set("kerai-vlang", lang.value); voices(); };
  voice.onchange = () => set("kerai-voice", voice.value);
  speed.onchange = () => set("kerai-speed", speed.value);
  make("button", "⏯ Pause").onclick = () => synth.paused ? synth.resume() : synth.pause();
  make("button", "⏹ Stop").onclick = () => { synth.cancel(); synth.resume(); mood("idle"); };

  function speak(text) {
    synth.cancel(); synth.resume();
    const chosen = synth.getVoices().find(v => v.name === voice.value);
    // Phrase par phrase : certains navigateurs coupent les longues lectures.
    (text.replace(/```[\s\S]*?```/g, " (voir le code à l’écran). ").replace(/[*#`]/g, "").match(/[^.!?\n]+[.!?]*/g) || [])
      .filter(s => s.trim()).forEach(s => {
        const u = new SpeechSynthesisUtterance(s);
        u.lang = lang.value; u.rate = +speed.value; if (chosen) u.voice = chosen;
        u.onstart = () => mood("speaking"); u.onend = () => { if (!synth.pending) mood("ready"); };
        synth.speak(u);
      });
  }
  function decorate() {
    document.querySelectorAll("#chat .a").forEach(bubble => {
      const copy = [...bubble.querySelectorAll("button[data-copy]")].find(b => b.textContent.startsWith("Copier la réponse"));
      if (!copy || bubble.querySelector(".listen")) return;
      const b = make("button", "🔊 Écouter", copy.parentNode); b.className = "listen";
      b.onmousedown = e => e.preventDefault(); // conserve la sélection
      b.onclick = () => {
        const sel = getSelection();
        speak(!sel.isCollapsed && bubble.contains(sel.anchorNode) ? sel.toString() : copy.dataset.copy);
      };
    });
  }
  new MutationObserver(decorate).observe($("#chat"), { childList: true, subtree: true });
  decorate();
})();
