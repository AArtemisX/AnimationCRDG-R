// Character Preview Studio — pick one of the nine characters (or a QA fixture), see Idle + Walk in all 8 directions,
// compare several characters with different textures at once, and read performance / texture-format / cache numbers.
// Prototype only: nothing here is wired into the game. Characters without production assets show as Pending.
//   ?id=<character>  ?mode=grid|compare  ?fmt=uastc|webp  ?tier=auto|sd|hd  ?autotest=1  (+ ?ktx2fail=… from the runtime)
import { createRoot } from "react-dom/client";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { html, React } from "../../../map-3d/runtime.js";
import { SpriteCharacter, sharedAtlasCache, SPRITE_DIRECTIONS, SPRITE_CHARACTERS, loadSpriteRegistry, ATLAS_FORMAT } from "../runtime/sprite-character.js";

const { useEffect, useRef, useState, useMemo } = React;
const P = new URLSearchParams(location.search);
const WALK_SPEED = 1.35;              // foot-locked walk speed from PERFORMANCE_REPORT §4
const S = { stats: { frames: 0, t: 0, fps: 0, samples: [], calls: 0, tris: 0 }, gl: null, infos: {}, selectedAt: 0, readyMs: null, reg: null, qa: {} };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const thumb = (card) => card ? card.replace("/assets/", "/assets/thumbs/") : null;

// ---------------------------------------------------------------- 3D
function Stats() {
  useFrame((st, delta) => {
    const s = S.stats; S.gl = st.gl; s.frames++; s.t += delta; s.samples.push(delta * 1000); if (s.samples.length > 180) s.samples.shift();
    s.calls = st.gl.info.render.calls; s.tris = st.gl.info.render.triangles;
    if (s.t >= .5) { s.fps = s.frames / s.t; s.frames = 0; s.t = 0; }
  });
  return null;
}
function FitCamera({ width = 10.6, height = 5.4, look = [0, 2.05, 0] }) {
  const { camera, size } = useThree();
  useEffect(() => {
    camera.position.set(0, 4.2, 22); camera.lookAt(...look);
    camera.zoom = Math.min(size.width / width, size.height / height); camera.updateProjectionMatrix();
  }, [size.width, size.height, width, height]);
  return null;
}
function Grid({ id }) {
  // row 1 Idle, row 2 Walk (in place, foot-locked speed); one instance per direction, direction fixed
  const motions = useMemo(() => ({ Idle: { current: { animation: "Idle", heading: 0, speed: 0 } }, Walk: { current: { animation: "Walk", heading: 0, speed: WALK_SPEED } } }), []);
  const items = [];
  for (const [row, kind] of [[0, "Idle"], [1, "Walk"]]) SPRITE_DIRECTIONS.forEach((d, i) => {
    const key = `${id}:${kind}:${d}`;
    items.push(html`<group key=${key} position=${[(i - 3.5) * 1.3, row === 0 ? 2.45 : 0, 0]}>
      <${SpriteCharacter} characterId=${id} direction=${d} motion=${motions[kind]} castShadow=${false}
        onInfo=${(inf) => { S.infos[key] = { ...inf, expected: `${kind.toLowerCase()}_${d}` }; }} />
    </group>`);
  });
  return html`<group>${items}</group>`;
}
function Walker({ id, x, phase }) {
  // walks in place while turning slowly through every direction (heading drives the direction choice)
  const motion = useRef({ animation: "Walk", heading: phase, speed: WALK_SPEED });
  useFrame((_, dt) => { motion.current.heading += dt * .55; });
  return html`<group position=${[x, 0, 0]}><${SpriteCharacter} characterId=${id} motion=${motion} castShadow=${false}
    onInfo=${(inf) => { S.infos[`${id}:compare`] = inf; }} /></group>`;
}
function Compare({ ids }) {
  const gap = Math.min(2.2, 9 / Math.max(1, ids.length));
  return html`<group>${ids.map((id, i) => html`<${Walker} key=${id} id=${id} x=${(i - (ids.length - 1) / 2) * gap} phase=${i * .8} />`)}</group>`;
}
function Stage({ mode, id, compareIds }) {
  return html`<${Canvas} orthographic dpr=${[1, 1.5]} gl=${{ antialias: true }} camera=${{ position: [0, 4.2, 22], zoom: 60, near: .1, far: 100 }}>
    <color attach="background" args=${[getComputedStyle(document.documentElement).getPropertyValue("--bg").trim() || "#eef2f7"]} />
    <ambientLight intensity=${1} />
    <${Stats} /><${FitCamera} height=${mode === "grid" ? 5.4 : 3.2} look=${mode === "grid" ? [0, 2.05, 0] : [0, .95, 0]} />
    ${mode === "grid" ? html`<${Grid} key=${id} id=${id} />` : html`<${Compare} ids=${compareIds} />`}
  </${Canvas}>`;
}

