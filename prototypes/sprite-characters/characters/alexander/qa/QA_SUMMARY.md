# QA — Alexander (`alexander`)

**FAIL** · status `reference` · passed 99 · failed 1

| group | check | result | detail |
|---|---|---|---|
| A structure | character.json schema | ✅ |  |
| A structure | field world_height | ✅ |  |
| A structure | field frame | ✅ |  |
| A structure | field directions | ✅ |  |
| A structure | field states | ✅ |  |
| A structure | field atlas | ✅ |  |
| A structure | field rig | ✅ |  |
| A structure | card artwork in the game assets | ❌ | assets/Alexander.png |
| A structure | asset root exists | ✅ | prototypes/Alexander_8Dir/ |
| B reference | production sheets present (turnaround, parts cardinal/diagonal, technical rig) | ✅ | source_v2/turnaround_8dir.webp, source_v2/parts_sheet_cardinal.webp, source_v2/parts_sheet_diagonal.webp, source_v2/technical_rig_sheet_v2.webp |
| C rig | front: rig file | ✅ | prototypes/Alexander_8Dir/rigs/front.json |
| C rig | front: technical-sheet part names | ✅ | 11 parts |
| C rig | front: limbs carry screen_side + character_side | ✅ |  |
| C rig | front: part images exist and are not empty | ✅ |  |
| C rig | front: pivots inside images | ✅ |  |
| C rig | front: parents exist | ✅ |  |
| C rig | front: arms layered behind the shirt | ✅ | arms z 2.5/2.6 torso 3 |
| C rig | front: frame normalisation present | ✅ | norm.height / foot_x / foot_y |
| C rig | front_right: rig file | ✅ | prototypes/Alexander_8Dir/rigs/front_right.json |
| C rig | front_right: technical-sheet part names | ✅ | 11 parts |
| C rig | front_right: limbs carry screen_side + character_side | ✅ |  |
| C rig | front_right: part images exist and are not empty | ✅ |  |
| C rig | front_right: pivots inside images | ✅ |  |
| C rig | front_right: parents exist | ✅ |  |
| C rig | front_right: near arm > torso > far arm | ✅ | 3.5 > 3 > 0.5 |
| C rig | front_right: near leg over far leg | ✅ | 1.1 > 1.0 |
| C rig | front_right: frame normalisation present | ✅ | norm.height / foot_x / foot_y |
| C rig | right: rig file | ✅ | prototypes/Alexander_8Dir/rigs/right.json |
| C rig | right: technical-sheet part names | ✅ | 11 parts |
| C rig | right: limbs carry screen_side + character_side | ✅ |  |
| C rig | right: part images exist and are not empty | ✅ |  |
| C rig | right: pivots inside images | ✅ |  |
| C rig | right: parents exist | ✅ |  |
| C rig | right: near arm > torso > far arm | ✅ | 3.5 > 3 > 0.5 |
| C rig | right: near leg over far leg | ✅ | 1.1 > 1.0 |
| C rig | right: frame normalisation present | ✅ | norm.height / foot_x / foot_y |
| C rig | back_right: rig file | ✅ | prototypes/Alexander_8Dir/rigs/back_right.json |
| C rig | back_right: technical-sheet part names | ✅ | 10 parts |
| C rig | back_right: limbs carry screen_side + character_side | ✅ |  |
| C rig | back_right: part images exist and are not empty | ✅ |  |
| C rig | back_right: pivots inside images | ✅ |  |
| C rig | back_right: parents exist | ✅ |  |
| C rig | back_right: near arm > torso > far arm | ✅ | 3.5 > 3 > 0.5 |
| C rig | back_right: near leg over far leg | ✅ | 1.1 > 1.0 |
| C rig | back_right: frame normalisation present | ✅ | norm.height / foot_x / foot_y |
| C rig | back: rig file | ✅ | prototypes/Alexander_8Dir/rigs/back.json |
| C rig | back: technical-sheet part names | ✅ | 10 parts |
| C rig | back: limbs carry screen_side + character_side | ✅ |  |
| C rig | back: part images exist and are not empty | ✅ |  |
| C rig | back: pivots inside images | ✅ |  |
| C rig | back: parents exist | ✅ |  |
| C rig | back: arms layered behind the shirt | ✅ | arms z 2.5/2.6 torso 3 |
| C rig | back: frame normalisation present | ✅ | norm.height / foot_x / foot_y |
| C rig | back_left: rig file | ✅ | prototypes/Alexander_8Dir/rigs/back_left.json |
| C rig | back_left: technical-sheet part names | ✅ | 10 parts |
| C rig | back_left: limbs carry screen_side + character_side | ✅ |  |
| C rig | back_left: part images exist and are not empty | ✅ |  |
| C rig | back_left: pivots inside images | ✅ |  |
| C rig | back_left: parents exist | ✅ |  |
| C rig | back_left: near arm > torso > far arm | ✅ | 3.5 > 3 > 0.5 |
| C rig | back_left: near leg over far leg | ✅ | 1.1 > 1.0 |
| C rig | back_left: frame normalisation present | ✅ | norm.height / foot_x / foot_y |
| C rig | left: rig file | ✅ | prototypes/Alexander_8Dir/rigs/left.json |
| C rig | left: technical-sheet part names | ✅ | 11 parts |
| C rig | left: limbs carry screen_side + character_side | ✅ |  |
| C rig | left: part images exist and are not empty | ✅ |  |
| C rig | left: pivots inside images | ✅ |  |
| C rig | left: parents exist | ✅ |  |
| C rig | left: near arm > torso > far arm | ✅ | 3.5 > 3 > 0.5 |
| C rig | left: near leg over far leg | ✅ | 1.1 > 1.0 |
| C rig | left: frame normalisation present | ✅ | norm.height / foot_x / foot_y |
| C rig | front_left: rig file | ✅ | prototypes/Alexander_8Dir/rigs/front_left.json |
| C rig | front_left: technical-sheet part names | ✅ | 11 parts |
| C rig | front_left: limbs carry screen_side + character_side | ✅ |  |
| C rig | front_left: part images exist and are not empty | ✅ |  |
| C rig | front_left: pivots inside images | ✅ |  |
| C rig | front_left: parents exist | ✅ |  |
| C rig | front_left: near arm > torso > far arm | ✅ | 3.5 > 3 > 0.5 |
| C rig | front_left: near leg over far leg | ✅ | 1.1 > 1.0 |
| C rig | front_left: frame normalisation present | ✅ | norm.height / foot_x / foot_y |
| D manifest | atlas manifest exists | ✅ | prototypes/Alexander_8Dir/atlas_v2/manifest.json |
| D manifest | sd: tier present | ✅ |  |
| D manifest | sd: 16 clips (8 directions x idle/walk) | ✅ | 16 clips |
| D manifest | sd: frame counts, fps, grid, cells, anchors | ✅ |  |
| D manifest | sd: every declared format exists (uastc/webp) | ✅ |  |
| D manifest | sd: file sizes match the manifest (WebP decoded, KTX2 header) | ✅ |  |
| E pixels | sd: no empty frames | ✅ |  |
| E pixels | sd: idle feet locked | ✅ |  |
| E pixels | sd: feet on the anchor (+-4 px) | ✅ |  |
| D manifest | hd: tier present | ✅ |  |
| D manifest | hd: 16 clips (8 directions x idle/walk) | ✅ | 16 clips |
| D manifest | hd: frame counts, fps, grid, cells, anchors | ✅ |  |
| D manifest | hd: every declared format exists (uastc/webp) | ✅ |  |
| D manifest | hd: file sizes match the manifest (WebP decoded, KTX2 header) | ✅ |  |
| F deep QA | one-sided details on their own side, not mirrored (emblem / earbud / pocket) | ✅ | 8 directions measured |
| F deep QA | shoes point the facing way | ✅ | 8 directions measured |
| F deep QA | near arm never pokes out of the sleeve (every frame) | ✅ | max poke px per direction {'front_right': 0, 'right': 0, 'back_right': 0, 'back_left': 0, 'left': 0, 'front_left': 0} |
| F deep QA | head / neck / collar gaps <= 128 px (QA_Report_v4 limit) | ✅ | max gap px {'front': 0, 'front_right': 0, 'right': 0, 'back_right': 0, 'back': 0, 'back_left': 0, 'left': 0, 'front_left': 0} |
| F deep QA | leg near/far + toe direction every frame (side + 3/4) | ✅ | 12 clips |
| F deep QA | verify8: loops seamless, foot contact | ✅ | 16 clips |
