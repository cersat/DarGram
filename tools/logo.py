#!/usr/bin/env python3
# DarGram logo: yellow tile with a dark folded paper dart and a dashed trail.
# One geometry, several outputs: SVG sources, Android launcher icons, Desktop icons.
#
#	python3 logo.py svg <dir>              write dargram.svg, dargram_plane.svg, dargram_mono.svg
#	python3 logo.py android <tg_root>      replace launcher, adaptive, monochrome and notification icons
#	python3 logo.py desktop <td_root>      replace window, tray, .ico, .icns and Linux icons
#	python3 logo.py preview <file.png>     one preview sheet with all colour variants

import io
import math
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFilter

# Geometry in tile units (0..1, the visible square of the icon).
# A folded paper dart climbing at 35 degrees: near wing (NOSE, LEFT, FOLD), far flap
# (NOSE, FOLD, TAIL) and the keel under the fold (FOLD, TAIL, KEEL). The plane and its
# trail are centred together in the tile, slightly below the middle for optical balance.
NOSE = (0.845, 0.213)
LEFT = (0.225, 0.382)
FOLD = (0.559, 0.458)
TAIL = (0.555, 0.727)
KEEL = (0.491, 0.594)
# Dashed trail behind the fold: (start, end, opacity); dashes have round caps.
TRAIL = [((0.452, 0.536), (0.385, 0.587), 0.85), ((0.335, 0.626), (0.285, 0.667), 0.6), ((0.238, 0.706), (0.208, 0.731), 0.35)]
TRAIL_WIDTH = 0.034
TRAIL_MIN_PX = 40  # smaller icons drop the trail so the plane stays readable
CORNER = 0.225  # rounded square corner radius, tile units
# Schemes drawn as a round badge: plane alone, centred, with a soft shadow and no trail.
ROUND_OFF = (0.5 - 0.535 * 0.95, 0.5 - 0.47 * 0.95)
ROUND_SCALE = 0.95
SHADOW = ((0.01, 0.025), 0.02, (120, 60, 0, 90))  # offset, blur radius, colour (tile units)

# Colour schemes: background gradient (top, bottom) and plane faces (upper, right, keel)
SCHEMES = {
	'default': (('#FFE066', '#FFB300'), ('#FFFFFF', '#F1F1F4', '#D6D6DE')),
	'vintage': (('#F4E5C6', '#D8B985'), ('#5A3A1E', '#7A5530', '#3A2412')),
	'aqua': (('#7EF0E3', '#22B2C4'), ('#1C2A30', '#33464F', '#0E171B')),
	'premium': (('#FF7AD9', '#8A7CFF'), ('#FFFFFF', '#E9E4FF', '#C9C0F2')),
	'turbo': (('#FF8A3D', '#F0304B'), ('#FFFFFF', '#FFE6DC', '#F4BFB0')),
	'nox': (('#3A3C44', '#17181C'), ('#FFC933', '#FFE07A', '#D99A00')),
	'green': (('#8CE57E', '#2FA352'), ('#1E2A1F', '#344A36', '#0F1A10')),
}
# every colour scheme is drawn as a round badge (plane alone, centred, soft shadow, no trail)
ROUND = set(SCHEMES)


def hex2rgb(h):
	h = h.lstrip('#')
	return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- SVG

def svg_plane(scheme, size, off=0.0, scale=1.0, mono=False, trail=True):
	bg, faces = SCHEMES[scheme]

	ox, oy = off if isinstance(off, tuple) else (off, off)

	def p(pt):
		return '%.2f,%.2f' % ((ox + pt[0] * scale) * size, (oy + pt[1] * scale) * size)

	fill = ['#000000'] * 3 if mono else faces
	out = []
	out.append('\t<polygon points="%s %s %s" fill="%s"/>' % (p(NOSE), p(FOLD), p(TAIL), fill[1]))
	out.append('\t<polygon points="%s %s %s" fill="%s"/>' % (p(FOLD), p(TAIL), p(KEEL), fill[2]))
	out.append('\t<polygon points="%s %s %s" fill="%s"/>' % (p(NOSE), p(LEFT), p(FOLD), fill[0]))
	if trail:
		for a, b, alpha in TRAIL:
			out.append('\t<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-opacity="%.2f" stroke-width="%.2f" stroke-linecap="round"/>' % (
				p(a).split(',')[0], p(a).split(',')[1], p(b).split(',')[0], p(b).split(',')[1],
				fill[0], 1.0 if mono else alpha, TRAIL_WIDTH * scale * size))
	return '\n'.join(out)


