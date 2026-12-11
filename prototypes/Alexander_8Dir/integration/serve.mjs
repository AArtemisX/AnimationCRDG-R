// Read-only static server for the Crystal Palace × Alexander integration test. Serves the repository root so the
// test page can import the real crystal-palace/ and map-3d/ modules without copying them.
// Usage: node prototypes/Alexander_8Dir/integration/serve.mjs  ->  http://127.0.0.1:4192/prototypes/Alexander_8Dir/integration/
import http from "node:http";
import path from "node:path";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { fileURLToPath } from "node:url";
const root = fileURLToPath(new URL("../../../", import.meta.url));
// The game modules (crystal-palace/, map-3d/, assets/) live in "Web Content/"; paths not found at the repo root are served from there.
const webRoot = path.join(root, "Web Content");
const readWithFallback = (p) => readFile(path.resolve(root, "." + p)).catch(() => readFile(path.resolve(webRoot, "." + p)));
const mime = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json",
  ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".css": "text/css", ".glb": "model/gltf-binary", ".svg": "image/svg+xml", ".ktx2": "image/ktx2" };
const port = Number(process.env.PORT || 4192);
http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, "http://localhost");
    // the test page posts its automatic-test results here (only this one write path exists)
    if (req.method === "POST" && url.pathname === "/__itest-result") {
      let body = ""; for await (const chunk of req) { body += chunk; if (body.length > 2e6) throw Error("too big"); }
      const name = (url.searchParams.get("browser") || "unknown").replace(/[^a-z0-9_-]/gi, "").slice(0, 90) || "unknown";
      const dir = fileURLToPath(new URL("./results/", import.meta.url)); await mkdir(dir, { recursive: true });
      await writeFile(dir + name + ".json", JSON.stringify(JSON.parse(body), null, 1));
      res.writeHead(204); res.end(); return;
    }
    if (req.method === "POST" && url.pathname === "/__itest-shot") {
      let body = ""; for await (const chunk of req) { body += chunk; if (body.length > 3e7) throw Error("too big"); }
      const name = (url.searchParams.get("name") || "shot").replace(/[^a-z0-9_-]/gi, "").slice(0, 60);
      const dir = fileURLToPath(new URL("./screenshots/", import.meta.url)); await mkdir(dir, { recursive: true });
      await writeFile(dir + name + ".png", Buffer.from(body.replace(/^data:image\/png;base64,/, ""), "base64"));
      await writeFile(dir + name + ".txt", url.searchParams.get("label") || "");
      res.writeHead(204); res.end(); return;
    }
    if (url.pathname === "/") { res.writeHead(302, { Location: "/prototypes/Alexander_8Dir/integration/" }); res.end(); return; }
    let p = decodeURIComponent(url.pathname); if (p.endsWith("/")) p += "index.html";
    const file = path.resolve(root, "." + p);
    const rel = path.relative(root, file);
    if (rel.startsWith("..") || path.isAbsolute(rel) || rel.startsWith(".git") || !mime[path.extname(file)]) throw Error("not found");
    const data = await readWithFallback(p);
    res.writeHead(200, { "Content-Type": mime[path.extname(file)], "Cache-Control": "no-store" }); res.end(data);
  } catch { res.writeHead(404); res.end("Not found"); }
}).listen(port, "127.0.0.1", () => console.log(`Palace × Alexander integration test: http://127.0.0.1:${port}/prototypes/Alexander_8Dir/integration/`));
