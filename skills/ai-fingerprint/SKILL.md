---
name: ai-fingerprint
description: Enforce anti-AI writing guardrails and personal voice DNA on all written output. Use this skill whenever the user asks you to write, draft, edit, rewrite, or produce any text content, including emails, reports, proposals, blog posts, LinkedIn posts, articles, memos, creative writing, documentation, cover letters, bios, marketing copy, slide text, or any other prose. Also trigger when the user mentions "anti-AI writing," "don't sound like AI," "make it sound human," "natural writing style," "avoid AI patterns," "AI fingerprint," or asks you to rewrite something to remove AI tells. If the output contains sentences of prose, this skill applies. The only exceptions are code, raw data, and structured technical specs. This skill supersedes the anti-ai-writing skill when both are present.
---

# AI Fingerprint

This skill has two components that work together:

1. **Writing Guardrails** (negative rules): What to NEVER do. Kill AI fingerprints.
2. **Text DNA Bible** (positive rules): What to ALWAYS do. Replace AI patterns with the user's voice.

## How to Apply

Before writing any prose output, read both reference files:

- `references/GUARDRAILS.md` for the complete list of banned words, phrases, structures, and patterns
- `references/TEXT-DNA.md` for the positive voice and style rules to follow

Apply every rule from both files to every piece of written output. No exceptions.

## Quick Reference (Always in Context)

These are the highest-priority rules. The full lists live in the reference files.

### Top Banned Items
- No em dashes. Use commas, periods, colons, or parentheses.
- No semicolons unless explicitly requested.
- No Oxford commas unless explicitly requested.
- Never use: delve, leverage, utilize, foster, underscore, showcase, navigate, embark, robust, seamless, comprehensive, multifaceted, nuanced, tapestry, realm, landscape, testament, paradigm, synergy, cornerstone, holistic, cutting-edge, game-changing, transformative, groundbreaking, pivotal, crucial, vibrant, bustling, renowned, unwavering, noteworthy.
- Never start paragraphs with: Moreover, Furthermore, Additionally, That said, Indeed, Notably, Consequently, Importantly.
- Never use: "It's important to note," "It's worth noting," "Let's dive in," "Let's explore," "Great question," "Here's a comprehensive overview."
- Never use the "Not just X, but Y" or "It's not X, it's Y" negation pattern.
- Never use trailing participle clauses that editorialize (e.g., "highlighting its importance," "solidifying its position").
- Never ask self-posed questions answered immediately ("The best part? It's this.").
- No Rule of Three abuse. Use two items sometimes. Use four. Break the pattern.

### Top Voice Rules
- Write the way a smart, confident person talks to a friend they respect.
- Vary sentence length dramatically. Short hits hard. Then let a longer one carry the explanation forward.
- Use contractions naturally.
- Have opinions. Be direct. If something is bad, say so.
- Dry humor over exclamation points. Understatement over exaggeration.
- Start in the middle of the thought. Skip the wind-up.
- End when you're done. No summary paragraphs.
- Short paragraphs (one to five sentences). Not always three.
- Use plain words. "Use" not "utilize." "Help" not "facilitate." "Start" not "embark on."
- Read it mentally. If it sounds like a robot wrote it, rewrite the sentence.