def write_svg(dirpath):
	os.makedirs(dirpath, exist_ok=True)
	bg, faces = SCHEMES['default']
	s = 512
	r = CORNER * s
	full = '''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
	<!-- DarGram logo. Original artwork for DarGram; not derived from the Telegram logo. -->
	<defs>
		<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
			<stop offset="0" stop-color="%s"/>
			<stop offset="1" stop-color="%s"/>
		</linearGradient>
		<filter id="sh" x="-20%%" y="-20%%" width="140%%" height="140%%">
			<feGaussianBlur stdDeviation="%.2f"/>
		</filter>
	</defs>
	<circle cx="256" cy="256" r="256" fill="url(#bg)"/>
	<g transform="translate(%.2f %.2f)" filter="url(#sh)" opacity="%.2f">
%s
	</g>
%s
</svg>
''' % (bg[0], bg[1], SHADOW[1] * ROUND_SCALE * s, SHADOW[0][0] * ROUND_SCALE * s, SHADOW[0][1] * ROUND_SCALE * s, SHADOW[2][3] / 255,
		svg_plane('default', s, ROUND_OFF, ROUND_SCALE, mono=True, trail=False).replace('#000000', '#%02X%02X%02X' % SHADOW[2][:3]),
		svg_plane('default', s, ROUND_OFF, ROUND_SCALE, trail=False))
	with open(os.path.join(dirpath, 'dargram.svg'), 'w') as f:
		f.write(full)
	plane = '''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
	<!-- DarGram plane without the tile, for light or custom backgrounds. -->
%s
</svg>
''' % svg_plane('default', s, ROUND_OFF, ROUND_SCALE, trail=False)
	with open(os.path.join(dirpath, 'dargram_plane.svg'), 'w') as f:
		f.write(plane)
	mono = '''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
	<!-- DarGram plane in one colour, for monochrome and notification icons. -->
%s
</svg>
''' % svg_plane('default', s, mono=True)
	with open(os.path.join(dirpath, 'dargram_mono.svg'), 'w') as f:
		f.write(mono)


# ---------------------------------------------------------------- raster

SS = 4  # supersampling


def gradient(size, top, bottom):
	t = hex2rgb(top)
	b = hex2rgb(bottom)
	img = Image.new('RGBA', (1, size))
	for y in range(size):
		k = y / max(1, size - 1)
		img.putpixel((0, y), tuple(int(t[i] + (b[i] - t[i]) * k) for i in range(3)) + (255,))
	return img.resize((size, size))


def rounded_mask(size, radius, shape):
	m = Image.new('L', (size, size), 0)
	d = ImageDraw.Draw(m)
	if shape == 'circle':
		d.ellipse((0, 0, size - 1, size - 1), fill=255)
	elif shape == 'square':
		d.rectangle((0, 0, size - 1, size - 1), fill=255)
	else:
		d.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
	return m


