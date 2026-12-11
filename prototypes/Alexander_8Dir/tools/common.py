import os
# Nine-character pipeline: SPRITE_CHAR_ROOT / SPRITE_CHAR_ID point these tools at another character's folder
# (prototypes/sprite-characters/characters/<id>/). Unset = Alexander, exactly as before.
ROOT = os.path.abspath(os.environ.get('SPRITE_CHAR_ROOT') or os.path.join(os.path.dirname(__file__), '..')) + '/'
CHAR_ID = os.environ.get('SPRITE_CHAR_ID', 'alexander')
DIRS = ['front', 'front_right', 'right', 'back_right', 'back', 'back_left', 'left', 'front_left']
# which sheet panel holds each direction's parts (sheet, panel col, panel row)
PANELS = {
    'front':       ('parts_sheet_B_cardinal', 0, 0),
    'right':       ('parts_sheet_B_cardinal', 1, 1),   # parts face right; its full figure is a duplicate LEFT view
    'back':        ('parts_sheet_B_cardinal', 0, 1),
    'left':        ('parts_sheet_B_cardinal', 1, 0),
    'front_right': ('parts_sheet_A_3quarter', 0, 0),
    'back_right':  ('parts_sheet_A_3quarter', 1, 0),
    'back_left':   ('parts_sheet_A_3quarter', 0, 1),
    'front_left':  ('parts_sheet_A_3quarter', 1, 1),
}
FACE_VISIBLE = {'front', 'front_right', 'right', 'left', 'front_left'}
PART_NAMES = ['head_base', 'hair_front', 'hair_back', 'torso', 'arm_left', 'arm_right', 'leg_left', 'leg_right']
FPS = 24
