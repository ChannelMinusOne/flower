const $ = id => document.getElementById(id);
const { x: ON_X, file: FILE, start: START = "", seed: SEED } = document.body.dataset; // x is the picture inside our post, so the page reads the copy that X is serving
const here = path => new URL(path, document.currentScript.src).href, worker = new Worker(here("worker.js?5")), GLOSS = here("gloss.json?5");
let gloss, turn = 0;
const glossary = fetch(GLOSS).then(r => r.json()).then(g => gloss = g).catch(() => gloss = { chars: {}, words: {} });

function log(text, kind) { const li = document.createElement("li"); li.textContent = text; if (kind) li.className = kind; $("log").append(li); }
function begin() { $("log").replaceChildren(); $("writer").hidden = true; document.body.classList.add("reading"); $("read").disabled = true; }
function end() { document.body.classList.remove("reading"); $("read").disabled = false; }

$("read").onclick = () => { begin(); log(ON_X ? "Downloading the picture from our post on X" : "Downloading the picture"); worker.postMessage({ urls: [ON_X, new URL(FILE, location).href].filter(Boolean) }); };
async function take(file) { if (!file) return; begin(); log(`${file.name}, ${file.size.toLocaleString("en")} bytes`); worker.postMessage({ file: await file.arrayBuffer() }); }
$("file").onchange = e => { take(e.target.files[0]); e.target.value = ""; };
addEventListener("dragover", e => { e.preventDefault(); document.body.classList.add("drag"); });
addEventListener("dragleave", e => { if (!e.relatedTarget) document.body.classList.remove("drag"); });
addEventListener("drop", e => { e.preventDefault(); document.body.classList.remove("drag"); take(e.dataTransfer.files[0]); });

worker.onmessage = async ({ data: d }) => {
  if (d.say === "loaded") log(`${d.bytes.toLocaleString("en")} bytes from ${d.from}`);
  if (d.say === "read") log("Reading 262,144 blocks");
  if (d.say === "error") { log(d.text, "bad"); end(); }
  if (d.say === "awake") {
    log("638,976 numbers");
    log(d.same ? `SHA-256 ${d.hash.slice(0, 16)}… matches the weights on OpenAI's page` : `SHA-256 ${d.hash} does not match`, d.same ? "good" : "bad");
    end(); $("writer").hidden = false; await glossary; write(START, +SEED);
  }
  if (d.say === "poem" && d.id === turn) show(asked[d.id] + d.text, d.id);
};
worker.onerror = () => { log("Something broke while reading. Try a current version of Chrome, Firefox or Safari.", "bad"); end(); };

const asked = {};
function write(start, seed) { $("seed").textContent = seed; $("poem").replaceChildren(); asked[++turn] = start; worker.postMessage({ write: "~" + start, length: 96, heat: .85, seed, id: turn }); }
$("openings").onclick = e => { const b = e.target.closest("button"); if (b) write(b.dataset.start, crypto.getRandomValues(new Uint32Array(1))[0] % 1e6); };

function words(text) { // longest match first: whole words, then single characters
  const out = [], c = Array.from(text), first = s => s.split("|")[0];
  for (let i = 0; i < c.length;) {
    let n = Math.min(5, c.length - i); for (; n > 1; n--) if (gloss.words[c.slice(i, i + n).join("")]) break;
    const t = c.slice(i, i + n).join(""), g = n > 1 ? gloss.words[t] : gloss.chars[t] ?? ""; out.push([t, first(g), g.split("|").join(", ")]); i += n;
  }
  return out;
}
async function show(text, id) {
  const box = $("poem"); box.replaceChildren();
  const parts = [];
  for (const [t, g, all] of words(text)) {
    if (t === "~" || t === "\n") { if (box.lastChild && box.lastChild.tagName !== "HR") box.append(document.createElement("hr")); continue; }
    if (t === " ") continue;
    const mark = /^[。，？！]$/.test(t), w = document.createElement("span"); w.className = mark ? "w new stop" : "w new"; w.append(t);
    const s = document.createElement("small"); s.lang = "en"; s.textContent = mark ? "\u00a0" : g; w.append(s); if (all) w.title = all;
    box.append(w); parts.push(w);
  }
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return parts.forEach(w => w.classList.remove("new"));
  for (const w of parts) { if (id !== turn) return; w.classList.remove("new"); await new Promise(r => setTimeout(r, 45)); }
}
