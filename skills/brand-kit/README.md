# Brand Kit

One plugin for every brand Shane Turner, DBA works in. Name the brand or palette in a request and Claude applies its colors, fonts, icons, logo rules and layouts to documents, decks, web pages, thumbnails and charts.

## Brands inside

- **Personal brand (Dr. Shane Turner, st-dba.com):** six approved palettes (Deep Harbor is the default, plus Slate & Copper, Signal, Forest & Gold, Oxblood & Ink and Violet Sharp) and eleven candidate systems from the October 2026 brand study (A1 Flag Officer through C3 Steel and Brick).
- **S&L Milestone:** Obsidian & Marine, with Aptos headings and Garamond body.
- **Astrion:** not stored here. Requests for Astrion work go to the astrion-brand plugin, or the astrion-branding skill until that plugin is installed.

## How to use it

Say what you want and which brand or palette:

- "Make this a Word report in Deep Harbor."
- "Build the deck in A3 Test Range."
- "Same one-pager in A3, B1 and C1 so I can compare."
- "S&L Milestone executive summary from these notes."
- "Export the icon tiles for C1 as PNGs."
- "Make my YouTube avatar and favicons in Test Range."

With no palette named, personal-brand work uses Deep Harbor and says so.

## What's included

- Brand rules: voice, naming, logo use, Word and PowerPoint defaults.
- One reference file per candidate system: palette with HEX, RGB, CMYK and Pantone, role map, fonts with Office-safe fallbacks, contrast checks, chart color order, icon style, and recipes for covers, slides, web, thumbnails and avatars.
- The ST badge logo files, used exactly as supplied.
- 120 Lucide icons in 15 groups (ISC license), including status icons with a distinct shape per state, plus a script that restyles them for any palette as SVG or PNG.
- A color vision verdict for every palette, from a full-strength simulation of red-blind, green-blind and blue-blind vision and grayscale, with the text-use rules each palette needs.
- Scripts for CSS color and font tokens, and for avatars and favicons built from the badge.
- The brand board page, for comparing every option side by side.

## Changes in 0.2.0 (November 2026)

- Deep Harbor Teal is now `#0C737C` and Violet Sharp Violet is now `#6454D6`, so both pass AA as text for colorblind readers.
- A4 Counsel uses Ink Blue `#3F5AA8` in place of Claret, which looked identical to Forest for red-green colorblind readers.
- New text-use rules: accent-colored numbers never sit on white, and Copper, Sky and Sage are limited to large text or fills.
- 40 more icons: status, signals and networks, government and acquisition, research and media, web and navigation.

## Notes

- This plugin replaces the separate shane-turner-branding and sl-milestone-branding skills. Turn those off once it's installed so they don't compete for the same requests.
- The wordmark logo files are not supplied yet. Until they are, layouts that need the wordmark leave labeled space.
- When you pick a winning candidate system, ask Claude to make it the default and send an updated plugin.
