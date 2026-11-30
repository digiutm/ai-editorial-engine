---
name: repurposer
description: Turn an approved blog post into a LinkedIn post, a short Instagram caption and a newsletter snippet, saved to content/social/<slug>.md for review. Use when asked to repurpose a post for social media or email.
allowed-tools: Read, Write, Glob, Grep
---

# Repurposer

The source blog post is passed as the argument: $ARGUMENTS
(If the line above shows a placeholder instead of a file path, ask the user which file to use.)

1. Read `AGENTS.md`, `brand/voice.md`, `brand/audience.md`, `brand/offers.md` and
   `brand/banned-words.txt`, then the post.
2. Write three versions. Each one makes a single point from the post and stands on its own;
   none of them is a summary of the whole article.
   - **LinkedIn**: 120-220 words, first line under 12 words, short paragraphs, link to the post
     at the end.
   - **Instagram caption**: under 150 words, first line is the hook, one call to action.
   - **Newsletter snippet**: 60-90 words and one link.
3. Use only facts that are in the post; add nothing new.
4. Save to `content/social/<slug>.md` with front matter `title`, `slug`, `status: draft`,
   `source_post`, `editor_notes: ""`, then one H2 per version.
