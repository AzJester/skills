# Slides, web, charts, icons and pictures

## PowerPoint

Use `scripts/sl_deck.py` (python-pptx). Run it with no arguments to list the seven layouts and their placeholder numbers. It starts from the kit's own deck, `assets/templates/SL-Briefing.pptx`.

- Titles state the finding ("The crew gets the alert too late"), one point per slide.
- Close with the "Decision and next step" layout: request, limits, owner.
- Put the source in the small footer line of every slide that shows data.
- Slide text is left aligned. The justified rule is for Word.
- `SL-Pilot-Decision.pptx` is a single ready-made decision slide.
- Brand fonts are not embedded in decks. Tell Shane to send a PDF, or check that the recipient has the fonts.

## Web pages and HTML tools

- Start from the variables at the top of `assets/web/Signal-Blue.css`. The file is large because the fonts are embedded: read the first 40 lines only.
- Body 19 px at 1.7 line spacing in a 64ch column, left aligned. Controls 16 to 18 px with a 46 px minimum height, 10 px corner radius.
- Put the page on Porcelain, panels on white with a Mist border. One Cobalt button per view.
- Support dark mode, 320 px screens, keyboard focus, enlarged text and print. For a standalone file, embed fonts, logo and pictures.
- `assets/web/SL-Email-Signature.html` is the finished email signature.

## Charts and figures

- Series order: Cobalt solid, Deep teal with a hatch or pattern, Storm. Clay marks a miss.
- Label values and series directly. Give every number a unit. Add a source line and one sentence that says what the figure shows.
- It must read in grayscale: pair color with a pattern, marker or word.
- `assets/figures` has three SVG examples (bar results, trend with range, system architecture). Their data is fictional.

## Icons

432 icons in four colors: Primary on light, Reverse on Midnight, White on Cobalt, Navy for one ink.

    python scripts/icon.py find "test range"
    python scripts/icon.py export sl-test-range icon.png --size 512

Keep them square, 24 px or 0.25 in at least, with a text label beside any icon that carries meaning.

## Pictures

`assets/imagery` holds 25 scenes, and `Image-Index.csv` gives alt text and placement advice for each. All 25 are AI-generated: label them "AI illustration" and never present them as a real project, person or test. Look at the picture before placing text on it.

- `assets/social`: LinkedIn banner, Teams background, avatar, article card, principles artwork.
- `assets/portrait`: Shane's approved headshot. Do not alter his face or place him in a scene.

## Not in this skill

The full Brand Kit 5.0 (`SL5.zip`) also has print files (cards, badges, expo, merchandise), films, the website and release builder, extra LinkedIn and Teams collections, the dashboard and the research files. Ask Shane for that folder or zip when a task needs one. Never draw a stand-in.
