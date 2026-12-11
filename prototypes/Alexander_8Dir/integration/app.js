// Crystal Palace × Alexander — integration test (separate page; the game itself is untouched).
// Reuses the real Crystal Palace scene pieces, collision, movement and camera rig. Differences from
// crystal-palace/app.js: no login/data, Alexander SpriteCharacter instead of the token avatar, a limited
// camera yaw (Q/E, ±40°), camera-relative keys, toggles for the cutaway / shadow / walk speed, an on-screen
// performance panel and an automatic test route (?autotest=1) whose results land in window.__itest.
import { createRoot } from "react-dom/client";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { html, React } from "../../../map-3d/runtime.js";
import { SPAWN, ZONES } from "../../../crystal-palace/config/palace-layout.js";
import { EXHIBITS } from "../../../crystal-palace/config/exhibits.js";
import { buildCollisionWorld } from "../../../crystal-palace/systems/collision.js";
import { directionFromKeys, isMovementKey, smoothDirection, stepPlayer, WALK_SPEED } from "../../../crystal-palace/systems/movement.js";
import { createCameraRig, stepCameraRig } from "../../../crystal-palace/systems/camera-rig.js";
import { CUTAWAY, PalaceGround, PalaceStructure } from "../../../crystal-palace/scene/PalaceStructure.js";
import { TranseptVault } from "../../../crystal-palace/scene/TranseptVault.js";
import { AtriumLandmarks, ParkTrees } from "../../../crystal-palace/scene/AtriumLandmarks.js";
import { ExhibitStands } from "../../../crystal-palace/scene/ExhibitStand.js";
import { ZoneSign } from "../../../crystal-palace/scene/ZoneSign.js";
import { CardGallery } from "../../../crystal-palace/scene/CardGallery.js";
import { LightShafts, SoftEnvironment } from "../../../crystal-palace/scene/Atmosphere.js";
import { Signposts } from "../../../crystal-palace/scene/Signpost.js";
// ?ctl=v1 runs the pre-optimisation controller (kept for A/B); default is v2
const CTL_NAME = new URLSearchParams(location.search).get("ctl") === "v1" ? "v1" : "v2";
const { SpriteCharacter, sharedAtlasCache, SPRITE_DIRECTIONS, SPRITE_CHARACTERS } = await import(CTL_NAME === "v1" ? "./sprite-character-v1.js" : "./sprite-character.js");

const { useEffect, useRef, useState, useCallback } = React;
const SKY = "#bfe9f7";
const CUT_MARGIN = 1.8;
const YAW_LIMIT = 40 * Math.PI / 180;
const WORLD = buildCollisionWorld();
const params = new URLSearchParams(location.search);
// ?crowd=N: N Alexanders in all (the player + N-1 walkers), test only; crowd=0 hides the player too (scene baseline)
const CROWD = params.has("crowd") ? Math.max(0, Math.min(25, +params.get("crowd") || 0)) : 1;
// Speed that keeps the planted foot locked at ~1.7 gait cycles/s for a 1.75 u tall Alexander (side stride ≈ .78 u).
export const MATCHED_SPEED = 1.35;

const ctrl = {
  player: { x: SPAWN.x, z: SPAWN.z, heading: SPAWN.facing, moving: false, speed: 0 },
  keys: new Set(), target: null, velocity: { x: 0, z: 0 }, nearestId: null,
  yaw: 0, cutaway: true, shadow: true, speedMode: params.get("speed") === "game" ? "game" : "matched",
  rig: null, motion: { current: { animation: "Idle", heading: SPAWN.facing, speed: 0 } },
  info: {}, stats: { frames: 0, t: 0, fps: 0, worstMs: 0, samples: [] },
};
ctrl.rig = createCameraRig(ctrl.player);
const rotate = (x, z, a) => ({ x: x * Math.cos(a) + z * Math.sin(a), z: -x * Math.sin(a) + z * Math.cos(a) });

function tick(dt) {
  const keyDir = directionFromKeys(ctrl.keys);
  // keys walk relative to the (rotated) camera: "up" goes away from the camera
  const desired = keyDir.x || keyDir.z ? rotate(keyDir.x, keyDir.z, -ctrl.yaw) : { x: 0, z: 0 };
  if (desired.x || desired.z) ctrl.target = null;
  ctrl.velocity = ctrl.target ? desired : smoothDirection(ctrl.velocity, desired, dt);
  const scale = ctrl.speedOverride ? ctrl.speedOverride / WALK_SPEED : ctrl.speedMode === "game" ? 1 : MATCHED_SPEED / WALK_SPEED;     // stepPlayer walks at WALK_SPEED
  const before = { x: ctrl.player.x, z: ctrl.player.z };
  const next = stepPlayer(WORLD, ctrl.player, { direction: ctrl.velocity, target: ctrl.target, dt: dt * scale });
  Object.assign(ctrl.player, { x: next.x, z: next.z, heading: next.heading, moving: next.moving });
  ctrl.player.speed = Math.hypot(next.x - before.x, next.z - before.z) / Math.max(dt, 1e-4);
  ctrl.target = next.target;
  ctrl.motion.current.animation = next.moving ? "Walk" : "Idle";
  ctrl.motion.current.heading = next.heading;
  ctrl.motion.current.speed = ctrl.player.speed;
  ctrl.rig = stepCameraRig(ctrl.rig, { player: ctrl.player, dt });
}

