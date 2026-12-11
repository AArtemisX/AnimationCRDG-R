"""Summarise integration/results/perf-*.json (performance pass) into a markdown table + previews/perf/perf_summary.json."""
import json, glob, os, re
from common import ROOT

R = f'{ROOT}integration/results/'
rows = []
for f in sorted(glob.glob(R + 'perf-*.json')):
    r = json.load(open(f)); m = re.match(r'perf-(\w+?)-(v1|v2)-(sd|hd|v1|auto)(?:-(uastc|etc1s))?-c(\d+)(?:-(\w+))?\.json', os.path.basename(f))
    if not m: continue
    b, ctl, tier, fmt, crowd, pre = m.groups(); fmt = fmt or 'webp'
    w, i, c, sw = r['walk'], r['idle'], r['cache'], r['switches']
    rows.append(dict(browser=b, ctl=ctl, tier=tier, fmt=fmt, charReadyMs=r.get('charReadyMs'), crowd=int(crowd), preload=pre or ('-' if ctl == 'v1' else 'neighbors'),
        readyMs=r['readyAtMs'], animates=r.get('animatesAfterReady'), figurePx=r.get('figurePxOnScreen'),
        idle_fps=i['fps'], idle_p95=i['p95'], walk_fps=w['fps'], walk_p50=w['p50'], walk_p95=w['p95'], walk_p99=w['p99'], walk_max=w['max'],
        over33=w['over33'], over50=w['over50'], calls=w['drawCalls'], gpuMB=c.get('gpuMB'), loaded=c.get('loaded'),
        downloadedMB=round(c.get('downloadedBytes', 0) / 2 ** 20, 1), evicted=c.get('evicted'), uploadMax=c.get('uploadMsMax'),
        urgent=c.get('urgentUploads'), overBudget=c.get('overBudgetFrames'), jumps=sw['frameJumps'], fallbackMs=sw['maxFallbackMs'],
        longFrames=sw['longFrames'], textures=r.get('textures'), heapMB=r.get('heapMB')))
json.dump(rows, open(f'{ROOT}previews/perf/perf_summary.json', 'w'), indent=1)
cols = ['browser', 'ctl', 'tier', 'fmt', 'preload', 'charReadyMs', 'crowd', 'readyMs', 'walk_fps', 'walk_p95', 'walk_p99', 'walk_max', 'over33', 'jumps', 'calls', 'gpuMB', 'downloadedMB', 'evicted', 'uploadMax', 'overBudget']
print('| ' + ' | '.join(cols) + ' |'); print('|' + '---|' * len(cols))
for r in sorted(rows, key=lambda r: (r['browser'], r['ctl'], r['tier'], r['fmt'], r['preload'], r['crowd'])):
    print('| ' + ' | '.join(str(r[k]) for k in cols) + ' |')
