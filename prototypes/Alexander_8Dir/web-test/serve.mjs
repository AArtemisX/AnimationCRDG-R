// Read-only static server for the Alexander 8-direction sprite test (no game code, no Supabase).
// Usage: node prototypes/Alexander_8Dir/web-test/serve.mjs  -> http://127.0.0.1:4191/web-test/
import http from 'node:http';
import path from 'node:path';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../', import.meta.url));
const mime = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.gif': 'image/gif', '.css': 'text/css' };
const port = Number(process.env.PORT || 4191);
http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, 'http://localhost');
    if (url.pathname === '/') { res.writeHead(302, { Location: '/web-test/' }); res.end(); return; }
    let p = decodeURIComponent(url.pathname); if (p.endsWith('/')) p += 'index.html';
    const file = path.resolve(root, '.' + p);
    const rel = path.relative(root, file);
    if (rel.startsWith('..') || path.isAbsolute(rel) || !mime[path.extname(file)]) throw Error('not found');
    const data = await readFile(file);
    res.writeHead(200, { 'Content-Type': mime[path.extname(file)], 'Cache-Control': 'no-store' }); res.end(data);
  } catch { res.writeHead(404); res.end('Not found'); }
}).listen(port, '127.0.0.1', () => console.log(`Alexander 8-dir test: http://127.0.0.1:${port}/web-test/`));