function FrameLoop() {
  const { camera, gl, scene } = useThree();
  const light = useRef();
  useFrame((_, delta) => {
    const dt = Math.min(delta, .1);
    tick(dt);
    const { position, target } = ctrl.rig.pose;
    // limited yaw: swing the follow camera around the look-at point
    const off = rotate(position.x - target.x, position.z - target.z, -ctrl.yaw);
    const px = target.x + off.x, pz = target.z + off.z;
    const fov = camera.aspect < .75 ? 64 : camera.aspect < 1 ? 56 : 46;
    if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); }
    camera.position.set(px, position.y, pz);
    camera.lookAt(target.x, target.y, target.z);
    let nx = target.x - px, ny = target.y - position.y, nz = target.z - pz;
    const len = Math.hypot(nx, ny, nz) || 1; nx /= len; ny /= len; nz /= len;
    const plane = CUTAWAY[0];
    plane.normal.set(nx, ny, nz);
    plane.constant = ctrl.cutaway ? -(nx * target.x + ny * target.y + nz * target.z) + CUT_MARGIN : 1e6;
    const sun = light.current;
    if (sun) {
      sun.position.set(ctrl.player.x + 14, 26, ctrl.player.z + 10);
      sun.target.position.set(ctrl.player.x, 0, ctrl.player.z); sun.target.updateMatrixWorld();
    }
    // stats
    const s = ctrl.stats; s.frames++; s.total = (s.total || 0) + 1; s.t += delta; s.samples.push(delta * 1000); if (s.samples.length > 240) s.samples.shift();
    if (ctrl.frameLog) ctrl.frameLog.push({ ms: delta * 1000, calls: gl.info.render.calls, tris: gl.info.render.triangles });
    if (s.t >= .5) { s.fps = s.frames / s.t; s.frames = 0; s.t = 0; s.worstMs = Math.max(...s.samples); }
    ctrl.gl = gl; ctrl.scene = scene;
    if (ctrl.trace) traceSample();
    if (ctrl.capture) {                      // render now and read the canvas while its buffer is still valid
      const { name, resolve } = ctrl.capture; ctrl.capture = null;
      gl.render(scene, camera); resolve({ name, data: gl.domElement.toDataURL("image/png") });
    }
  });
  return html`<directionalLight ref=${light} intensity=${2.15} color="#ffe2b5" castShadow
    shadow-mapSize-width=${1024} shadow-mapSize-height=${1024} shadow-bias=${-.0006} shadow-radius=${3}
    shadow-camera-near=${1} shadow-camera-far=${70} shadow-camera-left=${-20} shadow-camera-right=${20} shadow-camera-top=${20} shadow-camera-bottom=${-20} />`;
}

// test walkers: random waypoints around the player, same movement + collision as the player
function rng(seed) { let x = seed * 2654435761 % 4294967296; return () => ((x = (x * 1664525 + 1013904223) % 4294967296) / 4294967296); }
function Walker({ index }) {
  const group = useRef();
  const me = useRef(null);
  if (!me.current) {
    const r = rng(index + 7); const a = index * 2.4, rad = 1.6 + (index % 3) * .9;
    me.current = { r, p: { x: ctrl.player.x + Math.sin(a) * rad, z: ctrl.player.z + Math.cos(a) * rad, heading: r() * 6.28, moving: false, speed: 0 },
      target: null, next: 0, motion: { current: { animation: "Idle", heading: 0, speed: 0 } } };
  }
  useFrame((_, delta) => {
    const w = me.current; const dt = Math.min(delta, .1); const t = performance.now();
    if (!w.target && t > w.next) {
      // a waypoint 2-5 u from the player so the walker stays in view; pause 0.3-1.2 s between legs
      const a = w.r() * 6.28, d = 2 + w.r() * 3;
      w.target = { x: ctrl.player.x + Math.sin(a) * d, z: ctrl.player.z + Math.cos(a) * d };
    }
    const scale = ctrl.speedMode === "game" ? 1 : MATCHED_SPEED / WALK_SPEED;
    const before = { x: w.p.x, z: w.p.z };
    const next = stepPlayer(WORLD, w.p, { direction: { x: 0, z: 0 }, target: w.target, dt: dt * scale });
    Object.assign(w.p, { x: next.x, z: next.z, heading: next.heading, moving: next.moving });
    w.p.speed = Math.hypot(next.x - before.x, next.z - before.z) / Math.max(dt, 1e-4);
    if (w.target && !next.target) w.next = t + 300 + w.r() * 900;
    w.target = next.target;
    Object.assign(w.motion.current, { animation: next.moving ? "Walk" : "Idle", heading: next.heading, speed: w.p.speed });
    if (group.current) group.current.position.set(w.p.x, 0, w.p.z);
  });
  return html`<group ref=${group}><${SpriteCharacter} characterId="alexander" motion=${me.current.motion} castShadow=${ctrl.shadow} /></group>`;
}
function Crowd() {
  return html`<group>${Array.from({ length: Math.max(0, CROWD - 1) }, (_, i) => html`<${Walker} key=${i} index=${i} />`)}</group>`;
}

function Alexander() {
  if (CROWD === 0) return null;
  const group = useRef();
  useFrame(() => { if (group.current) group.current.position.set(ctrl.player.x, 0, ctrl.player.z); });
  return html`<group ref=${group}><${SpriteCharacter} characterId="alexander" motion=${ctrl.motion} castShadow=${ctrl.shadow}
    onInfo=${(i) => { ctrl.info = i; }} onReady=${(r) => { ctrl.readyInfo = { ...r, atMs: Math.round(performance.now()) }; }} /></group>`;
}

function Scene() {
  const onFloorClick = useCallback((e) => { if (e.delta > 8) return; ctrl.target = { x: e.point.x, z: e.point.z }; }, []);
  const controller = useRef(ctrl);
  return html`<${Canvas} shadows dpr=${[1, 1.5]} gl=${{ antialias: true, powerPreference: "high-performance" }}
    camera=${{ position: [ctrl.rig.pose.position.x, ctrl.rig.pose.position.y, ctrl.rig.pose.position.z], fov: 46, near: .1, far: 260 }}
    onCreated=${(s) => { s.gl.localClippingEnabled = true; }}>
    <color attach="background" args=${[SKY]} />
    <fog attach="fog" args=${[SKY, 70, 170]} />
    <${SoftEnvironment} intensity=${.32} />
    <hemisphereLight args=${["#fff3dd", "#a9d88a", .55]} />
    <ambientLight intensity=${.12} color="#ffe9c7" />
    <${FrameLoop} />
    <${PalaceGround} onFloorClick=${onFloorClick} />
    <${PalaceStructure} />
    <${TranseptVault} />
    <${LightShafts} />
    <${AtriumLandmarks} />
    <${ParkTrees} />
    <${ExhibitStands} exhibits=${EXHIBITS} controller=${controller} onStandClick=${() => {}} />
    <${CardGallery} />
    <${Signposts} fontsReady=${true} />
    ${ZONES.map((zone) => html`<${ZoneSign} key=${zone.id} zone=${zone} fontsReady=${true} controller=${controller} />`)}
    <${Alexander} />
    <${Crowd} />
  </${Canvas}>`;
}

