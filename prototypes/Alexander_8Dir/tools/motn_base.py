"""Generate an Apple Motion 6.4 (.motn, ozml 5.15) project from the Alexander rig.

Every part is an Image layer whose Anchor Point sits on the rig pivot. Animation is
baked as per-frame keyframes (Position X/Y, Rotation Z, Scale X/Y, Opacity) computed
from the hierarchical rig, so Motion shows exactly the same poses as the Python preview.
"""
import os as _os
ROOT=_os.path.abspath(_os.path.join(_os.path.dirname(__file__),'..'))+'/'

import math, re, os
from urllib.parse import quote
# (old single-direction rig import removed; Project8 supplies the rig)

TEMPLATE = os.path.join(os.path.dirname(__file__), 'motn_header_template.xml')
TS = 120000            # Motion's time scale
FPS = 24
FR = TS // FPS          # 5000 ticks per frame

def t(frames):
    return f"{int(round(frames * FR))} {TS} 1 0"

def curve(vals, default):
    """vals: list of per-frame values. Collapses to a constant if nothing changes."""
    if max(vals) - min(vals) < 1e-6:
        return None, vals[0]
    kps = []
    for f, v in enumerate(vals):
        kps.append(f"""<keypoint interpolation="1" flags="0"><time>{t(f)}</time><value>{v:.6f}</value></keypoint>""")
    body = f'<curve type="1" default="{default}" value="{vals[0]:.6f}"><numberOfKeypoints>{len(vals)}</numberOfKeypoints>' + ''.join(kps) + '</curve>'
    return body, None

def param(name, pid, flags, vals, default):
    body, const = curve(vals, default)
    if body is None:
        return f'<parameter name="{name}" id="{pid}" flags="{flags}" default="{default}" value="{const:.6f}"/>'
    return f'<parameter name="{name}" id="{pid}" flags="{flags}">{body}</parameter>'

