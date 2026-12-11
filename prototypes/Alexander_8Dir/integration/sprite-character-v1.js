// SpriteCharacter — 8-direction 2D sprite for the existing React Three Fiber scenes.
//
// Same contract as characters/3d/Character.js so the two are interchangeable later:
//   <SpriteCharacter characterId="alexander" motion={ref} reducedMotion ...groupTransform />
//   motion.current = { animation: 'Idle' | 'Walk' | ..., heading /* atan2(dx, dz), like the game */, speed /* world u/s */ }
// States outside Idle/Walk fall back to Idle (ANIMATION_STATES in characters/3d/registry.js names the rest).
//
// What it does each frame
// - direction: heading relative to the camera's yaw -> one of 8 sprite directions (45° sectors, 4° dead band,
//   0.12 s minimum hold) so a rotating camera re-picks the view and small wobble never flickers.
// - upright card: a vertical quad turned to face the camera around Y only (so depth/occlusion behave like a standing
//   figure and walls behind never cut the head), stretched by 1/cos(elevation) so on screen it keeps the drawn
//   proportions under the 50° follow camera. The feet anchor from the manifest sits exactly on the group origin.
// - gait: walk plays at the rate the planted foot needs (ground_stride_px_per_cycle), clamped; idle at 24 fps.
// - atlases load on demand (current direction first, its walk/idle twin next), LRU-capped and disposed when evicted.
import { useFrame, useThree } from "@react-three/fiber";
import { useEffect, useMemo, useRef } from "react";
import {
  CanvasTexture, Color, DoubleSide, ImageBitmapLoader, LinearFilter, LinearMipmapLinearFilter, MeshBasicMaterial, MeshDepthMaterial,
  PlaneGeometry, RGBADepthPacking, SRGBColorSpace, TextureLoader, Vector3,
} from "three";
import { html } from "../../../map-3d/runtime.js";

// test pages only: ?spriteBase=backup/<folder>/ loads an older asset set (same layout) for before/after comparisons
const TEST_BASE = (() => { const b = new URLSearchParams(location.search).get("spriteBase") || ""; return /^backup\/[\w.-]+\/$/.test(b) ? b : ""; })();
export const SPRITE_CHARACTERS = Object.freeze({
  alexander: Object.freeze({
    manifest: `/prototypes/Alexander_8Dir/${TEST_BASE}Animation_Manifest.json`,
    base: `/prototypes/Alexander_8Dir/${TEST_BASE}`,
    assetSet: TEST_BASE || "current",
    webp: "atlas_webp/",          // compressed copies (same names, .webp)
    height: 1.75,                 // world units, feet to hair top
  }),
});
export const SPRITE_DIRECTIONS = Object.freeze(["front", "front_right", "right", "back_right", "back", "back_left", "left", "front_left"]);
const SECTOR = Math.PI / 4;
const DEAD_BAND = (4 * Math.PI) / 180;
const HOLD_SECONDS = .12;
const MAX_ELEVATION_STRETCH = 1.8;

const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// ---------------------------------------------------------------- atlas cache (shared by every instance)
const manifests = new Map();
export function loadManifest(characterId) {
  const config = SPRITE_CHARACTERS[characterId];
  if (!config) return Promise.reject(new Error(`no sprite set for ${characterId}`));
  if (!manifests.has(characterId)) manifests.set(characterId, fetch(config.manifest).then((r) => r.json()));
  return manifests.get(characterId);
}