// ---------------------------------------------------------------- panel
function Panel() {
  const [, force] = useState(0);
  const [shadow, setShadow] = useState(ctrl.shadow);
  useEffect(() => { const id = setInterval(() => force((n) => n + 1), 300); return () => clearInterval(id); }, []);
  const s = ctrl.stats; const c = sharedAtlasCache.summary(); const i = ctrl.info;
  const heap = performance.memory ? (performance.memory.usedJSHeapSize / 2 ** 20).toFixed(0) + " MB" : "n/a (Safari)";
  const tex = ctrl.gl?.info?.memory?.textures ?? "-";
  const yawDeg = Math.round(ctrl.yaw * 180 / Math.PI);
  const setYaw = (d) => { ctrl.yaw = Math.max(-YAW_LIMIT, Math.min(YAW_LIMIT, ctrl.yaw + d * Math.PI / 180)); };
  return html`<aside class="it-panel">
    <h1>Crystal Palace × Alexander</h1>
    <div class="row"><button onClick=${() => setYaw(-10)}>⟲ Q</button><span>กล้อง ${yawDeg}°</span><button onClick=${() => setYaw(10)}>E ⟳</button><button onClick=${() => { ctrl.yaw = 0; }}>0°</button></div>
    <div class="row">
      <button class=${ctrl.cutaway ? "on" : ""} onClick=${() => { ctrl.cutaway = !ctrl.cutaway; }}>Cutaway</button>
      <button class=${ctrl.speedMode === "matched" ? "on" : ""} onClick=${() => { ctrl.speedMode = ctrl.speedMode === "game" ? "matched" : "game"; }}>${ctrl.speedMode === "game" ? `ความเร็วเกม ${WALK_SPEED}` : `ความเร็วเท้าล็อก ${MATCHED_SPEED}`}</button>
      <button class=${shadow ? "on" : ""} onClick=${() => { ctrl.shadow = !shadow; setShadow(!shadow); }}>เงา</button>
    </div>
    <div class="row spots">${SPOTS.map((p) => html`<button key=${p.id} onClick=${() => teleport(p)}>${p.label}</button>`)}</div>
    <pre>${`ท่า   ${i.clip || "-"}  เฟรม ${i.frame ?? "-"}
ทิศ   ${i.dir || "-"}   กล้อง yaw ${yawDeg}°
gait  ${i.footLockedCycles ? i.footLockedCycles.toFixed(2) + " รอบ/วิ" + (i.gaitClamped ? " (เกิน 2.2 → เท้าไถล)" : "") : "-"}
fps   ${s.fps.toFixed(0)}   เฟรมช้าสุด ${s.worstMs.toFixed(1)} ms
atlas ${c.loaded} ไฟล์ · GPU ≈${(+c.gpuMB).toFixed(0)} MB · โหลด ${(c.downloadedBytes / 2 ** 20).toFixed(1)} MB
format ${c.formatStatus ? `${c.formatStatus.active} (ขอ ${c.formatStatus.requested}) · ${c.formatStatus.gpuFormat || "-"}${c.formatStatus.fallbackReason ? " · fallback: " + c.formatStatus.fallbackReason : ""}${c.formatStatus.clipFallbacks.length ? ` · WebP สำรอง ${c.formatStatus.clipFallbacks.length} ไฟล์` : ""}` : sharedAtlasCache.format}
three textures ${tex} · JS heap ${heap}`}</pre>
    <p class="hint">WASD/ลูกศร เดินตามจอ · คลิกพื้นเพื่อเดิน · Q/E หมุนกล้อง ±40°</p>
  </aside>`;
}

// test spots: in front of / behind objects (camera looks north from the south, +z)
const SPOTS = [
  { id: "spawn", label: "ประตู", x: SPAWN.x, z: SPAWN.z, heading: Math.PI },
  { id: "stand-front", label: "หน้าแท่น", x: 12, z: -6.3, heading: 0 },
  { id: "stand-behind", label: "หลังแท่น", x: 12, z: -9.9, heading: Math.PI },
  { id: "fountain-behind", label: "หลังน้ำพุ", x: 0, z: -3.4, heading: Math.PI },
  { id: "fountain-close", label: "ชิดหลังน้ำพุ", x: 0.8, z: -2.55, heading: Math.PI },
  { id: "archive-wall", label: "ชิดผนัง", x: 0, z: -23.2, heading: Math.PI },
  { id: "elm-behind", label: "หลังต้นเอล์ม", x: 3.4, z: -10.9, heading: Math.PI },
  { id: "column-behind", label: "หลังเสา", x: 14, z: 8.9, heading: Math.PI },
];
function teleport(p) {
  Object.assign(ctrl.player, { x: p.x, z: p.z, heading: p.heading, moving: false });
  ctrl.target = null; ctrl.motion.current.heading = p.heading; ctrl.rig = createCameraRig(ctrl.player);
}

