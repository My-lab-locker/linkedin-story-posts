#!/usr/bin/env python3
"""Check that every quoted passage in a draft appears in the guest's real answers.

Usage:
  python check_quotes.py answers.txt draft.txt      # caption or article
  python check_quotes.py answers.txt story.json     # carousel story file

Prints each quote as OK or NOT FOUND. A quote is OK when its words appear in
order in the answers (case, punctuation and curly/straight quotes ignored).
Exit code 1 if any quote is not found, so drafts with drifted quotes get caught.

It only checks quoted text. Unquoted sentences still need a human (or Claude)
to read them against the answers.
"""
import json, re, sys

def norm(s):
    s = s.lower().replace('’', "'").replace('‘', "'")
    s = re.sub(r"[^a-z0-9' ]+", ' ', s)
    return ' '.join(s.split())

def quotes_in_text(text):
    found = re.findall(r'["“]([^"“”]{3,}?)["”]', text)
    return [q.strip() for q in found if len(q.split()) >= 2]

def quotes_in_story(story):
    qs = [story.get('cover_quote', '')] + [l.get('quote', '') for l in story.get('lessons', [])]
    return [q for q in qs if q.strip()]

def check(answers_text, quotes):
    answers = norm(answers_text)
    return [(q, norm(q) in answers) for q in quotes]

def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    answers = open(sys.argv[1], encoding='utf-8').read()
    raw = open(sys.argv[2], encoding='utf-8').read()
    quotes = quotes_in_story(json.loads(raw)) if sys.argv[2].endswith('.json') else quotes_in_text(raw)
    if not quotes:
        print('No quotes found in the draft.')
        return
    results = check(answers, quotes)
    for q, ok in results:
        print(('OK         ' if ok else 'NOT FOUND  ') + q)
    bad = sum(not ok for _, ok in results)
    print(f'\n{bad} quote(s) not found in the answers.' if bad else '\nAll quotes match the answers.')
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