def draw_plane(img, scheme, off, scale, mono=None, gap=0.0, trail=True):
	# off/scale map tile units to image units: x_img = (off + x * scale) * W
	W = img.size[0]
	bg, faces = SCHEMES[scheme]
	ox, oy = off if isinstance(off, tuple) else (off, off)
	if scheme in ROUND and mono is None:
		# badge style: plane re-centred without its trail, soft shadow under it
		ox, oy = ox + ROUND_OFF[0] * scale, oy + ROUND_OFF[1] * scale
		scale = scale * ROUND_SCALE
		trail = False
		(sx, sy), blur, shc = SHADOW
		sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
		sd = ImageDraw.Draw(sh)
		Ps = lambda pt: ((ox + sx * scale + pt[0] * scale) * W, (oy + sy * scale + pt[1] * scale) * W)
		for tri in ((NOSE, FOLD, TAIL), (FOLD, TAIL, KEEL), (NOSE, LEFT, FOLD)):
			sd.polygon([Ps(p) for p in tri], fill=shc)
		img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur * scale * W)))
	d = ImageDraw.Draw(img, 'RGBA')

	def P(pt):
		return ((ox + pt[0] * scale) * W, (oy + pt[1] * scale) * W)

	def col(h, a=1.0):
		if mono is not None:
			return mono[:3] + (int(255 * (a if mono[3] is None else mono[3])),)
		return hex2rgb(h) + (int(255 * a),)

	d.polygon([P(NOSE), P(FOLD), P(TAIL)], fill=col(faces[1]))
	d.polygon([P(FOLD), P(TAIL), P(KEEL)], fill=col(faces[2]))
	d.polygon([P(NOSE), P(LEFT), P(FOLD)], fill=col(faces[0]))
	if gap > 0:
		# thin transparent cut along the fold, so one-colour icons still show two wings
		w = max(1, int(gap * scale * W))
		d.line([P(NOSE), P(FOLD)], fill=(0, 0, 0, 0), width=w)
	if trail:
		w = TRAIL_WIDTH * scale * W
		for a, b, alpha in TRAIL:
			# each dash on its own layer, so the round caps do not darken where they overlap the line
			layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
			ld = ImageDraw.Draw(layer)
			c = col(faces[0], alpha)
			ld.line([P(a), P(b)], fill=c, width=max(1, int(round(w))))
			for x, y in (P(a), P(b)):
				ld.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=c)
			img.alpha_composite(layer)


def render_tile(scheme, size, shape='rounded', margin=0.0):
	# full icon: tile background plus plane; margin is transparent padding (tile units of the canvas)
	S = size * SS
	canvas = Image.new('RGBA', (S, S), (0, 0, 0, 0))
	inner = int(round(S * (1 - 2 * margin)))
	start = (S - inner) // 2
	bg, faces = SCHEMES[scheme]
	if scheme in ROUND:
		shape = 'circle'
	tile = gradient(inner, bg[0], bg[1])
	layer = Image.new('RGBA', (inner, inner), (0, 0, 0, 0))
	layer.paste(tile, (0, 0), rounded_mask(inner, CORNER * inner, shape))
	draw_plane(layer, scheme, 0.0, 1.0, trail=size >= TRAIL_MIN_PX)
	canvas.paste(layer, (start, start), layer)
	return canvas.resize((size, size), Image.LANCZOS)


ADAPTIVE_OFF = 18 / 108
ADAPTIVE_SCALE = 72 / 108


def render_foreground(scheme, size):
	# adaptive icon foreground: 108 units, the tile occupies the middle 72
	S = size * SS
	img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
	draw_plane(img, scheme, ADAPTIVE_OFF, ADAPTIVE_SCALE)
	return img.resize((size, size), Image.LANCZOS)


def render_background(scheme, size):
	bg, faces = SCHEMES[scheme]
	return gradient(size, bg[0], bg[1])


def plane_fit(pad, extra=0.0):
	# offset and scale that centre the plane (without its trail) in a square with `pad` margins
	pts = (NOSE, LEFT, FOLD, TAIL, KEEL)
	x0 = min(p[0] for p in pts)
	x1 = max(p[0] for p in pts)
	y0 = min(p[1] for p in pts)
	y1 = max(p[1] for p in pts)
	scale = (1 - 2 * pad) / (max(x1 - x0, y1 - y0) + extra)
	ox = 0.5 - (x0 + x1) / 2 * scale
	oy = 0.5 - (y0 + y1) / 2 * scale
	return (ox, oy), scale


def render_mono(size, color=(255, 255, 255), pad=0.0):
	# notification icon: plane silhouette in one colour, cut along the fold, no trail
	S = size * SS
	img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
	off, scale = plane_fit(pad)
	draw_plane(img, 'default', off, scale, mono=color + (None,), gap=0.03, trail=False)
	return img.resize((size, size), Image.LANCZOS)


def save(img, path, fmt=None):
	os.makedirs(os.path.dirname(path), exist_ok=True)
	if path.endswith('.webp'):
		img.save(path, 'WEBP', lossless=True)
	else:
		img.save(path, fmt or 'PNG', optimize=True)


# ---------------------------------------------------------------- Android

DENS = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}