// ---------------------------------------------------------------- automatic test route
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
// measure only once the shown clip has stayed the same for 10 rendered frames (frame-based, so a slow frame or a
// texture upload stall cannot make the test read a stale state); gives up after 4 s
async function settle() {
  const t0 = performance.now(); let last = ctrl.info.clip, frames = ctrl.stats.total || 0, stable = 0;
  while (performance.now() - t0 < 4000) {
    await wait(16);
    const f = ctrl.stats.total || 0; if (f === frames) continue; frames = f;
    if (ctrl.info.clip === last) { if (++stable >= 10) return; } else { last = ctrl.info.clip; stable = 0; }
  }
}
async function walkScreen(angleDeg, ms) {
  // screen direction: 0 = toward the camera (down the screen), 90 = screen right
  const a = angleDeg * Math.PI / 180;
  const sx = Math.sin(a), sz = Math.cos(a);           // camera-space floor vector (z toward camera)
  const w = rotate(sx, sz, -ctrl.yaw);
  ctrl.target = { x: ctrl.player.x + w.x * 40, z: ctrl.player.z + w.z * 40 };
  await wait(ms); await settle();
  const got = { dir: ctrl.info.dir, clip: ctrl.info.clip, cycles: ctrl.info.footLockedCycles };
  ctrl.target = null; await wait(400); await settle();
  return { ...got, idle: ctrl.info.clip };
}
async function autotest() {
  const out = { directions: [], rotated: [], perf: [], spots: [] };
  await wait(2500);
  for (const yaw of [0, 30]) {
    ctrl.yaw = yaw * Math.PI / 180;
    for (const [k, ang] of SPRITE_DIRECTIONS.map((d, k) => [k, k * 45])) {
      teleport({ x: -18, z: 0, heading: 0 }); await wait(400);
      const t0 = performance.now(); let firstWalk = null;
      const probe = setInterval(() => { if (firstWalk === null && ctrl.info.clip?.startsWith("walk")) firstWalk = Math.round(performance.now() - t0); }, 16);
      const r = await walkScreen(ang, 900); clearInterval(probe); r.msToWalkClip = firstWalk;
      const exp = SPRITE_DIRECTIONS[k];
      (yaw ? out.rotated : out.directions).push({ expected: exp, walk: r.clip, idle: r.idle, msToWalkClip: r.msToWalkClip, ok: r.clip === `walk_${exp}` && r.idle === `idle_${exp}` });
    }
  }
  ctrl.yaw = 0;
  // the character keeps walking north while the camera swings: the sprite view must follow the camera
  teleport({ x: 0, z: 12, heading: Math.PI });
  ctrl.target = { x: 0, z: -40 };
  const swing = [];
  for (const yaw of [-40, -20, 0, 20, 40]) { ctrl.yaw = yaw * Math.PI / 180; await wait(300); await settle(); swing.push({ yaw, dir: ctrl.info.dir }); }
  out.cameraSwing = swing; ctrl.target = null; ctrl.yaw = 0;
  // fps while walking a loop, game speed and matched speed
  for (const mode of ["matched", "game"]) {
    ctrl.speedMode = mode; teleport({ x: -20, z: 0, heading: Math.PI / 2 });
    ctrl.target = { x: 25, z: 0 };
    const samples = [];
    for (let k = 0; k < 8; k++) { await wait(500); samples.push(Math.round(ctrl.stats.fps)); }
    out.perf.push({ mode, fps: samples, worstMs: +ctrl.stats.worstMs.toFixed(1), gaitCycles: +(ctrl.info.footLockedCycles || 0).toFixed(2), clamped: !!ctrl.info.gaitClamped });
    ctrl.target = null; await wait(300);
  }
  ctrl.speedMode = "matched";
  out.cache = sharedAtlasCache.summary();
  out.textures = ctrl.gl?.info?.memory?.textures;
  out.heapMB = performance.memory ? Math.round(performance.memory.usedJSHeapSize / 2 ** 20) : null;
  out.done = true; window.__itest = out;
  out.userAgent = navigator.userAgent;
  out.renderer = (() => { const g = ctrl.gl?.getContext(); const ext = g?.getExtension("WEBGL_debug_renderer_info"); return ext ? g.getParameter(ext.UNMASKED_RENDERER_WEBGL) : "unknown"; })();
  out.viewport = [innerWidth, innerHeight, devicePixelRatio];
  out.format = sharedAtlasCache.format;
  const browser = /Edg\//.test(navigator.userAgent) ? "edge" : /Chrome\//.test(navigator.userAgent) ? (/Electron/.test(navigator.userAgent) ? "electron" : "chrome") : /Safari\//.test(navigator.userAgent) ? "safari" : "other";
  try { await fetch(`/__itest-result?browser=${browser}-${sharedAtlasCache.format}`, { method: "POST", body: JSON.stringify(out) }); } catch {}
  document.body.dataset.autotest = "done";
  return out;
}

