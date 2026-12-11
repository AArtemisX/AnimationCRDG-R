// SpriteCharacter v2 — 8-direction 2D sprite for the React Three Fiber scenes (performance pass, 2026-11-12).
// Shared runtime of the nine-character pipeline (moved here 2026-11-17 from Alexander_8Dir/integration/, which now
// re-exports it). Characters come from prototypes/sprite-characters/registry.json (loadSpriteRegistry) — each with its own
// asset base, world height, tiers and formats; Alexander is also built in so the older test pages work without the registry.
//
// Same contract as characters/3d/Character.js and as v1 (sprite-character-v1.js, kept for A/B tests):
//   <SpriteCharacter characterId="alexander" motion={ref} reducedMotion onReady onInfo ...groupTransform />
//   motion.current = { animation: 'Idle' | 'Walk' | ..., heading /* atan2(dx, dz) */, speed /* world u/s */ }
//
// Atlas format (2026-11-16): KTX2 UASTC by default, transcoded to ASTC/BC7/ETC2 (1 byte/px on the GPU), with automatic
// WebP fallback: the whole KTX2 path switches to WebP when the loader cannot be imported, the GPU has no compressed
// format, or the transcoder fails before any atlas worked; a single missing/broken KTX2 file falls back to its WebP copy
// alone. Every decision is logged ("[SpriteCharacter] ..." in the console), kept in sharedAtlasCache.log, and readable
// with sharedAtlasCache.status() / window.__spriteAtlasStatus(). ?fmt=webp forces the WebP pipeline.
//
// What changed from v1 (see PERFORMANCE_REPORT.md)
// - assets: atlas_v2/ (per-clip crop, walk 5x4) in two texel densities, hd (= v1 detail) and sd (0.625 of it).
//   tier "auto" picks sd when the figure is drawn smaller than ~300 device px (Crystal Palace camera), else hd.
// - GPU upload is scheduled: decoded atlases are uploaded with renderer.initTexture() at most one per frame, before
//   they are needed, so a direction/animation switch is only a material change. An atlas a character needs right
//   now (nothing nearby ready) is uploaded immediately.
// - preload: the starting direction's idle + walk are decoded and uploaded before onReady fires; then the
//   neighbouring directions trickle in (one upload every few frames, only while frames are on time).
// - cache: shared by every instance, capped in MB (not in count). An atlas shown in the last second by any instance
//   is never evicted; going over the cap that way is reported (stats.overBudgetFrames) instead of thrashing.
// - several characters can show the same atlas at different frames: the texture (one GPU copy) is shared, and each
//   instance writes its own frame window into it just before it is drawn (onBeforeRender / onBeforeShadow; every
//   instance has its own material, so three.js refreshes the UV transform per object). v1 set the offset on the shared
//   texture during the update pass, so every character on the same clip showed the last writer's frame.
import { useFrame, useThree } from "@react-three/fiber";
import { useEffect, useMemo, useRef } from "react";
import { CanvasTexture, Color, DoubleSide, LinearFilter, LinearMipmapLinearFilter, MeshBasicMaterial, MeshDepthMaterial,
  PlaneGeometry, RGBADepthPacking, SRGBColorSpace, Vector2, Vector3 } from "three";
import { html } from "../../../map-3d/runtime.js";

const Q = new URLSearchParams(location.search);
// test pages only: ?spriteBase=backup/<folder>/ loads an older asset set (v1 layout) for before/after comparisons
const TEST_BASE = (() => { const b = Q.get("spriteBase") || ""; return /^backup\/[\w.-]+\/$/.test(b) ? b : ""; })();
export const SPRITE_CHARACTERS = {
  alexander: Object.freeze({
    displayName: "Alexander", status: "reference", formats: ["uastc", "webp"],
    assetBase: "/prototypes/Alexander_8Dir/",
    manifest: `/prototypes/Alexander_8Dir/${TEST_BASE}Animation_Manifest.json`,       // v1 manifest (tier "v1")
    manifestV2: "/prototypes/Alexander_8Dir/atlas_v2/manifest.json",
    base: `/prototypes/Alexander_8Dir/${TEST_BASE}`,
    assetSet: TEST_BASE || "current",
    height: 1.75,                 // world units, feet to hair top
  }),
};
export const SPRITE_DIRECTIONS = Object.freeze(["front", "front_right", "right", "back_right", "back", "back_left", "left", "front_left"]);

