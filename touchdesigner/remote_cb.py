# PHONE REMOTE - Web Server DAT callbacks (remote_cb, synced to this file)
# Serves Visuals/web and talks to the page over a WebSocket.
import json, os, time

WEB = os.path.join(project.folder, 'web')
MIME = {'.html': 'text/html; charset=utf-8', '.js': 'application/javascript', '.css': 'text/css',
        '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json',
        '.webmanifest': 'application/manifest+json', '.ico': 'image/x-icon'}
CLIENTS = set()
SEEN = {}            # relay DAT name -> last time a phone talked through it
LAST = {'pars': None, 'L': None, 'b': None, 'n': 0}
LIVE = {'t': time.perf_counter(), 'f': absTime.frame, 'fps': 60.0}

# name, label, min, max, step, group
MSLOT_SLIDERS = []                                       # media layers 1-6: one set each (phone groups m<n>crop / key / obj / fr / op)
for _i in range(1, 7):
    _m = 'M%d' % _i
    MSLOT_SLIDERS += [(_m + 'cropl', 'Crop left', 0, 0.45, 0.01, 'm%dcrop' % _i), (_m + 'cropr', 'Crop right', 0, 0.45, 0.01, 'm%dcrop' % _i),
                      (_m + 'cropt', 'Crop top', 0, 0.45, 0.01, 'm%dcrop' % _i), (_m + 'cropb', 'Crop bottom', 0, 0.45, 0.01, 'm%dcrop' % _i),
                      (_m + 'keytol', 'Remove more screen', 0, 1, 0.01, 'm%dkey' % _i), (_m + 'keysoft', 'Edge softness', 0, 1, 0.01, 'm%dkey' % _i),
                      (_m + 'keyspill', 'Remove green / blue tint', 0, 1, 0.01, 'm%dkey' % _i), (_m + 'keyshrink', 'Shrink edges', 0, 4, 0.05, 'm%dkey' % _i),
                      (_m + 'objx', 'Left / right', -3, 3, 0.01, 'm%dobj' % _i), (_m + 'objy', 'Up / down', -2, 2, 0.01, 'm%dobj' % _i),
                      (_m + 'objz', 'Depth (back / front)', -4, 4, 0.05, 'm%dobj' % _i), (_m + 'objscale', 'Size', 0.2, 3, 0.01, 'm%dobj' % _i),
                      (_m + 'objturn', 'Turn', -180, 180, 1, 'm%dobj' % _i), (_m + 'objtilt', 'Tilt', -90, 90, 1, 'm%dobj' % _i),
                      (_m + 'mspeed', 'Spin speed (°/s)', 0, 720, 1, 'm%dmot' % _i), (_m + 'mamt', 'Amount', 0, 2, 0.01, 'm%dmot' % _i),
                      (_m + 'fzoom', 'Zoom', 0.2, 4, 0.01, 'm%dfr' % _i), (_m + 'fx', 'Left / right', -1, 1, 0.005, 'm%dfr' % _i),
                      (_m + 'fy', 'Up / down', -1, 1, 0.005, 'm%dfr' % _i), (_m + 'frot', 'Rotate', -180, 180, 1, 'm%dfr' % _i),
                      (_m + 'alpha', 'Opacity', 0, 1, 0.01, 'm%dop' % _i), (_m + 'op', 'Brightness', 0, 2, 0.01, 'm%dop' % _i), (_m + 'contrast', 'Contrast', 0, 2, 0.01, 'm%dop' % _i),
                      (_m + 'speed', 'Speed', 0, 4, 0.05, 'm%dplay' % _i), (_m + 'trimin', 'Start', 0, 1, 0.005, 'm%dplay' % _i),
                      (_m + 'trimout', 'End', 0, 1, 0.005, 'm%dplay' % _i),
                      (_m + 'nzscale', 'Size of the pattern', 0.3, 20, 0.05, 'm%dnz' % _i), (_m + 'nzspeed', 'Speed', 0, 10, 0.01, 'm%dnz' % _i),
                      (_m + 'nzdetail', 'Detail', 1, 8, 1, 'm%dnz' % _i), (_m + 'nzwarp', 'Swirl', 0, 2, 0.01, 'm%dnz' % _i),
                      (_m + 'nzcontrast', 'Colour sharpness', 0.2, 4, 0.01, 'm%dnz' % _i), (_m + 'nzdir', 'Direction', 0, 360, 1, 'm%dnz' % _i),
                      (_m + 'nzreact', 'Reacts to music', 0, 2, 0.01, 'm%dnz' % _i), (_m + 'nzbright', 'Brightness', 0, 2, 0.01, 'm%dnz' % _i),
                      (_m + 'nzsteps', 'Flat bands (0 = smooth)', 0, 12, 1, 'm%dnz' % _i), (_m + 'nzseed', 'Variation', 0, 100, 1, 'm%dnz' % _i),
                      (_m + 'nzarough', 'Roughness (ragged bottom)', 0, 1, 0.01, 'm%dnz' % _i), (_m + 'nzaglow', 'Bottom glow', 0, 2, 0.01, 'm%dnz' % _i),
                      (_m + 'nzafade', 'Ray height (fade up)', 0.2, 2.5, 0.01, 'm%dnz' % _i), (_m + 'nzarays', 'Ray thinness', 0.3, 3, 0.01, 'm%dnz' % _i),
                      (_m + 'nzastars', 'Stars', 0, 1, 0.01, 'm%dnz' % _i), (_m + 'nzasoft', 'Bottom softness', 0, 1, 0.01, 'm%dnz' % _i),
                      (_m + 'nzasway', 'Angle sway (how much)', 0, 2, 0.01, 'm%dnz' % _i), (_m + 'nzaswsp', 'Angle sway speed', 0, 10, 0.05, 'm%dnz' % _i),
                      (_m + 'nzacloud', 'Clouds (0 = none)', 0, 1, 0.01, 'm%dnz' % _i), (_m + 'nzacop', 'Cloud opacity', 0, 1, 0.01, 'm%dnz' % _i),
                      (_m + 'nzacsz', 'Cloud size', 0.2, 4, 0.01, 'm%dnz' % _i), (_m + 'nzacsp', 'Cloud movement', 0, 3, 0.01, 'm%dnz' % _i),
                      (_m + 'nzasky', 'Sky rotation (1 = real Earth)', 0, 50, 0.1, 'm%dnz' % _i),
                      (_m + 'nzapersp', 'Perspective (angle of the rays)', 0, 1, 0.01, 'm%dnz' % _i), (_m + 'nzalean', 'Light from (left ↔ right)', -1, 1, 0.01, 'm%dnz' % _i), (_m + 'nzacurve', 'Ray curve (bend as they rise)', -1.5, 1.5, 0.01, 'm%dnz' % _i),
                      (_m + 'nzamoon', 'Moon (0 = never)', 0, 1.5, 0.01, 'm%dnz' % _i), (_m + 'nzamevery', 'Moon comes every (minutes)', 5, 180, 1, 'm%dnz' % _i),
                      (_m + 'nzamstay', 'Moon stays (minutes)', 1, 60, 1, 'm%dnz' % _i), (_m + 'nzamsize', 'Moon size', 0.3, 3, 0.01, 'm%dnz' % _i),
                      (_m + 'rang', 'Gradient angle', 0, 360, 1, 'm%drc' % _i), (_m + 'rstripes', 'Stripes', 2, 40, 1, 'm%drc' % _i),
                      (_m + 'rflow', 'Flow (moves the colours)', 0, 2, 0.01, 'm%drc' % _i), (_m + 'rbeat', 'Flash on the beat', 0, 1, 0.01, 'm%drc' % _i),
                      (_m + 'rw', 'Width', 0.02, 1, 0.005, 'm%drs' % _i), (_m + 'rh', 'Height', 0.02, 1, 0.005, 'm%drs' % _i),
                      (_m + 'rround', 'Round corners', 0, 1, 0.01, 'm%drs' % _i), (_m + 'rline', 'Outline only (0 = filled)', 0, 1, 0.01, 'm%drs' % _i),
                      (_m + 'rsoft', 'Soft edge', 0, 1, 0.01, 'm%drs' % _i),
                      (_m + 'thick', 'Thickness (0 = flat)', 0, 1, 0.01, 'm%dthick' % _i), (_m + 'edge', 'Darker sides', 0, 1, 0.01, 'm%dthick' % _i),
                      (_m + 'cnt', 'How many', 2, 400, 1, 'm%dclone' % _i), (_m + 'lsp', 'Spacing', 0.2, 3, 0.01, 'm%dclone' % _i),
                      (_m + 'lspin', 'Turn the whole layout (°/s)', -90, 90, 1, 'm%dclone' % _i), (_m + 'lwave', 'Float (wave)', 0, 1, 0.01, 'm%dclone' % _i),
                      (_m + 'lturn', 'Rock left / right', 0, 1, 0.01, 'm%dclone' % _i),
                      (_m + 'csz', 'Copy size', 0.2, 3, 0.01, 'm%dclone' % _i), (_m + 'lzoom', 'Layout size (fill the screen)', 0.3, 4, 0.01, 'm%dclone' % _i),
                      (_m + 'gcols', 'Columns (0 = fit the screen)', 0, 40, 1, 'm%dclone' % _i), (_m + 'gbrick', 'Brick offset (every other row)', 0, 1, 0.01, 'm%dclone' % _i),
                      (_m + 'lscx', 'Slide left ← → right', -2, 2, 0.01, 'm%dslide' % _i), (_m + 'lscy', 'Slide down ↓ ↑ up', -2, 2, 0.01, 'm%dslide' % _i),
                      (_m + 'cspin', 'Spin each one (°/s)', -720, 720, 1, 'm%dcspin' % _i), (_m + 'cstag', 'Out of step', 0, 1, 0.01, 'm%dcspin' % _i),
                      (_m + 'aspd', 'Speed', 0, 3, 0.01, 'm%danim' % _i), (_m + 'aamt', 'How much', 0, 1, 0.01, 'm%danim' % _i), (_m + 'atile', 'Copies across', 1, 10, 1, 'm%danim' % _i), (_m + 'agap', 'Gap between repeats', 0, 2, 0.01, 'm%danim' % _i), (_m + 'ablend', 'Blend the edges (no seam)', 0, 0.45, 0.01, 'm%danim' % _i)]
SLIDERS = MSLOT_SLIDERS + [
    ('Fadetime', 'Blackout fade', 0, 3, 0.05, 'master'),
    ('Autofade', 'Autopilot transition', 0, 600, 0.1, 'apfade'),     # set by the phone's transition buttons
    ('Swapfade', 'Linked layer switch', 0, 3, 0.05, 'swapfade'),    # 0 = instant cut; set by the phone's link menu
    # projector output (OUTPUT tab); corners are dragged on the phone's keystone pad
    ('Kstlx', 'Top-left x', -0.5, 0.5, 0.001, 'kscorner'), ('Kstly', 'Top-left y', -0.5, 0.5, 0.001, 'kscorner'),
    ('Kstrx', 'Top-right x', -0.5, 0.5, 0.001, 'kscorner'), ('Kstry', 'Top-right y', -0.5, 0.5, 0.001, 'kscorner'),
    ('Ksblx', 'Bottom-left x', -0.5, 0.5, 0.001, 'kscorner'), ('Ksbly', 'Bottom-left y', -0.5, 0.5, 0.001, 'kscorner'),
    ('Ksbrx', 'Bottom-right x', -0.5, 0.5, 0.001, 'kscorner'), ('Ksbry', 'Bottom-right y', -0.5, 0.5, 0.001, 'kscorner'),
    ('Kszoom', 'Size', 0.3, 2, 0.005, 'proj'), ('Ksx', 'Move left / right', -1, 1, 0.002, 'proj'), ('Ksy', 'Move down / up', -1, 1, 0.002, 'proj'),
    ('Ksrot', 'Rotate (°)', -45, 45, 0.1, 'proj'), ('Ksfeather', 'Soft edges', 0, 0.2, 0.002, 'proj'),
    ('Ksbright', 'Brightness', 0, 2, 0.01, 'projlook'), ('Kslift', 'Black level', 0, 0.2, 0.002, 'projlook'), ('Ksgamma', 'Gamma', 0.5, 2, 0.01, 'projlook'),
    ('Autotime', 'Autopilot: new preset every (s)', 5, 300, 5, 'master'),
    ('Reactivity', 'Reactivity', 0, 2, 0.01, 'audio'),
    ('Gain', 'Input gain', 0, 4, 0.01, 'audio'),
    ('Gate', 'Noise gate dB', -90, -20, 1, 'audio'),
    ('Range', 'Dynamic range dB', 10, 60, 1, 'audio'),
    ('Smoothing', 'Smoothing', 0, 0.95, 0.01, 'audio'),
    ('Beatsense', 'Beat sensitivity', 0, 1, 0.01, 'beat'),
    ('Beatfeel', 'Beat feel (punchy - smooth)', 0, 1, 0.01, 'beat'),
    ('Safety', 'Flash safety', 0, 1, 0.01, 'beat'),
    ('Modeltrans', 'Transition time (s)', 0, 4, 0.05, 'model'),
    ('Textamount', 'Amount', 0, 1, 0.01, 'text'),
    ('Textsize', 'Size', 0.3, 2.5, 0.01, 'text'),
    ('Textglow', 'Glow', 0, 1.5, 0.01, 'text'),
    ('Textspeed', 'Speed', 0, 3, 0.01, 'text'),
    ('Textreact', 'Beat reaction', 0, 2, 0.01, 'text'),
    ('T2amount', 'Amount', 0, 1, 0.01, 'text2'), ('T2size', 'Size', 0.3, 2.5, 0.01, 'text2'), ('T2glow', 'Glow', 0, 1.5, 0.01, 'text2'), ('T2speed', 'Speed', 0, 3, 0.01, 'text2'), ('T2react', 'Beat reaction', 0, 2, 0.01, 'text2'),
    ('Textx', 'Left / right', -1, 1, 0.01, 'textpos'), ('Texty', 'Down / up', -1, 1, 0.01, 'textpos'),
    ('T2x', 'Left / right', -1, 1, 0.01, 'text2pos'), ('T2y', 'Down / up', -1, 1, 0.01, 'text2pos'),
    ('T3x', 'Left / right', -1, 1, 0.01, 'text3pos'), ('T3y', 'Down / up', -1, 1, 0.01, 'text3pos'),
    *[(pre + k, lab, lo, hi, st, grp + str(n)) for n, pre in ((1, 'Text'), (2, 'T2'), (3, 'T3'))
      for k, lab, lo, hi, st, grp in (('letter', 'Letter spacing', -0.3, 1.5, 0.01, 'ttype'), ('word', 'Word spacing', 0, 4, 0.5, 'ttype'),
                                      ('line', 'Line height', 0.5, 3, 0.01, 'ttype'), ('ctilt', 'Crawl tilt', 0.05, 0.92, 0.01, 'tcrawl'),
                                      ('cspeed', 'Crawl speed', 0, 3, 0.01, 'tcrawl'))],
    ('Textdepth', 'Depth (back / front)', -4, 4, 0.05, 'tobj1'), ('Textoscale', 'Size', 0.2, 3, 0.01, 'tobj1'), ('Textoturn', 'Turn', -180, 180, 1, 'tobj1'), ('Textotilt', 'Tilt', -90, 90, 1, 'tobj1'),
    ('T2depth', 'Depth (back / front)', -4, 4, 0.05, 'tobj2'), ('T2oscale', 'Size', 0.2, 3, 0.01, 'tobj2'), ('T2oturn', 'Turn', -180, 180, 1, 'tobj2'), ('T2otilt', 'Tilt', -90, 90, 1, 'tobj2'),
    ('T3depth', 'Depth (back / front)', -4, 4, 0.05, 'tobj3'), ('T3oscale', 'Size', 0.2, 3, 0.01, 'tobj3'), ('T3oturn', 'Turn', -180, 180, 1, 'tobj3'), ('T3otilt', 'Tilt', -90, 90, 1, 'tobj3'),
    ('Textmspeed', 'Spin speed (°/s)', 0, 180, 1, 'tmot1'), ('Textmamt', 'Amount', 0, 2, 0.01, 'tmot1'),
    ('T2mspeed', 'Spin speed (°/s)', 0, 180, 1, 'tmot2'), ('T2mamt', 'Amount', 0, 2, 0.01, 'tmot2'),
    ('T3mspeed', 'Spin speed (°/s)', 0, 180, 1, 'tmot3'), ('T3mamt', 'Amount', 0, 2, 0.01, 'tmot3'),
    ('Modelx', 'Left / right', -3, 3, 0.01, 'mobj'), ('Modely', 'Up / down', -2, 2, 0.01, 'mobj'), ('Modelz', 'Depth (back / front)', -4, 4, 0.05, 'mobj'),
    ('Beatpulse', 'Beat pulse (bigger on the beat)', 0, 0.6, 0.01, 'mobj'), ('Pulsedecay', 'Pulse falls back in (s)', 0.05, 1.5, 0.01, 'mobj'),
    ('Modelscale', 'Size', 0.2, 3, 0.01, 'mobj'), ('Modelturn', 'Turn', -180, 180, 1, 'mobj'), ('Modeltilt', 'Tilt', -90, 90, 1, 'mobj'),
    ('T3amount', 'Amount', 0, 1, 0.01, 'text3'), ('T3size', 'Size', 0.3, 2.5, 0.01, 'text3'), ('T3glow', 'Glow', 0, 1.5, 0.01, 'text3'), ('T3speed', 'Speed', 0, 3, 0.01, 'text3'), ('T3react', 'Beat reaction', 0, 2, 0.01, 'text3'),
    ('Allspeed', 'Speed', 0, 3, 0.01, 'master'),                # the whole visual: videos, 3D, animations, moving effects, noise
    ('Motion3d', '3D speed (all 3D movement)', 0, 2, 0.01, 'motion'),
] + [('Sf%d%s' % (_n, _k), _l, _a, _b, _s, ('sfmap%d' if _k in ('bright', 'soft', 'hue', 'px', 'py', 'zoom', 'rot', 'asp') else 'sfc%d') % _n) for _n in (1, 2, 3) for _k, _l, _a, _b, _s in
     [('px', 'Picture left / right', -1, 1, 0.005), ('py', 'Picture down / up', -1, 1, 0.005), ('zoom', 'Picture size', 0.25, 3, 0.01), ('asp', 'Picture shape: tall ↔ wide', 0.3, 3, 0.01), ('rot', 'Picture turn', -180, 180, 1), ('hue', 'Colour shift', 0, 1, 0.01), ('bright', 'Brightness', 0, 1.5, 0.01), ('soft', 'Soft edges', 0, 1, 0.01)] + [(c + xy, c + xy, -0.5, 1.5, 0.001) for c in 'abcd' for xy in 'xy']] + [

    ('Speed', 'Spin speed', -180, 180, 1, 'motion'),
    ('Spinboost', 'Bass spin boost', 0, 300, 1, 'motion'),
    ('Tilt', 'Model tilt', -60, 60, 1, 'motion'),
    ('Axtilt', 'Spin axis: forward / back (FREE)', -90, 90, 1, 'motion'), ('Axlean', 'Spin axis: left / right (FREE)', -90, 90, 1, 'motion'),
    ('Angle', 'Model angle', -180, 180, 1, 'motion'),
    ('Distance', 'Distance', 0.5, 15, 0.05, 'camera'),
    ('Elevation', 'Elevation', -85, 85, 1, 'camera'),
    ('Orbitspeed', 'Camera circles the scene (°/s)', -120, 120, 1, 'camera'),
    ('Fov', 'Lens (FOV)', 10, 120, 1, 'camera'),
    ('Roll', 'Roll', -180, 180, 1, 'camera'),
    ('Shake', 'Handheld shake', 0, 2, 0.01, 'camera'),
    ('Orbitsway', 'Camera sways around', 0, 90, 1, 'move'),
    ('Elevsway', 'Elevation sway', 0, 60, 1, 'move'),
    ('Distsway', 'Push / pull', 0, 5, 0.05, 'move'),
    ('Rollsway', 'Roll sway', 0, 45, 1, 'move'),
    ('Swayspeed', 'Sway speed', 0, 4, 0.01, 'move'),
    ('Audiocam', 'Audio > camera', 0, 3, 0.01, 'kick'),
    ('Punch', 'Kick push-in', 0, 1.5, 0.01, 'kick'),
    ('Kickjolt', 'Kick jolt', 0, 30, 0.5, 'kick'),
    ('Transition', 'Saved view glide (s)', 0, 5, 0.05, 'move'),
    ('Response', 'Response (s)', 0, 1, 0.01, 'move'),
    ('Inertia', 'Flick inertia', 0, 0.99, 0.01, 'move'),
    ('Gridcount', 'Copies per side', 1, 9, 1, 'grid'),
    ('Griddepth', 'Depth layers', 1, 4, 1, 'grid'),
    ('Gridspace', 'Spacing', 1, 6, 0.05, 'grid'),
    ('Gridwave', 'Bass wave', 0, 3, 0.01, 'grid'),
    ('Gridstagger', 'Spin offset', 0, 180, 1, 'grid'),
    ('Monitorvol', 'Headphone volume', 0, 1.5, 0.01, 'audio'),
    ('Cammix', 'Camera amount', 0, 1, 0.01, 'camfeed'),
    ('Clipspeed', 'Clip speed', 0.25, 2, 0.05, 'clip'),
    ('Drawmix', 'Drawing brightness', 0, 1.5, 0.01, 'draw'),
    ('Motionamt', 'Motion amount', 0, 2, 0.01, 'motion2'),
    ('Animspeed', 'Animation speed', 0, 3, 0.01, 'anim'),
    ('Animbeat', 'Speed-up on the beat', 0, 2, 0.01, 'anim'),
    ('Fcamzoom', 'Zoom', 0.2, 4, 0.01, 'frcam'), ('Fcamx', 'Left / right', -1, 1, 0.005, 'frcam'), ('Fcamy', 'Up / down', -1, 1, 0.005, 'frcam'), ('Fcamrot', 'Rotate', -180, 180, 1, 'frcam'),
    ('Fdrawzoom', 'Zoom', 0.2, 4, 0.01, 'frdraw'), ('Fdrawx', 'Left / right', -1, 1, 0.005, 'frdraw'), ('Fdrawy', 'Up / down', -1, 1, 0.005, 'frdraw'), ('Fdrawrot', 'Rotate', -180, 180, 1, 'frdraw'),
    ('Fxfade', 'Effect fade', 0, 600, 0.05, 'fxfade'), ('Allalpha', 'Opacity', 0, 1, 0.01, 'opall'), ('Master', 'Brightness', 0, 1.5, 0.01, 'opall'), ('Allcontrast', 'Contrast', 0, 2, 0.01, 'opall'), ('Alphamodel', 'Opacity', 0, 1, 0.01, 'opmodel'), ('Opmodel', 'Brightness', 0, 2, 0.01, 'opmodel'), ('Contrastmodel', 'Contrast', 0, 2, 0.01, 'opmodel'),
    ('Opcamera', 'Brightness', 0, 1.5, 0.01, 'opcamera'),
    ('Alphadraw', 'Opacity', 0, 1, 0.01, 'opdraw'), ('Opdraw', 'Brightness', 0, 2, 0.01, 'opdraw'), ('Contrastdraw', 'Contrast', 0, 2, 0.01, 'opdraw'),
]
TOGGLES = ['Mapon', 'Maptest', 'Sf1on', 'Sf2on', 'Sf3on', 'Nobeat', 'Trreplay', 'Textcrawl', 'T2crawl', 'T3crawl'] + ['M%d%s' % (i, n) for i in range(1, 7) for n in ('on', 'vis', 'keyon', 'mrev', 'fit', 'cueon', 'mirror', 'flip', 'bounce')] + ['Textmrev', 'T2mrev', 'T3mrev'] + [ 'Autopilot', 'Autospin', 'Spinrev', 'Blackout', 'Showlabel', 'Texton', 'T2on', 'T3on', 'Monitor', 'Cammirror', 'Textpin', 'Statue', 'Clipbounce', 'Drawon', 'Ksflipx', 'Ksflipy', 'Projwin', 'Aplost', 'Automic']
TEXTMENUS = ['Maptop', 'Sf1src', 'Sf2src', 'Sf3src', 'Sf1look', 'Sf2look', 'Sf3look', 'Sf1col', 'Sf2col', 'Sf3col'] + ['M%d%s' % (i, n) for i in range(1, 7) for n in ('kind', 'file', 'mode', 'keycolor', 'keyhex', 'motion', 'maxis', 'name', 'nztype', 'nzcmode', 'nzc1', 'nzc2', 'nzc3', 'blend', 'rcol', 'rcol2', 'rfill', 'lay', 'caxis', 'pat', 'file2', 'file3', 'file4', 'file5', 'file6', 'file7', 'file8', 'anim', 'adir', 'cues')] + ['Textmotion', 'Textmaxis', 'T2motion', 'T2maxis', 'T3motion', 'T3maxis', 'Textname', 'T2name', 'T3name', 'Modelname'] + ['Spinaxis', 'Layerorder', 'Links', 'Textstr', 'Textmode', 'Textlayout', 'Textanim', 'Textfont', 'Textcolor', 'Textdir', 'Textadir', 'Textspace'] + ['T%d%s' % (n, k) for n in (2, 3) for k in ('str', 'mode', 'layout', 'anim', 'font', 'color', 'dir', 'adir', 'space')] + ['Textalign', 'T2align', 'T3align', 'Textfill', 'T2fill', 'T3fill', 'Textblend', 'T2blend', 'T3blend'] + ['Camsrc', 'Clipstate', 'Camfit', 'Motion', 'Kstest', 'Projmon', 'Automode', 'Noreact', 'Modelblend', 'Drawblend', 'Transtyle']
ALLOWED = set(s[0] for s in SLIDERS) | set(TOGGLES) | {'Model', 'Height', 'Pan', 'Orbit', 'Scene', 'Modelstyle'} | set(TEXTMENUS) | set('M%dnzamoff' % i for i in range(1, 7))   # MOON NOW

