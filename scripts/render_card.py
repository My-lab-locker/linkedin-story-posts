#!/usr/bin/env python3
"""Render a quote card for a LinkedIn interview series (1080x1350, 4:5 portrait).

Text inside |pipes| in --lines is drawn in the accent colour.

Example:
  python render_card.py --out card.png --issue 02 \
    --headline "Career" --kicker "TURNING POINTS" \
    --name "Maya Chen" --title "Staff Data Engineer, Northwind Bank" \
    --palette cream-terracotta \
    --lines "Ship |small things|" "|often.|" "Ask the" "|obvious question.|"

Any palette colour can be overridden with --bg/--panel/--accent/--text/--muted (hex).
"""
import argparse, os, re, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'assets', 'fonts')
SERIF = os.path.join(FONTS, 'Lora.ttf')
SANS = os.path.join(FONTS, 'Montserrat.ttf')

PALETTES = {
    'cream-terracotta': dict(bg='#F3E9DC', panel='#FBF6EE', accent='#C05430', text='#2B1D16', muted='#7A6A5E'),
    'blush-burgundy':   dict(bg='#F2E4E0', panel='#FBF4F1', accent='#8E2D3E', text='#2B181C', muted='#786468'),
    'sand-olive':       dict(bg='#EEE8D8', panel='#F9F6ED', accent='#687034', text='#242218', muted='#706C5C'),
    'cream-amber':      dict(bg='#F4EAD6', panel='#FCF7EC', accent='#BE781E', text='#2E2012', muted='#7C6C58'),
    'green-gold':       dict(bg='#091E17', panel='#123227', accent='#D6B15E', text='#F6F1E4', muted='#AABBB0'),
    'black-coral':      dict(bg='#0A0A0A', panel='#1A1A1A', accent='#FF6F5E', text='#FFFFFF', muted='#A8A8A8'),
    'white-navy':       dict(bg='#FFFFFF', panel='#EEF3FA', accent='#1F4FA3', text='#0B1B3A', muted='#5B6B85'),
    'navy-blue':        dict(bg='#060F20', panel='#0E244A', accent='#78B6FF', text='#FFFFFF', muted='#A0B0CC'),
}
S = 2                 # supersampling factor
TEXT_X, MAX_W = 162, 760   # body text left edge and max width (px)

def hexrgb(h):
    h = h.lstrip('#')
    if not re.fullmatch(r'[0-9a-fA-F]{6}', h):
        sys.exit(f'Not a hex colour: #{h}')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def font(path, size, weight):
    f = ImageFont.truetype(path, round(size * S))
    f.set_variation_by_name(weight)
    return f

def tracked_width(d, text, f, track):
    return sum(d.textlength(c, font=f) for c in text) + track * S * (len(text) - 1)

def spaced(d, x, y, text, f, fill, track, right=False):
    x = x * S - tracked_width(d, text, f, track) if right else x * S
    for c in text:
        d.text((x, y * S), c, font=f, fill=fill, anchor='ls')
        x += d.textlength(c, font=f) + track * S

def fit(d, text, path, weight, size, max_w, min_size):
    """Largest font size <= size whose text width fits max_w."""
    while size > min_size and d.textlength(text, font=font(path, size, weight)) / S > max_w:
        size -= 0.5
    return font(path, size, weight)

def parse(line):
    return [(t, i % 2 == 1) for i, t in enumerate(line.split('|')) if t]

STYLES = ('classic', 'offset', 'sketch')
FRAME = (90, 230, 990, 1230)   # outer frame box (px, before supersampling)

def layer():
    return Image.new('RGBA', (1080 * S, 1350 * S), (0, 0, 0, 0))

def clear(lay, rects):
    """Erase rectangular gaps (e.g. where quote marks sit) from a layer."""
    dl = ImageDraw.Draw(lay)
    for r in rects:
        dl.rectangle([v * S for v in r], fill=(0, 0, 0, 0))

def keep_only(lay, rect):
    """Erase everything on a layer outside rect."""
    m = Image.new('L', lay.size, 0)
    ImageDraw.Draw(m).rectangle([v * S for v in rect], fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), Image.new('L', lay.size, 0), m))

