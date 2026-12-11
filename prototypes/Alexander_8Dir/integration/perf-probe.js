// Atlas load / decode / GPU upload probe (performance pass). Read-only; posts results to the test server.
// For every atlas of a set: fetch (ms, bytes), decode (ImageBitmap or <img>), then the first GPU use = texImage2D +
// generateMipmap + one draw, closed by a 1-pixel readPixels so the time includes the work the driver deferred.
// ?sets=v1,v2hd,v2sd,v2sd_uastc,v2sd_etc1s,v2hd_uastc,v2hd_etc1s  ?decoder=bitmap|image  ?mips=1|0
// ?quality=1: draws chosen frames of every set through the GPU at display sizes and posts them as PNGs (screenshots/q_*)
import { CanvasTexture, LinearFilter, LinearMipmapLinearFilter, Mesh, MeshBasicMaterial, OrthographicCamera, PlaneGeometry, Scene,
  SRGBColorSpace, Texture, WebGLRenderer, Color } from "three";
const { KTX2Loader } = await import("https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/loaders/KTX2Loader.js");

const P = new URLSearchParams(location.search);
const BASE = "/prototypes/Alexander_8Dir/";
const decoder = P.get("decoder") || "bitmap";
const mips = P.get("mips") !== "0";
const log = (s) => { document.querySelector("#log").textContent += "\n" + s; };

async function sets() {
  const v1 = await (await fetch(BASE + "Animation_Manifest.json", { cache: "no-store" })).json();
  const v2 = await (await fetch(BASE + "atlas_v2/manifest.json", { cache: "no-store" })).json();
  const out = {
    v1: Object.values(v1.animations).map((c) => ({ name: c.animation_name, url: BASE + "atlas_webp/" + c.source_atlas.split("/").pop().replace(".png", ".webp") })),
  };
  for (const t of Object.keys(v2.tiers)) {
    out["v2" + t] = Object.entries(v2.tiers[t].clips).map(([name, c]) => ({ name, url: BASE + c.webp, clip: c, tier: t }));
    for (const f of ["uastc", "etc1s"]) out[`v2${t}_${f}`] = Object.entries(v2.tiers[t].clips).map(([name, c]) => ({ name, url: BASE + c.webp.replace(/\.webp$/, `.${f}.ktx2`), ktx2: true, clip: c, tier: t }));
  }
  out.v2manifest = v2;
  return out;
}

const renderer = new WebGLRenderer({ canvas: document.querySelector("#c"), antialias: false, preserveDrawingBuffer: true });
const ktx2 = new KTX2Loader().setTranscoderPath("https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/libs/basis/").detectSupport(renderer);
renderer.setSize(64, 64, false);
const gl = renderer.getContext();
const scene = new Scene(); const cam = new OrthographicCamera(-.5, .5, .5, -.5, 0, 2); cam.position.z = 1;
const quad = new Mesh(new PlaneGeometry(1, 1), new MeshBasicMaterial({ transparent: true }));
scene.add(quad);
const px = new Uint8Array(4);

async function decode(blob) {
  if (decoder === "bitmap") return createImageBitmap(blob, { imageOrientation: "flipY", premultiplyAlpha: "none" });
  const img = new Image(); img.src = URL.createObjectURL(blob); await img.decode(); return img;
}
async function probeKTX2(item) {
  const t0 = performance.now();
  const tex = await ktx2.loadAsync(item.url);                 // fetch + transcode (worker)
  const t2 = performance.now();
  tex.minFilter = LinearMipmapLinearFilter; tex.magFilter = LinearFilter; tex.generateMipmaps = false;
  await new Promise(requestAnimationFrame);
  const t3 = performance.now(); renderer.initTexture(tex); const t4 = performance.now();
  quad.material.map = tex; quad.material.needsUpdate = true;
  renderer.render(scene, cam); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const t5 = performance.now();
  const timing = performance.getEntriesByName(new URL(item.url, location.href).href).pop();
  const w = tex.image.width, h = tex.image.height; const levels = tex.mipmaps?.length || 1;
  const gpuBytes = (tex.mipmaps || []).reduce((a, m) => a + (m.data?.byteLength || 0), 0);
  tex.dispose(); quad.material.map = null;
  return { name: item.name, bytes: timing?.encodedBodySize || timing?.transferSize || 0, w, h, levels, gpuFormat: tex.format,
    fetchMs: 0, decodeMs: +(t2 - t0).toFixed(1), uploadCallMs: +(t4 - t3).toFixed(1), firstDrawMs: +(t5 - t3).toFixed(1), gpuMB: +(gpuBytes / 2 ** 20).toFixed(2) };
}
async function probe(item) {
  if (item.ktx2) return probeKTX2(item);
  const t0 = performance.now();
  const blob = await (await fetch(item.url, { cache: "no-store" })).blob();
  const t1 = performance.now();
  const img = await decode(blob);
  const t2 = performance.now();
  const tex = decoder === "bitmap" ? new CanvasTexture(img) : new Texture(img);
  if (decoder === "bitmap") tex.flipY = false;
  tex.colorSpace = SRGBColorSpace; tex.minFilter = mips ? LinearMipmapLinearFilter : LinearFilter; tex.magFilter = LinearFilter;
  tex.generateMipmaps = mips; tex.needsUpdate = true;
  await new Promise(requestAnimationFrame);               // start the upload at the top of a frame, as the controller would
  const t3 = performance.now();
  renderer.initTexture(tex);
  const t4 = performance.now();
  quad.material.map = tex; quad.material.needsUpdate = true;
  renderer.render(scene, cam); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const t5 = performance.now();
  const w = img.width, h = img.height;
  tex.dispose(); img.close?.(); quad.material.map = null;
  return { name: item.name, bytes: blob.size, w, h, fetchMs: +(t1 - t0).toFixed(1), decodeMs: +(t2 - t1).toFixed(1),
    uploadCallMs: +(t4 - t3).toFixed(1), firstDrawMs: +(t5 - t3).toFixed(1), gpuMB: +(w * h * 4 * (mips ? 4 / 3 : 1) / 2 ** 20).toFixed(2) };
}
const stat = (a) => { const s = [...a].sort((x, y) => x - y); return { mean: +(a.reduce((p, v) => p + v, 0) / a.length).toFixed(1), p50: s[s.length >> 1], max: s[s.length - 1] }; };