def _C(): return op('/project1/CONTROLS')
def _E(): return op('/project1/fx_engine').module

# ---------------------------------------------------------------- phone camera frames
# JPEG frames published by the phone page to <base>/cam. Only accepted while the camera
# source is switched on (which needs an unlocked phone), decoded here, shown by /project1/phonecam.
CAMF = {'img': None, 'new': False, 't': 0.0, 'n': 0, 'bad': 0}
# ---------------------------------------------------------------- clip library
# Every recording is kept: td/clips/<id>.mjpg (the JPEG frames back to back) + <id>.json (frame sizes,
# arrival times, a small picture). Frames load from disk the first time a clip is played.
CLIPDIR = os.path.join(project.folder, 'td', 'clips')
CLIP_MAX = 60.0
CLIPS = {}                                   # id -> {'times', 'sizes', 'thumb', 'dur', 'frames' (None until played)}
REC = {'frames': [], 'times': []}
CLIP = {'id': None, 't0': 0.0, 'last': -1}

def jpegToRGBA(payload):
    import cv2, numpy as np
    img = cv2.imdecode(np.frombuffer(payload, np.uint8), cv2.IMREAD_COLOR)
    if img is None or img.shape[0] > 1080 or img.shape[1] > 1920: return None
    return np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGBA)[::-1])

def _clipScan():
    if CLIPS: return
    try:
        for fn in sorted(os.listdir(CLIPDIR)):
            if fn.endswith('.json'):
                try:
                    with open(os.path.join(CLIPDIR, fn)) as fh: m = json.load(fh)
                    CLIPS[fn[:-5]] = {'times': m['times'], 'sizes': m['sizes'], 'thumb': m.get('thumb', ''), 'dur': m['times'][-1], 'frames': None}
                except Exception as e:
                    print('clip skipped', fn, e)
    except FileNotFoundError:
        pass

def clipList():
    _clipScan()
    return [{'id': k, 'dur': round(v['dur'], 1), 'thumb': v['thumb']} for k, v in sorted(CLIPS.items())]

def fxpMsg():
    return {'t': 'fxps', 'v': [{'name': p['name'], 'on': [k for k, v in p['layers'].items() if v[0]]} for p in _E().fxList()]}

def clipsMsg():
    if CAMERA_REMOVED: return {'t': 'clips', 'v': [], 'cur': None}
    playing = CLIP['id'] if _C().par.Clipstate.eval() == 'loop' else None
    return {'t': 'clips', 'v': clipList(), 'cur': playing}

CAMERA_REMOVED = True        # phone camera + clips removed for privacy: frames are thrown away unread

def camFrame(payload):
    if CAMERA_REMOVED: return
    payload = streamCheck(payload)
    if payload is None: return
    C = _C()
    state = C.par.Clipstate.eval()
    if C.par.Camsrc.eval() == 'off' and state != 'rec': return
    if not isinstance(payload, (bytes, bytearray)) or len(payload) < 200 or len(payload) > 400000: return
    if state == 'loop': return                                   # a clip owns the picture now
    try:
        img = jpegToRGBA(payload)
        if img is None: CAMF['bad'] += 1; return
        now = time.perf_counter()
        if state == 'rec':
            REC['frames'].append(bytes(payload)); REC['times'].append(now)
            C.par.Cliplen = round(now - REC['times'][0], 1)
            if now - REC['times'][0] >= CLIP_MAX: clipStop(); _all(clipsMsg())
        CAMF['img'] = img; CAMF['new'] = True; CAMF['t'] = now; CAMF['n'] += 1
    except Exception:
        CAMF['bad'] += 1

# ---------------------------------------------------------------- doodles / shapes drawn on the phone
DRAWF = {'img': None, 'new': False, 't': 0.0}              # (old single drawing - kept so older code never breaks)
DRAWS = {}                                                  # media layer -> {'img': RGBA, 'new'} for layers of kind 'draw'

def drawRGBA(bgr):
    """Phone drawings are colour on black: black becomes see-through, colours keep full strength."""
    import numpy as np, cv2
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
    a = rgb.max(axis=2, keepdims=True)
    col = np.where(a > 0, rgb * 255.0 / np.maximum(a, 1.0), 0)
    return np.concatenate([col, a], axis=2).clip(0, 255).astype(np.uint8)

def drawImgMsg(slot):
    """A drawing layer's picture for the phone's drawing pad (colour on black PNG, the way the pad draws)."""
    m = {'t': 'drawimg', 'slot': slot, 'img': None}
    img = (DRAWS.get(slot) or {}).get('img')
    if img is None: return m
    try:
        import cv2, numpy as np, base64
        a = img[::-1].astype(np.float32); rgb = a[..., :3] * (a[..., 3:4] / 255.0)
        bgr = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        if bgr.shape[1] != 1280: bgr = cv2.resize(bgr, (1280, 720), interpolation=cv2.INTER_AREA)
        ok, buf = cv2.imencode('.png', bgr)
        if ok: m['img'] = base64.b64encode(buf.tobytes()).decode('ascii')
    except Exception as e: print('drawing for the pad failed', e)
    return m
def drawTell():
    C = _C()
    for i in range(1, 7):
        if C.par['M%don' % i].eval() and C.par['M%dkind' % i].eval() == 'draw': _all(drawImgMsg(i))
def drawFrame(payload):
    """The phone sends its whole drawing as a PNG whenever it changes (black = empty). Only while Draw is on."""
    payload = streamCheck(payload)
    if payload is None or not isinstance(payload, (bytes, bytearray)) or len(payload) < 60 or len(payload) > 1500000: return
    C = _C()
    if payload[0] != 0x89 and 1 <= payload[0] <= 6: slot, payload = payload[0], payload[1:]     # first byte = which drawing layer
    else: slot = next((i for i in range(1, 7) if C.par['M%don' % i].eval() and C.par['M%dkind' % i].eval() == 'draw'), 0)
    if not slot or not C.par['M%don' % slot].eval() or C.par['M%dkind' % slot].eval() != 'draw': return
    try:
        import cv2, numpy as np
        img = cv2.imdecode(np.frombuffer(payload, np.uint8), cv2.IMREAD_COLOR)
        if img is None or img.shape[0] > 1080 or img.shape[1] > 1920: return
        DRAWS[slot] = {'img': np.ascontiguousarray(drawRGBA(img)[::-1]), 'new': True, 't': time.perf_counter()}
        MLOG.append((time.strftime('%H:%M:%S'), {'t': 'drawframe', 'slot': slot, 'ink': int((img.max(axis=2) > 8).sum())})); del MLOG[:-60]
    except Exception as e:
        print('draw frame failed', e)

# ---------------------------------------------------------------- media library (images + videos)
# Drop files into <project>/media on the laptop, or send images from the phone (saved in media/uploads).
# Phones only ever pick files from this list by id - never a path.
MEDIADIR = os.path.join(project.folder, 'media')
MEDIA_THUMBS = os.path.join(project.folder, 'td', 'mediathumbs')
IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tif', '.tiff')
VID_EXT = ('.mp4', '.mov', '.m4v', '.webm', '.avi', '.mkv', '.gif')
VIDEODIR = os.path.join(project.folder, 'videos')       # your own clip library: shows up in the phone's Media list
UPLOADS = {}

def _mediaFiles():
    out = []
    for root, pre in ((MEDIADIR, ''), (VIDEODIR, 'videos/')):
        for dp, dn, fn in os.walk(root):
            for n in fn:
                ext = os.path.splitext(n)[1].lower()
                if (ext in IMG_EXT or ext in VID_EXT) and '.part.' not in n:
                    full = os.path.join(dp, n)
                    out.append((pre + os.path.relpath(full, root).replace('\\', '/'), full, 'video' if ext in VID_EXT else 'image'))
    return sorted(out, key=lambda x: os.path.getmtime(x[1]))

def _asciiPath(p):
    """OpenCV on Windows can't open names with letters like č ć đ š ž: use the short 8.3 name instead."""
    try:
        p.encode('ascii'); return p
    except UnicodeEncodeError: pass
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(1024)
        if ctypes.windll.kernel32.GetShortPathNameW(p, buf, 1024): return buf.value
    except Exception: pass
    return p

def _tdGrab(full):
    """A frame read by a hidden Movie File In TOP (handles any name and format TouchDesigner can play)."""
    try:
        import numpy as np, cv2
        g = op('/project1/thumb_grab') or op('/project1').create(moviefileinTOP, 'thumb_grab')
        g.par.play = False; g.par.file = full; g.par.indexunit = 'fraction'; g.par.index = 0.2
        g.cook(force=True)
        a = g.numpyArray(delayed=False)
        g.par.file = ''
        if a is None or a.size == 0 or g.width < 8: return None
        a = (np.clip(a[::-1, :, :3], 0, 1) * 255).astype(np.uint8)
        return cv2.cvtColor(a, cv2.COLOR_RGB2BGR)
    except Exception as e:
        print('thumb grab failed', full, e); return None

GIFQ = {'q': [], 'busy': False}
def _gifQueue(rel, full, tp):
    if any(x[0] == rel for x in GIFQ['q']): return
    GIFQ['q'].append((rel, full, tp))
    if not GIFQ['busy']: GIFQ['busy'] = True; run("op('/project1/remote_cb').module._gifBatch()", delayFrames=2)

def _gifBatch():
    """Load up to 24 GIFs at once in hidden Movie File In TOPs; read them back a moment later (_gifCollect)."""
    P = op('/project1'); job = GIFQ['q'][:24]; GIFQ['q'] = GIFQ['q'][24:]
    for k, (rel, full, tp) in enumerate(job):
        t = P.op('gth%d' % k) or P.create(moviefileinTOP, 'gth%d' % k); t.nodeX = -2400; t.nodeY = -2400 - k * 120
        t.par.play = True; t.par.file = full                   # paused GIFs never decode a frame here, so let them play
    GIFQ['job'] = job
    run("op('/project1/remote_cb').module._gifCollect()", delayFrames=30)

def _gifCollect():
    import numpy as np, cv2, base64
    P = op('/project1')
    for k, (rel, full, tp) in enumerate(GIFQ.get('job') or []):
        t = P.op('gth%d' % k)
        try:
            a = t.numpyArray()
            if a is not None and a.size and t.width >= 4:
                a = np.clip(a[::-1], 0, 1); al = a[:, :, 3:4]; bg = np.array([46, 34, 38], dtype=np.float32) / 255.0    # see-through parts on dark grey (BGR)
                im = ((a[:, :, 2::-1] * al + bg * (1 - al)) * 255).astype(np.uint8)
                h, w = im.shape[:2]; s = 192.0 / max(w, h)
                cv2.imwrite(tp, cv2.resize(im, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_NEAREST), [cv2.IMWRITE_JPEG_QUALITY, 85])
                _all({'t': 'mthumb', 'id': rel, 'img': base64.b64encode(open(tp, 'rb').read()).decode('ascii')})
        except Exception as e: print('gif thumb failed', rel, e)
        if t is not None: t.destroy()
    GIFQ['job'] = []
    if GIFQ['q']: run("op('/project1/remote_cb').module._gifBatch()", delayFrames=2)
    else: GIFQ['busy'] = False

def _mediaThumb(rel, full, kind):
    import cv2, base64, hashlib
    os.makedirs(MEDIA_THUMBS, exist_ok=True)
    gif = str(full).lower().endswith('.gif')
    key = hashlib.sha1((rel + str(os.path.getmtime(full)) + ('gif4' if gif else '')).encode()).hexdigest()[:16]
    tp = os.path.join(MEDIA_THUMBS, key + '.jpg')
    if gif and not os.path.exists(tp):                          # GIF: decoded by TouchDesigner a few frames later, then sent on its own
        _gifQueue(rel, full, tp); return ''
    if not os.path.exists(tp):
        im = None
        try:
            if kind == 'video':
                cap = cv2.VideoCapture(_asciiPath(full)); n = cap.get(cv2.CAP_PROP_FRAME_COUNT)
                if n > 10: cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * 0.2))
                ok, im = cap.read(); cap.release()
            else:
                im = cv2.imread(full)
        except Exception as e:
            print('media thumb failed', rel, e)
        if im is None:                                           # GIFs and odd files: try Pillow
            try:
                from PIL import Image
                import numpy as np
                g = Image.open(full); g.seek(0)
                im = cv2.cvtColor(np.array(g.convert('RGB')), cv2.COLOR_RGB2BGR)
            except Exception: pass
        if im is None: im = _tdGrab(full)                       # last resort: TouchDesigner decodes it itself
        if im is None: return ''
        h, w = im.shape[:2]; k = 192.0 / max(w, h)
        cv2.imwrite(tp, cv2.resize(im, (max(1, int(w * k)), max(1, int(h * k)))), [cv2.IMWRITE_JPEG_QUALITY, 70])
    return base64.b64encode(open(tp, 'rb').read()).decode('ascii')

def mediaMsg():
    """The list only (small enough for every relay); pictures follow one per message (mediaThumbs)."""
    S = _srcRead(); srcs = {os.path.normcase(os.path.abspath(r.get('src') or '')) for r in S.values()}
    used = {}
    try:                                                         # which presets play each file
        t = _E()._bankTable()
        for r in range(1, t.numRows):
            v = t[r, 1].val
            if not v or '"file"' not in v: continue
            sl = (json.loads(v).get('src') or {}).get('mslots') or {}
            for x in (sl.values() if isinstance(sl, dict) else sl):
                if isinstance(x, dict) and x.get('file'): used.setdefault(x['file'], set()).add(r)
    except Exception: pass
    items = []
    for rel, full, kind in _mediaFiles():
        it = {'id': rel, 'kind': kind, 'up': rel.startswith('uploads/'), 'mt': int(os.path.getmtime(full))}
        if os.path.normcase(os.path.abspath(full)) in srcs: it['full'] = 1
        if rel in used: it['used'] = sorted(used[rel])
        r = S.get(rel)
        if r and r.get('dur'):
            o = r.get('o') or {}; it['rng'] = [round(float(o.get('in', 0)) / r['dur'], 4), round(min(r['dur'], float(o.get('out', r['dur']))) / r['dur'], 4)]
        items.append(it)
    return {'t': 'media', 'v': items[-400:]}

def mediaThumbs(send):
    for rel, full, kind in list(reversed(_mediaFiles()))[:400]:          # every file, newest first (they were cut off after 80)
        th = _mediaThumb(rel, full, kind)
        if th: send({'t': 'mthumb', 'id': rel, 'img': th})

def _fitSoon(i=None):
    run("op('/project1/fx_engine').module.mediaFit(%r)" % i, delayFrames=12)   # after the new file has loaded (its size is known)

def isVideo(rel):
    return os.path.splitext(str(rel))[1].lower() in VID_EXT

MEDIA_UP = {'slot': None}                                  # the layer that pressed + ADD gets the next upload

def mediaFree(kind='video'):
    """First empty media layer (1-6), switched on and ready for a file; None when all 6 are used."""
    C = _C()
    for i in range(1, 7):
        if not C.par['M%don' % i].eval():
            _E().mediaSlotClear(C, i)
            C.par['M%don' % i] = True; C.par['M%dvis' % i] = True; C.par['M%dkind' % i] = kind
            o = [k for k in _E().layerOrder(C) if k != 'm%d' % i]                 # a new layer goes on top of the others
            C.par.Layerorder = ','.join(['m%d' % i] + o)
            return i
    return None

def mediaPlay(mid, fit=False, slot=None, keep=False):
    """Put a picture / video on media layer <slot> (a new layer if none given)."""
    C = _C()
    for rel, full, kind in _mediaFiles():
        if rel == mid:
            i = slot or mediaFree(kind)
            if not i: return False
            mf = op('/project1/mf%d' % i); mf.par.file = playFile(full); mf.par.play = True
            C.par['M%dfile' % i] = rel; C.par['M%dkind' % i] = kind
            if not keep: C.par['M%don' % i] = True; C.par['M%dvis' % i] = True       # picking a file switches its layer on
            if C.par['M%dmode' % i].eval() == 'object' and fit: _fitSoon(i)
            return True
    return False

def mediaFull(rel):
    """'videos/x.mp4' -> the file in the clip library, anything else -> Visuals/media/... (a light play copy when there is one)"""
    rel = str(rel or '')
    if not rel: return ''
    if rel.startswith('videos/'):                                   # the clip library (Visuals/videos) - or a folder called 'videos' inside Visuals/media
        lib = os.path.join(VIDEODIR, rel[7:])
        return playFile(lib if os.path.exists(lib) or not os.path.exists(os.path.join(MEDIADIR, rel)) else os.path.join(MEDIADIR, rel))
    return playFile(os.path.join(MEDIADIR, rel))

# --- light play copies -----------------------------------------------------------------------------------------------
# Heavy videos (bigger than 1280 - the most this TouchDesigner licence shows anyway - or faster than 30 fps) get a copy
# made for live playback: max 1280 px, max 30 fps, a keyframe every 15 frames (cheap to speed up / jump), no sound.
# The copy lives in td/_play/; the original stays where it is and is never changed. Made one at a time in the background.
PLAYDIR = os.path.join(project.folder, 'td', '_play')
PLAY_EXT = ('.mp4', '.m4v', '.webm', '.mkv', '.avi', '.mov')     # not GIFs
PLAYQ = {'busy': None, 'done': 0, 'skip': {}, 'last': 0.0, 'err': ''}

def _playName(full):
    import hashlib
    full = os.path.normcase(os.path.normpath(full))
    return os.path.join(PLAYDIR, hashlib.md5(full.encode('utf-8')).hexdigest()[:16] + '.mp4')

def playFile(full):
    """The file a layer should actually play: the light copy if it is ready and not older than the original."""
    try:
        if os.path.splitext(full)[1].lower() not in PLAY_EXT: return full
        c = _playName(full)
        if os.path.exists(c) and os.path.getmtime(c) >= os.path.getmtime(full): return c
    except Exception: pass
    return full