export class AtlasCache {
  constructor({ format = "webp", maxTextures = 6 } = {}) {
    this.format = format; this.max = maxTextures;
    this.entries = new Map();      // key -> { promise, texture, bytes, gpuBytes, used }
    // decode off the main thread where possible (ImageBitmap), so a 1768×2736 atlas does not freeze a frame
    this.decoder = new URLSearchParams(location.search).get("decoder") || (typeof createImageBitmap === "function" ? "bitmap" : "image");
    this.loader = new TextureLoader();
    this.bitmapLoader = this.decoder === "bitmap" ? new ImageBitmapLoader().setOptions({ imageOrientation: "flipY", premultiplyAlpha: "none" }) : null;
    this.stats = { requests: 0, downloadedBytes: 0, evicted: 0 };
  }
  url(characterId, clip) {
    const c = SPRITE_CHARACTERS[characterId];
    const file = clip.source_atlas.split("/").pop();
    return this.format === "webp" ? c.base + c.webp + file.replace(/\.png$/, ".webp") : c.base + clip.source_atlas;
  }
  peek(characterId, clip) { return this.entries.get(`${characterId}/${clip.animation_name}`) || null; }
  get(characterId, clip) {
    const key = `${characterId}/${clip.animation_name}`;
    let entry = this.entries.get(key);
    if (!entry) {
      const url = this.url(characterId, clip);
      entry = { used: performance.now(), texture: null, bytes: 0, gpuBytes: 0, url };
      this.stats.requests++;
      const load = this.bitmapLoader
        ? this.bitmapLoader.loadAsync(url).then((bmp) => { const t = new CanvasTexture(bmp); t.flipY = false; return t; })
        : this.loader.loadAsync(url);
      entry.promise = load.then((tex) => {
        tex.colorSpace = SRGBColorSpace;
        tex.minFilter = LinearMipmapLinearFilter; tex.magFilter = LinearFilter;
        tex.repeat.set(1 / clip.columns, 1 / clip.rows);
        const img = tex.image;
        entry.gpuBytes = img.width * img.height * 4 * 4 / 3;   // RGBA8 + mip chain once uploaded
        tex.needsUpdate = true;
        const timing = performance.getEntriesByName(new URL(url, location.href).href).pop();
        entry.bytes = timing?.transferSize || timing?.encodedBodySize || 0;
        this.stats.downloadedBytes += entry.bytes;
        entry.texture = tex;
        this.evict();
        return tex;
      });
      this.entries.set(key, entry);
    }
    entry.used = performance.now();
    return entry;
  }
  evict(keep) {
    const loaded = [...this.entries.entries()].filter(([, e]) => e.texture);
    while (loaded.length > this.max) {
      loaded.sort((a, b) => a[1].used - b[1].used);
      const [key, e] = loaded.shift();
      if (keep && keep.has(key)) continue;
      e.texture.dispose(); e.texture.image?.close?.(); this.entries.delete(key); this.stats.evicted++;
    }
  }
  summary() {
    const loaded = [...this.entries.values()].filter((e) => e.texture);
    return { loaded: loaded.length, gpuMB: loaded.reduce((s, e) => s + e.gpuBytes, 0) / 2 ** 20, decoder: this.decoder, ...this.stats };
  }
}
export const sharedAtlasCache = new AtlasCache({ format: new URLSearchParams(location.search).get("fmt") === "png" ? "png" : "webp", maxTextures: 8 });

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
export function SpriteCharacter({ characterId = "alexander", motion, animation = "Idle", heading = 0, reducedMotion = false,
  cache = sharedAtlasCache, castShadow = true, tint = "#ffffff", onInfo, ...transform }) {
  const config = SPRITE_CHARACTERS[characterId];
  const { camera } = useThree();
  const group = useRef(); const card = useRef();
  const state = useRef({ manifest: null, dir: null, holdT: 1, clip: null, frame: 0, acc: 0, want: null, cardH: 1, cardW: 1, info: {} });
  const material = useMemo(() => new MeshBasicMaterial({ transparent: true, alphaTest: .35, depthWrite: true, side: DoubleSide, color: new Color(tint), toneMapped: false }), [tint]);
  const depthMaterial = useMemo(() => new MeshDepthMaterial({ depthPacking: RGBADepthPacking, alphaTest: .5 }), []);
  const geometry = useMemo(() => new PlaneGeometry(1, 1), []);

  useEffect(() => {
    let live = true;
    loadManifest(characterId).then((m) => {
      if (!live) return;
      const s = state.current; s.manifest = m;
      const a = m.atlas; const figurePx = m.canvas.figure_height_px * a.scale_from_canvas;
      s.cardH = config.height * a.frame_height / figurePx; s.cardW = s.cardH * a.frame_width / a.frame_height;
      // feet anchor on the origin: shift the unit quad so the anchor texel sits at (0, 0)
      geometry.translate(-(a.feet_anchor[0] - .5), (a.feet_anchor[1] - .5), 0);
    });
    return () => { live = false; };
  }, [characterId, config, geometry]);
  useEffect(() => () => { material.dispose(); depthMaterial.dispose(); geometry.dispose(); }, [material, depthMaterial, geometry]);

  const tmp = useMemo(() => ({ v: new Vector3(), w: new Vector3() }), []);
  useFrame((_, delta) => {
    const s = state.current; const node = group.current; const mesh = card.current;
    if (!s.manifest || !node || !mesh) return;
    const dt = Math.min(delta, .1);
    const m = motion?.current || {};
    const anim = reducedMotion ? "Idle" : (m.animation || animation);
    const kind = anim === "Walk" ? "walk" : "idle";
    // camera yaw (direction from the character to the camera, on the floor)
    node.getWorldPosition(tmp.v);
    const camYaw = Math.atan2(camera.position.x - tmp.v.x, camera.position.z - tmp.v.z);
    const rel = (m.heading ?? heading) - camYaw;
    s.holdT += dt;
    const nd = directionFor(rel, s.dir);
    if (nd !== s.dir && (s.holdT > HOLD_SECONDS || !s.dir)) { s.dir = nd; s.holdT = 0; }
    const name = `${kind}_${s.dir}`;
    let clip = s.manifest.animations[name];
    let entry = cache.get(characterId, clip);
    // warm the twin state of this direction too (idle <-> walk switch is instant), and while walking the two
    // neighbouring walk directions (a turn usually goes to an adjacent sector)
    cache.get(characterId, s.manifest.animations[`${kind === "walk" ? "idle" : "walk"}_${s.dir}`]);
    const k = SPRITE_DIRECTIONS.indexOf(s.dir);
    if (kind === "walk") for (const n of [k + 1, k + 7]) cache.get(characterId, s.manifest.animations[`walk_${SPRITE_DIRECTIONS[n % 8]}`]);
    if (!entry.texture) {
      // not decoded yet: keep the right STATE using the nearest direction that is ready (never slide in idle)
      for (const n of [k + 1, k + 7, k + 2, k + 6]) {
        const alt = s.manifest.animations[`${kind}_${SPRITE_DIRECTIONS[n % 8]}`]; const e = cache.peek(characterId, alt);
        if (e?.texture) { clip = alt; entry = e; s.info.fallback = alt.animation_name; break; }
      }
    } else s.info.fallback = null;
    if (entry.texture && s.clip !== clip) {
      const phase = s.clip ? s.frame / s.clip.frame_count : 0;
      const sameKind = s.clip && s.clip.state === clip.state;
      s.clip = clip; s.frame = sameKind ? Math.floor(phase * clip.frame_count) % clip.frame_count : 0; if (!sameKind) s.acc = 0;
      material.map = entry.texture; depthMaterial.map = entry.texture;
      material.needsUpdate = true; depthMaterial.needsUpdate = true;
    }
    const c = s.clip; if (!c) return;
    // gait rate
    let fps = c.fps;
    if (c.state === "walk") {
      const a = s.manifest.atlas; const worldPerPx = config.height / (s.manifest.canvas.figure_height_px * a.scale_from_canvas);
      const stride = c.ground_stride_px_per_cycle * worldPerPx;                     // world units per cycle
      const across = Math.abs(Math.sin(wrap(rel))) * (m.speed || 0);               // speed across the screen
      const cycles = stride > 0 && across > .05 ? across / stride : (m.speed || 0) / (config.height * .55);
      s.info.footLockedCycles = cycles;
      fps = Math.min(2.2, Math.max(.6, cycles)) * c.frame_count;
      s.info.gaitClamped = cycles > 2.2;
    }
    if (!reducedMotion) { s.acc += dt * fps; while (s.acc >= 1) { s.acc -= 1; s.frame = (s.frame + 1) % c.frame_count; } }
    const tex = material.map; tex.offset.set((s.frame % c.columns) / c.columns, 1 - (Math.floor(s.frame / c.columns) + 1) / c.rows);
    // upright card facing the camera around Y, stretched for the camera's elevation
    const horiz = Math.hypot(camera.position.x - tmp.v.x, camera.position.z - tmp.v.z);
    const elev = Math.atan2(camera.position.y - tmp.v.y, horiz);
    const stretch = Math.min(MAX_ELEVATION_STRETCH, 1 / Math.max(.2, Math.cos(elev)));
    mesh.rotation.set(0, camYaw, 0);
    mesh.scale.set(s.cardW, s.cardH * stretch, 1);
    Object.assign(s.info, { dir: s.dir, clip: c.animation_name, frame: s.frame, stretch, camYawDeg: camYaw * 180 / Math.PI });
    onInfo?.(s.info);
  });

  return html`<group ref=${group} ...${transform}>
    <mesh position=${[0, .02, 0]} rotation-x=${-Math.PI / 2} raycast=${() => null} renderOrder=${-1}>
      <circleGeometry args=${[.42, 24]} />
      <meshBasicMaterial color="#24412c" transparent opacity=${.24} depthWrite=${false} />
    </mesh>
    <mesh ref=${card} geometry=${geometry} material=${material} customDepthMaterial=${depthMaterial} castShadow=${castShadow} raycast=${() => null} />
  </group>`;
}
