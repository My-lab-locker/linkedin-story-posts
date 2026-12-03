"""Tests for the skill's scripts. Run with:  python -m pytest tests/   (or just: python tests/test_scripts.py)"""
import json, os, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'scripts')
EX = os.path.join(ROOT, 'examples')
sys.path.insert(0, SCRIPTS)
import check_quotes  # noqa: E402

ANSWERS = open(os.path.join(EX, 'maya-answers.txt'), encoding='utf-8').read()

def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True)

# ---- check_quotes ----------------------------------------------------------

def test_exact_quote_passes():
    assert check_quotes.check(ANSWERS, ['Learn the boring parts first.'])[0][1]

def test_curly_quotes_and_case_are_ignored():
    assert check_quotes.check(ANSWERS, ['LEARN THE BORING PARTS FIRST. They’re where the real problems hide.'])[0][1]

def test_paraphrase_is_caught():
    assert not check_quotes.check(ANSWERS, ["It's just wearing a technical costume."])[0][1]

def test_invented_quote_is_caught():
    assert not check_quotes.check(ANSWERS, ['I always knew I would become an engineer.'])[0][1]

def test_quotes_found_in_text():
    text = 'Intro "Learn the boring parts first." and “Every problem is a people problem”.'
    assert check_quotes.quotes_in_text(text) == ['Learn the boring parts first.', 'Every problem is a people problem']

def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        a = os.path.join(t, 'a.txt'); open(a, 'w').write(ANSWERS)
        good = os.path.join(t, 'good.txt'); open(good, 'w').write('"Learn the boring parts first."')
        bad = os.path.join(t, 'bad.txt'); open(bad, 'w').write('"Learn the fun parts first."')
        assert run(os.path.join(SCRIPTS, 'check_quotes.py'), a, good).returncode == 0
        r = run(os.path.join(SCRIPTS, 'check_quotes.py'), a, bad)
        assert r.returncode == 1 and 'NOT FOUND' in r.stdout

def test_example_story_quotes_are_real():
    story = json.load(open(os.path.join(EX, 'maya-story.json'), encoding='utf-8'))
    assert all(ok for _, ok in check_quotes.check(ANSWERS, check_quotes.quotes_in_story(story)))

# ---- render_card -----------------------------------------------------------

CARD = [os.path.join(SCRIPTS, 'render_card.py'), '--issue', '03', '--name', 'Maya Chen',
        '--title', 'Staff Data Engineer, Harbourline Bank', '--lines', 'Learn the', '|boring parts|', '|first.|']

def test_every_style_and_palette_renders_at_linkedin_size():
    sys.path.insert(0, SCRIPTS)
    from render_card import PALETTES, STYLES
    with tempfile.TemporaryDirectory() as t:
        for style in STYLES:
            for pal in PALETTES:
                out = os.path.join(t, f'{style}-{pal}.png')
                r = run(*CARD, '--out', out, '--style', style, '--palette', pal)
                assert r.returncode == 0, r.stderr
                assert Image.open(out).size == (1080, 1350)

def test_long_title_wraps_instead_of_failing():
    with tempfile.TemporaryDirectory() as t:
        out = os.path.join(t, 'c.png')
        r = run(*CARD[:-4], '--out', out, '--title',
                'Senior Vice President, Global Head of Machine Learning Platform Engineering, Harbourline Bank',
                '--lines', 'Learn the', '|boring parts|')
        assert r.returncode == 0, r.stderr

def test_line_too_long_gives_clear_error():
    with tempfile.TemporaryDirectory() as t:
        r = run(*CARD[:-4], '--out', os.path.join(t, 'c.png'),
                '--lines', 'this single line is far far far too long to ever fit on a quote card at all ok')
        assert r.returncode != 0 and 'Split it' in r.stderr

def test_bad_colour_gives_clear_error():
    with tempfile.TemporaryDirectory() as t:
        r = run(*CARD, '--out', os.path.join(t, 'c.png'), '--accent', 'notacolour')
        assert r.returncode != 0 and 'hex' in r.stderr

# ---- render_carousel -------------------------------------------------------

def test_carousel_makes_slides_and_pdf():
    with tempfile.TemporaryDirectory() as t:
        r = run(os.path.join(SCRIPTS, 'render_carousel.py'), os.path.join(EX, 'maya-story.json'), '--out-dir', t)
        assert r.returncode == 0, r.stderr
        slides = sorted(f for f in os.listdir(t) if f.endswith('.png'))
        assert len(slides) == 6   # cover + 4 lessons + closing
        assert all(Image.open(os.path.join(t, s)).size == (1080, 1350) for s in slides)
        assert os.path.getsize(os.path.join(t, 'carousel.pdf')) > 0

def test_carousel_rejects_missing_fields():
    with tempfile.TemporaryDirectory() as t:
        bad = os.path.join(t, 's.json'); json.dump({'guest': {'name': 'X'}}, open(bad, 'w'))
        r = run(os.path.join(SCRIPTS, 'render_carousel.py'), bad, '--out-dir', t)
        assert r.returncode != 0 and 'missing' in r.stderr

if __name__ == '__main__':
    tests = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
    failed = 0
    for t in tests:
        try:
            t(); print('PASS', t.__name__)
        except AssertionError as e:
            failed += 1; print('FAIL', t.__name__, e)
    print(f'\n{len(tests) - failed}/{len(tests)} passed')
    sys.exit(1 if failed else 0)
