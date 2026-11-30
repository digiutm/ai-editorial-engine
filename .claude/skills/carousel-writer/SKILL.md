---
name: carousel-writer
description: Turn an approved blog post from content/blog/ into a hook-first social carousel (slide copy, caption, alt text) saved to content/carousels/<slug>/carousel.md. Use when asked to make a carousel, slides or a swipe post from a blog post.
allowed-tools: Read, Write, Edit, Glob, Grep
---

# Carousel writer

The source blog post is passed as the argument: $ARGUMENTS (a path in `content/blog/`).
(If the line above shows a placeholder instead of a file path, ask the user which file to use.)

## 1. Load the rules

Read `AGENTS.md`, `brand/voice.md`, `brand/audience.md`, `brand/offers.md`,
`brand/banned-words.txt` and `config/editorial.yml` (the `carousel` section), then the post.

## 2. Find the carousel inside the post

A carousel is not the post cut into pieces. Pick the one idea from the post that is most useful
on its own, usually a list, a sequence or a before/after. Everything else stays in the blog.

## 3. Write the slides

Follow `references/slide-patterns.md`.

- Slide 1 is the hook: the reader's problem or the promise, in under 12 words.
- Middle slides: one point each, at most `carousel.max_words_per_slide` words.
- Last slide: the call to action from the post's `cta`.
- Total slides between `carousel.min_slides` and `carousel.max_slides`.
- Write alt text for every slide: what the slide says and shows, in one sentence.

## 4. Save

Save to `content/carousels/<slug>/carousel.md`, using the post's slug:

```markdown
---
title: "..."
slug: "..."
status: draft
source_post: "content/blog/<slug>.md"
channel: instagram
publish_at: ""          # optional, local time "YYYY-MM-DD HH:MM"; empty = next free slot
caption: >
  ...
editor_notes: ""
---

## Slide 1
Headline: ...
Body: ...
Alt: ...

## Slide 2
...
```

Do not create images. A person designs the slides from this copy (see
`docs/troubleshooting.md` and `scripts/build_carousel_csv.py`), then adds them as
`slide-01.png`, `slide-02.png`... in the same folder before approving.
