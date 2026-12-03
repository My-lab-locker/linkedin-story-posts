# LinkedIn Story Posts

**Feature other people on LinkedIn without ever misquoting them.**

Most AI LinkedIn tools write posts about *you*. This Claude skill runs an interview series about *other people*: it writes the outreach message, turns their answers into a caption, an article, a quote card and a carousel, and **checks every quote against what your guest actually said** before you post.

![Demo: profile to finished post](examples/demo.gif)

### The problem it solves

When AI rewrites a guest's answers, it quietly "improves" them. That's how a real quote turns into something they never said:

```
Guest's answer:   "Every problem is a people problem wearing a technical costume."
AI draft:         Maya Chen thinks every problem is a people problem.
                  "It's just wearing a technical costume."
```

Then the quote checker runs:

```
$ python scripts/check_quotes.py answers.txt draft.txt

NOT FOUND  It's just wearing a technical costume.

1 quote(s) not found in the answers.
```

The draft is fixed before you ever see it. It also catches invented facts outside the quotes, like "she almost quit tech" when the guest never said it, through a mandatory reread of every unquoted line.

It was built while running a real series, *Career Turning Points*, and every rule in it comes from feedback on real drafts.

<p>
  <img src="examples/example-career-turning-points.png" width="32%" alt="Example card: Career Turning Points">
  <img src="examples/example-custom-series.png" width="32%" alt="Example card with a custom series name">
</p>

> All guests, companies and answers in this README are **fictional** examples.

---

## What it does

| You give Claude | You get back |
|---|---|
| A guest's LinkedIn profile | A personalized outreach message with interview questions |
| A DM thread ("he said he's busy") | What to do next, plus a casual reminder for later |
| The guest's answers | A quote card, a caption, an article and a carousel |
| A post you love ("make it like this") | Your guest's story in that post's shape, never its words |
| "sounds AI" / "stronger hook" / "too repetitive" | A focused rewrite of just that part |
| "I posted it" | A message sharing the post with your guest |

### What makes it reliable

- **Tested.** 13 automated tests for the scripts, plus 4 behaviour test cases in `evals/` (misquotes, sensitive topics, private extras, card rendering).
- **Quote checker.** `scripts/check_quotes.py` compares every quote in a draft with the guest's real answers and flags anything that doesn't match.
- **Answers saved first.** The guest's answers are saved word for word before any writing starts.
- **Hand-over checklist.** Invented claims, private details shared without permission, repeated words and misspelled names are all checked before you see a draft.
- **Human voice.** Built-in guidance against "AI-sounding" phrasing.
- **Your series, your style.** Series name, voice, hashtag and colours are set once in a short profile.

---

## Install

**Claude apps:** click **Code → Download ZIP** at the top of this page, then upload the ZIP as a skill in your Claude settings.

**Claude Code:**

```bash
git clone https://github.com/My-lab-locker/linkedin-story-posts ~/.claude/skills/linkedin-story-posts
pip install pillow
```

Then just talk to Claude. The first time, it asks a few quick questions about your series (or uses the defaults).

## Folder structure

```
linkedin-story-posts/
├── SKILL.md                 instructions Claude follows
├── README.md                this guide, with worked examples
├── scripts/
│   ├── render_card.py       makes the 1080×1350 quote card
│   ├── render_carousel.py   makes carousel slides + a PDF for LinkedIn document posts
│   └── check_quotes.py      flags quotes that aren't in the real answers
├── tests/                   automated tests for the scripts
├── evals/                   behaviour test cases for the skill
├── assets/fonts/            Lora + Montserrat (SIL Open Font License)
└── examples/                example cards
```

---

## Quote cards

```bash
python scripts/render_card.py --out card.png --issue 01 \
  --headline "Career" --kicker "Turning Points" \
  --name "Maya Chen" --title "Staff Data Engineer, Harbourline Bank" \
  --palette cream-terracotta \
  --lines "Learn the" "|boring parts|" "|first.|" "They’re where" "the |real problems|" "|hide.|"
```

- Each `--lines` value is one line on the card. Words inside `|pipes|` are highlighted.
- `--headline` and `--kicker` set your series name ("First Job" + "Files" in the second example).
- Text is centred automatically, long job titles wrap, and lines that can't fit produce a clear error.
- `--style` picks the frame: `classic`, `offset` or `sketch`.
- Size is 1080×1350 (4:5 portrait), which takes up the most space in the LinkedIn mobile feed.

### Frame styles

![Frame styles](examples/styles.png)

`--style classic` (default) · `--style offset` · `--style sketch`

### Palettes

![Palettes](examples/palettes.png)

Top: `cream-terracotta`, `blush-burgundy`, `sand-olive`, `cream-amber`
Bottom: `green-gold`, `black-coral`, `white-navy`, `navy-blue`

Match your brand by overriding any colour:

```bash
python scripts/render_card.py ... --accent "#0A66C2" --bg "#F3F2EF"
```

## Carousels

Lesson-style stories turn naturally into a swipeable LinkedIn carousel (a "document" post). Write a small story file (see [`examples/maya-story.json`](examples/maya-story.json)) and run:

```bash
python scripts/render_carousel.py examples/maya-story.json --out-dir carousel/
```

You get a cover slide, one slide per lesson and a closing question, as PNGs plus `carousel.pdf` ready to upload. It uses the same styles and palettes as the quote card. See the [example PDF](examples/carousel-example.pdf).

![Carousel](examples/carousel.png)

## Checking quotes

```bash
python scripts/check_quotes.py answers.txt draft.txt
```

```
OK         Learn the boring parts first.
OK         Every problem is a people problem wearing a technical costume.
NOT FOUND  I always knew I'd end up in engineering.

1 quote(s) not found in the answers.
```

Fix anything marked NOT FOUND before posting. It also works on carousel story files: `python scripts/check_quotes.py answers.txt story.json`.

## Tests

```bash
pip install pillow pytest
python -m pytest tests/
```

The `evals/` folder holds behaviour test cases for the skill itself. Each one is a realistic request plus statements a good answer must satisfy. They use the standard test-case layout, so with Claude Code you can run them with `claude plugin eval .`

---

## Worked example: from profile to post

### 1. Outreach

Profile: *Maya Chen, Staff Data Engineer at Harbourline Bank. Recent post about moving from analytics into data engineering.*

```
Hi Maya, thanks for connecting! I loved your post about switching from analytics into data engineering 😊

I'm putting together a series called Career Turning Points, where people share the moments that changed their career path and the advice they'd give to beginners.

I promise it won't take much of your time, just a few quick questions. A few lines for each is perfect:

1. What was the turning point that led you into data engineering?
2. What was the hardest part of making that switch?
3. What's one thing you wish you had known earlier?
4. Your advice to beginners in one line?

And one just for fun: do you have a weird theory about life that you believe in? 😊

If you have any interesting story from your journey, I'm always happy to hear it!

Would you prefer I credit you by name or keep it anonymous? Thank you so much!
```

### 2. Her answers (saved to `answers.txt`)

1. **Turning point:** I kept fixing broken pipelines that nobody owned. Eventually I realized I enjoyed that more than building dashboards, so I asked to move teams.
2. **Hardest part:** Admitting how much I didn't know. I had to ask basic questions in front of senior engineers, and that felt uncomfortable for months.
3. **Wish known earlier:** That the boring parts, like data quality, documentation and monitoring, are where the real problems hide.
4. **Advice:** Learn the boring parts first. They're where the real problems hide.
5. **Weird theory:** Every problem is a people problem wearing a technical costume.
6. **Credit:** Happy to be named.

### 3. Quote card

![Example card](examples/example-career-turning-points.png)

### 4. Caption

```
Maya Chen has a theory about every problem at work.
"Every problem is a people problem wearing a technical costume."

But first, her career story.

@Maya Chen is a Staff Data Engineer at Harbourline Bank. Her turning point? She kept fixing broken pipelines that nobody owned, realized she enjoyed it more than building dashboards, and asked to move teams.

The hardest part was admitting how much she didn't know. Asking basic questions in front of senior engineers felt uncomfortable for months.

What she wishes she had known earlier:
→ Data quality
→ Documentation
→ Monitoring
That's where the real problems hide.

Her advice to beginners 👇
Learn the boring parts first. They're where the real problems hide.

The unglamorous work is often the work that changes your career.

What "boring" skill turned out to matter most in your job?

#DataEngineering #CareerAdvice #LearningInPublic #CareerTurningPoints
```

Notice what's hers and what isn't: every fact comes from her answers. Only the hook framing, "But first", the arrows, one closing line and the question are added.

### 5. Article (lesson format)

```
"Every problem is a people problem wearing a technical costume." — Maya Chen, Staff Data Engineer, Harbourline Bank

Maya Chen started out building dashboards.
Then she kept fixing pipelines nobody owned.

But first, her career story. It comes with four lessons worth keeping.


Lesson 1: Follow the work you can't stop doing

Maya kept fixing broken pipelines that nobody owned.

"Eventually I realized I enjoyed that more than building dashboards, so I asked to move teams." — Maya

Takeaway: Your next role might already be hiding in your side tasks.


Lesson 2: Ask the basic question anyway

The hardest part of her switch?

"Admitting how much I didn't know. I had to ask basic questions in front of senior engineers, and that felt uncomfortable for months." — Maya

Takeaway: Discomfort is often what learning feels like from the inside.


Lesson 3: Respect the boring parts

What she wishes she had known earlier:

"The boring parts, like data quality, documentation and monitoring, are where the real problems hide." — Maya

Takeaway: Unglamorous skills are often the ones that make you trusted.


Lesson 4: Start where the problems are

Her advice to beginners 👇

"Learn the boring parts first. They're where the real problems hide." — Maya

Takeaway: Depth in the basics beats breadth in the buzzwords.


What "boring" skill turned out to matter most in your job?

#DataEngineering #CareerAdvice #LearningInPublic #CareerTurningPoints
```

> **Watch the unquoted lines too.** A line like "The hardest part of her switch wasn't the code" would be an invented claim, because Maya never mentioned code. The quote checker can't catch it, since it isn't a quote, so the skill rereads every unquoted line against the answers. That's why the article says "The hardest part of her switch?" instead.