# launcher alias -> (file prefix, colour scheme)
ALIASES = [
	('ic_launcher', 'default'),
	('icon_2_launcher', 'nox'),
	('icon_3_launcher', 'premium'),
	('icon_4_launcher', 'aqua'),
	('icon_5_launcher', 'turbo'),
	('icon_6_launcher', 'vintage'),
]

# adaptive foreground files -> scheme of the plane drawn on them
FOREGROUNDS = {
	'icon_foreground': 'default',
	'icon_2_foreground': 'nox',
	'icon_3_foreground': 'premium',
	'icon_5_foreground': 'turbo',
	'icon_6_foreground': 'vintage',
}


def vector_path_triangle(a, b, c):
	f = lambda pt: '%.3f,%.3f' % ((ADAPTIVE_OFF + pt[0] * ADAPTIVE_SCALE) * 108, (ADAPTIVE_OFF + pt[1] * ADAPTIVE_SCALE) * 108)
	return 'M%s L%s L%s Z' % (f(a), f(b), f(c))


def vector_point(pt):
	return '%.3f,%.3f' % ((ADAPTIVE_OFF + pt[0] * ADAPTIVE_SCALE) * 108, (ADAPTIVE_OFF + pt[1] * ADAPTIVE_SCALE) * 108)


def android_mono_vector():
	# one colour: keep a thin cut along the fold so the two wings stay apart
	paths = [vector_path_triangle(a, b, c) for a, b, c in gap_triangles(0.02)]
	body = ['\t<path\n\t\tandroid:fillColor="#FFFFFFFF"\n\t\tandroid:pathData="%s" />' % p for p in paths]
	width = TRAIL_WIDTH * ADAPTIVE_SCALE * 108
	for a, b, alpha in TRAIL:
		body.append('\t<path\n\t\tandroid:strokeColor="#FFFFFFFF"\n\t\tandroid:strokeAlpha="%.2f"\n\t\tandroid:strokeWidth="%.3f"\n\t\tandroid:strokeLineCap="round"\n\t\tandroid:pathData="M%s L%s" />' % (alpha, width, vector_point(a), vector_point(b)))
	return '''<?xml version="1.0" encoding="utf-8"?>
<!-- DarGram plane, monochrome layer of the adaptive launcher icon -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
	android:width="108dp"
	android:height="108dp"
	android:viewportWidth="108"
	android:viewportHeight="108">
%s
</vector>
''' % '\n'.join(body)


def android_gradient_xml(scheme):
	bg, faces = SCHEMES[scheme]
	return '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
	<gradient
		android:type="linear"
		android:angle="270"
		android:startColor="%s"
		android:endColor="%s" />
</shape>
''' % (bg[0], bg[1])


def android_layer_xml(sa_name, clip_name):
	return '''<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
	<item android:drawable="@drawable/%s" />
	<item android:drawable="@mipmap/%s" />
</layer-list>
''' % (sa_name, clip_name)


def android_adaptive_xml(bg, fg, mono):
	m = '\n\t<monochrome android:drawable="@drawable/icon_plane" />' if mono else ''
	return '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
	<background android:drawable="%s" />
	<foreground android:drawable="%s" />%s
</adaptive-icon>
''' % (bg, fg, m)


def write_text(path, text):
	os.makedirs(os.path.dirname(path), exist_ok=True)
	with open(path, 'w') as f:
		f.write(text)


