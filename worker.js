importScripts("jpeg.js?4", "model.js?4");
const HASH = "c5eec640fe2d67322d0d941c1519bc04d019a273829678097e3fc5f20a696142", COUNT = 638976;
// [vertical frequency, horizontal frequency, bits] of the 30 coefficients that carry data in every 8x8 block. The rule is in the README.
const PLACES = [[0,3,3],[2,2,3],[3,1,3],[4,0,3],[1,3,3],[0,4,2],[2,3,2],[3,2,2],[4,1,2],[5,0,2],[1,4,2],[3,3,2],[4,2,2],[5,1,2],[0,5,2],[2,4,2],[0,6,2],[3,4,2],[6,0,2],
  [1,5,1],[1,7,1],[2,5,1],[2,7,1],[4,3,1],[5,2,1],[0,7,1],[1,6,1],[3,7,1],[5,3,1],[6,1,1]];
let write;

function readGrain(jpeg) {
  const { cols, rows, stride, data } = jpeg, out = new Uint8Array(Math.floor(cols * rows * 54 / 8)); let acc = 0, bits = 0, n = 0;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const o = 64 * (r * stride + c);
    for (const [v, h, b] of PLACES) { acc = acc << b | data[o + 8 * v + h] & (1 << b) - 1; bits += b; if (bits >= 8) { bits -= 8; out[n++] = acc >> bits & 255; acc &= (1 << bits) - 1; } }
  }
  return out;
}
async function wake(bytes) {
  if (typeof DecompressionStream === "undefined") throw Error("This browser is too old to unpack the numbers. Any current one will do.");
  postMessage({ say: "read" });
  const jpeg = readJpeg(bytes);
  if (jpeg.width !== 4096 || jpeg.height !== 4096) throw Error(`This copy is ${jpeg.width} × ${jpeg.height}. Resizing keeps the picture and loses the model. The original is 4096 × 4096.`);
  const grain = readGrain(jpeg), size = new DataView(grain.buffer).getUint32(0); let plain;
  try {
    if (size < 1e6 || size > grain.length - 4) throw 0;
    plain = new Uint8Array(await new Response(new Blob([grain.subarray(4, 4 + size)]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).arrayBuffer());
  } catch { throw Error("The picture is here but the model is gone. This copy was edited or compressed again."); }
  const weights = new Uint8Array(4 * COUNT);
  for (let b = 0; b < 4; b++) for (let i = 0, p = b * COUNT; i < COUNT; i++) weights[4 * i + b] = plain[p + i];
  const meta = JSON.parse(new TextDecoder().decode(plain.subarray(4 * COUNT)));
  const hash = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", weights)), b => b.toString(16).padStart(2, "0")).join("");
  write = createModel(weights.buffer, meta);
  postMessage({ say: "awake", size, hash, same: hash === HASH, progressive: jpeg.progressive });
}
onmessage = async ({ data: d }) => {
  try {
    if (d.file) return await wake(new Uint8Array(d.file));
    if (d.urls) {
      for (const url of d.urls) {
        try {
          const r = await fetch(url); if (!r.ok) continue;
          const b = new Uint8Array(await r.arrayBuffer()); postMessage({ say: "loaded", bytes: b.length, from: new URL(url, location).host }); return await wake(b);
        } catch (e) { if (url === d.urls[d.urls.length - 1]) throw e; }
      }
      throw Error("The picture could not be downloaded.");
    }
    if (d.write) { let text = ""; for (const c of write(d.write, d.length, d.heat, d.seed)) text += c; postMessage({ say: "poem", text, seed: d.seed, id: d.id }); }
  } catch (e) { postMessage({ say: "error", text: e.message }); }
};