// ---------------------------------------------------------------- UI
function Badges({ c }) {
  const q = S.qa[c.id];
  return html`<div class="badges"><span class=${"b " + c.status}>${c.status}</span>${q ? html`<span class=${"b " + q.qa}>QA ${q.qa}</span>` : null}</div>`;
}
function Roster({ chars, sel, onSel }) {
  const group = (kind, title) => html`<h2>${title}</h2>${chars.filter((c) => c.kind === kind).map((c) => html`
    <div key=${c.id} class=${"char" + (c.id === sel ? " on" : "")} onClick=${() => onSel(c.id)} data-id=${c.id}>
      ${c.card ? html`<img src=${thumb(c.card)} alt="" />` : html`<div class="ph">QA</div>`}
      <div><div class="name">${c.displayName}</div><${Badges} c=${c} /></div>
    </div>`)}`;
  return html`<aside class="roster"><h1>Character Preview Studio</h1>${group("character", "ตัวละคร (9)")}${group("fixture", "QA fixtures (ไม่ใช่ตัวละคร)")}</aside>`;
}
function Pending({ c }) {
  const q = S.qa[c.id];
  return html`<div class="pending-view" data-pending=${c.id}>
    <img src=${c.card} alt=${c.displayName} />
    <div>
      <div class="big">Pending — ยังไม่มี Asset สำหรับผลิต</div>
      <p>${c.displayName} มีแค่ภาพการ์ด (ครึ่งตัว) ซึ่งใช้เป็นภาพอ้างอิงตัวตนได้ แต่ยังไม่พอสร้าง sprite 8 ทิศ</p>
      <h2>ต้องได้รับก่อนเริ่มผลิต</h2>
      <ul>${(c.missing.length ? c.missing : ["turnaround_8dir", "parts_cardinal", "parts_diagonal", "technical_rig"]).map((m) => html`<li key=${m}><code>${m}</code></li>`)}</ul>
      <h2>สิ่งที่เห็นจากการ์ด (ต้องยืนยันจาก turnaround)</h2>
      <ul>${c.notes.map((n) => html`<li key=${n}>${n}</li>`)}</ul>
      <h2>QA</h2><pre>${q ? `${q.qa} · passed ${q.passed} · failed ${q.failed}` : "ยังไม่มีรายงาน"}</pre>
    </div>
  </div>`;
}
function SidePanel({ c, mode }) {
  const [, force] = useState(0);
  useEffect(() => { const t = setInterval(() => force((n) => n + 1), 300); return () => clearInterval(t); }, []);
  const s = S.stats; const sm = [...s.samples].sort((a, b) => a - b); const p95 = sm.length ? sm[Math.floor(sm.length * .95)] : 0;
  const sum = sharedAtlasCache.summary(); const st = sum.formatStatus || {};
  const mine = Object.entries(S.infos).filter(([k]) => k.startsWith(c.id + ":"));
  const okCells = mine.filter(([, v]) => v.ready && v.clip === v.expected).length;
  return html`<aside class="side">
    <h1>${c.displayName}</h1>
    <pre>${`สถานะ   ${c.status}${c.kind === "fixture" ? " (QA fixture)" : ""}
ความสูง ${c.height} หน่วยโลก
format  ขอ ${st.requested || ATLAS_FORMAT} → ใช้ ${st.active || "-"}${st.gpuFormat ? " · " + st.gpuFormat : ""}
${st.fallbackReason ? "fallback: " + st.fallbackReason + "\n" : ""}${st.clipFallbacks?.length ? `WebP สำรอง ${st.clipFallbacks.length} ไฟล์\n` : ""}${mode === "grid" && c.status !== "pending" ? `ช่องพร้อม ${okCells}/16${S.readyMs != null ? ` · พร้อมใน ${S.readyMs} ms` : ""}` : ""}`}</pre>
    <h2>ประสิทธิภาพ</h2>
    <pre>${`fps ${s.fps.toFixed(0)} · เฟรม p95 ${p95.toFixed(1)} ms
draw calls ${s.calls} · textures ${S.gl?.info?.memory?.textures ?? "-"}
atlas ${sum.loaded} ไฟล์ · GPU ${sum.gpuMB} / ${sum.budgetMB} MB
อัปโหลดนานสุด ${sum.uploadMsMax} ms · เกินเพดาน ${sum.overBudgetFrames} เฟรม`}</pre>
    <h2>Texture แยกตามตัวละคร</h2>
    <table><thead><tr><th>id</th><th>พร้อม</th><th>KTX2</th><th>WebP</th><th>MB</th></tr></thead><tbody>
      ${Object.entries(st.byCharacter || {}).map(([id, v]) => html`<tr key=${id}><td>${id}</td><td>${v.ready}</td><td>${v.ktx2}</td><td>${v.webp}</td><td>${v.gpuMB}</td></tr>`)}
    </tbody></table>
    <h2>Log</h2><pre>${(sharedAtlasCache.log || []).slice(-6).map((l) => `${l.level === "warn" ? "⚠" : "·"} ${l.msg}`).join("\n")}</pre>
  </aside>`;
}
function link(params) { const u = new URLSearchParams(location.search); for (const [k, v] of Object.entries(params)) v == null ? u.delete(k) : u.set(k, v); return "?" + u.toString(); }
function App() {
  const [chars, setChars] = useState(null);
  const [sel, setSel] = useState(P.get("id") || "alexander");
  const [mode, setMode] = useState(P.get("mode") === "compare" ? "compare" : "grid");
  useEffect(() => {
    loadSpriteRegistry().then(async (reg) => {
      S.reg = reg;
      await Promise.all(reg.characters.map((c) => fetch(c.qaReport, { cache: "no-store" }).then((r) => r.ok ? r.json() : null).then((q) => { if (q) S.qa[c.id] = q; }).catch(() => {})));
      setChars(reg.characters);
    });
  }, []);
  useEffect(() => { S.selectedAt = performance.now(); S.readyMs = null; S.selected = sel; S.mode = mode; }, [sel, mode]);
  useEffect(() => {   // time until every one of the 16 cells shows its own clip
    const t = setInterval(() => {
      if (S.readyMs != null || mode !== "grid") return;
      const mine = Object.entries(S.infos).filter(([k]) => k.startsWith(sel + ":") && !k.endsWith(":compare"));
      if (mine.length === 16 && mine.every(([, v]) => v.ready && v.clip === v.expected)) S.readyMs = Math.round(performance.now() - S.selectedAt);
    }, 30);
    return () => clearInterval(t);
  }, [sel, mode]);
  window.__studio = { select: (id) => { for (const k of Object.keys(S.infos)) delete S.infos[k]; setSel(id); }, setMode, S };
  if (!chars) return html`<div style=${{ padding: 20 }}>กำลังโหลดรายชื่อตัวละคร…</div>`;
  const c = chars.find((x) => x.id === sel) || chars[0];
  const compareIds = chars.filter((x) => x.status !== "pending").map((x) => x.id);
  const fmtNow = P.get("fmt") || "uastc", tierNow = P.get("tier") || "auto";
  return html`<div class="studio">
    <${Roster} chars=${chars} sel=${c.id} onSel=${(id) => window.__studio.select(id)} />
    <main class="main">
      <div class="bar">
        <button class=${mode === "grid" ? "on" : ""} onClick=${() => setMode("grid")}>Idle / Walk 8 ทิศ</button>
        <button class=${mode === "compare" ? "on" : ""} onClick=${() => setMode("compare")}>เทียบหลายตัว (${compareIds.length})</button>
        <span style=${{ flex: 1 }}></span>
        format ${["uastc", "webp"].map((f) => html`<a key=${f} class=${fmtNow === f ? "on" : ""} href=${link({ fmt: f === "uastc" ? null : f, id: c.id, mode })}>${f.toUpperCase()}</a>`)}
        tier ${["auto", "sd", "hd"].map((t) => html`<a key=${t} class=${tierNow === t ? "on" : ""} href=${link({ tier: t === "auto" ? null : t, id: c.id, mode })}>${t}</a>`)}
      </div>
      <div class="stage">
        ${mode === "grid" && c.status === "pending" ? html`<${Pending} c=${c} />` : html`
          <${Stage} mode=${mode} id=${c.id} compareIds=${compareIds} />
          ${mode === "grid" ? html`<div class="labels">${["Idle", "Walk"].flatMap((k) => SPRITE_DIRECTIONS.map((d) => html`<div key=${k + d}>${k} · ${d}</div>`))}</div>` : null}`}
      </div>
    </main>
    <${SidePanel} c=${c} mode=${mode} />
  </div>`;
}
createRoot(document.querySelector("#root")).render(html`<${App} />`);