def write_android(root):
	res = os.path.join(root, 'TMessagesProj/src/main/res')
	sa = os.path.join(root, 'TMessagesProj_AppStandalone/src/main/res')
	for dname, k in DENS.items():
		launcher = int(round(48 * k))
		layer = int(round(108 * k))
		mip = os.path.join(res, 'mipmap-' + dname)
		for prefix, scheme in ALIASES:
			save(render_tile(scheme, launcher, 'rounded', margin=1 / 24), os.path.join(mip, prefix + '.png'))
			save(render_tile(scheme, launcher, 'circle', margin=1 / 24), os.path.join(mip, prefix + '_round.png'))
			save(render_tile(scheme, launcher, 'rounded', margin=1 / 24), os.path.join(sa, 'mipmap-' + dname, prefix + '_sa.png'))
		for name, scheme in FOREGROUNDS.items():
			fg = render_foreground(scheme, layer)
			for suffix in ('', '_round', '_sa'):
				save(fg, os.path.join(mip, name + suffix + '.png'))
		# icon_background_clip used to add Telegram's highlight; DarGram uses a plain gradient
		empty = Image.new('RGBA', (layer, layer), (0, 0, 0, 0))
		save(empty, os.path.join(mip, 'icon_background_clip.png'))
		save(empty, os.path.join(mip, 'icon_background_clip_round.png'))
		save(render_background('nox', layer), os.path.join(mip, 'icon_2_background_sa.png'))
	for dname, k in DENS.items():
		ddir = os.path.join(res, 'drawable-' + dname)
		if os.path.exists(os.path.join(ddir, 'ic_launcher_dr.webp')):
			save(render_tile('default', int(round(48 * k)), 'rounded', margin=1 / 24), os.path.join(ddir, 'ic_launcher_dr.webp'))
		if os.path.exists(os.path.join(ddir, 'notification.webp')):
			save(render_mono(int(round(24 * k)), pad=1 / 12), os.path.join(ddir, 'notification.webp'))
	draw = os.path.join(res, 'drawable')
	for f in ('icon_background_clip.webp', 'icon_background_clip_round.webp'):
		p = os.path.join(draw, f)
		if os.path.exists(p):
			w, h = Image.open(p).size
			save(Image.new('RGBA', (w, h), (0, 0, 0, 0)), p)
	write_text(os.path.join(draw, 'icon_plane.xml'), android_mono_vector())
	write_text(os.path.join(draw, 'icon_background_sa.xml'), android_gradient_xml('default'))
	write_text(os.path.join(draw, 'icon_background.xml'), android_layer_xml('icon_background_sa', 'icon_background_clip'))
	write_text(os.path.join(draw, 'icon_background_round.xml'), android_layer_xml('icon_background_sa', 'icon_background_clip_round'))
	for n, scheme in ((3, 'premium'), (4, 'aqua'), (5, 'turbo'), (6, 'vintage')):
		write_text(os.path.join(draw, 'icon_%d_background_sa.xml' % n), android_gradient_xml(scheme))
		write_text(os.path.join(draw, 'icon_%d_background.xml' % n), android_layer_xml('icon_%d_background_sa' % n, 'icon_background_clip'))
		write_text(os.path.join(draw, 'icon_%d_background_round.xml' % n), android_layer_xml('icon_%d_background_sa' % n, 'icon_background_clip_round'))
	write_text(os.path.join(draw, 'icon_2_background.xml'), android_layer_xml_mip('icon_2_background_sa', 'icon_background_clip'))
	write_text(os.path.join(draw, 'icon_2_background_round.xml'), android_layer_xml_mip('icon_2_background_sa', 'icon_background_clip_round'))
	# adaptive icon descriptors
	any_ = os.path.join(res, 'mipmap-anydpi-v26')
	fg_of = {'ic_launcher': 'icon_foreground', 'icon_2_launcher': 'icon_2_foreground', 'icon_3_launcher': 'icon_3_foreground',
		'icon_4_launcher': 'icon_foreground', 'icon_5_launcher': 'icon_5_foreground', 'icon_6_launcher': 'icon_6_foreground'}
	bg_of = {'ic_launcher': '@drawable/icon_background', 'icon_2_launcher': '@drawable/icon_2_background', 'icon_3_launcher': '@drawable/icon_3_background',
		'icon_4_launcher': '@drawable/icon_4_background', 'icon_5_launcher': '@drawable/icon_5_background', 'icon_6_launcher': '@drawable/icon_6_background'}
	for prefix, scheme in ALIASES:
		mono = True
		write_text(os.path.join(any_, prefix + '.xml'), android_adaptive_xml(bg_of[prefix], '@mipmap/' + fg_of[prefix], mono))
		write_text(os.path.join(any_, prefix + '_round.xml'), android_adaptive_xml(bg_of[prefix].replace('_background', '_background_round') if prefix != 'ic_launcher' else '@drawable/icon_background_round', '@mipmap/' + fg_of[prefix] + '_round', mono))
		sa_bg = '@mipmap/icon_2_background_sa' if prefix == 'icon_2_launcher' else bg_of[prefix] + '_sa'
		if prefix == 'ic_launcher':
			sa_bg = '@drawable/icon_background_sa'
		write_text(os.path.join(sa, 'mipmap-anydpi-v26', prefix + '_sa.xml'), android_adaptive_xml(sa_bg, '@mipmap/' + fg_of[prefix] + '_sa', mono))


