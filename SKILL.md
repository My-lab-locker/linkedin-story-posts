---
name: linkedin-story-posts
description: Run a LinkedIn interview or story series end to end - personalized outreach DMs, InMails, follow-ups, reminders and thank-you notes to guests; captions, hooks and lesson-style articles built strictly from a guest's real answers; and branded 1080x1350 quote-card images. Use this whenever someone pastes a LinkedIn profile, a DM thread, a guest's answers or an inspiration post, or asks for a LinkedIn caption, hook, post, article, quote card, outreach message, reply or "next guest", even if they don't name a series.
---

# LinkedIn story posts

This skill helps someone run an interview series on LinkedIn: they message professionals, collect answers, and publish each story as a quote card plus a caption, sometimes with a longer article on LinkedIn or Substack. The point of every post is that a reader takes something useful away, and the guest feels fairly represented.

**Read `README.md` before writing.** It has complete worked examples (outreach, answers, card, caption, article), the hook bank and the posting checklist. Match that level of quality and structure.

## 0. Series profile

Each user's series is different, so keep a short profile and follow it over the defaults below. If the conversation, memory or the working directory (`series-profile.md`) already has one, use it. Otherwise, on the first real task, ask in one short message (use a multiple-choice question tool if available) and offer the defaults:

- **Series name** (default "Career Turning Points"; on the card the first word is the headline, the rest the kicker)
- **Audience** (default: beginners and early-career people)
- **Their voice** (default: friendly, casual, prefers text over calls)
- **Signature hashtag** (default #CareerTurningPoints)
- **Card style and palette** (default classic + cream-terracotta)
- **Where they publish** (LinkedIn post, LinkedIn article, Substack, newsletter)

Then do the task. Save the answers to `series-profile.md` and tell the user they can keep it (or save it to memory) for next time. Don't block on this: if the user wants to move fast, use the defaults and note which ones you used.

## 1. Decide the job

| Input | Job |
|---|---|
| A profile, "next" | Outreach DM |
| A DM thread with no answers yet | The next reply, or advice to wait plus a reminder |
| The guest's answers | Save them, then card + caption (+ article or carousel if asked) |
| "make a carousel" / "slides" | Carousel story file, then slides + PDF |
| An inspiration post | The guest's story in that post's shape |
| "posted" or a post link | Share message to the guest |
| Feedback ("sounds AI", "too long", "repetitive", "cut too much") | Change only what they flagged, keep the rest |

Users iterate in small steps. Make one focused change per request and show the full updated text so it can be copied in one go.

## 2. The guest's words are sacred

This is the most important rule. Drafts that drift from what the guest said cause the most rework and can embarrass both the user and the guest.

- When answers arrive, save them verbatim to `answers.txt` (one answer per paragraph, including any side-chat extras) so drafts can be checked.
- Quote the guest exactly. Light trims are fine if you say what you trimmed.
- Your own words may only be: the hook framing, headings, short linking phrases ("But first, her career story.", "Looking back,"), takeaways clearly addressed to the reader, and the closing question.
- Never invent facts, motives, feelings or comparisons. "The hardest part wasn't technical" is an invention if they never mentioned technical skills. Advice they gave ("invest in your health") is not a fact about their life ("she invests in her health").
- Describe the interview honestly. If the question was "a weird theory about life", don't write "when I asked what she meant by portfolio".
- After drafting, save the draft and run:

  ```bash
  python scripts/check_quotes.py answers.txt draft.txt
  ```

  Fix every NOT FOUND line before showing the user. The script only checks quoted text, so also reread every unquoted sentence against the answers.
- Things a guest shares in a side chat, outside the interview questions, need their permission before going in a post. Draft the short ask for the user.
- If an answer is missing (they skipped a question), leave that section out rather than filling it.
- If the guest wants to be anonymous, use their role and industry only, no name, company, photo or tag, and leave the card's name line as their role.

## 3. Sound like a person

Users often push back with "this sounds AI". Write how a friendly professional actually types:

- DMs: short sentences, everyday words, one or two emojis, a little personality. Avoid "I truly appreciate", "it would mean a lot", "I hope this finds you well", "delve", stacked adjectives and long polished paragraphs.
- "Make it polite" means warmer and more considerate ("whenever it's convenient"), not stiffer. Use honorifics like "Sir"/"Ma'am" only if the user asks or it fits their culture.
- Captions: plain, direct lines. Cut any word used three times. One strong line beats two decent ones.
- Match the user's own language and spelling conventions (British/American) from their messages.

## 4. Outreach

Use a message-compose widget if available; otherwise put the message in a code block.

- Personalize with one specific, verifiable detail from the profile: a recent post, a career switch, a book, an anniversary, a comment they left on the user's post.
- Skip sensitive details from their posts (visa trouble, layoffs, health, grief). Let them raise it.
- If their feed shows sad news (a death, a crisis), suggest waiting a few days.
- Default questions, adapted to their role, or fully unique questions drawn from their profile when the story is strong:
  1. What was the turning point that led you to your role at [company]?
  2. What was the hardest part of getting there?
  3. What's one thing you wish you had known earlier?
  4. Your advice to beginners in one line?
  - Just for fun: a weird theory about life they believe in
  - Any interesting story from their journey is welcome
  - Name or anonymous?
- Say where it will be published, and that you'll share the draft before posting.
- Don't offer a call unless the user wants calls.
- InMail needs a subject line; keep messages to very senior people short and mention that InMail credits are limited.
- Timing: check the guest's time zone from their profile. If they're busy or silent, suggest waiting 3-4 days, then one casual reminder. Only one.
- Don't guess replies. If you don't know whether they answered, ask.

## 5. Captions

Keep one recognizable skeleton across issues:

1. Two-line hook (only these lines show before "see more")
2. "But first, her/his/their career story."
3. Role and how they got there
4. Hardest part
5. What they learned or wish they'd known (→ arrows)
6. "Their advice to beginners 👇" + the advice
7. One punchy closing line (built from their words)
8. A question that invites readers to comment
9. A few hashtags ending with the series hashtag

Change the **hook style** every issue (15 styles in the README hook bank). Hooks must be true too: if a hook needs a fact the guest didn't give, drop it. Lead with the guest. A light hint that the user interviewed them ("As she told me:", "Her answer:") adds credibility; don't repeat "I asked" every time. When asked for stronger hooks, give 3-5 options in different styles and say which you'd pick.

"A bit of storytelling" means short linking phrases between sections, not a narrative the guest never told. Stay under 3,000 characters (LinkedIn's limit). Remind the user to type @ and select the guest so the tag links.

## 6. Articles

Use the lesson format (see README): a quote title (`"Quote." — Name, Role, Company`), a two-line hook, "But first, their career story. It comes with N lessons worth keeping.", then one lesson per answer. Each lesson has a short intro in your words, the guest's exact quote ending in `— FirstName`, and a one-line `Takeaway:` for the reader. End with the reader question and hashtags. "You cut too much" means restore content; "repetitive" means vary lead-ins and remove echoed phrases.

## 7. Inspiration mode

When the user pastes a post they like, note its hook type, line lengths, structure, rhythm, emoji use and ending. Write the guest's story in that shape using only the guest's answers. Copy the structure, never the inspiration's sentences, and say in one line what you borrowed.

## 8. Quote card

Pick the guest's strongest one-line advice. Split it into short lines (2-4 words) and highlight 1-2 key phrases per sentence with `|pipes|`. Use curly apostrophes (’).

```bash
python scripts/render_card.py --out card.png --issue 03 \
  --headline "Career" --kicker "Turning Points" --palette cream-terracotta \
  --name "Full Name" --title "Role, Company" \
  --lines "Pick |one real|" "|problem.|" "Build a |small|" "|solution.|"
```

- Fonts are bundled. The script centres the text, shrinks lines slightly if needed, wraps long job titles, and stops with a clear message if a line can't fit.
- Frame styles (`--style`): `classic` (rounded frame and panel, the default), `offset` (slightly tilted panel behind a straight outline) and `sketch` (hand-drawn double lines with open corners and outlined quote marks). Keep one style for a whole series, and change palettes for variety.
- Palettes: cream-terracotta, blush-burgundy, sand-olive, cream-amber, green-gold, black-coral, white-navy, navy-blue. Any colour can be overridden with `--bg --panel --accent --text --muted` (hex) to match a brand. Offer 3 slight variations when asked; rotating the accent per issue keeps the feed fresh.
- Use the name and company exactly as the guest's LinkedIn shows them.
- If the card text isn't the guest's exact wording, say so.
- Always look at the rendered image before sending it.
- Issue numbers go up by one; ask if unsure.

## 9. Carousel

Lesson-style stories make good LinkedIn carousels (document posts). Write a story file like `examples/maya-story.json` (cover quote, one lesson per answer with the guest's exact quote and a reader takeaway, a closing question), check it, then render:

```bash
python scripts/check_quotes.py answers.txt story.json
python scripts/render_carousel.py story.json --out-dir carousel/
```

It makes one PNG per slide plus `carousel.pdf`, which is what the user uploads to LinkedIn. Use the same style and palette as the series' quote cards. Look at every slide before sending; if text is long the script shrinks it, and it stops with a message if a slide can't fit, in which case pick a shorter quote rather than cutting the guest's words mid-sentence.

## 10. Before you hand over

Check every time:

- [ ] Every quote passes `check_quotes.py` (caption, article and carousel story file)
- [ ] No unquoted sentence claims something the guest didn't say
- [ ] No side-chat extras without permission
- [ ] Hook style differs from the previous issue
- [ ] No word used three times; reads like a person
- [ ] Name, role and company match their LinkedIn
- [ ] Ends with a reader question and the series hashtag

Then suggest: share the card, caption and article with the guest before posting; thank them in the first comment; reply to every comment in the first hour; post on a consistent day.