// ---------------------------------------------------------------- quality capture
async function loadAny(item) {
  if (item.ktx2) { const t = await ktx2.loadAsync(item.url); t.generateMipmaps = false; t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; return t; }
  const blob = await (await fetch(item.url, { cache: "no-store" })).blob();
  const t = new CanvasTexture(await createImageBitmap(blob, { imageOrientation: "flipY", premultiplyAlpha: "none" }));
  t.flipY = false; t.colorSpace = SRGBColorSpace; t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; return t;
}
async function quality(all) {
  const picks = [["idle_front", 0], ["walk_right", 5], ["walk_front_left", 5], ["idle_back", 0], ["walk_left", 12]];
  const sizes = [150, 250, 437];
  const m = all.v2manifest; let n = 0;
  scene.background = new Color(200 / 255, 205 / 255, 210 / 255);
  for (const setName of ["v2sd", "v2sd_uastc", "v2sd_etc1s", "v2hd", "v2hd_uastc", "v2hd_etc1s"]) {
    for (const [clipName, f] of picks) {
      const item = all[setName].find((x) => x.name === clipName); const c = item.clip;
      const tex = await loadAny(item);
      tex.repeat.set(1 / c.columns, 1 / c.rows); tex.offset.set((f % c.columns) / c.columns, 1 - (Math.floor(f / c.columns) + 1) / c.rows);
      quad.material.map = tex; quad.material.needsUpdate = true;
      for (const size of sizes) {
        const k = size / m.tiers[item.tier].figure_height_px;
        const W = Math.round(c.frame_width * k), H = Math.round(c.frame_height * k);
        renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.render(scene, cam);
        const data = renderer.domElement.toDataURL("image/png");
        await fetch(`/__itest-shot?name=${encodeURIComponent(`q_${setName}_${clipName}_f${f}_${size}`)}&label=${W}x${H}`, { method: "POST", body: data }); n++;
      }
      tex.dispose();
    }
  }
  return n;
}

(async () => {
  const all = await sets();
  if (P.get("quality") === "1") { const n = await quality(all); await fetch(`/__itest-result?browser=quality-${/Chrome\//.test(navigator.userAgent) ? "chrome" : "safari"}`, { method: "POST", body: JSON.stringify({ shots: n, ua: navigator.userAgent }) }); log("quality done " + n); return; }
  const pick = (P.get("sets") || "v1,v2hd,v2sd,v2hd_uastc,v2hd_etc1s,v2sd_uastc,v2sd_etc1s").split(",");
  const ext = ["WEBGL_compressed_texture_astc", "WEBGL_compressed_texture_etc", "WEBGL_compressed_texture_s3tc", "EXT_texture_compression_bptc", "WEBGL_compressed_texture_pvrtc"]
    .filter((e) => gl.getExtension(e));
  const out = { userAgent: navigator.userAgent, decoder, mips, compressedFormats: ext, maxTextureSize: gl.getParameter(gl.MAX_TEXTURE_SIZE), sets: {} };
  for (let round = 0; round < 2; round++) {                // round 0 warms the HTTP/decoder paths; round 1 is reported
    for (const k of pick) {
      const rows = [];
      if (round === 0 && all[k][0]?.ktx2) out.ktx2Targets = Object.entries(ktx2.workerConfig || {}).filter(([, v]) => v).map(([x]) => x); for (const item of all[k]) rows.push(await probe(item));
      if (round === 1) {
        out.sets[k] = { rows, totalMB: +(rows.reduce((p, r) => p + r.bytes, 0) / 2 ** 20).toFixed(2), gpuMBAll16: +rows.reduce((p, r) => p + r.gpuMB, 0).toFixed(1),
          fetch: stat(rows.map((r) => r.fetchMs)), decode: stat(rows.map((r) => r.decodeMs)), uploadCall: stat(rows.map((r) => r.uploadCallMs)), firstDraw: stat(rows.map((r) => r.firstDrawMs)) };
        log(`${k}: first draw mean ${out.sets[k].firstDraw.mean} max ${out.sets[k].firstDraw.max} ms · decode mean ${out.sets[k].decode.mean} · GPU all16 ${out.sets[k].gpuMBAll16} MB`);
      }
    }
  }
  const b = /HeadlessChrome/.test(navigator.userAgent) ? "chromeheadless" : /Chrome\//.test(navigator.userAgent) ? "chrome" : /Safari\//.test(navigator.userAgent) ? "safari" : "other";
  await fetch(`/__itest-result?browser=probe-${b}-${decoder}-${mips ? "mips" : "nomips"}`, { method: "POST", body: JSON.stringify(out) });
  document.body.dataset.done = "1"; log("done");
})();