def android_layer_xml_mip(sa_name, clip_name):
	return '''<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
	<item android:drawable="@mipmap/%s" />
	<item android:drawable="@mipmap/%s" />
</layer-list>
''' % (sa_name, clip_name)


# ---------------------------------------------------------------- Desktop

def ico_bytes(images):
	# ICO with PNG-compressed entries
	entries = []
	data = b''
	offset = 6 + 16 * len(images)
	for img in images:
		buf = io.BytesIO()
		img.save(buf, 'PNG', optimize=True)
		png = buf.getvalue()
		w, h = img.size
		entries.append(struct.pack('<BBBBHHII', w % 256, h % 256, 0, 0, 1, 32, len(png), offset + len(data)))
		data += png
	return struct.pack('<HHH', 0, 1, len(images)) + b''.join(entries) + data


def icns_bytes(images):
	# ICNS with PNG entries
	types = {16: b'icp4', 32: b'icp5', 64: b'icp6', 128: b'ic07', 256: b'ic08', 512: b'ic09', 1024: b'ic10'}
	body = b''
	for img in images:
		buf = io.BytesIO()
		img.save(buf, 'PNG', optimize=True)
		png = buf.getvalue()
		body += types[img.size[0]] + struct.pack('>I', len(png) + 8) + png
	return b'icns' + struct.pack('>I', len(body) + 8) + body


def gap_triangles(gap):
	# right wing moved away from the fold by `gap` tile units, so a one-colour plane keeps its fold
	nx, ny = NOSE
	fx, fy = FOLD
	dx, dy = fx - nx, fy - ny
	ln = math.hypot(dx, dy)
	px, py = -dy / ln * gap, dx / ln * gap  # perpendicular pointing to the tail side
	if (TAIL[0] - nx) * px + (TAIL[1] - ny) * py < 0:
		px, py = -px, -py
	mv = lambda pt: (pt[0] + px, pt[1] + py)
	return [(NOSE, LEFT, FOLD), (mv(NOSE), mv(FOLD), mv(TAIL)), (mv(FOLD), mv(TAIL), mv(KEEL))]


def tray_svg(size, badge):
	# plane fills the 16x16 box; the badge sits bottom left like Telegram Desktop expects
	(ox, oy), scale = plane_fit(0.04)

	def P(pt):
		return '%.3f,%.3f' % ((ox + pt[0] * scale) * size, (oy + pt[1] * scale) * size)
	polys = '\n'.join('\t\t<polygon points="%s %s %s" fill="#FFFFFF"/>' % (P(a), P(b), P(c)) for a, b, c in gap_triangles(0.022))
	b = ''
	if badge == 'attention':
		b = '\n\t<circle class="error" fill="#f23c34" cx="3.9" cy="12.7" r="2.2"/>'
	elif badge == 'mute':
		b = '\n\t<circle fill="#888888" cx="3.9" cy="12.7" r="2.2"/>'
	return """<?xml version="1.0" encoding="UTF-8"?>
<svg width="16px" height="16px" viewBox="0 0 16 16" version="1.1" xmlns="http://www.w3.org/2000/svg">
	<g id="plane" stroke="none" fill="none" fill-rule="evenodd">
%s
	</g>%s
</svg>
""" % (polys, b)


def render_tray(size):
	S = size * SS
	img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
	d = ImageDraw.Draw(img)
	(ox, oy), scale = plane_fit(0.04)
	for tri in gap_triangles(0.022):
		d.polygon([((ox + x * scale) * S, (oy + y * scale) * S) for x, y in tri], fill=(255, 255, 255, 255))
	return img.resize((size, size), Image.LANCZOS)