export const SPRITE_REGISTRY_URL = "/prototypes/sprite-characters/registry.json";
// add or replace one character (ready/reference/fixture need manifestV2 + assetBase; pending ones carry no assets)
export function registerSpriteCharacter(entry) {
  const prev = SPRITE_CHARACTERS[entry.id] || {};
  SPRITE_CHARACTERS[entry.id] = Object.freeze({ ...prev, ...entry,
    formats: entry.formats || prev.formats || ["webp"], height: entry.height ?? prev.height ?? 1.75 });
  return SPRITE_CHARACTERS[entry.id];
}
let registryPromise = null;
export function loadSpriteRegistry(url = SPRITE_REGISTRY_URL) {
  registryPromise ??= fetch(url, { cache: "no-store" }).then((r) => r.json()).then((reg) => {
    for (const c of reg.characters) registerSpriteCharacter({ id: c.id, displayName: c.displayName, status: c.status, kind: c.kind,
      height: c.height, assetBase: c.assetBase, manifestV2: c.manifestV2, formats: c.formats, card: c.card,
      ...(c.id === "alexander" ? { manifest: SPRITE_CHARACTERS.alexander?.manifest, base: SPRITE_CHARACTERS.alexander?.base } : {}) });
    return reg;
  });
  return registryPromise;
}
export const hasSpriteAssets = (id) => !!(SPRITE_CHARACTERS[id]?.manifestV2 && SPRITE_CHARACTERS[id]?.status !== "pending");
const SECTOR = Math.PI / 4;
const DEAD_BAND = (4 * Math.PI) / 180;
const HOLD_SECONDS = .12;
const MAX_ELEVATION_STRETCH = 1.8;
const HOT_MS = 1000;              // an atlas shown within this window is never evicted
const SD_BELOW_PX = 300;          // tier auto: use sd while the figure is drawn shorter than this (device px)
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const isTouchDevice = () => (navigator.maxTouchPoints || 0) > 1 && Math.min(screen.width, screen.height) < 1100;
export const DEFAULT_BUDGET_MB = +(Q.get("budget") || (isTouchDevice() ? 64 : 128));
// texture format for atlas_v2: webp (decoded to RGBA) or KTX2 Basis (uastc / etc1s), transcoded to ASTC/BC7/ETC2 on
// the GPU side: 1 byte per pixel instead of 4, mipmaps stored in the file (no generateMipmap at upload)
// Default: KTX2 UASTC, with automatic WebP fallback (see AtlasCache, "format + fallback"). ?fmt=webp|uastc|etc1s overrides.
export const ATLAS_FORMAT = ["webp", "uastc", "etc1s"].includes(Q.get("fmt")) ? Q.get("fmt") : "uastc";
// test only: ?ktx2fail=loader | transcoder | file | nosupport forces each failure path so the fallback can be checked
const KTX2_FAIL_TEST = Q.get("ktx2fail");
const KTX2_LOADER_URL = KTX2_FAIL_TEST === "loader" ? "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/loaders/KTX2Loader.missing.js"
  : "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/loaders/KTX2Loader.js";
const BASIS_TRANSCODER_PATH = KTX2_FAIL_TEST === "transcoder" ? "/prototypes/Alexander_8Dir/integration/missing-basis/"
  : "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/libs/basis/";
const KTX2_TIMEOUT_MS = 10000;      // loader start-up and each KTX2 file: slower than this counts as a failure
const GPU_FORMAT_NAMES = { 37808: "ASTC 4x4", 36492: "BC7 (BPTC)", 37496: "ETC2 RGBA8", 33779: "BC3 (DXT5)", 35842: "PVRTC 4bpp", 1023: "RGBA8 (uncompressed)" };
const withTimeout = (p, ms, what) => Promise.race([p, new Promise((_, no) => setTimeout(() => no(new Error(`${what} timed out after ${ms} ms`)), ms))]);

