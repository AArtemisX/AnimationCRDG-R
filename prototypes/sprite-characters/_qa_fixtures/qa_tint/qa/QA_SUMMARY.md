# QA — qa_tint (`qa_tint`)

**PASS** · status `fixture` · passed 17 · failed 0

| group | check | result | detail |
|---|---|---|---|
| A structure | character.json schema | ✅ |  |
| A structure | field world_height | ✅ |  |
| A structure | field frame | ✅ |  |
| A structure | field directions | ✅ |  |
| A structure | field states | ✅ |  |
| A structure | field atlas | ✅ |  |
| A structure | field rig | ✅ |  |
| A structure | asset root exists | ✅ | prototypes/sprite-characters/_qa_fixtures/qa_tint/ |
| D manifest | atlas manifest exists | ✅ | prototypes/sprite-characters/_qa_fixtures/qa_tint/atlas_v2/manifest.json |
| D manifest | sd: tier present | ✅ |  |
| D manifest | sd: 16 clips (8 directions x idle/walk) | ✅ | 16 clips |
| D manifest | sd: frame counts, fps, grid, cells, anchors | ✅ |  |
| D manifest | sd: every declared format exists (uastc/webp) | ✅ |  |
| D manifest | sd: file sizes match the manifest (WebP decoded, KTX2 header) | ✅ |  |
| E pixels | sd: no empty frames | ✅ |  |
| E pixels | sd: idle feet locked | ✅ |  |
| E pixels | sd: feet on the anchor (+-4 px) | ✅ |  |