class Project:
    def __init__(self, width=1024, height=1024, k=0.9, ground=960):
        self.W, self.H, self.k = width, height, k
        # place rig space (398x986, feet at ~972) into the canvas
        self.ox = width / 2 - 205 * k
        self.oy = ground - 972 * k
        self.next_id = 20000

    def nid(self):
        self.next_id += 1
        return self.next_id

    def build(self, name, poses, parts_dir, out_path, extra_layers=None, markers=None):
        """poses: list of pose dicts (one per frame)."""
        n = len(poses)
        worlds = [rig.world(p) for p in poses]
        imgs = rig.load() if rig.IM is None else rig.IM
        rig.IM = imgs
        footage, nodes = [], []
        # Motion lists the TOP-most layer first inside a group
        order = sorted(rig.RIG, key=lambda k: rig.RIG[k]['z'], reverse=True)
        for part in order:
            r = rig.RIG[part]
            im = imgs[part]
            w, h = im.size
            clip_id, foot_id, node_id = self.nid(), self.nid(), self.nid()
            path = os.path.abspath(os.path.join(parts_dir, part + '.png'))
            footage.append(self.footage_xml(part, foot_id, clip_id, path, w, h, n))
            px, py, rz, sx, sy, op = [], [], [], [], [], []
            for f in range(n):
                x, y, rot, psx, psy = worlds[f][part]
                cx = self.ox + x * self.k
                cy = self.oy + y * self.k
                px.append(cx - self.W / 2)
                py.append(self.H / 2 - cy)
                rz.append(-math.radians(rot))
                sx.append(r['s'] * self.k * psx)
                sy.append(r['s'] * self.k * psy)
                op.append(poses[f].get(part, {}).get('opacity', r.get('op', 1.0)))
            ax = (r['pv'][0] - 0.5) * w
            ay = (0.5 - r['pv'][1]) * h
            nodes.append(self.image_xml(part, node_id, clip_id, w, h, n, px, py, rz, sx, sy, op, ax, ay))
        group_id = self.nid()
        scene = self.scene_xml(name, n, group_id, nodes, footage, markers)
        head = open(TEMPLATE).read().split('<scene>')[0]
        # keep only the factories we use (Channel, Widget, Image, Project)
        head = re.sub(r'<factory id="[567]".*?</factory>\s*', '', head, flags=re.S)
        with open(out_path, 'w') as fh:
            fh.write(head + scene + '\n</ozml>\n')
        return out_path

    def image_xml(self, part, nid, clip_id, w, h, n, px, py, rz, sx, sy, op, ax, ay):
        F = '8589934608'
        return f'''
		<scenenode name="{part}" id="{nid}" factoryID="3" version="5">
			<validTracks>1</validTracks>
			<aspectRatio>0</aspectRatio>
			<flags>0</flags>
			<timing in="0 1 1 0" out="{t(n - 1)}" offset="0 1 1 0"/>
			<foldFlags>0</foldFlags>
			<baseFlags>524304</baseFlags>
			<parameter name="Properties" id="1" flags="8589938704">
				<parameter name="Transform" id="100" flags="8589938704">
					<parameter name="Position" id="101" flags="8589938704">
						<foldFlags>15</foldFlags>
						{param('X', 1, F, px, 0)}
						{param('Y', 2, F, py, 0)}
					</parameter>
					<parameter name="Rotation" id="109" flags="8589938704">
						<foldFlags>15</foldFlags>
						{param('Z', 3, F, rz, 0)}
					</parameter>
					<parameter name="Scale" id="105" flags="8589938704">
						<foldFlags>15</foldFlags>
						{param('X', 1, F, sx, 1)}
						{param('Y', 2, F, sy, 1)}
					</parameter>
					<parameter name="Anchor Point" id="107" flags="8589938704">
						<foldFlags>15</foldFlags>
						<parameter name="X" id="1" flags="{F}" default="0" value="{ax:.4f}"/>
						<parameter name="Y" id="2" flags="{F}" default="0" value="{ay:.4f}"/>
					</parameter>
				</parameter>
				<parameter name="Blending" id="200" flags="8589938704">
					{param('Opacity', 202, F, op, 1)}
				</parameter>
				<parameter name="Media" id="324" flags="8589938704">
					<foldFlags>4</foldFlags>
					<parameter name="Source Media" id="300" flags="81604444176" default="{clip_id}" value="{clip_id}"/>
				</parameter>
			</parameter>
			<parameter name="Object" id="2" flags="8589938704">
				<parameter name="Width" id="313" flags="8589934610" default="1" value="{w}"/>
				<parameter name="Height" id="314" flags="8589934610" default="1" value="{h}"/>
			</parameter>
		</scenenode>'''

    def footage_xml(self, part, foot_id, clip_id, path, w, h, n):
        url = 'file://' + quote(path)
        return f'''
	<footage name="{part}" id="{foot_id}">
		<clip name="{part}" id="{clip_id}">
			<pathURL>{url}</pathURL>
			<missingWidth>{w}</missingWidth>
			<missingHeight>{h}</missingHeight>
			<missingDuration>0.041666666666666664</missingDuration>
			<creationDuration>1</creationDuration>
			<flags>0</flags>
			<timing in="0 1 1 0" out="0 {TS} 1 0" offset="0 1 1 0"/>
			<foldFlags>0</foldFlags>
			<baseFlags>524304</baseFlags>
			<parameter name="Properties" id="1" flags="8589938704"/>
			<parameter name="Object" id="2" flags="8589938704">
				<parameter name="Alpha Type" id="100" flags="8589938704">
					<parameter name="Alpha Type" id="101" flags="8590000128" default="0" value="1"/>
				</parameter>
				<parameter name="Fixed Width" id="114" flags="12884901888" default="{w}" value="{w}"/>
				<parameter name="Fixed Height" id="115" flags="12884901888" default="{h}" value="{h}"/>
				<parameter name="Missing Is Still" id="128" flags="8589934610" default="0" value="1"/>
				<parameter name="Footage Version" id="131" flags="8589934610" default="1" value="2"/>
			</parameter>
		</clip>
		<flags>0</flags>
		<timing in="0 1 1 0" out="0 {TS} 1 0" offset="0 1 1 0"/>
		<foldFlags>0</foldFlags>
		<baseFlags>524304</baseFlags>
		<parameter name="Properties" id="1" flags="8589938704"/>
		<parameter name="Object" id="2" flags="8589938704"/>
	</footage>'''

    def scene_xml(self, name, n, group_id, nodes, footage, markers):
        dur = t(n)
        mk = ''
        if markers:
            mk = '<timemarkerset>' + ''.join(
                f'<timemarker><time>{t(f)}</time><duration>{t(d)}</duration><name>{nm}</name><comment></comment><flags>0</flags><color red="0.5" green="0.2" blue="0.8"/></timemarker>'
                for nm, f, d in markers) + '</timemarkerset>'
        else:
            mk = '<timemarkerset/>'
        return f'''<scene>
	<sceneSettings>
		<width>{self.W}</width>
		<height>{self.H}</height>
		<duration>{n}</duration>
		<shouldOverrideFCDuration>0</shouldOverrideFCDuration>
		<frameRate>{FPS}</frameRate>
		<NTSC>0</NTSC>
		<pixelAspectRatio>1</pixelAspectRatio>
		<workingGamut>0</workingGamut>
		<viewGamut>-1</viewGamut>
		<optimizeForDisplay>0</optimizeForDisplay>
		<backgroundColor red="0" green="0" blue="0" alpha="0"/>
		<audioChannels>2</audioChannels>
		<audioBitsPerSample>32</audioBitsPerSample>
		<fieldRenderingMode>0</fieldRenderingMode>
		<motionBlurSamples>8</motionBlurSamples>
		<motionBlurDuration>1</motionBlurDuration>
		<sharpScaling>0</sharpScaling>
		<startTimecode>0</startTimecode>
		<backgroundMode>1</backgroundMode>
		<reflectionRecursionLimit>2</reflectionRecursionLimit>
		<glyphOSCMode>0</glyphOSCMode>
		<animateFlag>0</animateFlag>
		<parameterColorSpaceID>3</parameterColorSpaceID>
		<savePreviewMovie>0</savePreviewMovie>
		<Object3DEnvironments>100</Object3DEnvironments>
		<DRTSupport>0</DRTSupport>
		<onHDRDisplay>0</onHDRDisplay>
	</sceneSettings>
	<publishSettings>
		<version>2</version>
	</publishSettings>
	<currentFrame>0 1 1 0</currentFrame>
	<activeLayer>{group_id}</activeLayer>
	<timeRange offset="0 1 1 0" duration="{dur}"/>
	<playRange offset="0 1 1 0" duration="{dur}"/>
	<flags>1</flags>
	<audioTracks>0</audioTracks>
	{mk}
	<guideset/>
	<curvesets selected="1"/>
	<scenenode name="Project" id="10000" factoryID="4" version="5">
		<scenenode name="Widget" id="10002" factoryID="2" version="5">
			<flags>0</flags>
			<timing in="0 1 1 0" out="{t(n - 1)}" offset="0 1 1 0"/>
			<foldFlags>0</foldFlags>
			<baseFlags>16</baseFlags>
			<parameter name="Properties" id="1" flags="8589938704"/>
			<parameter name="Object" id="2" flags="8589938704">
				<parameter name="Options" id="103" flags="8589938688"/>
				<parameter name="Hidden" id="102" flags="8589934608" default="0" value="1"/>
				<parameter name="Snapshots" id="101" flags="8589938706"/>
				<parameter name="Widget" id="100" flags="8589934608" default="1" value="1"/>
			</parameter>
		</scenenode>
		<flags>0</flags>
		<timing in="0 1 1 0" out="{t(n - 1)}" offset="0 1 1 0"/>
		<foldFlags>0</foldFlags>
		<baseFlags>16</baseFlags>
		<parameter name="Properties" id="1" flags="8589938704"/>
		<parameter name="Object" id="2" flags="8589938704"/>
	</scenenode>
	<layer name="{name}" id="{group_id}">
		{''.join(nodes)}
		<aspectRatio>1</aspectRatio>
		<flags>0</flags>
		<timing in="0 1 1 0" out="{t(n - 1)}" offset="0 1 1 0"/>
		<foldFlags>0</foldFlags>
		<baseFlags>524304</baseFlags>
		<parameter name="Properties" id="1" flags="8589938704"/>
		<parameter name="Object" id="2" flags="8589938704">
			<parameter name="Fixed Width" id="302" flags="12884901908" default="{self.W}" value="{self.W}"/>
			<parameter name="Fixed Height" id="303" flags="12884901908" default="{self.H}" value="{self.H}"/>
			<parameter name="Flatten" id="311" flags="8589934610" default="0" value="0"/>
			<parameter name="Layer Order" id="305" flags="8589934610" default="0" value="0"/>
		</parameter>
	</layer>
	{''.join(footage)}
</scene>
'''