async function shot(name) {
  const img = await new Promise((resolve) => { ctrl.capture = { name, resolve }; });
  const label = `${name} · ${ctrl.info.clip} · ${ctrl.info.dir} · yaw ${Math.round(ctrl.yaw * 180 / Math.PI)}° · cutaway ${ctrl.cutaway ? "on" : "off"}`;
  await fetch(`/__itest-shot?name=${encodeURIComponent(browserTag() + "_" + name)}&label=${encodeURIComponent(label)}`, { method: "POST", body: img.data });
}
function browserTag() { if ((navigator.maxTouchPoints || 0) > 1 && /Safari\//.test(navigator.userAgent) && !/Chrome\//.test(navigator.userAgent)) return (/iPhone/.test(navigator.userAgent) || Math.min(screen.width, screen.height) < 600) ? "iphone" : "ipad";
  return /HeadlessChrome\//.test(navigator.userAgent) ? "chromeheadless" : /Chrome\//.test(navigator.userAgent) ? "chrome" : /Safari\//.test(navigator.userAgent) ? "safari" : "other"; }
// screenshots for the report: spots in front of / behind objects, the cutaway on/off, camera yaw extremes
async function shots() {
  await wait(2500);
  const plan = [
    ["01_spawn_back", "spawn", 0, true, null], ["02_stand_front", "stand-front", 0, true, null], ["03_stand_behind", "stand-behind", 0, true, null],
    ["04_fountain_behind", "fountain-behind", 0, true, null], ["04b_fountain_close", "fountain-close", 0, true, null], ["04c_archive_wall", "archive-wall", 0, true, null], ["05_elm_behind", "elm-behind", 0, true, null],
    ["06_column_behind_cutaway_on", "column-behind", 0, true, null], ["07_column_behind_cutaway_off", "column-behind", 0, false, null],
    ["08_yaw_minus40", "stand-front", -40, true, null], ["09_yaw_plus40", "stand-front", 40, true, null],
    ["10_walk_right", "stand-front", 0, true, 90], ["11_walk_front_left", "stand-front", 0, true, 315],
  ];
  for (const [name, spot, yaw, cut, walk] of plan) {
    ctrl.yaw = yaw * Math.PI / 180; ctrl.cutaway = cut; teleport(SPOTS.find((p) => p.id === spot));
    if (walk !== null) { const a = walk * Math.PI / 180; const w = rotate(Math.sin(a), Math.cos(a), -ctrl.yaw); ctrl.target = { x: ctrl.player.x + w.x * 3, z: ctrl.player.z + w.z * 3 }; await wait(450); }
    else { await wait(600); }
    await settle(); await shot(name); ctrl.target = null;
  }
  ctrl.yaw = 0; ctrl.cutaway = true; document.body.dataset.shots = "done";
}
// ---------------------------------------------------------------- side-leg verification route (?legtest=1)
// After the reversed-shoe fix (QA_Report_v4 §11): checks the new atlases as the browser decodes them, and the controller
// while it turns, walks and the camera swings. Results -> results/legtest-<browser>-<fmt>.json
function spriteCard() {
  let found = null;
  ctrl.scene?.traverse((o) => { if (!found && o.isMesh && o.material?.alphaTest === .35 && o.customDepthMaterial) found = o; });
  return found;
}
function traceSample() {
  const card = spriteCard(); const i = ctrl.info;
  ctrl.trace.push({ t: performance.now(), moving: ctrl.motion.current.animation === "Walk", dir: i.dir, clip: i.clip, frame: i.frame,
    fallback: i.fallback || null, sx: card ? +card.scale.x.toFixed(5) : null, sy: card ? +card.scale.y.toFixed(5) : null, stretch: i.stretch,
    yaw: Math.round(ctrl.yaw * 180 / Math.PI), px: ctrl.player.x, pz: ctrl.player.z });
}
function analyseTrace(trace, manifest) {
  const walkSamples = trace.filter((s) => s.moving && s.clip);
  let jumps = 0, jumpsAfterLongFrame = 0, maxGapMs = 0, longFrames = 0, idleWhileWalking = 0, maxFallbackMs = 0, runStart = null, flicker = 0, lastDirT = null, lastDir = null, phaseBreaks = 0;
  const dirs = [];
  for (let k = 1; k < trace.length; k++) {
    const a = trace[k - 1], b = trace[k];
    if (!a.clip || !b.clip) continue;
    const gap = b.t - a.t; maxGapMs = Math.max(maxGapMs, gap); if (gap > 50) longFrames++;
    const ca = manifest.animations[a.clip], cb = manifest.animations[b.clip];
    if (a.clip === b.clip) { const d = (b.frame - a.frame + ca.frame_count) % ca.frame_count; if (d > 3) { jumps++; if (gap > 50) jumpsAfterLongFrame++; } }
    else if (ca.state === cb.state) {           // direction change inside the same state: the gait phase must carry over
      const pa = a.frame / ca.frame_count, pb = b.frame / cb.frame_count; const d = Math.abs(((pb - pa + 1.5) % 1) - .5);
      if (d > .16) phaseBreaks++;
    }
    if (b.moving && b.clip.startsWith("idle") && a.moving) idleWhileWalking++;
    if (b.fallback) { runStart ??= b.t; maxFallbackMs = Math.max(maxFallbackMs, b.t - runStart); } else runStart = null;
    if (b.dir !== lastDir) { if (lastDirT !== null && b.t - lastDirT < 110) flicker++; dirs.push(b.dir); lastDir = b.dir; lastDirT = b.t; }
  }
  const sx = [...new Set(trace.map((s) => s.sx).filter((v) => v !== null))];
  const ratio = trace.filter((s) => s.sx).map((s) => s.sy / s.sx / s.stretch);
  return { samples: trace.length, walkSamples: walkSamples.length, dirSequence: dirs.filter((d, k) => d !== dirs[k - 1]),
    frameJumps: jumps, jumpsAfterLongFrame, longFrames, maxGapMs: Math.round(maxGapMs), phaseBreaks, idleWhileWalking, maxFallbackMs: Math.round(maxFallbackMs), dirFlicker: flicker,
    cardWidths: sx, cardAspectMinMax: ratio.length ? [Math.min(...ratio), Math.max(...ratio)].map((v) => +v.toFixed(5)) : null };
}
async function atlasPixels(manifest, fmt) {
  // decode every atlas the way the controller does (fetch -> ImageBitmap) and measure each cell
  const a = manifest.atlas; const out = {};
  for (const [name, c] of Object.entries(manifest.animations)) {
    const file = c.source_atlas.split("/").pop();
    const url = SPRITE_CHARACTERS.alexander.base + (fmt === "webp" ? "atlas_webp/" + file.replace(/\.png$/, ".webp") : c.source_atlas);
    const bmp = await createImageBitmap(await (await fetch(url, { cache: "no-store" })).blob(), { premultiplyAlpha: "none" });
    const cv = document.createElement("canvas"); cv.width = bmp.width; cv.height = bmp.height;
    const g = cv.getContext("2d", { willReadFrequently: true }); g.drawImage(bmp, 0, 0);
    const data = g.getImageData(0, 0, bmp.width, bmp.height).data;
    const cells = [];
    for (let f = 0; f < c.frame_count; f++) {
      const x0 = (f % c.columns) * a.frame_width, y0 = Math.floor(f / c.columns) * a.frame_height;
      let top = 1e9, bottom = -1, count = 0;
      for (let y = 0; y < a.frame_height; y++) for (let x = 0; x < a.frame_width; x++) {
        if (data[((y0 + y) * bmp.width + x0 + x) * 4 + 3] > 128) { count++; if (y < top) top = y; if (y > bottom) bottom = y; }
      }
      let sx = 0, n = 0;
      for (let y = bottom - 11; y <= bottom; y++) for (let x = 0; x < a.frame_width; x++) if (data[((y0 + y) * bmp.width + x0 + x) * 4 + 3] > 128) { sx += x; n++; }
      cells.push({ top, bottom, count, footCx: +(sx / n).toFixed(1) });
    }
    out[name] = { size: [bmp.width, bmp.height], sizeOk: bmp.width === c.columns * a.frame_width && bmp.height === c.rows * a.frame_height, cells };
    bmp.close?.();
  }
  return out;
}
// a hidden page stops rendering, so anything measured while hidden is void: wait for visibility, and redo a step
// that was hidden at any moment
let hiddenEvents = 0;
document.addEventListener("visibilitychange", () => { if (document.hidden) hiddenEvents++; });
async function whenVisible() { while (document.hidden) await wait(200); }
async function guarded(fn, tries = 4) {
  for (let k = 0; k < tries; k++) { await whenVisible(); const h = hiddenEvents; const r = await fn(); if (hiddenEvents === h && !document.hidden) return { ...r, retries: k }; }
  return { ...(await fn()), retries: tries, hiddenDuringStep: true };
}
async function legtest() {
  ctrl.automated = true; ctrl.keys.clear();
  const out = { started: new Date().toISOString() };
  await wait(2500);
  const manifest = await (await fetch(SPRITE_CHARACTERS.alexander.manifest, { cache: "no-store" })).json();
  const setTag = SPRITE_CHARACTERS.alexander.assetSet === "current" ? "" : "-before"; out.assetSet = SPRITE_CHARACTERS.alexander.assetSet;
  out.manifest = { frame: [manifest.atlas.frame_width, manifest.atlas.frame_height], feetAnchor: manifest.atlas.feet_anchor,
    scale: manifest.atlas.scale_from_canvas, figurePx: manifest.canvas.figure_height_px,
    walkSide: ["walk_left", "walk_right"].map((n) => ({ n, frames: manifest.animations[n].frame_count, stride: manifest.animations[n].ground_stride_px_per_cycle, cell: [manifest.animations[n].frame_width, manifest.animations[n].frame_height] })) };
  out.atlas = { [sharedAtlasCache.format]: await atlasPixels(manifest, sharedAtlasCache.format) };
  // the card geometry: feet anchor must sit on the group origin (translated once, not per remount)
  const card = spriteCard(); card.geometry.computeBoundingBox();
  const bb = card.geometry.boundingBox; out.cardGeometry = { minY: +bb.min.y.toFixed(4), maxY: +bb.max.y.toFixed(4), minX: +bb.min.x.toFixed(4), maxX: +bb.max.x.toFixed(4),
    expectedMinY: +(-(1 - manifest.atlas.feet_anchor[1])).toFixed(4) };
  const figureWorld = (cell, sy) => (cell.bottom - cell.top) / manifest.atlas.frame_height * sy;
  // 1) every state, 8 directions × idle/walk, the card size and figure height on screen
  out.states = [];
  for (const yaw of [0, 30]) {
    ctrl.yaw = yaw * Math.PI / 180;
    for (const [k, dir] of SPRITE_DIRECTIONS.entries()) out.states.push(await guarded(async () => {
      teleport({ x: -18, z: 0, heading: 0 }); await wait(300);
      const a = k * 45 * Math.PI / 180; const w = rotate(Math.sin(a), Math.cos(a), -ctrl.yaw);
      ctrl.target = { x: ctrl.player.x + w.x * 40, z: ctrl.player.z + w.z * 40 }; await wait(700); await settle();
      const c1 = spriteCard(); const walk = { clip: ctrl.info.clip, sx: c1.scale.x, sy: c1.scale.y / ctrl.info.stretch };
      ctrl.target = null; await wait(400); await settle();
      const c2 = spriteCard(); const idle = { clip: ctrl.info.clip, sx: c2.scale.x, sy: c2.scale.y / ctrl.info.stretch };
      const cellW = out.atlas[sharedAtlasCache.format][`walk_${dir}`]?.cells[0]; const cellI = out.atlas[sharedAtlasCache.format][`idle_${dir}`]?.cells[0];
      return ({ yaw, expected: dir, walk: walk.clip, idle: idle.clip, ok: walk.clip === `walk_${dir}` && idle.clip === `idle_${dir}`,
        cardW: +walk.sx.toFixed(4), cardH: +walk.sy.toFixed(4), cardSame: Math.abs(walk.sx - idle.sx) < 1e-6 && Math.abs(walk.sy - idle.sy) < 1e-6,
        idleFigureWorld: cellI ? +figureWorld(cellI, idle.sy).toFixed(3) : null, walkFigureWorld: cellW ? +figureWorld(cellW, walk.sy).toFixed(3) : null });
    }));
  }
  ctrl.yaw = 0;
  // 2) turning while walking, traced every rendered frame
  const runs = {};
  const trace = (name, setup, fn) => guarded(async () => { await setup(); await wait(400); await settle(); ctrl.trace = []; await fn(); ctrl.target = null; await wait(500); const r = analyseTrace(ctrl.trace, manifest); ctrl.trace = null; return r; }).then((r) => { runs[name] = r; });
  const goScreen = (deg, dist = 40) => { const a = deg * Math.PI / 180; const w = rotate(Math.sin(a), Math.cos(a), -ctrl.yaw); ctrl.target = { x: ctrl.player.x + w.x * dist, z: ctrl.player.z + w.z * dist }; };
  await trace("right_then_left_180", () => teleport({ x: -6, z: 0, heading: Math.PI / 2 }), async () => { goScreen(90); await wait(1500); goScreen(270); await wait(1500); });
  await trace("left_then_right_180", () => teleport({ x: 6, z: 0, heading: -Math.PI / 2 }), async () => { goScreen(270); await wait(1500); goScreen(90); await wait(1500); });
  await trace("circle_8_dirs", () => teleport({ x: -18, z: 0, heading: 0 }), async () => { for (let k = 0; k < 16; k++) { goScreen((k % 8) * 45); await wait(450); } });
  await trace("keys_right_up_left", () => teleport({ x: -6, z: 2, heading: Math.PI / 2 }), async () => {
    for (const keys of [["KeyD"], ["KeyD", "KeyW"], ["KeyW"], ["KeyW", "KeyA"], ["KeyA"], ["KeyA", "KeyS"], ["KeyS"], ["KeyD"]]) { ctrl.keys.clear(); keys.forEach((k) => ctrl.keys.add(k)); await wait(500); }
    ctrl.keys.clear();
  });
  await trace("walk_right_camera_sweep", () => teleport({ x: -20, z: 0, heading: Math.PI / 2 }), async () => {
    ctrl.target = { x: 25, z: 0 };
    for (let y = -40; y <= 40; y += 5) { ctrl.yaw = y * Math.PI / 180; await wait(140); }
    for (let y = 40; y >= -40; y -= 10) { ctrl.yaw = y * Math.PI / 180; await wait(140); }
  });
  await trace("walk_left_camera_sweep", () => { ctrl.yaw = 40 * Math.PI / 180; teleport({ x: 20, z: 0, heading: -Math.PI / 2 }); }, async () => {
    ctrl.target = { x: -25, z: 0 };
    for (let y = 40; y >= -40; y -= 5) { ctrl.yaw = y * Math.PI / 180; await wait(140); }
  });
  ctrl.yaw = 0; out.runs = runs;
  // 3) screenshots of the side walks for the report (Python crops the character)
  for (const [name, deg] of [["leg_walk_right", 90], ["leg_walk_left", 270]]) {
    teleport({ x: deg === 90 ? -14 : 14, z: 0, heading: 0 }); await wait(300); goScreen(deg);
    for (let k = 0; k < 4; k++) { await wait(k ? 95 : 700); await shot(`${name}${setTag.replace("-", "_")}_${k}`); }
    ctrl.target = null; await wait(300);
  }
  out.cache = sharedAtlasCache.summary();
  out.userAgent = navigator.userAgent; out.format = sharedAtlasCache.format; out.viewport = [innerWidth, innerHeight, devicePixelRatio];
  out.renderer = (() => { const g = ctrl.gl?.getContext(); const ext = g?.getExtension("WEBGL_debug_renderer_info"); return ext ? g.getParameter(ext.UNMASKED_RENDERER_WEBGL) : "unknown"; })();
  out.hiddenEvents = hiddenEvents; out.done = true; window.__legtest = out;
  try { await fetch(`/__itest-result?browser=legtest-${browserTag()}-${sharedAtlasCache.format}${setTag}`, { method: "POST", body: JSON.stringify(out) }); } catch {}
  document.body.dataset.legtest = "done"; ctrl.automated = false;
  return out;
}
window.__legtest_run = legtest;

// ---------------------------------------------------------------- walk speed vs gait (?speedtest=1)
// walks screen-right (side view, the longest stride) at several speeds; measures the speed actually moved, the gait
// rate the controller asks for, the rate it plays (clamped at 2.2 cycles/s), and the resulting foot slide
async function speedtest() {
  ctrl.automated = true; await wait(2500);
  const out = { rows: [] };
  for (const v of [0.6, 0.9, 1.1, 1.35, 1.7, 2.2, 2.6, 3.2, 4.0, 5.2]) {
    ctrl.speedOverride = v; teleport({ x: -20, z: 0, heading: Math.PI / 2 }); await wait(300);
    ctrl.target = { x: 30, z: 0 }; await wait(900);
    ctrl.trace = []; const x0 = ctrl.player.x, t0 = performance.now(); await wait(2500);
    const tr = ctrl.trace; ctrl.trace = null; const dt = (performance.now() - t0) / 1000;
    let adv = 0; for (let k = 1; k < tr.length; k++) if (tr[k].clip === tr[k - 1].clip) adv += (tr[k].frame - tr[k - 1].frame + 20) % 20;
    const moved = (ctrl.player.x - x0) / dt; const played = adv / 20 / dt; const stride = ctrl.info.cardW ? null : null;
    out.rows.push({ speedSet: v, speedMoved: +moved.toFixed(2), clip: ctrl.info.clip, cyclesWanted: +(ctrl.info.footLockedCycles || 0).toFixed(2),
      cyclesPlayed: +played.toFixed(2), clamped: !!ctrl.info.gaitClamped });
    ctrl.target = null; await wait(300);
  }
  ctrl.speedOverride = null; out.userAgent = navigator.userAgent; out.done = true;
  try { await fetch(`/__itest-result?browser=speed-${browserTag()}`, { method: "POST", body: JSON.stringify(out) }); } catch {}
  ctrl.automated = false; if (params.get("close") === "1") location.replace("about:blank");
}

// ---------------------------------------------------------------- performance route (?perftest=1)
// time to Ready, idle and walking frame times, direction-switch stalls, draw calls, texture memory. One crowd size
// per page load (?crowd=N). Results -> results/perf-<browser>-<ctl>-<tier>-c<N>.json
const pct = (a, q) => { if (!a.length) return 0; const s = [...a].sort((x, y) => x - y); return +s[Math.min(s.length - 1, Math.floor(q * s.length))].toFixed(1); };
function frameStats(log) {
  const ms = log.map((f) => f.ms);
  return { frames: ms.length, fps: +(1000 * ms.length / ms.reduce((a, b) => a + b, 0)).toFixed(1), p50: pct(ms, .5), p95: pct(ms, .95), p99: pct(ms, .99),
    max: +Math.max(...ms).toFixed(1), over33: ms.filter((v) => v > 33.4).length, over50: ms.filter((v) => v > 50).length,
    drawCalls: Math.round(log.reduce((a, f) => a + f.calls, 0) / log.length), triangles: Math.round(log.reduce((a, f) => a + f.tris, 0) / log.length) };
}
async function perftest() {
  ctrl.automated = true; ctrl.keys.clear();
  const tier = params.get("tier") || (CTL_NAME === "v1" ? "v1" : "auto");
  const out = { ctl: CTL_NAME, crowd: CROWD, tierParam: tier, preload: params.get("preload") || "neighbors" };
  // 1) first load: from navigation start to the first animation frame on screen (v2: onReady)
  const tStart = performance.now();
  while (performance.now() - tStart < 20000) {
    if (CROWD === 0) break;
    if (CTL_NAME === "v2" ? ctrl.info.ready : ctrl.info.clip && sharedAtlasCache.summary().loaded >= 1) break;
    await wait(16);
  }
  out.readyAtMs = Math.round(performance.now()); out.tier = ctrl.info.tier || (CTL_NAME === "v1" ? "v1" : tier); out.figurePxOnScreen = ctrl.info.figurePxOnScreen ?? null;
  out.firstClip = ctrl.info.clip || null;
  const f0 = ctrl.info.frame; await wait(400); out.animatesAfterReady = CROWD === 0 ? null : ctrl.info.frame !== f0;
  // 2) idle, 3 s
  await wait(600);
  ctrl.frameLog = []; await wait(3000); out.idle = frameStats(ctrl.frameLog);
  // 3) walking: the player changes screen direction every 600 ms, 2 laps of 8 directions; walkers wander
  ctrl.frameLog = []; ctrl.trace = [];
  const goScreen = (deg) => { const a = deg * Math.PI / 180; const w = rotate(Math.sin(a), Math.cos(a), -ctrl.yaw); ctrl.target = { x: ctrl.player.x + w.x * 30, z: ctrl.player.z + w.z * 30 }; };
  for (let k = 0; k < 16; k++) { goScreen((k % 8) * 45); await wait(600); if (k === 6 && params.get("shot") === "1") await shot(`perf_${CTL_NAME}_${ctrl.info.tier || "v1"}_c${CROWD}`); }
  ctrl.target = null; await wait(500);
  out.walk = frameStats(ctrl.frameLog);
  const manifestLike = { animations: {} };
  // analyseTrace needs frame counts per clip
  for (const d of SPRITE_DIRECTIONS) { manifestLike.animations[`walk_${d}`] = { frame_count: 20, state: "walk" }; manifestLike.animations[`idle_${d}`] = { frame_count: 48, state: "idle" }; }
  out.switches = analyseTrace(ctrl.trace, manifestLike); ctrl.trace = null; ctrl.frameLog = null;
  out.cache = sharedAtlasCache.summary(); out.hiddenEvents = hiddenEvents; out.charReadyMs = ctrl.info.readyMs ?? null;
  out.textures = ctrl.gl?.info?.memory?.textures; out.geometries = ctrl.gl?.info?.memory?.geometries;
  out.heapMB = performance.memory ? Math.round(performance.memory.usedJSHeapSize / 2 ** 20) : null;
  out.userAgent = navigator.userAgent; out.viewport = [innerWidth, innerHeight, devicePixelRatio];
  out.renderer = (() => { const g = ctrl.gl?.getContext(); const ext = g?.getExtension("WEBGL_debug_renderer_info"); return ext ? g.getParameter(ext.UNMASKED_RENDERER_WEBGL) : "unknown"; })();
  out.done = true; window.__perf = out;
  out.format = sharedAtlasCache.requested || sharedAtlasCache.format || "webp"; out.formatStatus = sharedAtlasCache.status?.() || null; out.formatLog = sharedAtlasCache.log || null;
  const name = `perf-${browserTag()}-${CTL_NAME}-${out.tier}${out.format !== "webp" ? "-" + out.format : ""}-c${CROWD}${params.get("preload") ? "-" + params.get("preload") : ""}${params.get("ktx2fail") ? "-fail-" + params.get("ktx2fail") : ""}`;
  try { await fetch(`/__itest-result?browser=${name}`, { method: "POST", body: JSON.stringify(out) }); } catch {}
  document.body.dataset.perf = "done"; ctrl.automated = false;
  if (params.get("close") === "1") location.replace("about:blank");      // matrix runs: stop rendering this tab
  return out;
}
window.__ctrl = ctrl; window.__teleport = teleport; window.__spots = SPOTS; window.__autotest = autotest; window.__shots = shots; window.__shot = shot;

function App() {
  useEffect(() => {
    const down = (e) => {
      if (ctrl.automated) return;            // automatic test running: real key presses would steer the character
      if (isMovementKey(e.code)) { e.preventDefault(); ctrl.keys.add(e.code); ctrl.target = null; }
      if (e.code === "KeyQ") ctrl.yaw = Math.max(-YAW_LIMIT, ctrl.yaw - Math.PI / 18);
      if (e.code === "KeyE") ctrl.yaw = Math.min(YAW_LIMIT, ctrl.yaw + Math.PI / 18);
    };
    const up = (e) => { if (!ctrl.automated) ctrl.keys.delete(e.code); };
    addEventListener("keydown", down); addEventListener("keyup", up); addEventListener("blur", () => ctrl.keys.clear());
    if (params.get("autotest") === "1") autotest();
    if (params.get("shots") === "1") shots();
    if (params.get("legtest") === "1") legtest();
    if (params.get("perftest") === "1") perftest();
    if (params.get("speedtest") === "1") speedtest();
    const spot = SPOTS.find((p) => p.id === params.get("spot")); if (spot) teleport(spot);
    if (params.get("yaw")) ctrl.yaw = Math.max(-YAW_LIMIT, Math.min(YAW_LIMIT, +params.get("yaw") * Math.PI / 180));
    if (params.get("cutaway") === "0") ctrl.cutaway = false;
    return () => { removeEventListener("keydown", down); removeEventListener("keyup", up); };
  }, []);
  return html`<main class="it-shell"><div class="it-canvas"><${Scene} /></div><${Panel} /></main>`;
}

createRoot(document.querySelector("#root")).render(html`<${App} />`);