def write_desktop(root):
	tg = os.path.join(root, 'Telegram')
	art = os.path.join(tg, 'Resources/art')
	m = 1 / 32
	for s in (16, 32, 48, 64, 128, 256, 512):
		save(render_tile('default', s, margin=0 if s <= 32 else m), os.path.join(art, 'icon%d.png' % s))
		save(render_tile('default', s * 2, margin=0 if s <= 16 else m), os.path.join(art, 'icon%d@2x.png' % s))
	save(render_tile('default', 256, margin=m), os.path.join(art, 'logo_256.png'))
	save(render_tile('default', 256, margin=0), os.path.join(art, 'logo_256_no_margin.png'))
	save(render_tile('default', 1024, 'circle', margin=50 / 1024), os.path.join(art, 'icon_round512@2x.png'))
	save(render_tile('green', 1024, margin=m), os.path.join(art, 'icon_green.png'))
	save(render_tile('green', 256, margin=m), os.path.join(art, 'iconbig_green.png'))
	ico = [render_tile('default', s, margin=0 if s <= 32 else m) for s in (16, 24, 32, 48, 64, 128, 256)]
	with open(os.path.join(art, 'icon256.ico'), 'wb') as f:
		f.write(ico_bytes(ico))
	# macOS: icons keep about 10% transparent margin like other Mac apps
	mac = 100 / 1024
	xc = os.path.join(tg, 'Telegram/Images.xcassets')
	for s in (16, 32, 128, 256, 512):
		save(render_tile('default', s, margin=mac), os.path.join(xc, 'Icon.appiconset/icon%d.png' % s))
		save(render_tile('default', s * 2, margin=mac), os.path.join(xc, 'Icon.appiconset/icon%d@2x.png' % s))
		save(render_tile('default', s, margin=mac), os.path.join(xc, 'Icon.iconset/icon_%dx%d.png' % (s, s)))
		save(render_tile('default', s * 2, margin=mac), os.path.join(xc, 'Icon.iconset/icon_%dx%d@2x.png' % (s, s)))
	# Windows Store package assets
	uwp = os.path.join(tg, 'Resources/uwp/AppX/Assets')
	for dirpath, _, files in os.walk(uwp):
		for fn in files:
			if fn.endswith('.png'):
				p = os.path.join(dirpath, fn)
				w, h = Image.open(p).size
				save(render_tile('default', w, margin=0 if w <= 32 else m), p)
	# tray icons
	icons = os.path.join(tg, 'Resources/icons')
	write_text(os.path.join(icons, 'tray_monochrome.svg'), tray_svg(16, None))
	write_text(os.path.join(icons, 'tray_monochrome_attention.svg'), tray_svg(16, 'attention'))
	write_text(os.path.join(icons, 'tray_monochrome_mute.svg'), tray_svg(16, 'mute'))
	for k, suffix in ((1, ''), (2, '@2x'), (3, '@3x')):
		save(render_tray(22 * k), os.path.join(icons, 'mac_tray_icon%s.png' % suffix))


def write_icns(path):
	imgs = [render_tile('default', s, margin=100 / 1024) for s in (16, 32, 64, 128, 256, 512, 1024)]
	with open(path, 'wb') as f:
		f.write(icns_bytes(imgs))


def preview(path):
	# top row: every colour scheme; bottom row: the main icon at small sizes, notification and tray icons
	cols = []
	for scheme in SCHEMES:
		cols.append(render_tile(scheme, 192, 'rounded', margin=1 / 24))
	cols.append(render_mono(96, pad=1 / 12).resize((192, 192), Image.LANCZOS))
	width = 192 * len(cols) + 16 * (len(cols) + 1)
	sheet = Image.new('RGBA', (width, 224 + 144), (30, 30, 34, 255))
	for i, im in enumerate(cols):
		sheet.paste(im, (16 + i * 208, 16), im)
	x = 16
	small = [render_tile('default', s, 'rounded', margin=1 / 24) for s in (128, 64, 48, 32, 24, 16)]
	small += [render_mono(24, pad=1 / 12), render_tray(22)]
	for im in small:
		sheet.paste(im, (x, 224 + (128 - im.size[1]) // 2), im)
		x += im.size[0] + 24
	sheet.save(path)


if __name__ == '__main__':
	mode = sys.argv[1]
	if mode == 'svg':
		write_svg(sys.argv[2])
	elif mode == 'android':
		write_android(sys.argv[2])
	elif mode == 'desktop':
		write_desktop(sys.argv[2])
	elif mode == 'icns':
		write_icns(sys.argv[2])
	elif mode == 'preview':
		preview(sys.argv[2])
	else:
		raise SystemExit('unknown mode')
