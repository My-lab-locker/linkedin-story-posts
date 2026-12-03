#!/usr/bin/env python3
"""Render a LinkedIn carousel (document post) from a lesson-style story.

Makes one 1080x1350 PNG per slide plus a single PDF, which is what LinkedIn
expects for a swipeable "document" post. Uses the same styles, palettes and
fonts as render_card.py, so cards and carousels match.

Usage:
  python render_carousel.py story.json --out-dir carousel/

story.json:
{
  "issue": "01",
  "headline": "Career", "kicker": "Turning Points",
  "palette": "cream-terracotta", "style": "classic",
  "guest": {"name": "Maya Chen", "first_name": "Maya", "title": "Staff Data Engineer, Harbourline Bank"},
  "cover_quote": "Every problem is a people problem wearing a technical costume.",
  "lessons": [
    {"title": "Follow the work you can't stop doing",
     "quote": "Eventually I realized I enjoyed that more than building dashboards, so I asked to move teams.",
     "takeaway": "Your next role might already be hiding in your side tasks."}
  ],
  "closing_question": "What boring skill turned out to matter most in your job?",
  "closing_cta": "Follow for the next story"
}
Quotes must be the guest's exact words; run check_quotes.py on story.json too.
"""
import argparse, json, os, sys
from PIL import Image, ImageDraw
from render_card import PALETTES, STYLES, S, SERIF, SANS, hexrgb, font, spaced, tracked_width, draw_frame

W, H = 1080, 1350
LEFT, RIGHT, TOP, BOTTOM = 162, 918, 330, 1150   # content box inside the frame

def wrap(d, text, f, max_w):
    words, lines, cur = text.split(), [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if cur and d.textlength(trial, font=f) / S > max_w:
            lines.append(cur); cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines

def layout(d, blocks, box_h):
    """blocks: list of (text, path, weight, size, colour, gap_after, line_height_factor).
    Shrinks everything together until the block fits box_h. Returns placed lines."""
    for scale in [x / 100 for x in range(100, 49, -2)]:
        placed, h = [], 0
        for text, path, weight, size, colour, gap, lh in blocks:
            f = font(path, size * scale, weight)
            step = size * scale * lh
            for ln in wrap(d, text, f, RIGHT - LEFT):
                placed.append((ln, f, colour, h + size * scale))
                h += step
            h += gap * scale
        if h <= box_h:
            return placed, h
    sys.exit('Slide text is too long even at half size. Shorten the quote or takeaway.')

def base(c, style, headline, kicker, issue, page, total):
    im = Image.new('RGB', (W * S, H * S), c['bg'])
    d = ImageDraw.Draw(im)
    d.text((92 * S, 141 * S), headline, font=font(SERIF, 75, 'Bold'), fill=c['text'], anchor='ls')
    kf = font(SANS, 23, 'SemiBold'); track = 7.9
    while track > 1 and tracked_width(d, kicker, kf, track) / S > 600:
        track -= 0.5
    spaced(d, 95, 184, kicker, kf, c['accent'], track)
    d.text((988 * S, 155 * S), issue, font=font(SERIF, 83, 'Bold'), fill=c['accent'], anchor='rs')
    spaced(d, 988, 194, 'ISSUE', font(SANS, 22, 'Bold'), c['text'], 8.15, right=True)
    draw_frame(im, c, style)
    d = ImageDraw.Draw(im)
    spaced(d, 92, 1300, f'{page} / {total}', font(SANS, 20, 'SemiBold'), c['muted'], 3)
    return im, d

def place(d, placed, h, top=TOP, bottom=BOTTOM):
    y0 = top + (bottom - top - h) / 2
    for ln, f, colour, y in placed:
        d.text((LEFT * S, (y0 + y) * S), ln, font=f, fill=colour, anchor='ls')

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('story'); a.add_argument('--out-dir', default='carousel')
    v = a.parse_args()
    st = json.load(open(v.story, encoding='utf-8'))
    for k in ('guest', 'cover_quote', 'lessons'):
        if k not in st:
            sys.exit(f'story.json is missing "{k}"')
    palette = st.get('palette', 'cream-terracotta'); style = st.get('style', 'classic')
    if palette not in PALETTES: sys.exit(f'Unknown palette {palette}')
    if style not in STYLES: sys.exit(f'Unknown style {style}')
    c = {k: hexrgb(x) for k, x in {**PALETTES[palette], **st.get('colors', {})}.items()}
    headline = st.get('headline', 'Career'); kicker = st.get('kicker', 'Turning Points').upper()
    issue = str(st.get('issue', '01')); g = st['guest']
    first = g.get('first_name', g['name'].split()[0])
    total = len(st['lessons']) + 2
    os.makedirs(v.out_dir, exist_ok=True)
    slides = []

    # cover
    im, d = base(c, style, headline, kicker, issue, 1, total)
    placed, h = layout(d, [
        ('“' + st['cover_quote'] + '”', SERIF, 'Bold', 72, c['text'], 50, 1.2),
        (g['name'], SANS, 'Bold', 36, c['text'], 10, 1.3),
        (g['title'], SANS, 'Regular', 25, c['muted'], 60, 1.35),
        (st.get('cover_cta', f'{len(st["lessons"])} lessons from {first} →'), SANS, 'SemiBold', 30, c['accent'], 0, 1.3),
    ], BOTTOM - TOP)
    place(d, placed, h); slides.append(im)

    # lessons
    for i, ls in enumerate(st['lessons'], 1):
        im, d = base(c, style, headline, kicker, issue, i + 1, total)
        blocks = [
            (f'LESSON {i}', SANS, 'Bold', 26, c['accent'], 26, 1.3),
            (ls['title'], SERIF, 'Bold', 68, c['text'], 44, 1.16),
            ('“' + ls['quote'] + '”', SERIF, 'Regular', 42, c['text'], 14, 1.38),
            (f'— {first}', SANS, 'SemiBold', 24, c['muted'], 44, 1.3),
        ]
        if ls.get('takeaway'):
            blocks.append(('Takeaway: ' + ls['takeaway'], SANS, 'SemiBold', 32, c['accent'], 0, 1.4))
        placed, h = layout(d, blocks, BOTTOM - TOP)
        place(d, placed, h); slides.append(im)

    # closing
    im, d = base(c, style, headline, kicker, issue, total, total)
    placed, h = layout(d, [
        (st.get('closing_question', 'What was the turning point in your career?'), SERIF, 'Bold', 72, c['text'], 54, 1.18),
        (st.get('closing_cta', 'Share yours in the comments'), SANS, 'SemiBold', 32, c['accent'], 0, 1.3),
    ], BOTTOM - TOP)
    place(d, placed, h); slides.append(im)

    out = [s.resize((W, H), Image.LANCZOS) for s in slides]
    for n, s in enumerate(out, 1):
        s.save(os.path.join(v.out_dir, f'slide-{n:02d}.png'))
    pdf = os.path.join(v.out_dir, 'carousel.pdf')
    out[0].save(pdf, save_all=True, append_images=out[1:], resolution=150)
    print(f'saved {len(out)} slides and {pdf}')

if __name__ == '__main__':
    main()