// ---------------------------------------------------------------- asset sets (v1 manifest or atlas_v2 tiers)
const setPromises = new Map();
export function loadSet(characterId, tier, requestedFormat = ATLAS_FORMAT) {
  const c = SPRITE_CHARACTERS[characterId];
  if (!c) return Promise.reject(new Error(`unknown sprite character ${characterId}`));
  // a character that has no KTX2 yet (formats: ["webp"]) loads WebP directly instead of failing over file by file
  const format = (c.formats || ["webp"]).includes(requestedFormat) ? requestedFormat : "webp";
  const key = `${characterId}/${tier}/${format}`;
  if (setPromises.has(key)) return setPromises.get(key);
  const base = c.assetBase || "/prototypes/Alexander_8Dir/";
  const strideToWorld = c.height / 437.5;           // ground_stride_px_per_cycle is in px of a 0.5 frame (figure 437.5 px)
  const p = tier === "v1"
    ? fetch(c.manifest).then((r) => r.json()).then((m) => {
      const a = m.atlas; const wpp = c.height / (m.canvas.figure_height_px * a.scale_from_canvas);
      const clips = {};
      for (const [n, k] of Object.entries(m.animations)) clips[n] = { name: n, state: k.state, frames: k.frame_count, fps: k.fps,
        cols: k.columns, rows: k.rows, w: a.frame_width * wpp, h: a.frame_height * wpp, anchor: a.feet_anchor,
        stride: k.ground_stride_px_per_cycle * strideToWorld, url: c.base + "atlas_webp/" + k.source_atlas.split("/").pop().replace(/\.png$/, ".webp"),
        bytesGPU: k.columns * a.frame_width * k.rows * a.frame_height * 4 * 4 / 3 };
      return { tier, clips };
    })
    : fetch(c.manifestV2).then((r) => r.json()).then((m) => {
      // a character may ship fewer tiers (e.g. only sd): use the first one it has
      const tierUsed = m.tiers[tier] ? tier : Object.keys(m.tiers)[0];
      const t = m.tiers[tierUsed]; const wpp = c.height / t.figure_height_px; const clips = {};
      for (const [n, k] of Object.entries(t.clips)) clips[n] = { name: n, characterId, state: k.state, frames: k.frame_count, fps: k.fps,
        cols: k.columns, rows: k.rows, w: k.frame_width * wpp, h: k.frame_height * wpp, anchor: k.feet_anchor,
        stride: k.ground_stride_px_per_cycle * strideToWorld, format,
        url: base + (format === "webp" ? k.webp
          : k.webp.replace(/\.webp$/, KTX2_FAIL_TEST === "file" && k.state === "walk" ? ".missing.ktx2" : `.${format}.ktx2`)),
        bytesGPU: k.atlas_size[0] * k.atlas_size[1] * (format === "webp" ? 4 : 1) * 4 / 3,
        // WebP copy of the same atlas: used automatically when the KTX2 path fails
        fallback: format === "webp" ? null : { url: base + k.webp, bytesGPU: k.atlas_size[0] * k.atlas_size[1] * 4 * 4 / 3 } };
      return { tier: tierUsed, tierRequested: tier, format, formatRequested: requestedFormat, clips };
    });
  setPromises.set(key, p);
  return p;
}
// v1-compatible export (legtest uses it for the v1 manifest)
export function loadManifest(characterId) { return fetch(SPRITE_CHARACTERS[characterId].manifest).then((r) => r.json()); }