def _probe(full):
    """(width, height, fps) from ffmpeg's own report."""
    import re, subprocess
    r = subprocess.run([FFMPEG, '-hide_banner', '-i', full], capture_output=True, text=True, timeout=30, creationflags=0x08000000)
    m = re.search(r'Video: .*?(\d{2,5})x(\d{2,5})', r.stderr); f = re.search(r'([\d.]+) fps', r.stderr)
    if re.search(r'Video: [^\n]*(yuva|rgba|argb|bgra|gbrap)', r.stderr): return None        # see-through video: leave it alone
    return (int(m.group(1)), int(m.group(2)), float(f.group(1)) if f else 30.0) if m else None

def _playWork(full, out):
    import subprocess, threading
    def run():
        tmp = out + '.part.mp4'
        try:
            pr = _probe(full)
            if not pr or (pr[0] <= 1280 and pr[1] <= 1280 and pr[2] <= 31): PLAYQ['skip'][full] = os.path.getmtime(full); return
            vf = "scale='min(1280,iw)':'min(1280,ih)':force_original_aspect_ratio=decrease:flags=bicubic,scale=trunc(iw/2)*2:trunc(ih/2)*2" + (',fps=30' if pr[2] > 31 else '')
            cmd = [FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-i', full, '-vf', vf, '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-tune', 'fastdecode',
                   '-crf', '19', '-g', '15', '-bf', '0', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-threads', '2', tmp]
            p = subprocess.run(cmd, capture_output=True, text=True, creationflags=0x08000000 | 0x00004000)    # no window, below-normal priority
            if p.returncode == 0 and os.path.exists(tmp): os.replace(tmp, out); PLAYQ['done'] += 1
            else: PLAYQ['skip'][full] = os.path.getmtime(full); PLAYQ['err'] = (p.stderr or '').strip()[-150:]
        except Exception as e: PLAYQ['skip'][full] = 0; PLAYQ['err'] = str(e)[:150]
        finally:
            try:
                if os.path.exists(tmp): os.remove(tmp)
            except Exception: pass
            PLAYQ['busy'] = None
    PLAYQ['busy'] = full; threading.Thread(target=run, daemon=True).start()

# --- strips: several pictures joined into one long picture (A B C), which then scrolls round endlessly: A B C A B C ...
STRIPQ = {'busy': False, 'done': [], 'err': ''}
STRIPDIR = os.path.join(MEDIADIR, 'strips')

def stripMake(slot, rels, axis='h', gap=0.0):
    """Join pictures side by side (axis h) or one above the other (v) with ffmpeg, in the background; playTick puts the result on the layer."""
    import subprocess, threading, time as _t
    files = []
    for r in rels:
        for rel, full, kind in _mediaFiles():
            if rel == r: files.append(full); break
    if len(files) < 2 or STRIPQ['busy']: return False
    os.makedirs(STRIPDIR, exist_ok=True)
    name = 'strip_%s.png' % _t.strftime('%Y%m%d_%H%M%S'); out = os.path.join(STRIPDIR, name)
    H = 720 if axis == 'h' else 1280; g = int(max(0.0, min(2.0, float(gap))) * H)
    sc = ('scale=-2:%d' % H) if axis == 'h' else ('scale=%d:-2' % H)
    pad = (',pad=iw+%d:ih:0:0:color=black@0' % g) if axis == 'h' else (',pad=iw:ih+%d:0:0:color=black@0' % g)
    fc = ';'.join('[%d:v]format=rgba,%s,setsar=1%s[i%d]' % (k, sc, pad if g else '', k) for k in range(len(files)))
    fc += ';' + ''.join('[i%d]' % k for k in range(len(files))) + ('hstack' if axis == 'h' else 'vstack') + '=inputs=%d[o]' % len(files)
    cmd = [FFMPEG, '-y', '-hide_banner', '-loglevel', 'error']
    for f in files: cmd += ['-i', f]
    cmd += ['-filter_complex', fc, '-map', '[o]', '-frames:v', '1', out]
    def run():
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=120, creationflags=0x08000000)
            if p.returncode == 0 and os.path.exists(out): STRIPQ['done'].append((int(slot), 'strips/' + name, axis))
            else: STRIPQ['err'] = (p.stderr or 'failed')[-200:]
        except Exception as e: STRIPQ['err'] = str(e)[:200]
        STRIPQ['busy'] = False
    STRIPQ['busy'] = True; threading.Thread(target=run, daemon=True).start()
    return True

def stripTick():
    """Put a finished strip on its layer, set to scroll round endlessly (main thread)."""
    while STRIPQ['done']:
        slot, rel, axis = STRIPQ['done'].pop(0); C = _C()
        if mediaPlay(rel, slot=slot):
            C.par['M%dmode' % slot] = 'flat' if C.par['M%dmode' % slot].eval() == 'object' else C.par['M%dmode' % slot].eval()
            C.par['M%danim' % slot] = 'scroll'
            if axis == 'h' and C.par['M%dadir' % slot].eval() not in ('left', 'right'): C.par['M%dadir' % slot] = 'left'
            if axis == 'v' and C.par['M%dadir' % slot].eval() not in ('up', 'down'): C.par['M%dadir' % slot] = 'up'
            C.par['M%dfit' % slot] = False
        try: _all(mediaMsg()); _all({'t': 'toast', 'v': 'Strip ready: it scrolls on layer %d' % slot}); _publish(state(), active_only=True)
        except Exception: pass
    if STRIPQ['err']:
        try: _all({'t': 'toast', 'v': 'Strip failed: ' + STRIPQ['err'][-80:]})
        except Exception: pass
        STRIPQ['err'] = ''

# --- BOUNCE: a video plays forward, then backward, then forward ... (a ready-made copy: forward + reversed, so it plays smoothly at any speed)
BOUNCEDIR = os.path.join(project.folder, 'td', '_bounce')
BOUNCEQ = {'busy': None, 'fail': {}, 'msg': []}

def _mediaRaw(rel):
    rel = str(rel or '')
    if rel.startswith('videos/'):
        lib = os.path.join(VIDEODIR, rel[7:])
        return lib if os.path.exists(lib) or not os.path.exists(os.path.join(MEDIADIR, rel)) else os.path.join(MEDIADIR, rel)
    return os.path.join(MEDIADIR, rel)

def bounceFile(i):
    """The bounce copy for media layer i (its trimmed part), or None while it is being made (it gets queued)."""
    import hashlib
    C = _C(); rel = str(C.par['M%dfile' % i].eval()); raw = _mediaRaw(rel)
    if not rel or not os.path.exists(raw) or os.path.splitext(raw)[1].lower() not in VID_EXT: return None
    a = round(float(C.par['M%dtrimin' % i].eval()), 3); b = round(float(C.par['M%dtrimout' % i].eval()), 3)
    src = playFile(raw)
    key = hashlib.md5(('%s|%s|%s|%s' % (os.path.normcase(raw), os.path.getmtime(raw), a, b)).encode('utf-8')).hexdigest()[:16]
    out = os.path.join(BOUNCEDIR, key + '.mp4')
    if os.path.exists(out): return out
    if key in BOUNCEQ['fail'] or BOUNCEQ['busy']: return None
    _bounceWork(i, src, a, b, out, key); return None

