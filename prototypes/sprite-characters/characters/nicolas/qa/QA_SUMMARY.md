# QA — Nicolas (`nicolas`)

**PENDING** · status `pending` · passed 8 · failed 2

Waiting for production sheets:

- `turnaround_8dir` → `reference/turnaround_8dir.webp`
- `parts_cardinal` → `reference/parts_sheet_cardinal.webp`
- `parts_diagonal` → `reference/parts_sheet_diagonal.webp`
- `technical_rig` → `reference/technical_rig_sheet.webp`

| group | check | result | detail |
|---|---|---|---|
| A structure | character.json schema | ✅ |  |
| A structure | field world_height | ✅ |  |
| A structure | field frame | ✅ |  |
| A structure | field directions | ✅ |  |
| A structure | field states | ✅ |  |
| A structure | field atlas | ✅ |  |
| A structure | field rig | ✅ |  |
| A structure | card artwork in the game assets | ❌ | assets/Nicolas.png |
| A structure | asset root exists | ✅ | prototypes/sprite-characters/characters/nicolas/ |
| B reference | production sheets present (turnaround, parts cardinal/diagonal, technical rig) | ❌ | missing: ['turnaround_8dir', 'parts_cardinal', 'parts_diagonal', 'technical_rig'] |