### 6. After posting

```
Hi Maya, your feature is live! 😊

Please have a look and let me know if anything isn't right, I'll fix it straight away.

And feel free to like or share it if you'd like. Thank you again for being part of this!
```

---

## More outreach examples

**Career switch:**
```
Hi Daniel, thanks for connecting! I saw you moved from teaching into product design, that's such a cool switch!
...
1. What was the moment you decided to leave teaching for design?
```

**Unique questions from their profile** (when someone has a strong story):
```
1. Was there a moment you thought "I need to get into AI"? What happened?
2. You teach colleagues how to use AI. What do people struggle with most?
3. You're writing a book while working full time. What made you start?
4. If you could tell your first-day self one thing, what would it be?
5. What advice would you give someone just starting out?
```

**Very senior person (InMail):**
```
Subject: Your career turning point, in a few lines?

Hi [Name],

I run Career Turning Points, a LinkedIn series where leaders share the moments that changed their path, to help people just starting out.

If you ever have a few minutes, I'd be grateful for a few lines on:
1. What was your biggest career turning point?
2. What is one piece of advice you'd give beginners?

Thank you for inspiring so many of us.
```

**Preferring text over a call, with humour:**
```
Quick confession: I offered a call earlier, but I'm the kind of introvert who rehearses "hello" three times before picking up the phone 😅 Plus with the time difference, one of us would be half asleep. So typing it is! Answer whenever you're free, no rush at all.
```

**One casual reminder** (after 3-4 days of silence):
```
Hey Maya! Just popping in to nudge you about the questions 😊 Whenever you're free, no rush at all. Can't wait to share your story!
```

---

## Hook bank

Only the first two lines show before "...see more", so the hook decides whether anyone reads the rest. Lead with the guest, and use a different style each issue. **Hooks must be true too:** every example below is built only from Maya's answers.

| # | Style | Example |
|---|---|---|
| 1 | Their theory as a quote | Maya Chen has a theory about every problem at work. / "Every problem is a people problem wearing a technical costume." |
| 2 | Weird theory reveal | I asked a staff engineer for her weird theory about life. / She answered with a diagnosis. |
| 3 | Twist | Maya Chen builds data pipelines at a bank. / What she wishes she'd learned earlier? The boring parts. |
| 4 | Action | Maya Chen kept fixing pipelines nobody owned. / Then she asked to move teams. |
| 5 | Time | Months of feeling uncomfortable asking basic questions. / Maya Chen says that was the hardest part of her switch. |
| 6 | Contrarian | Most beginners chase the exciting skills. / Maya Chen says start with the boring parts. |
| 7 | Before / after | Before: building dashboards. / Now: Staff Data Engineer at Harbourline Bank. |
| 8 | Confession quote | "I had to ask basic questions in front of senior engineers." / Maya Chen on the hardest part of changing teams. |
| 9 | Advice first | Learn the boring parts first. / A staff data engineer explains why. |
| 10 | Reader question | What part of your job do you enjoy that isn't in your job description? / For Maya Chen, it was fixing pipelines nobody owned. |
| 11 | List tease | 3 things Maya Chen wishes she'd known earlier: / data quality, documentation and monitoring. |
| 12 | Wrong guess | The hardest part of Maya Chen's switch into data engineering? / Admitting how much she didn't know. |
| 13 | Short quote | "Uncomfortable for months." / How Maya Chen describes asking basic questions after switching teams. |
| 14 | Side task | Her side task became her next role. / Maya Chen on fixing pipelines nobody owned. |
| 15 | Reader identity | If you're the person who fixes things nobody owns, / Maya Chen's story is for you. |

A hook that sounds great but isn't true ("Maya almost quit tech") is the fastest way to lose a guest's trust. If a hook needs a fact the guest didn't give, drop the hook.

## Using an inspiration post

Paste a post you like and say "make it like this". Claude copies its **shape** (hook type, line length, rhythm, emojis, ending) and fills it with your guest's real answers. It never copies the inspiration's sentences, and tells you what it borrowed.

## Rules the skill follows

1. **The guest's words are never changed.** Quotes are exact; only framing, headings, takeaways and the closing question are added.
2. **No invented facts.** If they didn't say it, it's not in the post.
3. **Permission for extras.** Advice shared in a side chat needs a yes before it's published.
4. **Names as on LinkedIn.** Company and role spelled the way the guest writes them.
5. **Sounds human.** Short, warm and specific, not polished filler.
6. **Fresh hooks, familiar structure.** Every issue is recognizably part of the series without feeling copy-pasted.

## Posting checklist

- [ ] Send the guest the card, caption and article before posting
- [ ] Type @ and select their name so the tag links
- [ ] Thank them in the first comment
- [ ] Reply to every comment in the first hour
- [ ] Post on the same day and time each week

---

## License

Code and instructions: MIT (see `LICENSE`).
Fonts: [Lora](https://github.com/cyrealtype/Lora-Cyrillic) and [Montserrat](https://github.com/JulietaUla/Montserrat), SIL Open Font License 1.1 (see `assets/fonts/`).