def _bounceWork(i, src, a, b, out, key):
    import subprocess, threading, re, math
    def run():
        tmp = []; os.makedirs(BOUNCEDIR, exist_ok=True)
        try:
            r = subprocess.run([FFMPEG, '-hide_banner', '-i', src], capture_output=True, text=True, timeout=30, creationflags=0x08000000)
            m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', r.stderr); f = re.search(r'([\d.]+) fps', r.stderr)
            if not m: raise RuntimeError('cannot read the video')
            dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)); fps = float(f.group(1)) if f else 30.0
            s0 = max(0.0, min(a, b) * dur); e0 = max(s0 + 0.2, max(a, b) * dur); L = e0 - s0
            if L > 600: raise RuntimeError('bounce works on up to 10 minutes - trim the video shorter in TIME')
            vf = "scale='min(1280,iw)':'min(1280,ih)':force_original_aspect_ratio=decrease,scale=trunc(iw/2)*2:trunc(ih/2)*2" + (',fps=30' if fps > 31 else '')
            enc = ['-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-g', '15', '-bf', '0', '-pix_fmt', 'yuv420p', '-video_track_timescale', '30000', '-threads', '2']
            fl = 0x08000000 | 0x00004000                                # no window, below-normal priority
            fwd = out + '.f.mp4'; tmp.append(fwd)
            p = subprocess.run([FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-ss', '%.3f' % s0, '-t', '%.3f' % L, '-i', src, '-vf', vf] + enc + [fwd], capture_output=True, text=True, creationflags=fl)
            if p.returncode: raise RuntimeError(p.stderr[-150:])
            n = int(math.ceil(L / 10.0)); parts = []
            for k in range(n):                                          # reversed in 10 s pieces: little memory even for long clips
                cs = s0 + k * 10.0; cl = min(10.0, e0 - cs)
                if cl < 0.05: continue
                rk = out + '.r%d.mp4' % k; tmp.append(rk)
                p = subprocess.run([FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-ss', '%.3f' % cs, '-t', '%.3f' % cl, '-i', src, '-vf', vf + ',reverse'] + enc + [rk], capture_output=True, text=True, creationflags=fl)
                if p.returncode: raise RuntimeError(p.stderr[-150:])
                parts.append(rk)
            lst = out + '.txt'; tmp.append(lst)
            with open(lst, 'w', encoding='utf-8') as fh:
                for x in [fwd] + parts[::-1]: fh.write("file '%s'\n" % x.replace('\\', '/').replace("'", "'\\''"))
            part = out + '.part.mp4'; tmp.append(part)
            p = subprocess.run([FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', part], capture_output=True, text=True, creationflags=fl)
            if p.returncode or not os.path.exists(part): raise RuntimeError(p.stderr[-150:])
            os.replace(part, out); BOUNCEQ['msg'].append('Bounce ready on layer %d' % i)
        except Exception as e:
            BOUNCEQ['fail'][key] = str(e)[:150]; BOUNCEQ['msg'].append('Bounce failed: ' + str(e)[:90])
        finally:
            for x in tmp:
                try:
                    if os.path.exists(x): os.remove(x)
                except Exception: pass
            BOUNCEQ['busy'] = None
    BOUNCEQ['busy'] = key; BOUNCEQ['msg'].append('Making the bounce copy for layer %d…' % i)
    threading.Thread(target=run, daemon=True).start()

def bounceTick():
    while BOUNCEQ['msg']:
        m = BOUNCEQ['msg'].pop(0)
        try: _all({'t': 'toast', 'v': m})
        except Exception: pass

def playTick():
    stripTick(); bounceTick()
    """Called every few seconds: start the next light copy if nothing is converting or recording."""
    import time as _t
    if PLAYQ['busy'] or REC.get('t0') or _t.time() - PLAYQ['last'] < 5: return
    PLAYQ['last'] = _t.time()
    os.makedirs(PLAYDIR, exist_ok=True)
    playing = [os.path.normcase(str(op('/project1/mf%d' % i).par.file.eval())) for i in range(1, 7) if op('/project1/mf%d' % i)]
    todo = []
    for rel, full, kind in _mediaFiles():
        if kind != 'video' or os.path.splitext(full)[1].lower() not in PLAY_EXT or PLAYQ['skip'].get(full) == os.path.getmtime(full): continue
        c = _playName(full)
        if os.path.exists(c) and os.path.getmtime(c) >= os.path.getmtime(full): continue
        todo.append((os.path.normcase(full) not in playing, -os.path.getmtime(full), full, c))      # playing now first, then newest
    if todo: todo.sort(); _playWork(todo[0][2], todo[0][3])

def mediaStop(i):
    C = _C(); C.par['M%dfile' % i] = ''; op('/project1/mf%d' % i).par.file = ''

def mediaDel(mid):
    """Only pictures sent from a phone can be deleted from a phone."""
    if not mid.startswith('uploads/') or '..' in mid: return
    full = os.path.normpath(os.path.join(MEDIADIR, mid))
    if os.path.commonpath([os.path.normpath(os.path.join(MEDIADIR, 'uploads')), full]) != os.path.normpath(os.path.join(MEDIADIR, 'uploads')): return
    for i in range(1, 7):
        if _C().par['M%dfile' % i].eval() == mid: mediaStop(i)
    try: os.remove(full)
    except Exception: pass

def _relOf(full):
    return 'videos/' + os.path.relpath(full, VIDEODIR).replace('\\', '/')
def mediaMove(old, new, tries=0):
    """Rename or move a video inside 'videos'; layers, presets, quick switches and the clip index follow it."""
    import shutil
    src, dst = mediaFull(old), mediaFull(new)
    vd = os.path.abspath(VIDEODIR) + os.sep
    if not (old.startswith('videos/') and new.startswith('videos/') and os.path.abspath(src).startswith(vd) and os.path.abspath(dst).startswith(vd)): return 'not allowed'
    if not os.path.isfile(src): return 'not found'
    if os.path.exists(dst): return 'that name is taken'
    C = _C(); live = [i for i in range(1, 7) if C.par['M%dfile' % i].eval() == old]
    if live and tries == 0:                                    # let go of the file first, then move it (Windows locks open files)
        for i in live: op('/project1/mf%d' % i).par.file = ''
        run("op('/project1/remote_cb').module.mediaMove(%r, %r, 1)" % (old, new), delayFrames=20); return 'moving'
    try: os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.move(src, dst)
    except Exception as e:
        if tries < 4: run("op('/project1/remote_cb').module.mediaMove(%r, %r, %d)" % (old, new, tries + 1), delayFrames=30); return 'moving'
        for i in live: mediaPlay(old, slot=i, keep=True)
        _all({'t': 'toast', 'msg': 'Could not rename it: ' + str(e)[:60]}); return 'failed'
    for i in range(1, 7):
        if C.par['M%dfile' % i].eval() == old: mediaPlay(new, slot=i, keep=True)
    S = _srcRead(); nf = os.path.abspath(dst); of = os.path.normcase(os.path.abspath(src))
    if old in S: S[new] = S.pop(old)
    for k in list(S.keys()):
        r = S[k]
        if os.path.normcase(os.path.abspath(r.get('src') or '')) == of:
            r['src'] = nf
            if k.startswith('~'): S['~' + nf] = S.pop(k)
    _srcWrite(S)
    for j in PREP.values():
        for key in ('raw', 'pv'):
            if j.get(key) and os.path.normcase(os.path.abspath(j[key])) == of: j[key] = nf
    E = _E()
    try:                                                       # presets keep working with the new name
        t = E._bankTable()
        for r in range(1, t.numRows):
            v = t[r, 1].val
            if not v or old not in v: continue
            d = json.loads(v); ch = False
            sl = (d.get('src') or {}).get('mslots') or {}
            for x in (sl.values() if isinstance(sl, dict) else sl):
                if isinstance(x, dict) and x.get('file') == old: x['file'] = new; ch = True
            for q in ((d.get('_meta') or {}).get('quick') or []):
                if q.get('k') == 'vids' and old in (q.get('ids') or []): q['ids'] = [new if z == old else z for z in q['ids']]; ch = True
            if ch: t[r, 1] = json.dumps(d)
        Q = E.readJsonSafe(E.QUICK_FILE, []) or []; ch = False
        for q in Q:
            if q.get('k') == 'vids' and old in (q.get('ids') or []): q['ids'] = [new if z == old else z for z in q['ids']]; ch = True
        if ch: E.writeJsonSafe(E.QUICK_FILE, Q)
    except Exception as e: print('mediaMove presets', e)
    _allMedia(); _all(clipsMsg()); _all(prepMsg())
    return 'ok'

def mediaTrash(mid):
    """Remove a picture / video from the list: moved into 'Deleted' next to the project (not erased, you can get it back)."""
    import shutil
    hit = next((f for r, f, k in _mediaFiles() if r == mid), None)
    if not hit: return False
    for i in range(1, 7):
        if _C().par['M%dfile' % i].eval() == mid: mediaStop(i)
    rel = mid if mid.startswith('videos/') else 'media/' + mid                # keeps its folders, so it can go back where it was
    dst = os.path.join(TRASHDIR, *rel.split('/')); os.makedirs(os.path.dirname(dst), exist_ok=True); n = 2
    while os.path.exists(dst): b, e = os.path.splitext(os.path.join(TRASHDIR, *rel.split('/'))); dst = '%s %d%s' % (b, n, e); n += 1
    try: shutil.move(hit, dst); return True
    except Exception: return False
TRASHDIR = os.path.join(project.folder, 'Deleted')
def trashList():
    out = []
    for dp, dn, fn in os.walk(TRASHDIR):
        for n in fn:
            full = os.path.join(dp, n); rel = os.path.relpath(full, TRASHDIR).replace('\\', '/')
            if os.path.splitext(n)[1].lower() in IMG_EXT or os.path.splitext(n)[1].lower() in VID_EXT:
                out.append({'id': rel, 'size': os.path.getsize(full), 'mt': int(os.path.getmtime(full))})
    return {'t': 'trash', 'v': sorted(out, key=lambda x: -x['mt'])}
def trashRestore(rel):
    import shutil
    src = os.path.abspath(os.path.join(TRASHDIR, *str(rel).split('/')))
    if not src.startswith(os.path.abspath(TRASHDIR) + os.sep) or not os.path.isfile(src): return False
    p = str(rel).split('/')
    if p[0] == 'videos' and len(p) > 1: dst = os.path.join(VIDEODIR, *p[1:])
    elif p[0] == 'media' and len(p) > 1: dst = os.path.join(MEDIADIR, *p[1:])
    else: dst = os.path.join(VIDEODIR if os.path.splitext(src)[1].lower() in VID_EXT else MEDIADIR, p[-1])   # older deletes: no folder known
    os.makedirs(os.path.dirname(dst), exist_ok=True); b, e = os.path.splitext(dst); n = 2
    while os.path.exists(dst): dst = '%s %d%s' % (b, n, e); n += 1
    try: shutil.move(src, dst); return True
    except Exception: return False
def trashEmpty():
    """Deletes everything in the Trash for good (the phone asks first)."""
    import shutil; n = 0
    for x in os.listdir(TRASHDIR) if os.path.isdir(TRASHDIR) else []:
        f = os.path.join(TRASHDIR, x)
        try:
            if os.path.isdir(f): shutil.rmtree(f)
            else: os.remove(f)
            n += 1
        except Exception: pass
    return n

# ---- video upload: the phone sends JPEG frames (any phone, any codec) in parts; rebuilt here as an MP4
VUPS = {}
VJOBS = {}

# ---------------------------------------------------------------- VIDEO PREP: link -> download in the background -> trim / reverse / mirror -> media/videos
# Everything heavy runs in threads (no TouchDesigner calls there); a small poller on the main thread tells the phones.
def _keep(name, val):                           # survives this script being reloaded (lives in the operator's storage)
    o = op('/project1/remote_server'); v = o.fetch(name, None, storeDefault=False)
    if v is None: o.store(name, val); v = o.fetch(name)
    return v
PREP = _keep('PREP', {})                        # job id -> {id, url, title, state, pct, raw, dur, fps, w, h, out, err}
PREPQ = _keep('PREPQ', [])                      # finished thumbnails / frames waiting to be sent (filled by threads)
PREPDIR = os.path.join(project.folder, 'prep')
PREPLIB = os.path.join(project.folder, 'tools', 'pylib')
PREPSIG = {'s': ''}
def _prepPub(j): return dict({k: j.get(k) for k in ('id', 'url', 'title', 'folder', 'state', 'pct', 'dur', 'fps', 'w', 'h', 'out', 'err')}, pv=bool(j.get('pv')), pvq=j.get('pvq', 0), clips=_jobClips(j) if j.get('state') == 'ready' else [],
                              saves=[{k: v.get(k) for k in ('name', 'state', 'pct', 'out', 'err', 'note', 'rep')} for v in j.get('saves', [])][-12:])
def _jobClips(j):
    f = os.path.normcase(os.path.abspath(j.get('raw') or '')); out = []
    for rel, r in _srcRead().items():
        if rel.startswith('~') or os.path.normcase(os.path.abspath(r.get('src') or '')) != f or not os.path.isfile(mediaFull(rel)): continue
        o = r.get('o') or {}; out.append({'id': rel, 'name': os.path.splitext(rel.split('/')[-1])[0], 'in': o.get('in', 0), 'out': o.get('out')})
    return sorted(out, key=lambda x: x['in'] or 0)
def prepMsg(): return {'t': 'prep', 'jobs': [_prepPub(j) for j in sorted(PREP.values(), key=lambda j: j['t'])][-8:]}
def prepPoll():
    """Main thread: send job changes + finished pictures; keep polling while anything runs."""
    sig = json.dumps(prepMsg()['jobs'])
    if sig != PREPSIG['s']:
        PREPSIG['s'] = sig; _all(prepMsg())
        PREPSIG['until'] = time.time() + 8
        fresh = [(j, v) for j in PREP.values() for v in j.get('saves', []) if v['state'] == 'done' and not v.get('told')]
        if fresh:
            for j, v in fresh:
                v['told'] = True
                raw = j.get('raw') or ''                            # a loose video you cut a clip from joins its clips' folder
                if raw and os.path.normcase(os.path.dirname(os.path.abspath(raw))) == os.path.normcase(os.path.abspath(VIDEODIR)) and j.get('folder'):
                    mediaMove(_relOf(raw), 'videos/%s/%s' % (_safeName(j['folder'], 50) or 'Clips', os.path.basename(raw)))
            _allMedia(); _all(clipsMsg())
        for j in PREP.values():                                  # 'play on this layer when ready'
            ps = j.get('playto')
            if not ps or j.get('state') not in ('ready', 'fail'): continue
            if j.get('state') == 'fail': j.pop('playto', None); continue
            sv = j.get('saves') or []
            if sv and sv[0]['state'] == 'saving': continue
            rel = sv[0].get('out') if sv and sv[0].get('out') else j.get('fullrel')
            j.pop('playto', None)
            if rel: _allMedia(); mediaPlay(rel, fit=True, slot=ps); _publish(state(), active_only=True)
    if PREPQ: PREPSIG['until'] = time.time() + 6
    while PREPQ:
        q_ = PREPQ.pop(0)
        if isinstance(q_, tuple):
            if q_[0] == 'songready': songLoaded(q_[1], q_[2])
            elif q_[0] == 'songdl': _all(songMsg())
        else: _all(q_)
    if any(v['state'] == 'download' for v in SONGDL.values()): _all(songMsg())
    if any(j['state'] == 'download' or j.get('busy') or j.get('playto') or any(v['state'] == 'saving' for v in j.get('saves', [])) for j in PREP.values()) or PREPQ or RECCONV or any(v['state'] == 'download' for v in SONGDL.values()) or time.time() < PREPSIG.get('until', 0):
        run("op('/project1/remote_cb').module.prepPoll()", delayMilliSeconds=400)

def _prepDownload(j):
    """yt-dlp in its own process (the show keeps its frame rate); this thread only reads the progress."""
    import sys, glob, shutil, subprocess, re
    try:
        os.makedirs(PREPDIR, exist_ok=True)
        py = sys.executable if os.path.basename(sys.executable).lower().startswith('python') else None   # TouchDesigner's own Python 3.11, as a separate process
        py = py or shutil.which('python') or shutil.which('py')
        if not py: raise RuntimeError('Python is needed for downloads')
        env = dict(os.environ, PYTHONPATH=PREPLIB, PYTHONIOENCODING='utf-8')
        free = shutil.disk_usage(PREPDIR).free / 1e9                 # long videos (1-3 h) can be several GB
        if free < 4: raise RuntimeError('not enough disk space (%.1f GB free, keep at least 4 GB)' % free)
        cmd = [py, '-m', 'yt_dlp', '-f', 'bv*[height<=720][fps<=30][vcodec^=avc1][ext=mp4]/bv*[height<=720][vcodec^=avc1][ext=mp4]/bv*[height<=720][ext=mp4]/b[height<=720][ext=mp4]/b[ext=mp4]/b',
               '-o', os.path.join(PREPDIR, j['id'] + '.%(ext)s'), '--no-playlist', '--newline', '--no-warnings', '--max-filesize', '8000M',
               '--retries', '20', '--fragment-retries', '50', '--socket-timeout', '30',
               '--js-runtimes', 'node', '--ffmpeg-location', FFMPEG, '--print', 'before_dl:TITLE:%(title)s', '--no-simulate', j['url']]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env, text=True, encoding='utf-8', errors='replace',
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0) | getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0))
        j['proc'] = p; last = ''
        for line in p.stdout:
            line = line.strip()
            if line.startswith('TITLE:'): j['title'] = line[6:][:80] or 'video'
            m = re.search(r'\[download\]\s+([\d.]+)%', line)
            if m: j['pct'] = int(float(m.group(1)))
            if line.startswith('ERROR'): last = line
        p.wait()
        f = next(iter(sorted(x for x in glob.glob(os.path.join(PREPDIR, j['id'] + '.*')) if not x.endswith(('.part', '.ytdl')))), None)
        if p.returncode != 0 or not f: raise RuntimeError(last.replace('ERROR:', '').strip() or 'download failed')
        j['folder'] = _safeName(j.get('title'), 50) or 'Video'
        if f.lower().endswith('.mp4'):                            # the full video goes into its own folder in your videos
            d = os.path.join(VIDEODIR, j['folder']); os.makedirs(d, exist_ok=True)
            dst = os.path.join(d, j['folder'] + ' (full).mp4'); n = 2
            same = next((x for x in glob.glob(os.path.join(d, '*.mp4')) if os.path.getsize(x) == os.path.getsize(f)), None)
            if same:                                              # the same video downloaded again: keep the one you have, no copy
                os.remove(f); f = same
            else:
                while os.path.exists(dst): dst = os.path.join(d, '%s (full) %d.mp4' % (j['folder'], n)); n += 1
                shutil.move(f, dst); f = dst
            j['fullrel'] = _relOf(f)
        j['raw'] = f; _prepProbe(j); j['state'] = 'ready'; j['pct'] = 100
        S = _srcRead(); S['~' + f] = {'src': f, 'url': j['url'], 'title': j.get('title'), 'folder': j.get('folder')}; _srcWrite(S)
        tr = j.pop('trim', None)
        if tr:                                                    # start / end given with the link: the clip is made straight away
            v = {'name': str(j.get('title') or 'clip')[:60], 'state': 'saving', 'pct': 0}; j.setdefault('saves', []).append(v)
            _prepRender(j, dict(tr, name=v['name']), v)
        _prepStrip(j); _prepProxy(j)
    except Exception as e:
        j['state'] = 'fail'; j['err'] = str(e).replace('\n', ' ')[:160]
    j.pop('proc', None)

FFMPEG = os.path.join(project.folder, 'tools', 'ffmpeg.exe')
SRCIDX = os.path.join(VIDEODIR, '.sources.json')                # which full video + settings each saved clip came from (to trim it again)
def _safeName(x, n=60): return ''.join(ch for ch in str(x or '') if ch.isalnum() or ch in ' -_').strip()[:n].rstrip(' .-_')   # Windows drops a trailing space / dot from folder names: never end with one
def _srcRead():
    try:
        with open(SRCIDX, encoding='utf-8') as fh: return json.load(fh)
    except Exception: return {}
def _srcWrite(d):
    try:
        os.makedirs(VIDEODIR, exist_ok=True); tmp = SRCIDX + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as fh: json.dump(d, fh, ensure_ascii=False, indent=1)
        os.replace(tmp, SRCIDX)
    except Exception: pass
def _prepRun(cmd, **kw):
    import subprocess
    fl = getattr(subprocess, 'CREATE_NO_WINDOW', 0) | getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)   # never steals the show's frames
    return subprocess.run(cmd, capture_output=True, creationflags=fl, **kw)
def _prepProbe(j):
    import re
    r = _prepRun([FFMPEG, '-hide_banner', '-i', j['raw']]); e = r.stderr.decode('utf-8', 'replace')
    m = re.search(r'Duration:\s*(\d+):(\d+):([\d.]+)', e); dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0
    f = re.search(r'([\d.]+)\s*fps', e); wh = re.search(r'Video:.*?(\d{2,5})x(\d{2,5})', e)
    j.update(dur=round(dur, 2), fps=float(f.group(1)) if f else 30.0, w=int(wh.group(1)) if wh else 0, h=int(wh.group(2)) if wh else 0)
    j['h264'] = bool(re.search(r'Video:\s*h264', e))
def _prepShot(j, t, w):
    import base64
    r = _prepRun([FFMPEG, '-hide_banner', '-loglevel', 'error', '-ss', '%.3f' % max(0.0, t), '-i', j['raw'], '-frames:v', '1', '-vf', 'scale=%d:-2' % w,
                  '-q:v', '5', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-'])
    return base64.b64encode(r.stdout).decode('ascii') if r.stdout else ''
def _prepProxy(j):
    """Something the phone can play for trimming: the video itself when it is ordinary H.264 MP4, else a light 360p copy."""
    if j.get('h264') and j['raw'].lower().endswith('.mp4') and (j.get('h') or 0) <= 1100: j['pv'] = j['raw']   # plays at once...
    if j.get('pv') and (j.get('dur') or 0) > 900: return                    # long videos (over 15 min): the video itself is enough, no hour-long copy
    out = os.path.join(PREPDIR, j['id'] + '_sc.mp4'); j['busy'] = True                                          # ...then a light copy made for smooth scrubbing
    try:
        r = _prepRun([FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', '-i', j['raw'], '-vf', 'scale=-2:360,fps=30', '-an', '-c:v', 'libx264', '-preset', 'ultrafast',
                      '-tune', 'fastdecode', '-crf', '30', '-g', '3', '-bf', '0', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out])
        if r.returncode == 0 and os.path.exists(out): j['pv'] = out; j['pvq'] = 1
    finally: j['busy'] = False
def _prepStrip(j, n=12):
    PREPQ.append({'t': 'prepstrip', 'id': j['id'], 'v': [_prepShot(j, (k + 0.5) / n * (j['dur'] or 1), 160) for k in range(n)]})
def _prepFrame(j, t):
    b = _prepShot(j, t, 320)
    if b: PREPQ.append({'t': 'prepframe', 'id': j['id'], 'at': t, 'img': b})

def _prepRender(j, o, v):
    """Trim + speed + reverse / ping-pong + mirror, filled to 1280x720 H.264, into media/videos (ffmpeg, its own process)."""
    import subprocess, re
    try:
        t0 = max(0.0, float(o.get('in', 0))); t1 = min(j['dur'] or 1e9, float(o.get('out', j['dur']))); ln = t1 - t0
        if ln < 0.1: raise ValueError('the clip is too short')
        sp = max(0.1, min(8.0, float(o.get('speed', 1) or 1))); rev, pp = bool(o.get('reverse')), bool(o.get('pingpong'))
        if (rev or pp) and ln > 60: raise ValueError('reverse / ping-pong: keep the clip under 60 s')
        fps = min(60.0, j.get('fps') or 30.0)
        cl, cr, ct, cb = (max(0.0, min(0.45, float(o.get(k, 0) or 0))) for k in ('cl', 'cr', 'ct', 'cb'))
        vf = []
        if cl + cr + ct + cb > 0.001: vf.append('crop=trunc(iw*%.4f/2)*2:trunc(ih*%.4f/2)*2:trunc(iw*%.4f):trunc(ih*%.4f)' % (1 - cl - cr, 1 - ct - cb, cl, ct))
        if o.get('fit') == 'whole': vf += ['scale=1280:720:force_original_aspect_ratio=decrease', 'pad=1280:720:(ow-iw)/2:(oh-ih)/2:black']
        else: vf += ['scale=1280:720:force_original_aspect_ratio=increase', 'crop=1280:720']
        vf.append('fps=%g' % (min(fps, 30.0) if (rev or pp) else fps))
        if o.get('mirror'): vf.append('hflip')
        if o.get('flip'): vf.append('vflip')
        if abs(sp - 1.0) > 0.001: vf.append('setpts=PTS/%g' % sp)
        chain = ','.join(vf)
        if pp: fc = '[0:v]%s,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[v]' % chain
        elif rev: fc = '[0:v]%s,reverse[v]' % chain
        else: fc = '[0:v]%s[v]' % chain
        outlen = ln / sp * (2 if pp else 1)
        name = _safeName(o.get('name') or j.get('title') or 'clip') or 'clip'
        folder = _safeName(j.get('folder') or j.get('title'), 50) or 'Clips'
        d = os.path.join(VIDEODIR, folder); os.makedirs(d, exist_ok=True)   # one folder per full video: all its clips together
        if o.get('auto'):                                                  # clips are numbered: 'Title 1', 'Title 2' ...
            n = 1
            while os.path.exists(os.path.join(d, '%s %d.mp4' % (name, n))): n += 1
            path = os.path.join(d, '%s %d.mp4' % (name, n))
        else:
            path = os.path.join(d, name + '.mp4'); n = 2
            while os.path.exists(path): path = os.path.join(d, '%s %d.mp4' % (name, n)); n += 1
        rp = str(o.get('replace') or ''); target = None
        if rp.startswith('videos/'):
            t = os.path.abspath(os.path.join(VIDEODIR, rp[7:]))
            if t.startswith(os.path.abspath(VIDEODIR) + os.sep) and os.path.isfile(t): target = t
        tmp = os.path.join(PREPDIR, '%s_out%x.mp4' % (j['id'], id(v)))   # made outside the media folder: nothing opens it half-written
        cmd = [FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', '-ss', '%.3f' % t0, '-t', '%.3f' % ln, '-i', j['raw'], '-filter_complex', fc, '-map', '[v]', '-an',
               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-g', '30', '-movflags', '+faststart', '-progress', 'pipe:1', '-nostats', tmp]
        fl = getattr(subprocess, 'CREATE_NO_WINDOW', 0) | getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, creationflags=fl)
        for line in p.stdout:
            m = re.match(r'out_time_us=(\d+)', line.strip())
            if m: v['pct'] = min(99, int(int(m.group(1)) / 1e6 / max(0.1, outlen) * 100))
        p.wait(); err = p.stderr.read()
        if p.returncode != 0 or not os.path.exists(tmp): raise RuntimeError((err or 'ffmpeg failed').strip().splitlines()[-1][:150])
        import shutil
        if target:
            try: os.replace(tmp, target); path = target
            except Exception: v['note'] = 'the old clip was in use, so this one is saved as new'
        if os.path.exists(tmp): shutil.move(tmp, path)
        rel = 'videos/' + os.path.relpath(path, VIDEODIR).replace('\\', '/')
        S = _srcRead(); S[rel] = {'src': j['raw'], 'url': j.get('url', ''), 'title': j.get('title', ''), 'folder': folder, 'dur': j.get('dur'),
                                  'o': {k: o.get(k) for k in ('in', 'out', 'speed', 'reverse', 'pingpong', 'mirror', 'flip', 'cl', 'cr', 'ct', 'cb', 'fit') if o.get(k) is not None}}
        _srcWrite(S)
        v['out'] = rel; v['name'] = os.path.splitext(os.path.basename(path))[0]; v['state'] = 'done'; v['pct'] = 100; v['rep'] = path == target
    except Exception as e:
        v['state'] = 'fail'; v['err'] = str(e)[:160]

def _openSrc(hit, title, folder, url=''):
    import threading, secrets
    old = next((x for x in PREP.values() if x.get('raw') == hit and x['state'] != 'fail'), None)
    if old: old['folder'] = folder or old.get('folder'); old['t'] = time.time(); return old['id']          # already open: no second copy of the same video
    jid = secrets.token_hex(4)
    PREP[jid] = j = {'id': jid, 'url': url, 'title': title, 'folder': folder, 'state': 'download', 'pct': 50, 't': time.time(), 'raw': hit}
    def _loc(j=j):
        try:
            os.makedirs(PREPDIR, exist_ok=True); _prepProbe(j)
            if not j.get('dur'): raise RuntimeError('could not read that video')
            j['state'] = 'ready'; j['pct'] = 100; _prepStrip(j); _prepProxy(j)
        except Exception as e: j['state'] = 'fail'; j['err'] = str(e)[:160]
    threading.Thread(target=_loc, daemon=True).start()
    return jid
def _libKey(src):
    import hashlib; return hashlib.sha1(src.encode('utf-8', 'replace')).hexdigest()[:12]
def prepLib():
    """Every full video you have cut clips from (or downloaded), with its clips: the Video prep library."""
    S = _srcRead(); lib = {}
    def ent(src, title, folder, url):
        e = lib.get(src)
        if not e:
            try: mt = os.path.getmtime(src)
            except Exception: mt = 0
            e = lib[src] = {'k': _libKey(src), 'title': title or os.path.splitext(os.path.basename(src))[0], 'folder': folder or '', 'url': url or '', 'clips': [], 'ok': os.path.isfile(src), 'mt': int(mt)}
        return e
    for rel, r in S.items():
        if not r.get('src'): continue
        e = ent(r['src'], r.get('title'), r.get('folder'), r.get('url'))
        if not rel.startswith('~') and os.path.isfile(os.path.join(VIDEODIR, rel[7:])): e['clips'].append(rel); e['mt'] = max(e['mt'], int(os.path.getmtime(os.path.join(VIDEODIR, rel[7:]))))
    for j in PREP.values():
        if j.get('raw') and j['state'] != 'fail': e = ent(j['raw'], j.get('title'), j.get('folder'), j.get('url')); e['job'] = j['id']; e['mt'] = max(e['mt'], int(j.get('t') or 0))
    v = [e for e in lib.values() if e['ok'] or e['clips']]
    v.sort(key=lambda e: -e['mt'])
    return {'t': 'preplib', 'v': v[:400]}

def prepHandle(msg, reply):
    import threading, re, secrets
    a = msg.get('do'); j = PREP.get(str(msg.get('id', '')))
    if a == 'get':
        url = str(msg.get('url', '')).strip()
        if not re.match(r'^https?://[^\s]{4,500}$', url): return reply({'t': 'err', 'msg': 'That does not look like a link'})
        if not os.path.isdir(PREPLIB) or not os.path.exists(FFMPEG): return reply({'t': 'err', 'msg': 'Video download tools are not installed yet (tools folder)'})
        jid = secrets.token_hex(4)
        PREP[jid] = j = {'id': jid, 'url': url, 'title': 'Downloading…', 'state': 'download', 'pct': 0, 't': time.time()}
        try: ps = int(msg.get('playto') or 0)
        except Exception: ps = 0
        if 1 <= ps <= 6: j['playto'] = ps
        tr = msg.get('trim') or {}
        try:
            a0 = max(0.0, float(tr.get('in') or 0)); b0 = float(tr['out']) if tr.get('out') not in (None, '') else 1e9
            if tr and b0 > a0 + 0.1: j['trim'] = {'in': a0, 'out': b0}
        except Exception: pass
        threading.Thread(target=_prepDownload, args=(j,), daemon=True).start()
    elif a == 'local':                                           # a video already in your list: trim / reverse / mirror it into a new clip
        rel = str(msg.get('mid', '')); hit = next((f for r, f, k in _mediaFiles() if r == rel and k == 'video'), None)
        if not hit: return reply({'t': 'err', 'msg': 'That video was not found'})
        if not os.path.exists(FFMPEG): return reply({'t': 'err', 'msg': 'Video tools are not installed yet (tools folder)'})
        rec = _srcRead().get(rel); parts = rel.split('/')
        title = os.path.splitext(os.path.basename(hit))[0][:80]; folder = parts[1] if len(parts) > 2 else title
        sel = {'t': 'prepsel', 'name': os.path.splitext(parts[-1])[0]}
        if rec and os.path.isfile(rec.get('src', '')):              # a clip made here: open the full video again, with the cut you made
            hit, title, folder = rec['src'], rec.get('title') or title, rec.get('folder') or folder
            sel.update(o=rec.get('o') or {}, replace=rel)
        sel['id'] = _openSrc(hit, title, folder, rec.get('url', '') if rec and sel.get('replace') else '')
        reply(sel)
    elif a == 'lib': reply(prepLib())
    elif a == 'opensrc':                                         # from the library: a full video, by its key
        k = str(msg.get('k', ''))
        S = _srcRead(); hit = None; info = {}
        for r in list(S.values()) + [{'src': x.get('raw'), 'title': x.get('title'), 'folder': x.get('folder'), 'url': x.get('url')} for x in PREP.values() if x.get('raw')]:
            if r.get('src') and _libKey(r['src']) == k: hit, info = r['src'], r; break
        if not hit or not os.path.isfile(hit): return reply({'t': 'err', 'msg': 'That video is not there any more'})
        reply({'t': 'prepsel', 'id': _openSrc(hit, info.get('title') or os.path.splitext(os.path.basename(hit))[0], info.get('folder') or '', info.get('url') or '')})
    elif a == 'strip' and j and j.get('raw'): threading.Thread(target=_prepStrip, args=(j,), daemon=True).start()
    elif a == 'frame' and j and j.get('raw'): threading.Thread(target=_prepFrame, args=(j, float(msg.get('at', 0))), daemon=True).start()
    elif a == 'save' and j and j['state'] in ('ready', 'done') and j.get('raw'):      # one video, as many clips as you like
        o = msg.get('o') or {}; v = {'name': str(o.get('name') or j.get('title') or 'clip')[:60], 'state': 'saving', 'pct': 0}
        if o.get('replace') and any(_C().par['M%don' % i].eval() and _C().par['M%dfile' % i].eval() == o['replace'] for i in range(1, 7)):
            o = dict(o, replace=''); v['note'] = 'that clip is playing, so this one is saved as new'
        j.setdefault('saves', []).append(v)
        threading.Thread(target=_prepRender, args=(j, o, v), daemon=True).start()
    elif a == 'drop' and j:
        PREP.pop(j['id'], None)
        S = _srcRead(); keep = {r.get('src') for k, r in S.items() if not k.startswith('~')}
        if j.get('raw') not in keep and S.pop('~' + str(j.get('raw')), None): _srcWrite(S)
        for f in (None if j.get('raw') in keep else j.get('raw'), j.get('pv'), os.path.join(PREPDIR, j['id'] + '_pv.mp4'), os.path.join(PREPDIR, j['id'] + '_sc.mp4')):
            try:
                if f and os.path.dirname(os.path.abspath(f)) == os.path.abspath(PREPDIR): os.remove(f)
            except Exception: pass
    PREPSIG['until'] = time.time() + 8                       # keep listening for the thumbnails / frames the threads make
    reply(prepMsg()); prepPoll()
VID_MAXF, VID_MAXB = 480, 48 * 1024 * 1024

def videoPart(msg):
    import base64
    now = time.time()
    for k in [k for k, u in VUPS.items() if now - u['t'] > 600]: VUPS.pop(k, None)
    uid = str(msg.get('u', ''))[:24]
    n, f, p, np_ = int(msg.get('n', 0)), int(msg.get('f', -1)), int(msg.get('p', -1)), int(msg.get('np', 0))
    fps = float(msg.get('fps', 15))
    if not uid or not (0 < n <= VID_MAXF) or not (0 <= f < n) or not (0 < np_ <= 12) or not (0 <= p < np_) or not (4 <= fps <= 30): return
    d = str(msg.get('d', ''))
    if len(d) > 30000: return
    u = VUPS.setdefault(uid, {'n': n, 'fps': fps, 'fr': {}, 't': now, 'size': 0, 'c': str(msg.get('c', ''))[:16]})
    if u['n'] != n: return
    fr = u['fr'].setdefault(f, {'np': np_, 'parts': {}})
    if p in fr['parts']: return
    try: b = base64.b64decode(d, validate=True)
    except Exception: return
    u['size'] += len(b); u['t'] = now
    if u['size'] > VID_MAXB: VUPS.pop(uid, None); return
    fr['parts'][p] = b

def videoEnd(msg):
    """Phone finished sending: build the video, or ask again for whatever got lost on the way."""
    import threading
    uid = str(msg.get('u', ''))[:24]; u = VUPS.get(uid)
    if not u: return {'t': 'vmiss', 'u': uid, 'all': True}
    miss = []
    for f in range(u['n']):
        fr = u['fr'].get(f)
        if fr is None: miss.append([f, -1])
        else: miss += [[f, p] for p in range(fr['np']) if p not in fr['parts']]
        if len(miss) >= 300: break
    if miss: return {'t': 'vmiss', 'u': uid, 'miss': miss}
    VUPS.pop(uid, None)
    frames = [b''.join(u['fr'][f]['parts'][p] for p in range(u['fr'][f]['np'])) for f in range(u['n'])]
    os.makedirs(os.path.join(MEDIADIR, 'uploads'), exist_ok=True)
    name = 'uploads/phone_vid_%s.mp4' % time.strftime('%Y%m%d_%H%M%S')
    VJOBS[uid] = {'state': 'run', 'name': name, 'err': ''}
    threading.Thread(target=_videoBuild, args=(uid, frames, u['fps'], os.path.join(MEDIADIR, name)), daemon=True).start()
    run("op('/project1/remote_cb').module.videoPoll(%r)" % uid, delayMilliSeconds=300)
    return {'t': 'vbusy', 'u': uid}

def _videoBuild(uid, frames, fps, path):
    """Runs in a background thread (no TouchDesigner calls here). Every frame is decoded and re-encoded."""
    import cv2, numpy as np
    try:
        w = None; size = None; tmp = path + '.part.mp4'; good = 0
        for b in frames:
            im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
            if im is None: continue
            if size is None:
                h0, w0 = im.shape[:2]; k = min(1.0, 1280.0 / max(w0, h0))
                size = (max(2, int(w0 * k) // 2 * 2), max(2, int(h0 * k) // 2 * 2))
                w = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*'mp4v'), fps, size)
            if im.shape[1] != size[0] or im.shape[0] != size[1]: im = cv2.resize(im, size)
            w.write(im); good += 1
        if w is not None: w.release()
        if good < 2: raise ValueError('no usable frames')
        os.replace(tmp, path)
        VJOBS[uid]['state'] = 'done'
    except Exception as e:
        VJOBS[uid].update(state='fail', err=str(e)[:80])

def videoPoll(uid):
    j = VJOBS.get(uid)
    if not j: return
    if j['state'] == 'run':
        run("op('/project1/remote_cb').module.videoPoll(%r)" % uid, delayMilliSeconds=300); return
    VJOBS.pop(uid, None)
    if j['state'] == 'done':
        mediaPlay(j['name'], fit=True, slot=MEDIA_UP['slot'] if MEDIA_UP['slot'] and not _C().par['M%dfile' % MEDIA_UP['slot']].eval() else None)
        _all({'t': 'vdone', 'u': uid, 'id': j['name']}); _allMedia(); _all(clipsMsg()); _publish(state(), active_only=True)
    else:
        _all({'t': 'err', 'msg': 'Video failed: ' + j['err']})

def mediaChunk(msg):
    """Image upload from the phone, in base64 chunks. Re-encoded as a clean JPEG (nothing else gets through)."""
    import base64, cv2, numpy as np
    now = time.time()
    for k in [k for k, u in UPLOADS.items() if now - u['t'] > 120]: UPLOADS.pop(k, None)
    uid, i, n = str(msg.get('u', ''))[:24], int(msg.get('i', -1)), int(msg.get('n', 0))
    if not uid or not (0 < n <= 200) or not (0 <= i < n): return None
    u = UPLOADS.setdefault(uid, {'n': n, 'parts': {}, 't': now, 'size': 0})
    d = base64.b64decode(str(msg.get('d', '')), validate=True)
    u['size'] += len(d); u['t'] = now
    if u['size'] > 8 * 1024 * 1024: UPLOADS.pop(uid, None); return 'too big'
    u['parts'][i] = d
    if len(u['parts']) < u['n']: return None
    data = b''.join(u['parts'][k] for k in range(u['n'])); UPLOADS.pop(uid, None)
    im = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if im is None: return 'not an image'
    h, w = im.shape[:2]; k = min(1.0, 1920.0 / max(w, h))
    if k < 1: im = cv2.resize(im, (int(w * k), int(h * k)))
    os.makedirs(os.path.join(MEDIADIR, 'uploads'), exist_ok=True)
    name = 'uploads/phone_%s.jpg' % time.strftime('%Y%m%d_%H%M%S')
    cv2.imwrite(os.path.join(MEDIADIR, name), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
    mediaPlay(name, slot=MEDIA_UP['slot'] if MEDIA_UP['slot'] and not _C().par['M%dfile' % MEDIA_UP['slot']].eval() else None)
    return 'ok'

def clipRec():
    C = _C()
    REC['frames'] = []; REC['times'] = []; C.par.Cliplen = 0
    if C.par.Camsrc.eval() == 'off': C.par.Camsrc = 'cam'
    C.par.Clipstate = 'rec'

def clipStop():
    """Stop recording, keep it as a new clip and start looping it."""
    import cv2, numpy as np, base64
    C = _C(); fr, ts = REC['frames'], REC['times']
    REC['frames'], REC['times'] = [], []
    if len(fr) < 3: C.par.Clipstate = 'off'; return None
    cid = time.strftime('%Y%m%d_%H%M%S')
    times = [round(x - ts[0], 4) for x in ts]
    thumb = ''
    try:
        im = cv2.imdecode(np.frombuffer(fr[len(fr) // 2], np.uint8), cv2.IMREAD_COLOR)
        h, w = im.shape[:2]; k = 192.0 / max(w, h)
        ok, b = cv2.imencode('.jpg', cv2.resize(im, (int(w * k), int(h * k))), [cv2.IMWRITE_JPEG_QUALITY, 70])
        thumb = base64.b64encode(b.tobytes()).decode('ascii')
    except Exception as e:
        print('clip thumb failed', e)
    try:
        os.makedirs(CLIPDIR, exist_ok=True)
        with open(os.path.join(CLIPDIR, cid + '.mjpg'), 'wb') as fh:
            for b in fr: fh.write(b)
        _E().writeJsonSafe(os.path.join(CLIPDIR, cid + '.json'), {'times': times, 'sizes': [len(b) for b in fr], 'thumb': thumb}, bak=False)
    except Exception as e:
        print('clip save failed', e)
    _clipScan()
    CLIPS[cid] = {'times': times, 'sizes': [len(b) for b in fr], 'thumb': thumb, 'dur': times[-1], 'frames': fr}
    while len(CLIPS) > 24: clipDel(sorted(CLIPS)[0])                # keep the newest 24
    clipPlay(cid)
    return cid

def clipPlay(cid):
    _clipScan()
    c = CLIPS.get(cid)
    if c is None: return False
    if c['frames'] is None:
        data = open(os.path.join(CLIPDIR, cid + '.mjpg'), 'rb').read(); fr, p = [], 0
        for n in c['sizes']: fr.append(data[p:p + n]); p += n
        c['frames'] = fr
    for k, v in CLIPS.items():                                   # long sets: don't keep every clip ever played in memory
        if k != cid: v['frames'] = None
    C = _C()
    CLIP.update(id=cid, t0=time.perf_counter(), last=-1)
    C.par.Cliplen = round(c['dur'], 1)
    if C.par.Camsrc.eval() == 'off': C.par.Camsrc = 'cam'
    C.par.Clipstate = 'loop'
    return True

def clipFrame():
    """Every frame while looping: show the frame for 'now' using the real recorded timing. Bounce = back and forth."""
    import bisect
    c = CLIPS.get(CLIP['id'])
    if not c or not c['frames'] or len(c['frames']) < 2: return
    fr, ts = c['frames'], c['times']
    C = _C(); dur = max(0.05, ts[-1])
    pos = (time.perf_counter() - CLIP['t0']) * float(C.par.Clipspeed.eval())
    if C.par.Clipbounce.eval():
        pos = pos % (2.0 * dur); pos = pos if pos <= dur else 2.0 * dur - pos
    else:
        pos = pos % dur
    i = min(len(fr) - 1, max(0, bisect.bisect_right(ts, pos) - 1))
    CAMF['t'] = time.perf_counter()
    if i == CLIP['last']: return
    img = jpegToRGBA(fr[i])
    if img is not None:
        CAMF['img'] = img; CAMF['new'] = True; CLIP['last'] = i

def clipLive():
    _C().par.Clipstate = 'off'; CLIP['id'] = None

def clipDel(cid):
    if CLIP['id'] == cid: clipLive()
    CLIPS.pop(cid, None)
    for ext in ('.mjpg', '.json'):
        try: os.remove(os.path.join(CLIPDIR, cid + ext))
        except Exception: pass

def _pars():
    C = _C()
    g = lambda n: C.par[n]                            # a setting missing from an older .toe is skipped, never a crash
    d = {s[0]: round(float(g(s[0]).eval()), 4) for s in SLIDERS if g(s[0]) is not None}
    for t in TOGGLES:
        if g(t) is not None: d[t] = bool(g(t).eval())
    d['Model'] = C.par.Model.eval(); d['Scene'] = C.par.Scene.eval(); d['Modelstyle'] = C.par.Modelstyle.eval()
    for t in TEXTMENUS:
        if g(t) is not None: d[t] = g(t).eval()
    d['Presetslot'] = int(C.par.Presetslot.eval()); d['Presetname'] = C.par.Presetname.eval()
    d['Cliplen'] = round(float(C.par.Cliplen.eval()), 1)
    for pre in ('Text', 'T2', 'T3'):
        d[pre + 'cm'] = int(C.par[pre + 'cm'].eval()); d[pre + 'ca'] = C.par[pre + 'ca'].eval(); d[pre + 'cb'] = C.par[pre + 'cb'].eval(); d[pre + 'cang'] = round(float(C.par[pre + 'cang'].eval()), 1)
    return d

def _presets():
    t = op('/project1/CAM_PRESETS')
    return [t[r, 'name'].val for r in range(1, t.numRows)]

def _presetData():
    """Each saved view's camera numbers, for the little movement icons on the phone."""
    t = op('/project1/CAM_PRESETS'); out = []
    keys = ('Orbit', 'Orbitspeed', 'Orbitsway', 'Elevation', 'Elevsway', 'Distance', 'Distsway', 'Roll', 'Rollsway', 'Shake', 'Fov')
    for r in range(1, t.numRows):
        d = {}
        for k in keys:
            try: d[k] = round(float(t[r, k].val or 0), 2)
            except Exception: d[k] = 0.0
        out.append(d)
    return out

def _presetsMoving():
    """Saved views whose camera keeps moving (circles / sways) - marked on the phone so they aren't mistaken for object spin."""
    t = op('/project1/CAM_PRESETS'); out = []
    for r in range(1, t.numRows):
        try: out.append(any(abs(float(t[r, k].val or 0)) > 0.01 for k in ('Orbitspeed', 'Orbitsway', 'Elevsway', 'Distsway', 'Rollsway')))
        except Exception: out.append(False)
    return out

def _layers():
    out = []
    for r in _E().layers():
        out.append({'k': r['key'], 'label': r['label'], 'g': r['group'], 'on': _E().fadeOn(r['key'], r['on'] in ('1', 'True', 'true')),
                    'amt': float(r['amt']), 'p1': float(r['p1']), 'p1label': r['p1label'],
                    'p1min': float(r['p1min']), 'p1max': float(r['p1max']), 'p1step': float(r['p1step']),
                    'col': r['key'] in _E().COLFX})
    return out

def _layersLive():
    return [[r['key'], int(_E().fadeOn(r['key'], r['on'] in ('1', 'True', 'true'))), round(float(r['amt']), 3), round(float(r['p1']), 3)] for r in _E().layers()]

def _audioDev():
    a = op('/project1/AUDIO')
    if a is None: return None
    d = [o for o in a.findChildren(type=audiodeviceinCHOP)]
    return d[0] if d else None

def audioInputs():
    """Sound inputs Windows offers (laptop mic, line-in, USB sound card...) for the AUDIO tab."""
    d = _audioDev()
    if d is None: return {'v': [], 'cur': ''}
    try: return {'v': [{'n': n, 'l': l} for n, l in zip(d.par.device.menuNames, d.par.device.menuLabels)][:12], 'cur': d.par.device.eval()}
    except Exception: return {'v': [], 'cur': ''}

# ---------------------------------------------------------------- recording the show (what the projector shows, before keystone)
# Motion-JPEG .mov + the audio input: cheap to encode, so the show keeps 60 fps (H.264 needs a paid TouchDesigner licence).
REC = {'t0': None, 'file': ''}
def recMsg(): return {'t': 'rec', 'fmt': REC.get('fmt', '16:9'), 'on': REC['t0'] is not None, 'secs': round(time.time() - REC['t0'], 1) if REC['t0'] else 0, 'file': os.path.basename(REC['file']), 'conv': len(RECCONV)}
def recStart(fmt='16:9'):
    m = op('/project1/rec')
    if m is None or REC['t0'] is not None: return
    d = os.path.join(project.folder, 'recordings'); os.makedirs(d, exist_ok=True)
    fmt = fmt if fmt in ('16:9', '9:16', '9:16b') else '16:9'; REC['fmt'] = fmt; recGuide(fmt)
    s_, v_ = op('/project1/rec_src'), op('/project1/rec_v')                 # 9:16 for phones: the middle cut out, or the whole picture on a blurred copy
    if s_ is not None: s_.par.index = 0 if fmt == '16:9' else 1
    if v_ is not None: v_.par.index = 1 if fmt == '9:16b' else 0
    REC['file'] = os.path.join(d, 'VJ_' + time.strftime('%Y-%m-%d_%H-%M-%S') + ('' if fmt == '16:9' else '_9x16') + '.mov')
    if op('/project1/AUDIO/source') is not None and m.par.audiochop.eval() != op('/project1/AUDIO/source'): m.par.audiochop = '/project1/AUDIO/source'
    m.par.file = REC['file']; m.par.record = True; REC['t0'] = time.time(); recGuide(fmt)
def recGuide(fmt):
    """The 9:16 frame + dimmed sides on the projector window only (OUT, the stream and the recording stay clean)."""
    s_, g_ = op('/project1/disp_src'), op('/project1/disp_guide')
    frame, rec = fmt == '9:16', REC['t0'] is not None
    on = REC.get('guide', True) and (frame or rec)
    if s_ is not None: s_.par.index = 1 if on else 0
    if g_ is not None:
        w = 720 * 9 / 16 / 1280.0; x0 = (1 - w) / 2
        g_.par.vec0valuex, g_.par.vec0valuey, g_.par.vec0valuez, g_.par.vec0valuew = (1.0 if frame else 0.0), (1.0 if rec else 0.0), x0, 1 - x0
def recAuto(phone):
    """A phone preset switches the recording (and the frame on screen) to 9:16; the next normal preset switches back."""
    if REC['t0'] is not None: return                              # never change the format in the middle of a take
    if phone and REC.get('fmt') != '9:16': REC['fmt'] = '9:16'; REC['auto'] = True
    elif not phone and REC.get('auto'): REC['fmt'] = '16:9'; REC['auto'] = False
    else: return
    recGuide(REC['fmt']); _all(recMsg())
def recStop(conv=True):
    m = op('/project1/rec')
    f = REC['file'] if REC['t0'] is not None else ''
    if m is not None: m.par.record = False
    if conv and f: run("op('/project1/remote_cb').module._recConv(%r, 6)" % f, delayFrames=30)     # once the recorder has let go of the file
    REC['t0'] = None; recGuide(REC.get('fmt', '16:9'))
    s_ = op('/project1/rec_src')
    if s_ is not None: run("op('/project1/rec_src').par.index = 0", delayFrames=10)     # the phone-format chain stops cooking
def recDiscard():
    """Stop and throw the take away (the file is deleted once the recorder has let go of it)."""
    f = REC['file']; recStop(conv=False); REC['file'] = ''
    if f: run("op('/project1/remote_cb').module._recDel(%r, 5)" % f, delayFrames=20)
RECCONV = set()
def _recConv(f, tries):
    """Finished takes become small .mp4 files (H.264 + AAC, compressed for sharing) in the background; the big .mov is removed once the .mp4 checks out."""
    if not os.path.exists(f) or not os.path.exists(FFMPEG): return
    try:
        with open(f, 'rb+'): pass                                  # still held by the recorder: try again a bit later
    except Exception:
        if tries > 0: run("op('/project1/remote_cb').module._recConv(%r, %d)" % (f, tries - 1), delayFrames=60)
        return
    import threading
    RECCONV.add(f); _all(recMsg())
    threading.Thread(target=_recConvT, args=(f,), daemon=True).start()
    run("op('/project1/remote_cb').module.prepPoll()", delayMilliSeconds=400)
def _recConvT(f):
    out = os.path.splitext(f)[0] + '.mp4'; tmp = os.path.splitext(f)[0] + '_conv.mp4'
    try:
        r = _prepRun([FFMPEG, '-y', '-v', 'error', '-i', f, '-c:v', 'libx264', '-preset', 'faster', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-threads', '2',
                      '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', tmp])
        if r.returncode == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 1024:
            os.replace(tmp, out)
            try: os.remove(f)
            except Exception: pass
        else:
            print('recording convert failed', f, (r.stderr or b'')[-300:])
            try: os.remove(tmp)
            except Exception: pass
    except Exception as e: print('recording convert failed', f, e)
    finally:
        RECCONV.discard(f); PREPQ.append(recMsg())

# ---------------------------------------------------------------- SONG: music tracks for the song timeline (music/, keyframes in <song>.vj.json)
MUSICDIR = os.path.join(project.folder, 'music')
AUD_EXT = ('.mp3', '.wav', '.m4a', '.aac', '.flac', '.ogg', '.opus')
SONGDL = {}                                                     # url -> {'state', 'pct', 'title'}
def _songFiles():
    os.makedirs(MUSICDIR, exist_ok=True)
    return sorted((f for f in os.listdir(MUSICDIR) if f.lower().endswith(AUD_EXT)), key=lambda f: -os.path.getmtime(os.path.join(MUSICDIR, f)))
def _songInfo(fn):
    """Duration + a 600-point loudness outline (cached next to the song)."""
    cache = os.path.join(MUSICDIR, os.path.splitext(fn)[0] + '.wave.json')
    try:
        d = json.load(open(cache, encoding='utf-8'))
        if d.get('m') == os.path.getmtime(os.path.join(MUSICDIR, fn)): return d
    except Exception: pass
    import array
    r = _prepRun([FFMPEG, '-v', 'error', '-i', os.path.join(MUSICDIR, fn), '-ac', '1', '-ar', '2000', '-f', 's16le', '-'])
    a = array.array('h', r.stdout or b''); n = len(a); dur = n / 2000.0; pk = []
    if n:
        step = max(1, n // 600)
        for k in range(0, n, step):
            seg = a[k:k + step]; pk.append(round(max(abs(min(seg)), abs(max(seg))) / 32768.0, 3))
    d = {'m': os.path.getmtime(os.path.join(MUSICDIR, fn)), 'dur': round(dur, 2), 'peaks': pk[:600]}
    try: json.dump(d, open(cache, 'w', encoding='utf-8'))
    except Exception: pass
    return d
def _songKeysPath(fn): return os.path.join(MUSICDIR, os.path.splitext(fn)[0] + '.vj.json')
def songMsg(full=False):
    E = _E(); S_ = E.SONG
    m = {'t': 'song', 'files': _songFiles(), 'file': S_['file'], 'dur': S_['dur'], 'pos': round(E.songPos(), 3), 'play': bool(S_['play']),
         'rec': bool(S_.get('rec')), 'keys': S_['keys'], 'dl': [dict(v, url=k) for k, v in SONGDL.items() if v['state'] != 'done']}
    if full: m['peaks'] = S_.get('peaks', [])
    return m
def _songLoadT(fn):
    try: info = _songInfo(fn)
    except Exception as e: info = {'dur': 0.0, 'peaks': []}; print('song info failed', e)
    PREPQ.append(('songready', fn, info))
def songLoaded(fn, info):
    E = _E(); E.songPlay(False, 0.0)
    try: keys = json.load(open(_songKeysPath(fn), encoding='utf-8'))
    except Exception: keys = {}
    E.SONG.update(file=fn, dur=float(info.get('dur') or 0), pos=0.0, keys=keys if isinstance(keys, dict) else {}, peaks=info.get('peaks', []), fxon={})
    C = _C(); C.par.File = os.path.join(MUSICDIR, fn).replace('\\', '/')
    f_ = op('/project1/AUDIO/file_in')
    if f_ is not None and f_.par.file.mode == ParMode.CONSTANT: f_.par.file = C.par.File.eval()
    _all(songMsg(True))
def _songDlT(url):
    import sys, shutil, subprocess, re
    st = SONGDL[url]
    try:
        py = sys.executable if os.path.basename(sys.executable).lower().startswith('python') else None
        py = py or shutil.which('python') or shutil.which('py')
        env = dict(os.environ, PYTHONPATH=PREPLIB, PYTHONIOENCODING='utf-8')
        cmd = [py, '-m', 'yt_dlp', '-x', '--audio-format', 'mp3', '--audio-quality', '2', '-o', os.path.join(MUSICDIR, '%(title).80s.%(ext)s'),
               '--no-playlist', '--newline', '--no-warnings', '--js-runtimes', 'node', '--ffmpeg-location', FFMPEG, '--print', 'before_dl:TITLE:%(title)s', '--no-simulate', url]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env, text=True, encoding='utf-8', errors='replace',
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0) | getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0))
        for line in p.stdout:
            line = line.strip()
            if line.startswith('TITLE:'): st['title'] = line[6:][:80]
            if line.startswith('ERROR'): st['why'] = 'YouTube is asking this computer to sign in (bot check) - try another site or put the file in the music folder' if 'not a bot' in line or 'Sign in' in line else line[6:160]
            m = re.search(r'\[download\]\s+([\d.]+)%', line)
            if m: st['pct'] = float(m.group(1))
        p.wait(); st['state'] = 'done' if p.returncode == 0 else 'fail'
    except Exception as e: st['state'] = 'fail'; print('song download failed', e)
    PREPQ.append(('songdl', url))
def songCmd(msg, reply):
    E = _E(); a = msg.get('do')
    if a == 'list': reply(songMsg(True)); return
    if a == 'load':
        fn = os.path.basename(str(msg.get('file', '')))
        if fn in _songFiles():
            import threading; threading.Thread(target=_songLoadT, args=(fn,), daemon=True).start(); _pollKick()
        return
    if a == 'dl':
        url = str(msg.get('url', '')).strip()
        if url.startswith('http') and (url not in SONGDL or SONGDL[url]['state'] != 'download'):     # a failed link can be tried again
            import threading; SONGDL[url] = {'state': 'download', 'pct': 0.0, 'title': ''}
            threading.Thread(target=_songDlT, args=(url,), daemon=True).start(); _pollKick()
        _all(songMsg()); return
    if not E.SONG['file']: return
    if a == 'play': E.songPlay(True, msg.get('pos'))
    elif a == 'pause': E.songPlay(False)
    elif a == 'seek':
        if E.SONG['play']: E.songPlay(True, float(msg.get('pos', 0)))
        else: E.SONG['pos'] = max(0.0, min(float(msg.get('pos', 0)), E.SONG['dur']))
    elif a == 'rec':                                             # the whole song from the start, recorded with the song as its sound
        if REC['t0'] is None: recStart(REC.get('fmt', '16:9'))
        E.SONG['rec'] = True; E.songPlay(True, 0.0)
    elif a == 'keys' and isinstance(msg.get('keys'), dict):
        k = msg['keys']; E.SONG['keys'] = k
        try: _E().writeJsonSafe(_songKeysPath(E.SONG['file']), k, bak=False, indent=1)
        except Exception as e: print('song keys not saved', e)
        if E.SONG['play']: E._songFx(E.songPos(), force=True)
    _all(songMsg()); _all(recMsg())
def _pollKick(): run("op('/project1/remote_cb').module.prepPoll()", delayMilliSeconds=400)

def _recDel(f, tries):
    try:
        if os.path.exists(f) and os.path.dirname(os.path.abspath(f)) == os.path.abspath(os.path.join(project.folder, 'recordings')): os.remove(f)
    except Exception:
        if tries > 0: run("op('/project1/remote_cb').module._recDel(%r, %d)" % (f, tries - 1), delayFrames=30)

TLIB_FILE = project.folder + '/td/textlib.json'               # SAVED WORDS: text buttons shared by every remote
def tlibGet():
    try:
        v = json.load(open(TLIB_FILE, encoding='utf-8'))
        return [str(x) for x in v if isinstance(x, str) and x.strip()][:60]
    except Exception: return []
def tlibEdit(do, v):
    L = tlibGet(); v = str(v or '')[:900]
    if not v.strip(): return L
    if do == 'add': L = [v] + [x for x in L if x != v]
    elif do == 'del': L = [x for x in L if x != v]
    L = L[:60]
    try:
        tmp = TLIB_FILE + '.tmp'; json.dump(L, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, TLIB_FILE)
    except Exception as e: print('textlib save failed', e)
    return L

def state():
    C = _C()
    return {'t': 'state', 'prep': prepMsg()['jobs'], 'rec': recMsg(), 'pars': _pars(), 'presets': _presets(), 'presetmov': _presetsMoving(), 'presetdata': _presetData(), 'layers': _layers(), 'looks': _E().lookNames(),
            'queue': {'v': _E().qMsg()['v'], 'pos': _E().qMsg()['pos']}, 'lcols': {k: v for k, v in _E().LCOL.items()},
            'fxbeat': sorted(_E().BEATFX), 'tfx': _E().tLive(), 'tcol': {t: dict(v) for t, v in _E().TCOL.items()},
            'bank': _E().bankList(), 'archn': len(_E().archList()), 'gord': _E().groupOrder(), 'b': _E().S.get('bank', 0), 'mons': _E().projMonitors(), 'quick': _E().quickAll(), 'tlib': tlibGet(), 'store': _E().storeInfo(), 'local': localLink(),
            'models': [dict({'name': n, 'label': l, 'anim': n.startswith('anim_')}, **({'loop': _E().animLoop(_E().animInfo(n))} if n.startswith('anim_') else {}))
                       for n, l in zip(C.par.Model.menuNames, C.par.Model.menuLabels)],
            'audioin': audioInputs(),
            'sliders': [dict(zip(('p', 'label', 'min', 'max', 'step', 'group'), s)) for s in SLIDERS]}

def _send(dat, client, obj):
    try: dat.webSocketSendText(client, json.dumps(obj))
    except Exception: CLIENTS.discard(client)

RELAY = {'host': 'broker.hivemq.com', 'tcp': 1883, 'wss': 'wss://broker.hivemq.com:8884/mqtt',
         'page': 'https://gryva.github.io/moai-vj/'}

def relayKey():
    C = _C()
    k = C.par.Remotekey.eval() if hasattr(C.par, 'Remotekey') else ''
    if not k:
        import secrets
        k = secrets.token_hex(6)
        try: C.par.Remotekey = k
        except Exception: pass
    return k

def relayBase(): return 'moaivj/' + relayKey()

def relayLink(): return RELAY['page'] + '#k=' + relayKey()

def _mqs():
    out = []
    for n in ('remote_mqtt', 'remote_mqtt2', 'remote_mqtt3'):
        m = op('/project1/' + n)
        if m is not None and m.isConnected: out.append(m)
    return out

def _mq():
    l = _mqs()
    return l[0] if l else None

def _publish(obj, retain=False, active_only=False):
    ms = _mqs()
    if active_only:                                   # live meters: only relays a phone used in the last 30 s
        now = time.perf_counter()
        ms = [m for m in ms if now - SEEN.get(m.name, -1e9) < 30]
    if not ms: return
    topic, data = relayBase() + '/' + obj.get('t', 'evt'), json.dumps(obj).encode('utf-8')
    for m in ms:
        try: m.publish(topic, data, qos=0, retain=retain)
        except Exception as e: print('relay publish failed', m.name, e)

def _all(obj, skip=None, retain=False):
    dat = op('/project1/remote_server')
    for c in list(CLIENTS):
        if c != skip: _send(dat, c, obj)
    _publish(obj, retain, active_only=not retain)     # the internet relays only get updates while a phone actually uses them

def _allMedia():
    _all(mediaMsg()); mediaThumbs(_all)

def _thumbsPaced(reply, items, gap=3):
    """Send preset pictures a few frames apart instead of all at once."""
    for idx, (s_, img_) in enumerate(list(items.items())):
        try: run("args[0]({'t': 'thumb', 's': args[1], 'img': args[2]})", reply, int(s_), img_, delayFrames=2 + idx * gap)
        except Exception as e: print('thumb send failed', e)

def _phones():
    now = time.perf_counter()
    return bool(CLIENTS) or any(now - t < 30 for t in SEEN.values())

def broadcastMeters():
    if not _phones(): return                          # nobody listening -> no work, no traffic
    now = time.perf_counter(); f = _E().S['frame']                 # real frames drawn (absTime skips when throttled)
    if now - LIVE['t'] > 0.5:
        LIVE['fps'] = (f - LIVE['f']) / (now - LIVE['t']); LIVE['t'], LIVE['f'] = now, f
    S = _E().S
    msg = {'t': 'm', 'l': round(S['low'], 3), 'm': round(S['mid'], 3), 'h': round(S['high'], 3),
           'k': round(S['kick'], 3), 'v': round(S['level'], 3), 'fps': round(LIVE['fps']), 'b': S.get('bank', 0),
           'db': round(_E().A.get('lvl', -120.0), 1), 'ag': round(_E().A.get('ag', 1.0), 1)}
    C_ = _C(); vt = {}
    for i in range(1, 7):                                       # where each playing video is (for the cue timeline)
        if C_.par['M%don' % i].eval() and C_.par['M%dkind' % i].eval() == 'video':
            x = _E().vidTime(i)
            if x: vt[i] = [round(x[0], 2), round(x[1], 2)]
    if vt: msg['vt'] = vt
    LAST['n'] += 1
    full = LAST['n'] % 40 == 0                        # full resync every ~10 s, otherwise only changes
    P, L = _pars(), _layersLive()
    if full or P != LAST['pars']: msg['pars'] = P; LAST['pars'] = P
    if full or L != LAST['L']: msg['L'] = L; LAST['L'] = L
    LT = _E().tLive()
    if full or LT != LAST.get('LT'): msg['LT'] = LT; LAST['LT'] = LT
    dat = op('/project1/remote_server')
    for c in list(CLIENTS): _send(dat, c, msg)
    _publish(msg, active_only=True)

# ---------------------------------------------------------------- HTTP
def _prepServe(request, response, jid):
    """The small preview copy of a downloaded video, in 1 MB pieces (the browser asks for ranges, so playback and seeking work)."""
    import re
    j = PREP.get(jid); f = j and j.get('pv')
    if not f or not os.path.isfile(f):
        response['statusCode'] = 404; response['statusReason'] = 'Not Found'; response['data'] = 'not found'; return response
    size = os.path.getsize(f); rng = str(request.get('Range') or request.get('range') or '')
    m = re.match(r'bytes=(\d*)-(\d*)', rng); a = int(m.group(1)) if m and m.group(1) else 0
    b = int(m.group(2)) if m and m.group(2) else size - 1
    b = min(b, a + 1024 * 1024 - 1, size - 1)
    with open(f, 'rb') as fh: fh.seek(a); data = fh.read(b - a + 1)
    response['statusCode'] = 206; response['statusReason'] = 'Partial Content'
    response['content-type'] = 'video/mp4'; response['accept-ranges'] = 'bytes'; response['content-range'] = 'bytes %d-%d/%d' % (a, b, size)
    response['cache-control'] = 'no-cache'; response['data'] = data
    return response

def onHTTPRequest(dat, request, response):
    uri = request.get('uri', '/').split('?')[0]
    if uri.startswith('/prep/') and uri.endswith('.mp4'): return _prepServe(request, response, uri[6:14])
    if uri in ('', '/'): uri = '/index.html'
    root_ = os.path.normpath(WEB); path = os.path.normpath(os.path.join(root_, uri.lstrip('/')))
    if os.path.commonpath([root_, path]) != root_ or not os.path.isfile(path):
        response['statusCode'] = 404; response['statusReason'] = 'Not Found'; response['data'] = 'not found'
        return response
    ext = os.path.splitext(path)[1].lower()
    with open(path, 'rb') as f: data = f.read()
    response['statusCode'] = 200; response['statusReason'] = 'OK'
    response['content-type'] = MIME.get(ext, 'application/octet-stream')
    response['cache-control'] = 'no-cache'
    response['data'] = data.decode('utf-8') if ext in ('.html', '.js', '.css', '.json', '.svg', '.webmanifest') else data
    return response

# ---------------------------------------------------------------- WebSocket
def onWebSocketOpen(dat, client, uri):
    CLIENTS.add(client)
    _send(dat, client, state())

def onWebSocketClose(dat, client):
    CLIENTS.discard(client)

def onWebSocketReceiveText(dat, client, data):
    try: msg = json.loads(data)
    except Exception: return
    CLIENTS.add(client)                               # self-healing: a phone that talks is always on the list (survives code reloads)
    r = lambda o: _send(dat, client, o)
    r.local = True                                    # direct link: may be told the computer's addresses (never sent to the public relays)
    handle(msg, r)

# ---------------------------------------------------------------- addresses for the direct link
# The phone keeps every address of this computer (Wi-Fi, USB cable, Bluetooth) and moves to another when one goes quiet.
HOSTS = {'v': [], 't': 0, 'busy': False}

def _hostsRefresh():
    if HOSTS['busy'] or time.time() - HOSTS['t'] < 4: return
    try:                                              # cheap check first: only ask Windows for details when an address changed
        import socket
        ips = sorted({a[4][0] for a in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)})
    except Exception: ips = None
    if ips is not None and ips == HOSTS.get('ips') and HOSTS['v']:
        HOSTS['t'] = time.time(); return
    HOSTS['ips'] = ips
    HOSTS['busy'] = True
    import threading
    def job():
        try:
            import subprocess
            cmd = ("Get-NetIPAddress -AddressFamily IPv4 | ForEach-Object { $a = Get-NetAdapter -InterfaceIndex $_.InterfaceIndex -ErrorAction SilentlyContinue; "
                   "if ($a -and $a.Status -eq 'Up') { $_.IPAddress + '|' + $a.InterfaceDescription } }")
            r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd], capture_output=True, text=True, timeout=15, creationflags=0x08000000)
            out = []
            for ln in r.stdout.splitlines():
                ip, _, d = ln.strip().partition('|'); dl = d.lower()
                if not ip or ip.startswith(('127.', '169.254.')) or any(w in dl for w in ('hyper-v', 'virtual', 'loopback', 'vpn', 'tap-', 'wintun')): continue
                k = 'USB' if ('ndis' in dl or 'usb' in dl) else 'BT' if 'bluetooth' in dl else 'WIFI' if any(w in dl for w in ('wi-fi', 'wireless', 'wlan', '802.11')) else 'LAN'
                out.append({'ip': ip, 'k': k})
            if out: HOSTS['v'] = out
        except Exception: pass
        HOSTS['t'] = time.time(); HOSTS['busy'] = False
    threading.Thread(target=job, daemon=True).start()

def hostsMsg():
    _hostsRefresh()
    return {'t': 'hosts', 'v': HOSTS['v']}

def authToken():
    import hashlib
    pw = _C().par.Remotepass.eval()
    return hashlib.sha256((relayKey() + ':' + pw).encode('utf-8')).hexdigest() if pw else ''

# ---------------------------------------------------------------- security
# Phones never send the password or the token. Each command is {p: <json text>, s: HMAC-SHA256(token, p)}.
# p carries a timestamp; a signature is accepted once, within 2 minutes. Wrong guesses are rate limited.
SIGS = {}                     # signature -> expiry (replay protection)
FAILS = []                    # times of failed logins

def _hm(tok, text):
    import hmac, hashlib
    return hmac.new(tok.encode('utf-8'), text.encode('utf-8'), hashlib.sha256).hexdigest()

def _verify(msg):
    """-> (inner message, ok)"""
    import hmac
    tok = authToken()
    if 'p' not in msg:
        return msg, not tok                                   # unsigned: only allowed when no password is set
    try: inner = json.loads(str(msg['p']))
    except Exception: return {}, False
    if not isinstance(inner, dict): return {}, False
    if not tok: return inner, True
    if not hmac.compare_digest(str(msg.get('s', '')), _hm(tok, str(msg['p']))): return inner, False
    now = time.time()
    if abs(now * 1000.0 - float(inner.get('ts', 0))) > 120000: return inner, False
    for k in [k for k, e in SIGS.items() if e < now]: SIGS.pop(k, None)
    if msg['s'] in SIGS: return inner, False                   # replayed
    SIGS[msg['s']] = now + 130
    return inner, True

def _tooManyFails():
    now = time.time()
    while FAILS and FAILS[0] < now - 60: FAILS.pop(0)
    return len(FAILS) >= 8

def streamKey(minute):
    tok = authToken()
    return bytes.fromhex(_hm(tok, 'stream:%d' % minute)[:32]) if tok else b''

def streamCheck(payload):
    """Camera / drawing frames start with a 16-byte key that changes every minute. -> frame bytes or None"""
    if not isinstance(payload, (bytes, bytearray)): return None
    if not authToken(): return bytes(payload)
    m = int(time.time() // 60); head = bytes(payload[:16])
    import hmac
    for k in (m, m - 1, m + 1, m - 2):
        if hmac.compare_digest(head, streamKey(k)): return bytes(payload[16:])
    return None

SLIDERDEF = {}

def _clean(p, v):
    """Clamp / type-check a value sent by a phone."""
    if not SLIDERDEF: SLIDERDEF.update({s[0]: (s[2], s[3]) for s in SLIDERS})
    if p in SLIDERDEF: lo, hi = SLIDERDEF[p]; return min(hi, max(lo, float(v)))
    if p in TOGGLES: return bool(v)
    if p.endswith('cues'):                                        # video cues: [{t0, t1, k, tgt, fade}]
        v = json.loads(v) if isinstance(v, str) else v
        if not isinstance(v, list) or len(v) > 40: raise ValueError('bad cues')
        keys = {r['key'] for r in _E().layers()}; out = []
        for c in v:
            if not isinstance(c, dict) or str(c.get('k')) not in keys: continue
            out.append({'t0': round(max(0.0, float(c.get('t0', 0))), 2), 't1': round(max(0.0, float(c.get('t1', 0))), 2), 'k': str(c['k']),
                        'tgt': 'all' if c.get('tgt') == 'all' else 'layer', 'fade': round(min(600.0, max(0.0, float(c.get('fade', 0) or 0))), 2)})
        return json.dumps(out, separators=(',', ':'))
    if p.endswith('blend'):
        v = str(v)
        if v not in _E().BLENDS: raise ValueError('bad blend')
        return v
    if p == 'Noreact':
        ok = _E().LAYER_IDS
        return ','.join(k for k in dict.fromkeys(str(v).split(',')) if k in ok)
    if p.endswith('keyhex') or p[-4:-1] == 'nzc' or p.endswith('rcol') or p.endswith('rcol2'):
        import re
        v = str(v).strip().lower()
        if not re.fullmatch(r'#[0-9a-f]{6}', v): raise ValueError('bad colour')
        return v
    if p in TEXTMENUS or p in ('Scene', 'Modelstyle', 'Model'): return str(v)[:900 if p in ('Textstr', 'T2str', 'T3str') else 120]   # text can be a whole crawl
    return float(v)

def _ensurePars():
    """Settings added after the project was built: create them if this .toe doesn't have them yet."""
    try:
        C = op('/project1/CONTROLS')
        if not hasattr(C.par, 'Automic'): C.par.Gain.page.appendToggle('Automic', label='Room mic mode')
        if not hasattr(C.par, 'Nobeat'): C.par.Gain.page.appendToggle('Nobeat', label='Beat off (whole picture)')
        if not hasattr(C.par, 'Mapon'):                            # PROJECTION MAPPING: 3 surfaces, laid out for a room corner to start
            pg_ = C.appendCustomPage('Mapping'); pg_.appendToggle('Mapon', label='Mapping on'); pg_.appendToggle('Maptest', label='Mapping test grid')
            CORN = {1: [(0.0, 0.0), (0.5, 0.0), (0.5, 0.62), (0.0, 0.78)], 2: [(0.5, 0.0), (1.0, 0.0), (1.0, 0.78), (0.5, 0.62)], 3: [(0.0, 0.78), (0.5, 0.62), (1.0, 0.78), (0.5, 1.0)]}
            for n in (1, 2, 3):
                pg_.appendToggle('Sf%don' % n, label='Surface %d on' % n)[0].val = True
                p_ = pg_.appendStr('Sf%dsrc' % n, label='Surface %d picture' % n)[0]; p_.default = 'all'; p_.val = 'all'
                p_ = pg_.appendFloat('Sf%dbright' % n, label='Surface %d brightness' % n)[0]; p_.default = 1.0; p_.val = 1.0
                p_ = pg_.appendFloat('Sf%dsoft' % n, label='Surface %d soft edges' % n)[0]; p_.default = 0.0; p_.val = 0.0
                for (x, y), c in zip(CORN[n], 'abcd'):
                    p_ = pg_.appendFloat('Sf%d%sx' % (n, c))[0]; p_.default = x; p_.val = x
                    p_ = pg_.appendFloat('Sf%d%sy' % (n, c))[0]; p_.default = y; p_.val = y
        if hasattr(C.par, 'Mapon') and not hasattr(C.par, 'Sf1look'):   # each surface its own look, so the 3 walls differ from the start
            pg_ = C.par.Mapon.page
            for n, lk, hu in ((1, 'none', 0.0), (2, 'mirror', 0.33), (3, 'kaleido', 0.66)):
                p_ = pg_.appendStr('Sf%dlook' % n, label='Surface %d look' % n)[0]; p_.default = 'none'; p_.val = lk
                p_ = pg_.appendStr('Sf%dcol' % n, label='Surface %d colour' % n)[0]; p_.default = 'none'; p_.val = 'none'
                p_ = pg_.appendFloat('Sf%dhue' % n, label='Surface %d colour shift' % n)[0]; p_.default = 0.0; p_.val = hu
        if hasattr(C.par, 'Mapon') and not hasattr(C.par, 'Sf1zoom'):   # the picture inside each surface: move / size / turn; which surface is on top
            pg_ = C.par.Mapon.page
            p_ = pg_.appendStr('Maptop', label='Mapping surface on top')[0]; p_.default = '0'; p_.val = '0'
            for n in (1, 2, 3):
                for k, l, dv in (('px', 'move x', 0.0), ('py', 'move y', 0.0), ('zoom', 'size', 1.0), ('rot', 'turn', 0.0)):
                    p_ = pg_.appendFloat('Sf%d%s' % (n, k), label='Surface %d picture %s' % (n, l))[0]; p_.default = dv; p_.val = dv
        if hasattr(C.par, 'Mapon') and not hasattr(C.par, 'Sf1asp'):    # the picture's shape inside each surface (stretch wide / tall)
            for n in (1, 2, 3):
                p_ = C.par.Mapon.page.appendFloat('Sf%dasp' % n, label='Surface %d picture shape' % n)[0]; p_.default = 1.0; p_.val = 1.0
        fx = op('/project1/fx_src')
        for i in range(1, 7):                          # per layer: fill the screen (crop) or show the whole picture
            if not hasattr(C.par, 'M%dfit' % i):
                C.par['M%dfzoom' % i].page.appendToggle('M%dfit' % i, label='M%d whole picture' % i)
            C.par['M%dfit' % i].default = True                 # new pictures / videos: the whole picture, nothing cut off
            if fx is not None:
                vp = fx.par['vec%dvaluex' % (18 + i)]
                want = "op('/project1/CONTROLS').par.M%dfzoom * (-1 if op('/project1/CONTROLS').par.M%dfit else 1)" % (i, i)
                if vp is not None and vp.expr != want and 'M%dfzoom' % i in (vp.expr or ''): vp.expr = want
        if C.par.Master.default != 1.0: C.par.Master.default = 1.0      # TUNE brightness starts at 1
        pg = C.par.Opmodel.page                         # per layer opacity + blend mode
        for n_ in ('Allalpha', 'Allcontrast'):                       # whole picture: opacity (fade to black) + contrast
            if not hasattr(C.par, n_): pp = C.par.Opmodel.page.appendFloat(n_, label=n_)[0]; pp.default = 1.0; pp.val = 1.0
        for n_, dv in (('Beatpulse', 0.0), ('Pulsedecay', 0.35)):
            if not hasattr(C.par, n_): pp = C.par.Opmodel.page.appendFloat(n_, label=n_)[0]; pp.default = dv; pp.val = dv
        if not hasattr(C.par, 'Fxfade'): pp = pg.appendFloat('Fxfade', label='Effect fade (s)')[0]; pp.default = 0.0; pp.val = 0.0
        if not hasattr(C.par, 'Allspeed'): pp = pg.appendFloat('Allspeed', label='Overall speed')[0]; pp.default = 1.0; pp.val = 1.0; pp.normMin = 0.0; pp.normMax = 3.0
        if not hasattr(C.par, 'Motion3d'): pp = pg.appendFloat('Motion3d', label='3D speed')[0]; pp.default = 1.0; pp.val = 1.0; pp.normMin = 0.0; pp.normMax = 2.0
        for n, dv in [('M%dalpha' % i, 1.0) for i in range(1, 7)] + [('Alphamodel', 1.0), ('Alphadraw', 1.0)] + [('M%dcontrast' % i, 1.0) for i in range(1, 7)] + [('Contrastmodel', 1.0), ('Contrastdraw', 1.0)]:
            if not hasattr(C.par, n): pp = pg.appendFloat(n, label=n)[0]; pp.default = dv; pp.val = dv
        for n, dv in [('M%dblend' % i, 'normal') for i in range(1, 7)] + [('Modelblend', 'normal'), ('Drawblend', 'screen')]:
            if not hasattr(C.par, n): pp = pg.appendStr(n, label=n)[0]; pp.default = dv; pp.val = dv
        fx = op('/project1/fx_src'); E_ = _E()
        if fx is not None and E_.BLI.get('ct') is None:
            names = {fx.par['vec%dname' % k].eval(): k for k in range(40) if fx.par['vec%dname' % k] is not None}
            for want in (('uAL1', 'uAL2', 'uBL1', 'uBL2'), ('uCT1', 'uCT2')):
                if want[0] in names: continue
                for f_ in (fx, op('/project1/lyr1')):           # lyr1 (single-layer preview) shares the shader: neutral values
                    if f_ is None: continue
                    nm_ = {f_.par['vec%dname' % k].eval() for k in range(40) if f_.par['vec%dname' % k] is not None}
                    if want[0] in nm_: continue
                    free = [k for k in range(40) if f_.par['vec%dname' % k] is not None and not f_.par['vec%dname' % k].eval()][:len(want)]
                    for k, nm in zip(free, want):
                        f_.par['vec%dname' % k] = nm
                        for ax in 'xyzw': f_.par['vec%dvalue%s' % (k, ax)] = 0.0 if nm.startswith('uBL') else 1.0
                        if f_ is fx: names[nm] = k
            if names.get('uAL2') == names.get('uAL1', -9) + 1 and names.get('uBL2') == names.get('uBL1', -9) + 1:
                E_.BLI.update({'al': names['uAL1'], 'bl': names['uBL1']})
            if names.get('uCT2') == names.get('uCT1', -9) + 1: E_.BLI['ct'] = names['uCT1']
        NZ = [('nzscale', 3.0), ('nzspeed', 0.3), ('nzdetail', 5), ('nzwarp', 0.4), ('nzcontrast', 1.2), ('nzdir', 0.0), ('nzreact', 0.5),
              ('nzbright', 1.0), ('nzsteps', 0), ('nzseed', 0), ('nzarough', 0.5), ('nzaglow', 1.0), ('nzafade', 1.0), ('nzarays', 1.0), ('nzastars', 0.6), ('nzasoft', 0.55), ('nzasway', 0.6), ('nzaswsp', 1.0), ('nzacloud', 0.0), ('nzacop', 0.75), ('nzacsz', 1.0), ('nzacsp', 0.5), ('nzasky', 4.0), ('nzapersp', 0.88), ('nzalean', 0.95), ('nzamoon', 1.0), ('nzamevery', 60.0), ('nzamstay', 15.0), ('nzamsize', 1.0), ('nzamoff', 0.0), ('nzacurve', 0.7)]
        for i in range(1, 7):                          # NOISE source settings, per media layer
            m = C.par['M%dkind' % i]
            if m is not None and m.menuNames and 'noise' not in m.menuNames:
                m.menuNames = list(m.menuNames) + ['noise']; m.menuLabels = list(m.menuLabels) + ['Noise']
            pg = C.par['M%dfzoom' % i].page
            for n, dv in NZ:
                if not hasattr(C.par, 'M%d%s' % (i, n)):
                    pp = pg.appendFloat('M%d%s' % (i, n), label='M%d noise %s' % (i, n[2:]))[0]; pp.default = dv; pp.val = dv
            for n, names, dv in (('nztype', ['smooth', 'clouds', 'ridges', 'cells', 'marble', 'waves', 'static', 'plasma', 'aurora'], 'clouds'),
                                 ('nzcmode', ['two', 'three', 'rainbow', 'mono'], 'three')):
                if not hasattr(C.par, 'M%d%s' % (i, n)):
                    pp = pg.appendMenu('M%d%s' % (i, n), label='M%d noise %s' % (i, n[2:]))[0]; pp.menuNames = names; pp.menuLabels = [x.title() for x in names]; pp.default = dv; pp.val = dv
                pp = C.par['M%d%s' % (i, n)]
                if list(pp.menuNames) != names: pp.menuNames = names; pp.menuLabels = [x.title() for x in names]      # new kinds (aurora) on older projects
            for n, dv in (('nzc1', '#05030a'), ('nzc2', '#7b2cff'), ('nzc3', '#22e6ff')):
                if not hasattr(C.par, 'M%d%s' % (i, n)):
                    pp = pg.appendStr('M%d%s' % (i, n), label='M%d noise colour' % i)[0]; pp.default = dv; pp.val = dv
        if not hasattr(C.par, 'Noreact'): C.par.Links.page.appendStr('Noreact', label='Layers ignoring the music')
        if absTime.frame < 900 and C.par.Autopilot.eval(): C.par.Autopilot = False      # the show always starts with autopilot OFF
        C.par.Autopilot.default = False
        if not hasattr(C.par, 'Aplost'): C.par.Autopilot.page.appendToggle('Aplost', label='Remote lost -> autopilot')
        sa = C.par.Spinaxis                                    # FREE spin: any axis
        if 'free' not in sa.menuNames: sa.menuNames = list(sa.menuNames) + ['free']; sa.menuLabels = list(sa.menuLabels) + ['Free']
        for n_ in ('Axtilt', 'Axlean'):
            if not hasattr(C.par, n_): pp = C.par.Tilt.page.appendFloat(n_, label=n_)[0]; pp.default = 0.0; pp.val = 0.0
        try:                                                   # every shipped font can be picked (the menu only takes listed names)
            for pre in ('Text', 'T2', 'T3'):
                fp = C.par[pre + 'font']; add = [k for k in _E().TFONTFILES if k not in fp.menuNames]
                if add: fp.menuNames = list(fp.menuNames) + add; fp.menuLabels = list(fp.menuLabels) + add
        except Exception as er: print('font menu', er)
        for pre in ('Text', 'T2', 'T3'):                       # TYPE: alignment, spacing, Star Wars crawl
            pg = C.par[pre + 'size'].page
            if not hasattr(C.par, pre + 'align'): pp = pg.appendStr(pre + 'align', label=pre + ' align')[0]; pp.default = 'center'; pp.val = 'center'
            if not hasattr(C.par, pre + 'fill'): pp = pg.appendStr(pre + 'fill', label=pre + ' fill')[0]; pp.default = 'colour'; pp.val = 'colour'
            if not hasattr(C.par, pre + 'blend'): pp = pg.appendStr(pre + 'blend', label=pre + ' blend')[0]; pp.default = 'normal'; pp.val = 'normal'
            for k, dv in (('letter', 0.0), ('word', 0.0), ('line', 1.0), ('ctilt', 0.6), ('cspeed', 0.5)):
                if not hasattr(C.par, pre + k): pp = pg.appendFloat(pre + k, label=pre + ' ' + k)[0]; pp.default = dv; pp.val = dv
            if not hasattr(C.par, pre + 'crawl'): pp = pg.appendToggle(pre + 'crawl', label=pre + ' crawl')[0]; pp.default = False; pp.val = False
        if not hasattr(C.par, 'Trreplay'): pp = C.par.Autopilot.page.appendToggle('Trreplay', label='Transitions replay the old look')[0]; pp.default = False; pp.val = False
        if not hasattr(C.par, 'Transtyle'): pp = C.par.Autopilot.page.appendStr('Transtyle', label='Preset transition style')[0]; pp.default = 'adaptive'; pp.val = 'adaptive'
        for i in range(1, 7):                          # any background colour can be removed (picked on the remote)
            m = C.par['M%dkeycolor' % i]
            if m is None: continue
            if 'custom' not in m.menuNames:
                m.menuNames = ['auto', 'green', 'blue', 'custom']; m.menuLabels = ['Auto', 'Green', 'Blue', 'Picked']
            if not hasattr(C.par, 'M%dkeyhex' % i):
                pp = m.page.appendStr('M%dkeyhex' % i, label='M%d key colour' % i)[0]; pp.default = '#00ff00'; pp.val = '#00ff00'
            if not hasattr(C.par, 'M%dcues' % i):                       # VIDEO CUES: effects on at set times of the video
                pp = m.page.appendStr('M%dcues' % i, label='M%d video cues' % i)[0]; pp.default = '[]'; pp.val = '[]'
            if not hasattr(C.par, 'M%dcueon' % i):
                pp = m.page.appendToggle('M%dcueon' % i, label='M%d cues on' % i)[0]; pp.default = True; pp.val = True
            for nm, lb in (('mirror', 'mirror'), ('flip', 'flip upside down')):
                if not hasattr(C.par, 'M%d%s' % (i, nm)): m.page.appendToggle('M%d%s' % (i, nm), label='M%d %s' % (i, lb))
            if not hasattr(C.par, 'M%drcol' % i):                       # RECTANGLE layers: a plain colour card
                pp = m.page.appendStr('M%drcol' % i, label='M%d rectangle colour' % i)[0]; pp.default = '#000000'; pp.val = '#000000'
            for n_, dv in (('thick', 0.0), ('edge', 0.5), ('cnt', 9.0), ('lsp', 1.0), ('lspin', 0.0), ('lwave', 0.0), ('lturn', 0.0)):   # GIF thickness + clone layouts
                if not hasattr(C.par, 'M%d%s' % (i, n_)): pp = m.page.appendFloat('M%d%s' % (i, n_), label='M%d %s' % (i, n_))[0]; pp.default = dv; pp.val = dv
            if not hasattr(C.par, 'M%dlay' % i): pp = m.page.appendStr('M%dlay' % i, label='M%d layout' % i)[0]; pp.default = 'single'; pp.val = 'single'
            for n_, dv in (('cspin', 0.0), ('cstag', 0.5), ('csz', 1.0), ('lzoom', 1.0), ('gcols', 0.0), ('gbrick', 0.0), ('lscx', 0.0), ('lscy', 0.0)):
                if not hasattr(C.par, 'M%d%s' % (i, n_)): pp = m.page.appendFloat('M%d%s' % (i, n_), label='M%d %s' % (i, n_))[0]; pp.default = dv; pp.val = dv
            if not hasattr(C.par, 'M%dbounce' % i): pp = pg.appendToggle('M%dbounce' % i, label='M%d bounce (forward, then backward)' % i)[0]; pp.default = False; pp.val = False
            for n_, dv in (('aspd', 1.0), ('aamt', 0.5), ('atile', 3.0), ('agap', 0.0), ('ablend', 0.0)):         # text-style animation for this layer
                if not hasattr(C.par, 'M%d%s' % (i, n_)): pp = m.page.appendFloat('M%d%s' % (i, n_), label='M%d %s' % (i, n_))[0]; pp.default = dv; pp.val = dv
            for n_, dv in (('caxis', 'y'), ('pat', 'order'), ('file2', ''), ('file3', ''), ('file4', ''), ('file5', ''), ('file6', ''), ('file7', ''), ('file8', ''), ('anim', 'static'), ('adir', 'left')):
                if not hasattr(C.par, 'M%d%s' % (i, n_)): pp = m.page.appendStr('M%d%s' % (i, n_), label='M%d %s' % (i, n_))[0]; pp.default = dv; pp.val = dv
            for n_, dv in (('rcol2', '#ff3da8'), ('rfill', 'solid')):         # RECTANGLE depth: gradients, shape, motion
                if not hasattr(C.par, 'M%d%s' % (i, n_)): pp = m.page.appendStr('M%d%s' % (i, n_), label='M%d rect %s' % (i, n_))[0]; pp.default = dv; pp.val = dv
            for n_, dv in (('rang', 0.0), ('rstripes', 8.0), ('rflow', 0.0), ('rbeat', 0.0), ('rw', 1.0), ('rh', 1.0), ('rround', 0.0), ('rline', 0.0), ('rsoft', 0.0)):
                if not hasattr(C.par, 'M%d%s' % (i, n_)): pp = m.page.appendFloat('M%d%s' % (i, n_), label='M%d rect %s' % (i, n_))[0]; pp.default = dv; pp.val = dv
            P_ = op('/project1'); sw = P_.op('msrc%d' % i)
            if sw is not None and P_.op('rectg%d' % i) is None and P_.op('rectfill_src') is not None:
                r = P_.create(td.glslTOP, 'rectg%d' % i); r.nodeX = sw.nodeX - 200; r.nodeY = sw.nodeY - 420
                r.par.outputresolution = 'custom'; r.par.resolutionw = 1280; r.par.resolutionh = 720; r.par.format = 'rgba16float'
                r.par.pixeldat = P_.op('rectfill_src')
                c_ = "op('/project1/CONTROLS').par.M%d" % i; e_ = "op('/project1/fx_engine').module"
                U = [('uA', [e_ + ".hexc(%srcol.eval(), 0)" % c_, e_ + ".hexc(%srcol.eval(), 1)" % c_, e_ + ".hexc(%srcol.eval(), 2)" % c_, e_ + ".RFILL.get(%srfill.eval(), 0)" % c_]),
                     ('uB', [e_ + ".hexc(%srcol2.eval(), 0)" % c_, e_ + ".hexc(%srcol2.eval(), 1)" % c_, e_ + ".hexc(%srcol2.eval(), 2)" % c_, "math.radians(%srang.eval())" % c_]),
                     ('uS', [c_ + 'rw', c_ + 'rh', c_ + 'rround', c_ + 'rline']), ('uE', [c_ + 'rsoft', c_ + 'rflow', c_ + 'rbeat', c_ + 'rstripes']),
                     ('uT', ['absTime.seconds', e_ + ".S.get('pulse', 0.0)", '0', '0'])]
                for k_, (nm_, ex_) in enumerate(U):
                    r.par['vec%dname' % k_] = nm_
                    for ax, x_ in zip('xyzw', ex_): r.par['vec%dvalue%s' % (k_, ax)].expr = x_
                sw.inputConnectors[3].connect(r)
            k = op('/project1/mk%d' % i)
            if k is not None and k.par.vec3name.eval() != 'uKC':
                k.par.vec3name = 'uKC'; k.par.vec3valuew = 1
                for j, ax in enumerate('xyz'):
                    k.par['vec3value' + ax].expr = "op('/project1/fx_engine').module.hexc(op('/project1/CONTROLS').par.M%dkeyhex.eval(), %d)" % (i, j)
    except Exception as e: print('ensurePars', e)
run("op('/project1/remote_cb').module._ensurePars()", delayFrames=1)   # after loading, never during: reading settings while this file loads made it reload every frame

LOST = {'t': 0.0, 'fired': False}
MLOG = []
HISTT = ('set', 'layer', 'lcol', 'tcol', 'look', 'media', 'model', 'scene', 'bank', 'preset', 'clean', 'clear', 'swap', 'fxp', 'fxcopy', 'qtext', 'animloop', 'center')
def _histLabel(m):
    t = m.get('t')
    try:
        if t == 'layer':
            lab = next((r['label'] for r in _E().layers() if r['key'] == m.get('k')), m.get('k'))
            return '%s %s' % (lab, ('on' if m.get('on') else 'off') if 'on' in m else 'changed')
        if t == 'set':
            p = m.get('p'); return str(next((x[1] for x in SLIDERS if x[0] == p), p))
        if t == 'bank': return 'Preset change'
        return {'media': 'Source', 'model': '3D model', 'lcol': 'Effect colour', 'tcol': 'Effect colour', 'qtext': 'Words', 'clean': 'New clean preset', 'clear': 'Effects cleared',
                'scene': 'Scene', 'preset': 'Camera view', 'look': 'Look', 'swap': 'Layer switch', 'fxcopy': 'Effects pasted', 'center': 'Camera centred'}.get(t, str(t))
    except Exception: return str(t)      # last time a signed message came from a remote

def lostCheck():
    """Called once a second by the engine: remote silent for 15 s and the option is on -> autopilot carries the show."""
    C = _C()
    return                                                    # autopilot only ever comes on when you switch it on yourself
    if not LOST['t'] or LOST['fired'] or not getattr(C.par, 'Aplost', None) or not C.par.Aplost.eval(): return
    if time.time() - LOST['t'] > 15 and not C.par.Autopilot.eval():
        C.par.Autopilot = True; LOST['fired'] = True

def handle(msg, reply):
    msg, ok = _verify(msg)
    if ok and msg:
        LOST['t'] = time.time(); LOST['fired'] = False
        if msg.get('t') not in ('ping', 'thumbs', 'hello'):          # last commands, to explain surprises later (no content, just what was asked)
            MLOG.append((time.strftime('%H:%M:%S'), {k: msg.get(k) for k in ('t', 'do', 'slot', 'p', 'tgt', 'k', 'on') if k in msg}))
            del MLOG[:-60]
        if msg.get('t') in HISTT:                                    # undo history: remember the look just before this change
            try:
                if _E().histMark(_histLabel(msg)): _all(dict(_E().histList(), t='hist'))
            except Exception as e: print('hist', e)
    t = msg.get('t'); C, E = _C(), _E()
    cid = str(msg.get('c', ''))[:16]
    if not ok:                                        # locked: nothing happens without the password
        if t == 'hello':
            FAILS.append(time.time())
            if not _tooManyFails():                   # answer only a login attempt, only to that phone, not too often
                reply({'t': 'auth', 'ok': False, 'locked': True, 'to': cid, 'now': time.time() * 1000.0})   # phone clocks can be wrong
        return
    if t == 'setpass':
        C.par.Remotepass = str(msg.get('v', ''))[:64]
        _all({'t': 'auth', 'ok': False, 'locked': bool(C.par.Remotepass.eval()), 'changed': True})
        return
    try:
        if t == 'set' and msg.get('p') in ALLOWED:
            p = msg['p']; v = _clean(p, msg['v'])
            if CAMERA_REMOVED and p in ('Camsrc', 'Clipstate') and v != 'off': return
            if p in ('Model', 'Scene', 'Modelstyle', 'Camsrc', 'Camfit', 'Clipstate') or p in TEXTMENUS and p != 'Textstr':
                par = C.par[p]
                if hasattr(par, 'menuNames') and par.menuNames and v not in par.menuNames: return
            setattr(C.par, p, v)
        elif t == 'layer':
            tg = msg.get('tgt') or 'all'                          # which layer the effect is for (FX tab chips)
            if msg.get('dip') and msg.get('fade') and msg.get('p1') is not None:      # A <-> B with a transition: fade out, switch, fade back in
                fdd = max(0.05, min(600.0, float(msg['fade']))) / 2.0; E.fxFadeToggle(tg, msg['k'], False, fdd)
                run("m = op('/project1/remote_cb').module; E = op('/project1/fx_engine').module; tg, k, p1, fd = args\n"
                    "(E.setLayer(k, on=True, p1=p1) if tg == 'all' else E.tSetLayer(tg, k, on=True, p1=p1)); E.fxFadeToggle(tg, k, True, fd)",
                    tg, msg['k'], float(msg['p1']), fdd, delayMilliSeconds=int(fdd * 1000))
            else:
                if tg == 'all': E.setLayer(msg['k'], on=msg.get('on'), amt=msg.get('amt'), p1=msg.get('p1'))
                else: E.tSetLayer(tg, msg['k'], on=msg.get('on'), amt=msg.get('amt'), p1=msg.get('p1'))
                fd = float(C.par.Fxfade.eval()) if hasattr(C.par, 'Fxfade') else 0.0
                if msg.get('fade') is not None: fd = max(0.0, min(600.0, float(msg['fade'])))          # a pinned tile can have its own transition
                if msg.get('on') is not None and fd > 0.01: E.fxFadeToggle(tg, msg['k'], bool(msg.get('on')), fd)
        elif t == 'fxcopy':                                        # hold a layer in FX = copy, hold another = paste
            if E.fxCopy(str(msg.get('from', '')), str(msg.get('to', ''))):
                _all({'t': 'lcols', 'v': dict(E.LCOL)}); _publish(state(), active_only=True)
        elif t == 'clear':
            tg = msg.get('tgt') or 'all'
            if tg == 'all': E.clearLayers()
            else: E.tClear(tg)
        elif t == 'scene':
            C.par.Scene = msg['v']
        elif t == 'look':
            E.loadLook(int(msg['v']))
        elif t == 'savelook':
            E.saveLook(int(msg['v']), msg.get('name') or None)
            _all({'t': 'looks', 'looks': E.lookNames()})
            _publish(state(), active_only=True)
        elif t == 'model':
            C.par.Model = msg['v']
        elif t == 'preset':
            E.loadPreset(int(msg['v']))
        elif t == 'save':
            E.savePreset(int(msg['v']), msg.get('name') or None)
            _all({'t': 'presets', 'presets': _presets(), 'presetmov': _presetsMoving(), 'presetdata': _presetData()})
            _publish(state(), active_only=True)
        elif t == 'orbit':
            E.navOrbit(float(msg['dx']), float(msg['dy']))
        elif t == 'fling':
            E.navFling(float(msg['vy']), float(msg['vp']))
        elif t == 'pan':
            E.navPan(float(msg['du']), float(msg['dv']))
        elif t == 'zoom':
            E.navZoom(float(msg['f']))
        elif t == 'center':
            C.par.Pan = 0; C.par.Height = 0
        elif t == 'bank':
            E.bankLoad(int(msg['v']), fade=max(0.0, min(600.0, float(msg.get('fade', 0)))), cam=True, model=True, text=True)   # a preset is the whole look
            if E.qSync(int(msg['v'])): _all(E.qMsg())
        elif t == 'queue':
            a = msg.get('do')
            if a == 'set' and isinstance(msg.get('v'), list): E.qSet(msg['v'])
            elif a == 'go': E.qGo(int(msg.get('i', 0)), fade=max(0.0, min(600.0, float(msg.get('fade', 0)))))
            _all(E.qMsg())
        elif t == 'animloop':                                    # loop / bounce for the animation on screen
            m = str(C.par.Model.eval())
            if m.startswith('anim_') and E.animSetLoop(m[5:], str(msg.get('v', ''))):
                _all({'t': 'animloop', 'name': m, 'v': E.animLoop(E.animInfo(m))})
        elif t == 'tcol':
            c = E._colClean({'m': msg.get('m', 1), 'a': msg.get('a'), 'b': msg.get('b'), 'ang': msg.get('ang', 0)})
            pre = {2: 'T2', 3: 'T3'}.get(int(msg.get('n') or 1), 'Text')         # which text layer
            C.par[pre + 'cm'] = max(1, c['m']); C.par[pre + 'ca'] = c['a']; C.par[pre + 'cb'] = c['b']; C.par[pre + 'cang'] = c['ang']
        elif t == 'lcol':
            k = str(msg.get('k', '')); tg = msg.get('tgt') or 'all'
            cv = {'m': msg.get('m', 0), 'a': msg.get('a'), 'b': msg.get('b'), 'ang': msg.get('ang', 0)}
            if tg == 'all':
                c = E.colSet(k, cv)
                if c: _all({'t': 'lcols', 'v': {k: c}})
            else:
                c = E.tColSet(tg, k, cv)
                if c: _all({'t': 'tcols', 'tgt': tg, 'v': {k: c}})
        elif t == 'swap':                                          # linked layers: one goes off, the other comes on
            E.layerSwap(str(msg.get('a', '')), str(msg.get('b', '')), None if msg.get('fade') is None else max(0.0, min(30.0, float(msg['fade']))))
        elif t == 'prep': prepHandle(msg, reply)
        elif t == 'vseek':                                       # jump a video layer to a time (cue timeline scrub)
            i = int(msg.get('slot', 0)); m = op('/project1/mf%d' % i)
            if 1 <= i <= 6 and m is not None:
                m.par.cuepointunit = 'seconds'; m.par.cuepoint = max(0.0, float(msg.get('sec', 0))); m.par.cuepulse.pulse()
        elif t == 'rec':
            if msg.get('do') == 'start': REC['guide'] = bool(msg.get('guide', REC.get('guide', True))); recStart(str(msg.get('fmt') or '16:9'))
            elif msg.get('do') == 'guide': REC['guide'] = bool(msg.get('guide', True)); recGuide(REC.get('fmt', '16:9'))
            elif msg.get('do') == 'fmt':
                f = str(msg.get('fmt') or '16:9'); f = f if f in ('16:9', '9:16', '9:16b') else '16:9'; REC['auto'] = False; REC['guide'] = bool(msg.get('guide', True))
                if REC['t0'] is not None and f != REC.get('fmt'):          # mid-take: this file ends, a new one starts in the new format
                    recStop(); REC['fmt'] = f; run("op('/project1/remote_cb').module.recStart(%r); op('/project1/remote_cb').module._all(op('/project1/remote_cb').module.recMsg())" % f, delayFrames=4)
                    _all({'t': 'toast', 'msg': 'Saved that part · recording goes on in ' + ('16:9' if f == '16:9' else '9:16') + ' as a new file'})
                REC['fmt'] = f; recGuide(f)
            elif msg.get('do') == 'stop': recStop()
            elif msg.get('do') == 'discard': recDiscard(); _all(dict(recMsg(), discarded=True)); return
            _all(recMsg())
        elif t == 'tlib':                                          # saved words: add / remove a button
            _all({'t': 'tlib', 'v': tlibEdit(msg.get('do'), msg.get('v'))})
        elif t == 'quick':                                         # pinned controls for LIVE
            ok = E.quickEdit(msg.get('do'), 'all' if msg.get('scope') == 'all' else 'preset', msg.get('item') or {}, msg.get('slot'), int(msg.get('d') or 0))
            _all({'t': 'quick', 'v': E.quickAll()})
            if not ok: reply({'t': 'err', 'msg': 'Could not save the quick control'})
        elif t == 'crawlgo': E.crawlRestart(int(msg.get('n') or 1))
        elif t == 'fxbeat':                                        # ♪ on an effect: it only comes on with the beat
            E.fxBeat(str(msg.get('tgt') or 'all'), str(msg.get('k', '')), bool(msg.get('on'))); _publish(state(), active_only=True)
        elif t == 'song': songCmd(msg, reply)
        elif t == 'bankorder' and isinstance(msg.get('v'), list):
            E.bankOrder(msg['v'][:128]); _all({'t': 'bank', 'bank': E.bankList()})
        elif t == 'drawget': reply(drawImgMsg(int(msg.get('slot', 0) or 0)))
        elif t == 'archive':                                       # presets off the board, kept for later
            a_ = msg.get('do'); n_ = 0
            if a_ == 'add': E.bankArchive(int(msg.get('v', 0)))
            elif a_ == 'restore': n_ = E.archRestore(str(msg.get('id', '')))
            if a_ in ('add', 'restore'):
                _all({'t': 'bank', 'bank': E.bankList()}); _all(E.qMsg()); _publish(state(), active_only=True); _all(mediaMsg())
                if n_: _all({'t': 'thumb', 's': n_, 'img': E.thumbB64(n_)})
            _all({'t': 'arch', 'v': E.archList(True), 'did': a_, 'slot': n_})
        elif t == 'strip':                                         # join pictures into one scrolling strip (A B C A B C ...)
            ok = stripMake(int(msg.get('i', 0)), [str(x) for x in (msg.get('files') or [])][:12], 'v' if msg.get('axis') == 'v' else 'h', float(msg.get('gap', 0) or 0))
            reply({'t': 'toast', 'v': 'Making the strip…' if ok else ('Already making one, wait a moment' if STRIPQ['busy'] else 'Pick at least 2 pictures')})
        elif t == 'grpord':                                        # the order of the group tabs
            _all({'t': 'gord', 'v': E.groupOrderSet([str(x) for x in (msg.get('order') or [])][:60])})
        elif t == 'grpdel':                                        # delete a whole group: its presets go to the archive
            n_ = E.bankDeleteGroup(str(msg.get('g', '')))
            _all({'t': 'bank', 'bank': E.bankList()}); _all(E.qMsg()); _publish(state(), active_only=True)
            _all({'t': 'arch', 'v': E.archList(True), 'did': 'grpdel', 'slot': 0}); _all({'t': 'gord', 'v': E.groupOrder()})
            reply({'t': 'toast', 'v': 'Group deleted · %d preset%s moved to the Archive' % (n_, '' if n_ == 1 else 's')})
        elif t == 'bankgroupren':                                  # rename a group / take presets out of it
            ok = E.bankRenameGroup(msg.get('old', ''), msg.get('name', ''))
            reply({'t': 'saved', 'n': msg.get('n'), 'ok': bool(ok), 'v': {}})
            _all({'t': 'bank', 'bank': E.bankList()})
        elif t in ('banksave', 'bankclear', 'bankrename', 'bankgroup'):
            n = int(msg['v'])
            if t == 'banksave': ok = E.bankSave(n, msg.get('name') or None)
            elif t == 'bankclear': ok = E.bankClear(n)
            elif t == 'bankgroup': ok = E.bankSetGroup(n, msg.get('name') or '')
            else: ok = E.bankRename(n, msg.get('name') or ('Preset %d' % n))
            _all({'t': 'bank', 'bank': E.bankList()})
            _all(E.qMsg())
            _publish(state(), active_only=True)
            if t in ('banksave', 'bankclear'): _all(mediaMsg())             # 'used in presets' changes
            if t not in ('bankrename', 'bankgroup'):
                th = {'t': 'thumb', 's': n, 'img': E.thumbB64(n)}
                _all(th)
            _all({'t': 'saved', 's': n, 'do': t, 'ok': bool(ok), 'n': msg.get('n'), 'v': E.storeInfo()})   # the phone only says "saved" after this
        elif t == 'store':
            a = msg.get('do')
            if a == 'history': reply({'t': 'history', 'v': E.storeHistory(40)})
            elif a in ('undo', 'restore', 'reload'):
                ok = E.storeUndo() if a == 'undo' else E.storeReload() if a == 'reload' else E.storeRestore(str(msg.get('f', '')))
                reply({'t': 'history', 'v': E.storeHistory(40), 'done': a, 'ok': bool(ok)})
            elif a == 'backup': E.storeBackupNow(); reply({'t': 'history', 'v': E.storeHistory(40), 'done': 'backup', 'ok': True})
        elif t == 'clip' and CAMERA_REMOVED:
            return
        elif t == 'clip':
            a = msg.get('do')                                    # ('a' is the login token)
            if a == 'rec': clipRec()
            elif a == 'stop':
                if not clipStop(): reply({'t': 'err', 'msg': 'Clip too short - record a bit longer'})
            elif a == 'play': clipPlay(str(msg.get('id')))
            elif a == 'live': clipLive()
            elif a == 'del': clipDel(str(msg.get('id')))
            _all(clipsMsg()); _publish(state(), active_only=True)
        elif t == 'media':
            a = msg.get('do')
            try: sl = int(msg.get('slot') or 0)
            except Exception: sl = 0
            sl = sl if 1 <= sl <= 6 else 0
            if a == 'add':                                        # + ADD LAYER -> a new empty picture / video layer
                kd = msg.get('kind'); n = mediaFree(kd if kd in ('image', 'draw', 'noise', 'rect') else 'video')
                if n and kd == 'draw': DRAWS[n] = {'img': None, 'new': True}
                if n is None: reply({'t': 'err', 'msg': 'All 6 picture / video layers are in use - remove one first'})
                else: reply({'t': 'added', 'slot': n})
            elif a == 'dup' and sl and C.par['M%don' % sl].eval():   # duplicate: same source + settings + effects, its own layer
                n = mediaFree(C.par['M%dkind' % sl].eval())
                if n is None: reply({'t': 'err', 'msg': 'All 6 picture / video layers are in use - remove one first'})
                else:
                    for nm in E.MPARS:
                        if nm == 'file': continue
                        try: E.mp(C, n, nm).val = E.mp(C, sl, nm).eval()
                        except Exception: pass
                    f = C.par['M%dfile' % sl].eval()
                    if f: mediaPlay(f, slot=n, keep=True)
                    if sl in DRAWS and DRAWS[sl].get('img') is not None: DRAWS[n] = {'img': DRAWS[sl]['img'].copy(), 'new': True}
                    E.fxCopy('m%d' % sl, 'm%d' % n)
                    o = [k for k in E.layerOrder(C) if k != 'm%d' % n]; j = o.index('m%d' % sl) if 'm%d' % sl in o else 0
                    C.par.Layerorder = ','.join(o[:j] + ['m%d' % n] + o[j:])       # the copy sits right above the original
                    nr = [x for x in str(C.par.Noreact.eval()).split(',') if x] if hasattr(C.par, 'Noreact') else []
                    if 'm%d' % sl in nr: C.par.Noreact = ','.join(nr + ['m%d' % n])
                    reply({'t': 'added', 'slot': n})
            elif a == 'remove' and sl: E.mediaSlotClear(C, sl); E.tClear('m%d' % sl); E.unlink(C, 'm%d' % sl)
            elif a == 'target': MEDIA_UP['slot'] = sl or None
            elif a == 'play' and sl: mediaPlay(str(msg.get('id', '')), fit=True, slot=sl)
            elif a == 'mode' and sl:
                C.par['M%dmode' % sl] = 'object' if msg.get('v') == 'object' else 'flat'
                if C.par['M%dfile' % sl].eval(): mediaPlay(C.par['M%dfile' % sl].eval(), fit=True, slot=sl)
            elif a == 'fit': E.mediaFit(sl or None)
            elif a == 'stop' and sl: mediaStop(sl)
            elif a == 'del': mediaDel(str(msg.get('id', '')))
            elif a == 'frame' and sl:                             # a picture of what the layer shows now (for cropping)
                f = C.par['M%dfile' % sl].eval(); full = mediaFull(f)
                if C.par['M%dkind' % sl].eval() in ('noise', 'rect', 'draw') or msg.get('live'):     # made in TD: a small picture of the layer itself
                    import base64; P_ = op('/project1'); src = P_.op('msrc%d' % sl); t = P_.op('mprev%d' % sl)
                    if src is None: return
                    if t is None:
                        t = P_.create(td.fitTOP, 'mprev%d' % sl); t.nodeX = src.nodeX; t.nodeY = src.nodeY - 150
                        t.par.outputresolution = 'custom'; t.par.resolutionw = 320; t.par.resolutionh = 180; t.inputConnectors[0].connect(src)
                    return reply({'t': 'mframe', 'slot': sl, 'file': f or C.par['M%dkind' % sl].eval(), 'live': 1, 'img': base64.b64encode(t.saveByteArray('.jpg')).decode('ascii')})
                if not f or not os.path.isfile(full) or not os.path.exists(FFMPEG): return
                x = E.vidTime(sl) if C.par['M%dkind' % sl].eval() == 'video' else None
                def _mf(full=full, t=(x[0] if x else 0.0), sl=sl, f=f):
                    b = _prepShot({'raw': full}, t, 480)
                    if b: PREPQ.append({'t': 'mframe', 'slot': sl, 'file': f, 'img': b})
                import threading; threading.Thread(target=_mf, daemon=True).start()
                PREPSIG['until'] = time.time() + 6; run("op('/project1/remote_cb').module.prepPoll()", delayMilliSeconds=300); return
            elif a == 'rename':
                mid = str(msg.get('id', '')); nm = _safeName(msg.get('name'), 80)
                if not nm or not mid.startswith('videos/'): return reply({'t': 'toast', 'msg': 'Use letters and numbers for the name'})
                new = mid.rsplit('/', 1)[0] + '/' + nm + os.path.splitext(mid)[1]
                r = mediaMove(mid, new)
                return reply({'t': 'toast', 'msg': {'ok': 'Renamed', 'moving': 'Renaming…'}.get(r, 'Not renamed: ' + r)})
            elif a == 'trashlist': return reply(trashList())
            elif a == 'restore':
                ok = trashRestore(str(msg.get('id', ''))); reply({'t': 'toast', 'msg': 'Back in your list' if ok else 'Could not put it back'}); reply(trashList())
            elif a == 'emptytrash':
                n = trashEmpty(); reply({'t': 'toast', 'msg': 'Trash emptied (%d deleted for good)' % n}); reply(trashList())
            elif a == 'uses':                                    # which presets play this file (asked before deleting it)
                mid = str(msg.get('id', '')); names = []
                try:
                    t = E._bankTable()
                    for r in range(1, t.numRows):
                        v = t[r, 1].val
                        if not v or mid not in v: continue
                        sl = (json.loads(v).get('src') or {}).get('mslots') or {}
                        if any(isinstance(x, dict) and x.get('file') == mid for x in (sl.values() if isinstance(sl, dict) else sl)): names.append('%d · %s' % (r, t[r, 0].val or 'Preset'))
                except Exception: pass
                return reply({'t': 'muses', 'id': mid, 'v': names})
            elif a == 'trash':
                ok = mediaTrash(str(msg.get('id', '')))
                reply({'t': 'toast', 'msg': 'Moved to the Trash' if ok else 'Could not remove it (in use?)'}); _allMedia()
            _allMedia(); _all(clipsMsg()); _publish(state(), active_only=True)
        elif t == 'vup':
            videoPart(msg)
        elif t == 'vend':
            r_ = videoEnd(msg)
            if r_: reply(r_)
        elif t == 'up':
            r_ = mediaChunk(msg)
            if r_ == 'ok': _allMedia(); _all(clipsMsg()); _publish(state(), active_only=True)
            elif r_: reply({'t': 'err', 'msg': 'Upload failed: ' + r_})
        elif t == 'fxp':
            a = msg.get('do'); i = int(msg.get('i', -1))
            if a == 'save': E.fxSave(str(msg.get('name') or '') or None)
            elif a == 'apply': E.fxApply(i, float(msg.get('fade', 0)))
            elif a == 'del': E.fxDelete(i)
            elif a == 'rename': E.fxRename(i, str(msg.get('name', ''))[:40])
            elif a == 'from': E.fxFromPreset(int(msg.get('slot', 0)), float(msg.get('fade', 0)))
            _all(fxpMsg())
        elif t == 'clean':
            n = E.cleanSlate()
            if n and msg.get('group'):
                try: E.bankSetGroup(n, str(msg.get('group'))[:40])       # made straight in the group you were looking at
                except Exception as er: print('clean group', er)
            _all({'t': 'bank', 'bank': E.bankList()}); _publish(state(), active_only=True)
            if n:
                th = {'t': 'thumb', 's': n, 'img': E.thumbB64(n)}; _all(th)
        elif t == 'hist':                             # undo / redo (n steps back from the history list)
            E_ = _E(); n = max(1, min(40, int(msg.get('n', 1))))
            for _ in range(n):
                if not E_.histGo(redo=(msg.get('do') == 'redo')): break
            _all(state()); _all(dict(E_.histList(), t='hist'))
        elif t == 'audioin':                          # pick the sound input (laptop mic, line-in, USB card...)
            d = _audioDev(); v = str(msg.get('v', ''))
            if d is not None and v in d.par.device.menuNames:
                d.par.device = v; d.par.active = True
            reply({'t': 'audioin', 'v': audioInputs()})
            _all({'t': 'audioin', 'v': audioInputs()}, skip=None)
        elif t == 'ping':
            if getattr(reply, 'local', False): reply({'t': 'pong'}); reply(hostsMsg())
        elif t == 'thumbs':                               # the phone is missing some preset pictures: send just those
            need = {str(int(x)) for x in (msg.get('need') or [])[:128]}
            _thumbsPaced(reply, {k: v for k, v in E.thumbAll().items() if str(k) in need})
        elif t == 'qtext':                                # quick-control text: show it, and keep it in the preset on air
            n = int(msg.get('n', 1)); v = str(msg.get('v', ''))[:120]
            if n in (1, 2, 3):
                C.par[E.tpn(n, 'Textstr')] = v; C.par[E.tpn(n, 'Texton')] = True
                try:                                          # words from Quick must be seen: a flat text layer hidden behind a picture comes to the front
                    k_ = E.textKey(n); od = E.layerOrder(C)
                    if C.par[E.tpn(n, 'Textspace')].eval() != '3d' and E.textInStack(C, n) and k_ in od:
                        od.remove(k_); od.insert(0, k_); C.par.Layerorder = ','.join(od)
                        reply({'t': 'toast', 'v': 'Text %d moved to the front so you can see it' % n})
                except Exception as e_: print('qtext front', e_)
                if E.S.get('bank'): E.bankSetText(E.S['bank'], n, v)
        elif t == 'hello':
            reply({'t': 'auth', 'ok': True, 'locked': bool(authToken()), 'to': cid})
            reply(state())
            reply(dict(_E().histList(), t='hist'))
            if getattr(reply, 'local', False): reply(hostsMsg())
            if not E.STORE['ok']: reply({'t': 'store', 'v': E.storeInfo(), 'alert': 'PRESETS NOT SAVED: ' + E.STORE['err']})
            _thumbsPaced(reply, E.thumbAll())                 # one small message per picture, spaced out (public relays drop bursts)
            reply(clipsMsg())
            reply(mediaMsg()); mediaThumbs(reply)
            reply(fxpMsg())
    except Exception as e:
        reply({'t': 'err', 'msg': str(e)})

def onWebSocketReceiveBinary(dat, client, data):
    drawFrame(bytes(data))                                       # local Wi-Fi: drawings arrive as binary frames
def onWebSocketReceivePing(dat, client, data): dat.webSocketSendPong(client, data=data)
def onWebSocketReceivePong(dat, client, data): return
LOCAL = {'link': '', 't': -1e9}

def localLink():
    """Backup route: this computer's own address on the Wi-Fi - works with no internet at all."""
    now = time.perf_counter()
    if now - LOCAL['t'] < 30 and LOCAL['link']: return LOCAL['link']
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1)); ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    _hostsRefresh()                                   # a USB cable to the tablet is the most solid route: point the link there
    usb = [h['ip'] for h in HOSTS['v'] if h['k'] == 'USB']
    if usb: ip = usb[0]
    LOCAL['link'] = 'http://%s:%d/#k=%s' % (ip, int(op('/project1/remote_server').par.port.eval()), relayKey()); LOCAL['t'] = now
    try:
        if hasattr(_C().par, 'Locallink') and _C().par.Locallink.eval() != LOCAL['link']: _C().par.Locallink = LOCAL['link']
    except Exception: pass
    return LOCAL['link']

def phoneLink():
    LOCAL['t'] = -1e9; link = localLink()
    try: _C().par.Phonelink = relayLink()
    except Exception: pass
    return link

def onServerStart(dat):
    print('PHONE REMOTE ->', phoneLink())
def onServerStop(dat): CLIENTS.clear()
