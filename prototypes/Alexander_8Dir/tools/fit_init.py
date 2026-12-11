"""Hand-placed starting centres (reference-figure pixels) for directions where pure template matching drifts.
Read off a gridded view of each reference figure; fit8.py refines from here."""
INIT = {
 'front_right': dict(hair_back=(105,75), hair_front=(110,70), head_base=(125,120), torso=(115,255),
                     arm_left=(75,280), arm_right=(195,280), leg_left=(85,390), leg_right=(150,395)),
 'right':       dict(hair_back=(85,85), hair_front=(100,70), head_base=(115,125), torso=(95,255),
                     arm_left=(95,280), arm_right=(95,280), leg_left=(90,380), leg_right=(100,380)),
 'back_right':  dict(hair_back=(95,90), hair_front=(95,60), head_base=(115,120), torso=(95,250),
                     arm_left=(35,280), arm_right=(155,285), leg_left=(70,395), leg_right=(125,395)),
 'back_left':   dict(hair_back=(108,95), hair_front=(110,70), head_base=(92,125), torso=(100,250),
                     arm_left=(45,285), arm_right=(165,280), leg_left=(70,395), leg_right=(130,395)),
 'left':        dict(hair_back=(96,85), hair_front=(81,70), head_base=(66,125), torso=(86,255),
                     arm_left=(86,280), arm_right=(86,280), leg_left=(81,380), leg_right=(91,380)),
 'front_left':  dict(hair_back=(100,75), hair_front=(90,70), head_base=(75,120), torso=(95,255),
                     arm_left=(25,290), arm_right=(175,290), leg_left=(75,395), leg_right=(135,395)),
}

# directions whose head group should only be nudged around the hand placement
HEAD_TIGHT = {'back_left'}