// ---------------------------------------------------------------- shared texture cache + upload scheduler
export class AtlasCache {
  constructor({ budgetMB = DEFAULT_BUDGET_MB, maxConcurrentDecodes = 2 } = {}) {
    this.budget = budgetMB * 2 ** 20; this.maxDecodes = maxConcurrentDecodes;
    this.entries = new Map();     // key -> { clip, state: queued|loading|decoded|ready, texture, bytes, gpuBytes, used, prio, t0 }
    this.decoding = 0; this.frameId = -1; this.lastUploadFrame = -99;
    // format + fallback: requested = what the page asked for; ktx2State pending -> ready | failed (whole KTX2 path off,
    // everything decodes from WebP); per-atlas failures are listed in clipFallbacks and only that atlas uses WebP
    this.requested = ATLAS_FORMAT; this.format = ATLAS_FORMAT; this.decoder = ATLAS_FORMAT === "webp" ? "bitmap" : "ktx2"; this.ktx2 = null;
    this.ktx2State = ATLAS_FORMAT === "webp" ? "not used" : "pending"; this.fallbackReason = null; this.clipFallbacks = [];
    this.ktx2Ok = 0; this.ktx2Fail = 0; this.gpuFormat = null; this.log = [];
    if (ATLAS_FORMAT === "webp") this.note("info", "atlas format: WebP (requested with ?fmt=webp)");
    this.stats = { requests: 0, downloadedBytes: 0, evicted: 0, uploads: [], decodes: [], overBudgetFrames: 0, urgentUploads: 0 };
  }
  key(clip) { return clip.url; }
  peek(clip) { const e = this.entries.get(this.key(clip)); return e?.state === "ready" ? e : null; }
  // ask for an atlas; priority 0 = needed now, 1 = twin state, 2 = neighbour, 3 = background
  want(clip, prio) {
    const k = this.key(clip); let e = this.entries.get(k);
    // preloads never push the cache over its cap (otherwise they are evicted and fetched again, over and over)
    if (!e && prio >= 2 && this.usedBytes() + this.pendingBytes() + clip.bytesGPU > this.budget) return null;
    if (!e) { e = { clip, state: "queued", texture: null, bytes: 0, gpuBytes: clip.bytesGPU, used: 0, prio }; this.entries.set(k, e); this.stats.requests++; }
    e.prio = Math.min(e.prio, prio);
    if (prio <= 1) e.used = performance.now();
    this.pump();
    return e;
  }
  touch(e) { e.used = performance.now(); }
  pump() {
    while (this.decoding < this.maxDecodes) {
      if (this.ktx2State === "pending" && !this.ktx2) return;     // KTX2 loader needs the renderer first (tick)
      let best = null;
      for (const e of this.entries.values()) if (e.state === "queued" && (!best || e.prio < best.prio)) best = e;
      if (!best) return;
      this.decode(best);
    }
  }
  note(level, msg) {
    this.log.push({ t: Math.round(performance.now()), level, msg }); (level === "warn" ? console.warn : console.info)(`[SpriteCharacter] ${msg}`);
  }
  // whole KTX2 path off: every atlas from now on (and any still queued) decodes from its WebP copy
  failKTX2(reason) {
    if (this.ktx2State === "failed") return;
    this.ktx2State = "failed"; this.fallbackReason = reason; this.format = "webp"; this.decoder = "bitmap";
    this.note("warn", `KTX2 ${this.requested.toUpperCase()} unavailable (${reason}) -> falling back to WebP for all atlases`);
    this.pump();
  }
  decode(e) {
    e.state = "loading"; this.decoding++; e.t0 = performance.now();
    const ktx = e.clip.fallback && !e.forceWebp && this.ktx2State === "ready";
    if (ktx) {
      // KTX2: fetch + transcode in the loader's workers; the result is already a GPU-format CompressedTexture
      withTimeout(this.ktx2.loadAsync(e.clip.url), KTX2_TIMEOUT_MS, "KTX2 load").then((t) => {
        t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; t.generateMipmaps = false;
        const timing = performance.getEntriesByName(new URL(e.clip.url, location.href).href).pop();
        e.bytes = timing?.transferSize || timing?.encodedBodySize || 0; this.stats.downloadedBytes += e.bytes;
        e.texture = t; e.state = "decoded"; e.usedFormat = this.requested; this.stats.decodes.push(Math.round(performance.now() - e.t0));
        if (!this.ktx2Ok++) {
          this.gpuFormat = GPU_FORMAT_NAMES[t.format] || `format ${t.format}`;
          this.note("info", `atlas format: KTX2 ${this.requested.toUpperCase()} -> ${this.gpuFormat} on the GPU (transcoder ok)`);
        }
        this.decoding--; this.pump();
      }).catch((err) => {
        // this atlas falls back to WebP; if KTX2 has never worked and keeps failing, switch the whole path off
        const reason = String(err?.message || err).slice(0, 160);
        e.forceWebp = true; e.gpuBytes = e.clip.fallback.bytesGPU; e.state = "queued"; this.ktx2Fail++;
        this.clipFallbacks.push({ clip: e.clip.name, reason });
        this.note("warn", `KTX2 failed for ${e.clip.name} (${reason}) -> WebP for this atlas`);
        this.decoding--;
        // a missing/blocked atlas file (HTTP error on that file) only affects that atlas; anything else (transcoder
        // wasm/js missing, worker error, timeout)
        // before a single KTX2 success means the KTX2 path itself is broken
        const fileMissing = /responded with \d{3}|HTTP \d{3}/.test(reason) && reason.includes(e.clip.url.split("/").pop());
        if (!fileMissing && this.ktx2Ok === 0 && this.ktx2Fail >= 2) this.failKTX2(`transcoding failed: ${reason}`); else this.pump();
      });
      return;
    }
    const url = e.clip.fallback ? e.clip.fallback.url : e.clip.url;
    if (e.clip.fallback) e.gpuBytes = e.clip.fallback.bytesGPU;
    fetch(url).then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.blob(); }).then((blob) => { e.bytes = blob.size; this.stats.downloadedBytes += blob.size;
      return createImageBitmap(blob, { imageOrientation: "flipY", premultiplyAlpha: "none" }); })
      .then((bmp) => {
        const t = new CanvasTexture(bmp); t.flipY = false; t.colorSpace = SRGBColorSpace;
        t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter;
        e.texture = t; e.state = "decoded"; e.usedFormat = "webp"; this.stats.decodes.push(Math.round(performance.now() - e.t0));
      })
      .catch((err) => { e.state = "failed"; e.error = String(err); this.note("warn", `WebP failed for ${e.clip.name}: ${e.error}`); })
      .finally(() => { this.decoding--; this.pump(); });
  }
  // once per rendered frame (whichever instance runs first): upload at most one decoded atlas, evict over budget
  tick(gl, frameId, frameMs) {
    if (frameId === this.frameId) return; this.frameId = frameId;
    if (this.ktx2State === "pending" && !this.ktx2Loading) {
      this.ktx2Loading = withTimeout(import(KTX2_LOADER_URL), KTX2_TIMEOUT_MS, "KTX2Loader import").then(({ KTX2Loader }) => {
        const loader = new KTX2Loader().setTranscoderPath(BASIS_TRANSCODER_PATH).detectSupport(gl);
        this.ktx2Target = Object.entries(loader.workerConfig || {}).filter(([, v]) => v).map(([k]) => k);
        const compressed = this.ktx2Target.some((k) => /astc|etc|bptc|dxt|pvrtc/i.test(k) && !/HDR/i.test(k));
        if (!compressed || KTX2_FAIL_TEST === "nosupport") { loader.dispose(); this.failKTX2("no compressed texture format on this GPU"); return; }
        this.ktx2 = loader; this.ktx2State = "ready"; this.pump();
      }).catch((err) => this.failKTX2(`loader: ${String(err?.message || err).slice(0, 160)}`));
    }
    let best = null;
    for (const e of this.entries.values()) if (e.state === "decoded" && (!best || e.prio < best.prio)) best = e;
    if (best) {
      const urgent = best.prio === 0;
      // background uploads wait for an on-time frame and leave 3 frames between uploads
      if (urgent || (frameMs < 20 && frameId - this.lastUploadFrame >= 3)) this.upload(gl, best, urgent);
    }
    this.evict();
  }
  upload(gl, e, urgent) {
    const t0 = performance.now(); gl.initTexture(e.texture); const ms = performance.now() - t0;
    e.texture.image?.close?.();          // the GPU copy is all we need now (frees the decoded bitmap; KTX2 has none)
    e.state = "ready"; this.lastUploadFrame = this.frameId; if (urgent) this.stats.urgentUploads++;
    this.stats.uploads.push({ clip: e.clip.name, ms: +ms.toFixed(1), prio: e.prio, urgent });
  }
  pendingBytes() { let s = 0; for (const e of this.entries.values()) if (e.state === "queued" || e.state === "loading") s += e.gpuBytes; return s; }
  usedBytes() { let s = 0; for (const e of this.entries.values()) if (e.state === "ready" || e.state === "decoded") s += e.gpuBytes; return s; }
  evict() {
    let used = this.usedBytes(); if (used <= this.budget) return;
    const now = performance.now();
    const cold = [...this.entries.entries()].filter(([, e]) => (e.state === "ready" || e.state === "decoded" || e.state === "queued") && now - e.used > HOT_MS)
      .sort((a, b) => b[1].prio - a[1].prio || a[1].used - b[1].used);
    for (const [k, e] of cold) {
      if (used <= this.budget) break;
      if (e.texture) { e.texture.dispose(); e.texture.image?.close?.(); }
      if (e.state !== "queued") { used -= e.gpuBytes; this.stats.evicted++; }
      this.entries.delete(k);
    }
    if (used > this.budget) this.stats.overBudgetFrames++;
  }
  // what is actually on the GPU right now, for logs, the test panel and the reports
  status() {
    const ready = [...this.entries.values()].filter((e) => e.state === "ready");
    const ktx = ready.filter((e) => e.usedFormat && e.usedFormat !== "webp").length, webp = ready.length - ktx;
    const active = !ready.length ? (this.ktx2State === "failed" || this.requested === "webp" ? "webp" : "pending") : ktx && webp ? "mixed" : ktx ? this.requested : "webp";
    return { requested: this.requested, active, ktx2State: this.ktx2State, gpuFormat: ktx ? this.gpuFormat : (webp ? "RGBA8 (WebP)" : null),
      atlasesKTX2: ktx, atlasesWebP: webp, fallbackReason: this.fallbackReason, clipFallbacks: this.clipFallbacks.slice(), testFailure: KTX2_FAIL_TEST || null,
      byCharacter: this.byCharacter() };
  }
  // per character: which atlases are on the GPU, in which format, and how much memory they take
  byCharacter() {
    const out = {};
    for (const e of this.entries.values()) {
      const id = e.clip.characterId || "alexander"; const o = (out[id] ??= { ready: 0, ktx2: 0, webp: 0, loading: 0, failed: 0, gpuMB: 0 });
      if (e.state === "ready") { o.ready++; o.gpuMB = +(o.gpuMB + e.gpuBytes / 2 ** 20).toFixed(1); if (e.usedFormat && e.usedFormat !== "webp") o.ktx2++; else o.webp++; }
      else if (e.state === "failed") o.failed++; else o.loading++;
    }
    return out;
  }
  summary() {
    const ready = [...this.entries.values()].filter((e) => e.state === "ready");
    const up = this.stats.uploads.map((u) => u.ms);
    return { loaded: ready.length, gpuMB: +(ready.reduce((s, e) => s + e.gpuBytes, 0) / 2 ** 20).toFixed(1), budgetMB: this.budget / 2 ** 20,
      decoder: this.decoder, format: this.format, ktx2Targets: this.ktx2Target || null, requests: this.stats.requests, downloadedBytes: this.stats.downloadedBytes, evicted: this.stats.evicted,
      uploads: up.length, uploadMsMax: up.length ? Math.max(...up) : 0, uploadMsMean: up.length ? +(up.reduce((a, b) => a + b, 0) / up.length).toFixed(1) : 0,
      urgentUploads: this.stats.urgentUploads, overBudgetFrames: this.stats.overBudgetFrames,
      decodeMsMax: this.stats.decodes.length ? Math.max(...this.stats.decodes) : 0, formatStatus: this.status() };
  }
}
export const sharedAtlasCache = new AtlasCache();
if (typeof window !== "undefined") window.__spriteAtlasStatus = () => sharedAtlasCache.status();   // console: __spriteAtlasStatus()

