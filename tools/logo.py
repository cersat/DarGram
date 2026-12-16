#!/usr/bin/env python3
# DarGram logo: yellow tile with a dark folded paper dart and a dotted trail.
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

from PIL import Image, ImageDraw

# Geometry in tile units (0..1, the visible square of the icon).
NOSE = (0.785, 0.205)
LEFT = (0.205, 0.455)
FOLD = (0.500, 0.565)
TAIL = (0.590, 0.820)
KEEL = (0.462, 0.648)
TRAIL = [((0.385, 0.692), 0.036), ((0.303, 0.757), 0.029), ((0.228, 0.812), 0.022)]
TRAIL_ALPHA = [0.9, 0.65, 0.4]
CORNER = 0.225  # rounded square corner radius, tile units

# Colour schemes: background gradient (top, bottom) and plane faces (upper, right, keel)
SCHEMES = {
	'default': (('#FFD84D', '#FFA41B'), ('#26262C', '#43434C', '#121216')),
	'vintage': (('#F4E5C6', '#D8B985'), ('#5A3A1E', '#7A5530', '#3A2412')),
	'aqua': (('#7EF0E3', '#22B2C4'), ('#1C2A30', '#33464F', '#0E171B')),
	'premium': (('#FF7AD9', '#8A7CFF'), ('#FFFFFF', '#E9E4FF', '#C9C0F2')),
	'turbo': (('#FF8A3D', '#F0304B'), ('#FFFFFF', '#FFE6DC', '#F4BFB0')),
	'nox': (('#3A3C44', '#17181C'), ('#FFC933', '#FFE07A', '#D99A00')),
	'green': (('#8CE57E', '#2FA352'), ('#1E2A1F', '#344A36', '#0F1A10')),
}


def hex2rgb(h):
	h = h.lstrip('#')
	return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- SVG

def svg_plane(scheme, size, off=0.0, scale=1.0, mono=False):
	bg, faces = SCHEMES[scheme]

	def p(pt):
		return '%.2f,%.2f' % ((off + pt[0] * scale) * size, (off + pt[1] * scale) * size)

	def c(pt, r):
		return 'cx="%.2f" cy="%.2f" r="%.2f"' % ((off + pt[0] * scale) * size, (off + pt[1] * scale) * size, r * scale * size)

	fill = ['#000000'] * 3 if mono else faces
	out = []
	out.append('\t<polygon points="%s %s %s" fill="%s"/>' % (p(NOSE), p(FOLD), p(TAIL), fill[1]))
	out.append('\t<polygon points="%s %s %s" fill="%s"/>' % (p(FOLD), p(TAIL), p(KEEL), fill[2]))
	out.append('\t<polygon points="%s %s %s" fill="%s"/>' % (p(NOSE), p(LEFT), p(FOLD), fill[0]))
	for (pt, r), a in zip(TRAIL, TRAIL_ALPHA):
		out.append('\t<circle %s fill="%s" fill-opacity="%.2f"/>' % (c(pt, r), fill[0], 1.0 if mono else a))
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
	</defs>
	<rect width="512" height="512" rx="%.1f" ry="%.1f" fill="url(#bg)"/>
%s
</svg>
''' % (bg[0], bg[1], r, r, svg_plane('default', s))
	with open(os.path.join(dirpath, 'dargram.svg'), 'w') as f:
		f.write(full)
	plane = '''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
	<!-- DarGram plane without the tile, for light or custom backgrounds. -->
%s
</svg>
''' % svg_plane('default', s)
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


def draw_plane(img, scheme, off, scale, mono=None, gap=0.0):
	# off/scale map tile units to image units: x_img = (off + x * scale) * W
	W = img.size[0]
	bg, faces = SCHEMES[scheme]
	d = ImageDraw.Draw(img, 'RGBA')

	def P(pt):
		return ((off + pt[0] * scale) * W, (off + pt[1] * scale) * W)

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
	for (pt, r), a in zip(TRAIL, TRAIL_ALPHA):
		x, y = P(pt)
		rr = r * scale * W
		d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col(faces[0], a))


def render_tile(scheme, size, shape='rounded', margin=0.0):
	# full icon: tile background plus plane; margin is transparent padding (tile units of the canvas)
	S = size * SS
	canvas = Image.new('RGBA', (S, S), (0, 0, 0, 0))
	inner = int(round(S * (1 - 2 * margin)))
	start = (S - inner) // 2
	bg, faces = SCHEMES[scheme]
	tile = gradient(inner, bg[0], bg[1])
	layer = Image.new('RGBA', (inner, inner), (0, 0, 0, 0))
	layer.paste(tile, (0, 0), rounded_mask(inner, CORNER * inner, shape))
	draw_plane(layer, scheme, 0.0, 1.0)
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


def render_mono(size, color=(255, 255, 255), pad=0.0):
	# notification icon: plane silhouette in one colour, cut along the fold
	S = size * SS
	img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
	# tighten: the plane spans roughly 0.2..0.8 of the tile, enlarge it to fill the icon
	scale = 1.3 * (1 - 2 * pad)
	off = -0.15 * (1 - 2 * pad) + pad
	draw_plane(img, 'default', off, scale, mono=color + (None,), gap=0.03)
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


def vector_path_circle(pt, r):
	x = (ADAPTIVE_OFF + pt[0] * ADAPTIVE_SCALE) * 108
	y = (ADAPTIVE_OFF + pt[1] * ADAPTIVE_SCALE) * 108
	rr = r * ADAPTIVE_SCALE * 108
	return 'M%.3f,%.3f m-%.3f,0 a%.3f,%.3f 0 1,0 %.3f,0 a%.3f,%.3f 0 1,0 -%.3f,0' % (x, y, rr, rr, rr, rr * 2, rr, rr, rr * 2)


def android_mono_vector():
	paths = [
		vector_path_triangle(NOSE, FOLD, TAIL),
		vector_path_triangle(FOLD, TAIL, KEEL),
		vector_path_triangle(NOSE, LEFT, FOLD),
	] + [vector_path_circle(pt, r) for pt, r in TRAIL]
	body = '\n'.join('\t<path\n\t\tandroid:fillColor="#FFFFFFFF"\n\t\tandroid:pathData="%s" />' % p for p in paths)
	return '''<?xml version="1.0" encoding="utf-8"?>
<!-- DarGram plane, monochrome layer of the adaptive launcher icon -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
	android:width="108dp"
	android:height="108dp"
	android:viewportWidth="108"
	android:viewportHeight="108">
%s
</vector>
''' % body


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
	scale = 1.38
	off = -0.205
	def P(pt):
		return '%.3f,%.3f' % ((off + pt[0] * scale) * size, (off + pt[1] * scale) * size + 0.6)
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
	scale = 1.38
	off = -0.205
	for tri in gap_triangles(0.022):
		d.polygon([((off + x * scale) * S, (off + y * scale) * S + 0.6 / 16 * S) for x, y in tri], fill=(255, 255, 255, 255))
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
	cols = []
	for scheme in SCHEMES:
		cols.append(render_tile(scheme, 192, 'rounded', margin=1 / 24))
	cols.append(render_mono(96, pad=1 / 12).resize((192, 192)))
	sheet = Image.new('RGBA', (192 * len(cols) + 16 * (len(cols) + 1), 224), (30, 30, 34, 255))
	for i, im in enumerate(cols):
		sheet.paste(im, (16 + i * 208, 16), im)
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