def draw_frame(im, c, style):
    x0, y0, x1, y1 = FRAME
    box = lambda v: [a * S for a in v]
    q = font(SERIF, 150, 'Bold')

    if style == 'classic':
        # filled panel, rounded outline, quote marks sitting in gaps in the line
        d = ImageDraw.Draw(im)
        d.rounded_rectangle(box((x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5)), 36 * S, fill=c['panel'])
        line = layer()
        ImageDraw.Draw(line).rounded_rectangle(box(FRAME), 37 * S, outline=c['accent'] + (255,), width=3 * S)
        clear(line, [(145, 220, 237, 242), (805, 1218, 897, 1242)])
        im.paste(line, (0, 0), line)
        d.text((157 * S, 321 * S), '“', font=q, fill=c['accent'], anchor='ls')
        d.text((816 * S, 1316 * S), '”', font=q, fill=c['accent'], anchor='ls')

    elif style == 'offset':
        # a slightly tilted filled panel behind a straight outline
        panel = layer()
        ImageDraw.Draw(panel).rounded_rectangle(box((x0 + 22, y0 + 34, x1 - 6, y1 - 20)), 30 * S, fill=c['panel'] + (255,))
        panel = panel.rotate(2.2, resample=Image.BICUBIC, center=(540 * S, 730 * S))
        im.paste(panel, (0, 0), panel)
        line = layer()
        ImageDraw.Draw(line).rounded_rectangle(box(FRAME), 26 * S, outline=c['accent'] + (255,), width=3 * S)
        clear(line, [(132, 220, 236, 242), (800, 1218, 904, 1242)])
        im.paste(line, (0, 0), line)
        d = ImageDraw.Draw(im)
        d.text((150 * S, 321 * S), '“', font=q, fill=c['accent'], anchor='ls')
        d.text((812 * S, 1316 * S), '”', font=q, fill=c['accent'], anchor='ls')

    else:  # sketch
        # thin double lines with open corners, outlined quote marks
        ink = c['text'] + (255,)
        main = layer()
        ImageDraw.Draw(main).rounded_rectangle(box(FRAME), 40 * S, outline=ink, width=3 * S)
        clear(main, [(x0 - 10, y0 - 10, 250, y0 + 20), (x0 - 10, y0 - 10, x0 + 20, 345),   # top-left corner open
                     (790, y1 - 20, x1 + 10, y1 + 10), (x1 - 20, 1110, x1 + 10, y1 + 10)])  # bottom-right open
        im.paste(main, (0, 0), main)
        outer = layer()
        ImageDraw.Draw(outer).rounded_rectangle(box((x0 - 16, y0 - 16, x1 + 16, y1 + 16)), 52 * S, outline=ink, width=3 * S)
        tr = outer.copy(); keep_only(tr, (760, 0, 1080, 640))        # echo line at top-right
        bl = outer; keep_only(bl, (0, 820, 330, 1350))                 # echo line at bottom-left
        im.paste(tr, (0, 0), tr); im.paste(bl, (0, 0), bl)
        d = ImageDraw.Draw(im)
        qo = font(SERIF, 170, 'Bold')
        d.text((84 * S, 362 * S), '“', font=qo, fill=c['bg'], stroke_width=3 * S, stroke_fill=c['text'], anchor='ls')
        d.text((842 * S, 1340 * S), '”', font=qo, fill=c['bg'], stroke_width=3 * S, stroke_fill=c['text'], anchor='ls')