// ---------------------------------------------------------------- direction choice (pure, testable)
export function directionFor(relativeHeading, current) {
  const a = (wrap(relativeHeading) + 2 * Math.PI) % (2 * Math.PI);
  if (current) {
    const centre = SPRITE_DIRECTIONS.indexOf(current) * SECTOR;
    if (Math.abs(wrap(a - centre)) <= SECTOR / 2 + DEAD_BAND) return current;
  }
  return SPRITE_DIRECTIONS[Math.round(a / SECTOR) % 8];
}

// ---------------------------------------------------------------- component
// a character without assets yet (status pending, or not registered) draws nothing and says so through onInfo
export function SpriteCharacter(props) {
  const id = props.characterId || "alexander"; const cfg = SPRITE_CHARACTERS[id];
  const ok = !!cfg && cfg.status !== "pending" && !!(cfg.manifestV2 || cfg.manifest);
  useEffect(() => { if (!ok) props.onInfo?.({ characterId: id, pending: true, status: cfg ? cfg.status : "unknown" }); }, [ok, id]);
  return ok ? html`<${SpriteCharacterInner} ...${props} characterId=${id} />` : null;
}
// direction: optional fixed sprite direction ("front" … "front_left"), used by the preview studio instead of heading
function SpriteCharacterInner({ characterId = "alexander", motion, animation = "Idle", heading = 0, direction = null, reducedMotion = false,
  cache = sharedAtlasCache, tier: tierProp, preload: preloadProp, castShadow = true, tint = "#ffffff", onInfo, onReady, ...transform }) {
  const config = SPRITE_CHARACTERS[characterId];
  const { camera, gl, size } = useThree();
  const tierWanted = Q.get("tier") || tierProp || "auto";
  const preload = Q.get("preload") || preloadProp || "neighbors";     // none | twin | neighbors | all
  const card = useRef(); const group = useRef(); const pivot = useRef();
  const state = useRef({ set: null, tier: null, dir: null, holdT: 1, clip: null, frame: 0, acc: 0, ready: false,
    uvOffset: new Vector2(), uvRepeat: new Vector2(1, 1),
    t0: performance.now(), info: { waitFrames: 0 } });
  const material = useMemo(() => new MeshBasicMaterial({ transparent: true, alphaTest: .35, depthWrite: true, side: DoubleSide, color: new Color(tint), toneMapped: false }), [tint]);
  const depthMaterial = useMemo(() => new MeshDepthMaterial({ depthPacking: RGBADepthPacking, alphaTest: .5 }), []);
  const geometry = useMemo(() => new PlaneGeometry(1, 1).translate(.5, .5, 0), []);     // origin at the bottom-left corner
  const tmp = useMemo(() => ({ v: new Vector3(), a: new Vector3(), b: new Vector3() }), []);

  // tier: fixed, or auto from how tall the figure is drawn on this canvas (perspective camera, character at the look-at
  // distance); decided once, before the first atlas is requested
  useEffect(() => {
    let live = true;
    const s = state.current;
    const pick = () => {
      if (tierWanted !== "auto") return tierWanted;
      // project the feet and the head top (with the elevation stretch the card gets) through the real camera
      group.current.getWorldPosition(tmp.v); camera.updateMatrixWorld();
      const horiz = Math.hypot(camera.position.x - tmp.v.x, camera.position.z - tmp.v.z);
      const stretch = Math.min(MAX_ELEVATION_STRETCH, 1 / Math.max(.2, Math.cos(Math.atan2(camera.position.y - tmp.v.y, horiz))));
      tmp.a.copy(tmp.v).project(camera); tmp.b.copy(tmp.v).setY(tmp.v.y + config.height * stretch).project(camera);
      const px = Math.abs(tmp.b.y - tmp.a.y) / 2 * size.height * gl.getPixelRatio();
      s.info.figurePxOnScreen = Math.round(px);
      return px < SD_BELOW_PX ? "sd" : "hd";
    };
    // a few frames later the follow camera has its real position
    const wait = (n) => n ? requestAnimationFrame(() => wait(n - 1)) : go();
    const go = () => {
      if (!live) return;
      const tier = pick(); s.tier = tier;
      loadSet(characterId, tier).then((set) => { if (live) { s.set = set; s.info.tier = set.tier; s.info.characterFormat = set.format; } })
        .catch((err) => { s.info.error = String(err); onInfo?.({ ...s.info, characterId }); });
    };
    wait(3);
    return () => { live = false; };
  }, [characterId, tierWanted]);
  useEffect(() => () => { material.dispose(); depthMaterial.dispose(); geometry.dispose(); }, [material, depthMaterial, geometry]);   // textures belong to the cache
  // write this instance's frame window into the shared texture right before each draw of this card
  useEffect(() => {
    const mesh = card.current; if (!mesh) return;
    const apply = () => { const t = material.map; if (t) { t.offset.copy(state.current.uvOffset); t.repeat.copy(state.current.uvRepeat); } };
    mesh.onBeforeRender = apply; mesh.onBeforeShadow = apply;
  }, [material]);

  useFrame((_, delta) => {
    const s = state.current; const node = group.current; const mesh = card.current;
    if (!s.set || !node || !mesh) return;
    const dt = Math.min(delta, .1);
    cache.tick(gl, gl.info.render.frame, delta * 1000);
    const m = motion?.current || {};
    const anim = reducedMotion ? "Idle" : (m.animation || animation);
    const kind = anim === "Walk" ? "walk" : "idle";
    node.getWorldPosition(tmp.v);
    const camYaw = Math.atan2(camera.position.x - tmp.v.x, camera.position.z - tmp.v.z);
    const forced = direction && SPRITE_DIRECTIONS.includes(direction) ? direction : null;
    const rel = forced ? SPRITE_DIRECTIONS.indexOf(forced) * SECTOR : (m.heading ?? heading) - camYaw;
    s.holdT += dt;
    const nd = forced || directionFor(rel, s.dir);
    if (nd !== s.dir && (forced || s.holdT > HOLD_SECONDS || !s.dir)) { s.dir = nd; s.holdT = 0; }
    const clips = s.set.clips; const k = SPRITE_DIRECTIONS.indexOf(s.dir);
    const other = kind === "walk" ? "idle" : "walk";
    let clip = clips[`${kind}_${s.dir}`];
    let entry = cache.want(clip, 0);
    cache.want(clips[`${other}_${s.dir}`], 1);
    if (preload === "neighbors" || preload === "all") {
      for (const n of [k + 1, k + 7]) { cache.want(clips[`walk_${SPRITE_DIRECTIONS[n % 8]}`], 2); cache.want(clips[`idle_${SPRITE_DIRECTIONS[n % 8]}`], 3); }
    }
    if (preload === "all") for (const c of Object.values(clips)) cache.want(c, 3);
    if (entry.state !== "ready") {
      // not uploaded yet: keep the right STATE using the nearest direction that is ready (never slide in idle)
      let alt = null;
      for (const n of [k + 1, k + 7, k + 2, k + 6, k + 3, k + 5, k + 4]) { const c = clips[`${kind}_${SPRITE_DIRECTIONS[n % 8]}`]; const e = cache.peek(c); if (e) { alt = c; entry = e; break; } }
      if (alt) clip = alt; else if (s.clip) { clip = s.clip; entry = cache.peek(s.clip) || entry; }
      s.info.fallback = alt ? alt.name : null; s.info.waitFrames++;
    } else s.info.fallback = null;
    if (entry.state === "ready") cache.touch(entry);
    if (entry.state === "ready" && s.clip !== clip) {
      const phase = s.clip ? s.frame / s.clip.frames : 0;
      const sameKind = s.clip && s.clip.state === clip.state;
      s.clip = clip; s.frame = sameKind ? Math.floor(phase * clip.frames) % clip.frames : 0; if (!sameKind) s.acc = 0;
      s.uvRepeat.set(1 / clip.cols, 1 / clip.rows);
      if (material.map !== entry.texture) { const first = !material.map; material.map = entry.texture; depthMaterial.map = entry.texture; if (first) { material.needsUpdate = true; depthMaterial.needsUpdate = true; } }
    }
    if (!s.ready && entry.state === "ready" && cache.peek(clips[`${other}_${s.dir}`])) {
      s.ready = true; s.info.readyMs = Math.round(performance.now() - s.t0); s.info.readyAtMs = Math.round(performance.now());
      onReady?.({ tier: s.tier, readyMs: s.info.readyMs });
    }
    const c = s.clip; if (!c) { mesh.visible = false; return; }
    mesh.visible = true;
    let fps = c.fps;
    if (c.state === "walk") {
      const across = Math.abs(Math.sin(wrap(rel))) * (m.speed || 0);
      const cycles = c.stride > 0 && across > .05 ? across / c.stride : (m.speed || 0) / (config.height * .55);
      s.info.footLockedCycles = cycles;
      fps = Math.min(2.2, Math.max(.6, cycles)) * c.frames;
      s.info.gaitClamped = cycles > 2.2;
    }
    if (!reducedMotion) { s.acc += dt * fps; while (s.acc >= 1) { s.acc -= 1; s.frame = (s.frame + 1) % c.frames; } }
    s.uvOffset.set((s.frame % c.cols) / c.cols, 1 - (Math.floor(s.frame / c.cols) + 1) / c.rows);
    const horiz = Math.hypot(camera.position.x - tmp.v.x, camera.position.z - tmp.v.z);
    const elev = Math.atan2(camera.position.y - tmp.v.y, horiz);
    const stretch = Math.min(MAX_ELEVATION_STRETCH, 1 / Math.max(.2, Math.cos(elev)));
    pivot.current.rotation.set(0, camYaw, 0);
    mesh.scale.set(c.w, c.h * stretch, 1);
    mesh.position.set(-c.anchor[0] * c.w, -(1 - c.anchor[1]) * c.h * stretch, 0);
    s.info.atlasFormat = cache.peek(c)?.usedFormat || s.info.atlasFormat;
    Object.assign(s.info, { characterId, dir: s.dir, clip: c.name, frame: s.frame, stretch, camYawDeg: camYaw * 180 / Math.PI, ready: s.ready, cardW: c.w, cardH: c.h });
    onInfo?.(s.info);
  });

  return html`<group ref=${group} ...${transform}>
    <mesh position=${[0, .02, 0]} rotation-x=${-Math.PI / 2} raycast=${() => null} renderOrder=${-1}>
      <circleGeometry args=${[.42, 24]} />
      <meshBasicMaterial color="#24412c" transparent opacity=${.24} depthWrite=${false} />
    </mesh>
    <group ref=${pivot}>
      <mesh ref=${card} visible=${false} geometry=${geometry} material=${material} customDepthMaterial=${depthMaterial} castShadow=${castShadow} raycast=${() => null} />
    </group>
  </group>`;
}
