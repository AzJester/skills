# Web pages and HTML

Use for web pages, microsites, HTML artifacts, dashboards, HTML email bodies and anything rendered from HTML to an image or PDF.

## Building blocks

- `assets/tokens/astrion-2026-tokens.css`: palette variables, `@font-face` for the bundled web fonts, and the site's components: `.wordmark`, `.display`, `.editorial`, `.label-mono`, `.nav-mono`, `.body-copy`, `.flare-cta` (primary button), `.link-arrow` (secondary link), `.seam-line`, `.seam-draw` / `.seam-flow` / `.node-pulse` (SVG motion), `.brand-table` (with `tr.is-signal` for the one highlighted row), `.brand-prose`, and `.surface-light` for signal-light sections.
- `assets/templates/astrion-page-starter.html`: a working page with header, cinematic hero on the calm-pulse loop, an operational-dark section with domain cards, a signal-light table section, a statement with the seam, and the footer with the tagline. Copy it, then replace the copy and sections. Keep the structure of alternating surfaces.
- `scripts/embed_fonts.py in.html out.html`: replaces the tokens `<link>` (or a `<!-- astrion:tokens -->` marker) with an inline `<style>` holding the full CSS and base64 fonts (about 370 KB). Run it for anything that must stand alone: Claude artifacts, email previews, files sent as a single HTML.

Images and video are not embedded by the script. When publishing an artifact with images, publish the page and its image files together (multi-file publish) and point `src` at the published paths, or inline small images as data URIs. The hero MP4 is 11 MB: publish it as a separate file, never inline it.

## Page rules

1. **Surfaces alternate:** cinematic dark hero, then operational dark sections on Void and Carbon, with a signal-light section for tables, charts or dense facts. Avoid two adjacent sections in the same surface unless a seam or image separates them.
2. **One display headline per section,** uppercase via `.display`, stating the point, with no closing period (also true for sub-heads, card titles and button labels). Pair it with a `.label-mono` section code above it ("01 · Domains") and two or three sentences of `.body-copy`.
3. **One primary action per view** (`.flare-cta`), secondary actions as `.link-arrow` with "→".
4. **Ion appears once per view** as a signal: the button flare, the seam, a highlighted row, an active nav item, a focus ring, or the key data series. Not as section backgrounds or large fills.
5. **Grid:** max width 1400 px; side padding 24 / 40 / 64 px at mobile / tablet / desktop; section padding about 96 to 128 px vertically. Generous negative space; left-aligned type.
6. **Corners:** buttons 4 px, cards 10 px or square for imagery. No pill buttons, no heavy shadows, no rounded image cards with drop shadows.
7. **Imagery:** full-bleed or large crops with a Void scrim where text sits (the starter's hero `::after` gradients). Card imagery from `assets/domains/` with the domain name in mono caps at bottom left.
8. **Accessibility:** body text Bone 70% or stronger on dark; Ink 72% or stronger on light; never Ion text on light. Visible `:focus-visible` ring in Ion. Honor `prefers-reduced-motion` (the tokens stop seam animation; the starter pauses the video).

## Hero video

`assets/hero/astrion-hero-calm-pulse.mp4` is 1920 x 1076, H.264, 8 s, 24 fps, made to loop. Use:

```html
<video autoplay muted loop playsinline preload="metadata"
       poster="astrion-hero-calm-pulse-poster.jpg" aria-hidden="true">
  <source src="astrion-hero-calm-pulse.mp4" type="video/mp4">
</video>
```

with `object-fit: cover` and the scrims from the starter. Use the WebP poster (`.webp`, 310 KB) where weight matters and no motion is needed.

## Motion

Quiet and functional. Seams draw in over 2.4 s with `cubic-bezier(.16, 1, .3, 1)`; data paths flow with a 5/16 dash; nodes pulse between 35% and 90% opacity over 4.5 s; hovers transition color and border over 0.3 to 0.5 s. No bouncing, spinning, parallax stacks or autoplaying sound.

Animated seam on an SVG path:

```html
<svg viewBox="0 0 900 40" fill="none" aria-hidden="true">
  <path class="seam-draw" style="--seam-len: 900" d="M0 20 H900" stroke="var(--color-ion)" stroke-width="1.5"/>
</svg>
```

## Data on the web

Follow `colors.md` → Charts and data. One Ion series, neutral context in Steel, sparse Bone 10% gridlines, conclusion in the headline, direct labels in JetBrains Mono 11 px. Put dense tables and charts on a `.surface-light` section.

## Email

Many clients strip web fonts and CSS variables. For HTML email: inline styles, hex values instead of variables, a dark Void header band with the light wordmark PNG (hosted), Bone or Ink text depending on the section, `Archivo, Arial, sans-serif` and `'JetBrains Mono', Consolas, monospace` stacks, and a single bordered button rather than the flare effect.