// ---------------------------------------------------------------- automatic test (?autotest=1)
async function until(cond, ms = 15000) { const t0 = performance.now(); while (performance.now() - t0 < ms) { if (cond()) return true; await wait(50); } return false; }
function frameStats() { const a = [...S.stats.samples].sort((x, y) => x - y); return { fps: +S.stats.fps.toFixed(1), p95: +(a[Math.floor(a.length * .95)] || 0).toFixed(1), max: +(a[a.length - 1] || 0).toFixed(1), calls: S.stats.calls }; }
const resourcesUnder = (path) => performance.getEntriesByType("resource").filter((e) => e.name.includes(path)).length;
async function autotest() {
  await until(() => window.__studio && S.reg, 20000); await wait(800);
  const out = { format: ATLAS_FORMAT, failTest: P.get("ktx2fail"), roster: S.reg.characters.map((c) => ({ id: c.id, kind: c.kind, status: c.status, qa: S.qa[c.id]?.qa || null })), characters: [], pending: [] };
  out.rosterOk = out.roster.filter((c) => c.kind === "character").length === 9 && out.roster.find((c) => c.id === "alexander")?.status === "reference";
  // 1) every character with assets: all 16 cells show their own clip, per-character sizes, formats
  for (const c of S.reg.characters.filter((x) => x.status !== "pending")) {
    const req0 = sharedAtlasCache.stats.requests;
    window.__studio.select(c.id); await wait(100);
    const ready = await until(() => S.readyMs != null, 20000);
    await wait(1500);
    const cells = Object.entries(S.infos).filter(([k]) => k.startsWith(c.id + ":") && !k.endsWith(":compare")).map(([k, v]) => ({ k, clip: v.clip, expected: v.expected, ready: v.ready, fmt: v.atlasFormat, cardH: v.cardH, cardW: v.cardW, tier: v.tier }));
    const man = await (await fetch(SPRITE_CHARACTERS[c.id].manifestV2)).json();
    const tier = cells[0]?.tier; const clipM = man.tiers[tier]?.clips?.idle_front;
    const expectH = clipM ? clipM.frame_height * c.height / man.tiers[tier].figure_height_px : null;
    const idleFront = cells.find((x) => x.expected === "idle_front");
    out.characters.push({ id: c.id, ready, readyMs: S.readyMs, cellsOk: cells.filter((x) => x.ready && x.clip === x.expected).length, cells: cells.length,
      formats: [...new Set(cells.map((x) => x.fmt))], tier, requests: sharedAtlasCache.stats.requests - req0,
      cardH: idleFront?.cardH, expectedCardH: expectH, cardHOk: idleFront && expectH ? Math.abs(idleFront.cardH - expectH) < 1e-6 : false,
      byCharacter: sharedAtlasCache.status().byCharacter[c.id], frames: frameStats() });
  }
  // 2) reselecting a character already in the cache must not download its atlases again
  const reqA = sharedAtlasCache.stats.requests; window.__studio.select("alexander"); await until(() => S.readyMs != null, 15000); await wait(500);
  out.reselectRequests = sharedAtlasCache.stats.requests - reqA; out.reselectReadyMs = S.readyMs;
  // 3) pending characters: Pending view, no asset requests for that id
  for (const c of S.reg.characters.filter((x) => x.status === "pending")) {
    const r0 = sharedAtlasCache.stats.requests, n0 = resourcesUnder(`/characters/${c.id}/`);
    window.__studio.select(c.id); await wait(500);
    out.pending.push({ id: c.id, pendingView: !!document.querySelector(`[data-pending="${c.id}"]`), atlasRequests: sharedAtlasCache.stats.requests - r0, networkUnderFolder: resourcesUnder(`/characters/${c.id}/`) - n0 });
  }
  // 4) several characters with different textures on screen together
  window.__studio.setMode("compare"); await wait(4000);
  const st = sharedAtlasCache.status();
  out.compare = { ids: Object.keys(st.byCharacter), byCharacter: st.byCharacter, frames: frameStats(), summary: sharedAtlasCache.summary(),
    instances: Object.entries(S.infos).filter(([k]) => k.endsWith(":compare")).map(([k, v]) => ({ id: v.characterId, clip: v.clip, ready: v.ready, fmt: v.atlasFormat })) };
  out.formatStatus = st; out.log = sharedAtlasCache.log; out.userAgent = navigator.userAgent;
  const tag = /HeadlessChrome/.test(navigator.userAgent) ? "chromeheadless" : /Chrome\//.test(navigator.userAgent) ? "chrome" : "safari";
  await fetch(`/__itest-result?browser=studio-${tag}-${ATLAS_FORMAT}${P.get("ktx2fail") ? "-fail-" + P.get("ktx2fail") : ""}`, { method: "POST", body: JSON.stringify(out) });
  document.body.dataset.autotest = "done";
  if (P.get("close") === "1") location.replace("about:blank");
}
if (P.get("autotest") === "1") autotest();