def render(out, issue, lines, name, title, colors, headline='Career', kicker='TURNING POINTS', issue_label='ISSUE', style='classic'):
    c = {k: hexrgb(v) for k, v in colors.items()}
    W, H = 1080, 1350
    im = Image.new('RGB', (W * S, H * S), c['bg'])
    d = ImageDraw.Draw(im)
    box = lambda v: [a * S for a in v]

    # header
    d.text((92 * S, 141 * S), headline, font=fit(d, headline, SERIF, 'Bold', 75, 560, 40), fill=c['text'], anchor='ls')
    kf = font(SANS, 23, 'SemiBold')
    track = 7.9
    while track > 1 and tracked_width(d, kicker, kf, track) / S > 600:
        track -= 0.5
    spaced(d, 95, 184, kicker, kf, c['accent'], track)
    d.text((988 * S, 155 * S), issue, font=font(SERIF, 83, 'Bold'), fill=c['accent'], anchor='rs')
    spaced(d, 988, 194, issue_label, font(SANS, 22, 'Bold'), c['text'], 8.15, right=True)

    draw_frame(im, c, style)
    d = ImageDraw.Draw(im)

    # body: shrink every line together if the widest one is too wide
    parsed = [parse(l) for l in lines]
    if not parsed or not any(parsed):
        sys.exit('Give at least one --lines value.')
    size = 69.5
    while True:
        body = font(SERIF, size, 'Bold')
        widest = max(sum(d.textlength(t, font=body) for t, _ in ln) / S for ln in parsed)
        if widest <= MAX_W or size <= 52:
            break
        size -= 0.5
    if widest > MAX_W:
        sys.exit('A line is too long even at the smallest size. Split it into shorter lines.')
    lead = size * 88 / 69.5
    if len(parsed) * lead > 720:
        sys.exit(f'Too many lines ({len(parsed)}). Use a shorter quote.')

    # title: one line if it fits, else wrap at commas/spaces onto two lines
    tf = font(SANS, 25.3, 'Regular')
    title_lines = [title]
    if d.textlength(title, font=tf) / S > MAX_W:
        words, cur, title_lines = title.split(' '), '', []
        for w in words:
            trial = (cur + ' ' + w).strip()
            if cur and d.textlength(trial, font=tf) / S > MAX_W:
                title_lines.append(cur); cur = w
            else:
                cur = trial
        title_lines.append(cur)
        if len(title_lines) > 2:
            title_lines = [title_lines[0], ' '.join(title_lines[1:])]
    extra = 34 * (len(title_lines) - 1)

    first = 730 - ((len(parsed) - 1) * lead + 114 + extra) / 2   # centre text + name block in the panel
    y = max(400, first)
    for ln in parsed:
        x = TEXT_X * S
        for t, hl in ln:
            d.text((x, y * S), t, font=body, fill=c['accent'] if hl else c['text'], anchor='ls')
            x += d.textlength(t, font=body)
        y += lead
    last = y - lead
    d.rectangle(box((160, last + 61, 231, last + 68)), fill=c['accent'])
    d.text((162 * S, (last + 127) * S), name, font=fit(d, name, SANS, 'Bold', 37.7, MAX_W, 24), fill=c['text'], anchor='ls')
    for i, tl in enumerate(title_lines):
        d.text((161 * S, (last + 169 + 34 * i) * S), tl, font=fit(d, tl, SANS, 'Regular', 25.3, MAX_W, 18), fill=c['muted'], anchor='ls')
    im.resize((W, H), Image.LANCZOS).save(out)

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--out', required=True, help='output .png path')
    a.add_argument('--issue', required=True, help='issue number, e.g. 03')
    a.add_argument('--name', required=True, help="guest's full name")
    a.add_argument('--title', required=True, help='Role, Company')
    a.add_argument('--lines', nargs='+', required=True, help='quote lines; |text| is highlighted')
    a.add_argument('--headline', default='Career', help='big header word (series name, part 1)')
    a.add_argument('--kicker', default='TURNING POINTS', help='small spaced header line (series name, part 2)')
    a.add_argument('--issue-label', default='ISSUE')
    a.add_argument('--palette', default='cream-terracotta', choices=sorted(PALETTES))
    a.add_argument('--style', default='classic', choices=STYLES, help='frame style')
    for k in ('bg', 'panel', 'accent', 'text', 'muted'):
        a.add_argument(f'--{k}', help=f'override {k} colour (hex)')
    v = a.parse_args()
    colors = dict(PALETTES[v.palette])
    colors.update({k: getattr(v, k) for k in colors if getattr(v, k)})
    render(v.out, v.issue, v.lines, v.name, v.title, colors, v.headline, v.kicker.upper(), v.issue_label.upper(), v.style)
    print('saved', v.out)

if __name__ == '__main__':
    main()
