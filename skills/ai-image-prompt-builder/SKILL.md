---
name: ai-image-prompt-builder
description: Build strong, detailed prompts for AI image generators (Midjourney, DALL-E, Stable Diffusion, Firefly, etc.) using a 7-element framework. Use this skill whenever the user wants to create, write, improve, or refine an image generation prompt, mentions generating an image, asks "how should I prompt for an image of X," gives a vague image idea that needs fleshing out, or pastes a weak prompt and wants it stronger. Trigger even when the user just describes an image they want made, since a bare description usually needs the framework applied. Do NOT trigger for generating the image itself or for non-image prompts.
---

# AI Image Prompt Builder

Turn a vague image idea into a detailed, generation-ready prompt by working through seven elements. AI image models render what you describe, not what you picture in your head. The gap between "a businessman" and a usable image is all the detail the model can't guess.

## The 7 elements

A complete prompt covers these, roughly in this order:

1. **Subject** — the main focus. (entrepreneur, dog, mountain, sports car)
2. **Environment** — where it is. (modern office, beach, forest, futuristic city)
3. **Action** — what's happening. (working, running, flying, presenting)
4. **Style** — how it should look. (photorealistic, cinematic, anime, watercolor, 3D render, digital art)
5. **Composition** — how it's framed. (close-up, portrait, wide shot, aerial view, low angle)
6. **Lighting** — how it's lit. (golden hour, natural light, studio lighting, neon, dramatic shadows)
7. **Quality** — final-output modifiers. (ultra detailed, sharp focus, high resolution, professional photography, award-winning)

Assembled: `Subject + Environment + Action + Style + Composition + Lighting + Quality`

## How to run this

Work in **fill-the-gaps** mode, not interrogation mode. Most users arrive with a subject and maybe a vibe already in mind. Do this:

1. **Read what they gave you and map it to the 7 elements.** Fill in whatever they already stated or clearly implied. Don't ask about those.
2. **Ask only about the missing elements.** Use the `ask_user_input` tool so they tap instead of type. Give 2-4 concrete options per element plus the implicit option to say something else. Pull option examples from the lists above, tailored to their subject. Ask about several missing elements in one tool call rather than one at a time.
3. **For elements they don't care about, make a sensible default** rather than forcing a choice. Tell them what you defaulted to so they can override.
4. **Assemble the full prompt** and show it as a clean, copy-ready line.
5. **Offer one or two variations** if a different style or framing would plausibly serve them better.

If the user explicitly wants to be walked through all seven (e.g. "ask me everything" or they're clearly learning the framework), do the full sequence instead.

### Example of mapping before asking

User says: *"a wolf in the snow, kind of cinematic"*

Already have: Subject (wolf), Environment (snow), Style (cinematic).
Missing: Action, Composition, Lighting, Quality.

So ask only about those four. Don't re-ask the style. A good `ask_user_input` call here offers, for Action: standing alert / mid-stride / howling; for Composition: close-up portrait / wide establishing shot / low angle; for Lighting: overcast diffused / golden hour / blue dusk; for Quality you can usually just default to "ultra detailed, sharp focus, cinematic color grade" and mention it.

## Templates for common jobs

When the request matches one of these, start from the template and fill the brackets:

- **Realistic photo:** `[Subject], [Environment], photorealistic, natural lighting, 85mm lens, shallow depth of field, ultra detailed`
- **Cinematic scene:** `[Subject], cinematic movie scene, dramatic lighting, epic atmosphere, highly detailed`
- **Product shot:** `[Product] on a premium display, studio lighting, commercial photography, ultra realistic`
- **Social media visual:** `[Subject], modern design, clean composition, professional branding, highly engaging`

## Power words by goal

Reach for these to push a prompt toward a specific feel:

- **Photography realism:** photorealistic, 85mm lens, bokeh, shallow depth of field
- **Cinematic:** cinematic, volumetric lighting, movie still, epic
- **Quality:** ultra detailed, sharp focus, high resolution, realistic textures
- **Mood:** inspirational, futuristic, minimalist, luxury, mysterious

## Common mistakes to steer the user away from

- Being too vague (the single biggest one: "a businessman" gives the model nothing)
- Forgetting to name a style, so the model picks one at random
- Ignoring lighting, which flattens the result
- Cramming in unrelated elements that fight each other
- Treating the first generation as final instead of refining

## Output format

End with the prompt on its own line, ready to copy, with nothing wrapped around it that would have to be deleted. Brief setup before it is fine. After it, optionally list the variations. Don't explain each of the seven choices back to them unless they ask. If the model they named has quirks worth flagging, add those as a short note after the prompt. For models that prefer prose (GPT Image 2, Midjourney natural language), deliver the assembled prompt as fluent sentences rather than a comma-stacked tag string.

### Model-specific notes

- **OpenAI GPT Image 2 (gpt-image-2, "ChatGPT Images 2.0", released April 2026):** the current OpenAI model, replacing DALL-E 3, GPT Image 1, and GPT Image 1.5. It reasons about the prompt before generating and can plan layout, so write the assembled prompt as **fluent descriptive prose, not comma-stacked tags**. Convert the 7 elements into natural sentences. Specifics it handles unusually well, so name them explicitly when relevant: in-image text (spell out the exact words you want rendered, in quotes), iconography, UI elements, dense multi-panel compositions, and non-Latin scripts. It outputs up to 2K resolution in three shapes only: square (1024×1024), landscape (1536×1024), and portrait (1024×1536), so phrase composition toward one of those rather than an arbitrary aspect ratio. It supports multi-turn editing, so tell the user they can refine by asking for one change at a time ("make the sign say OPEN," "warmer light," "remove the cup") and it preserves the rest. No negative-prompt field and no weight syntax; if they want something excluded, state it in plain words. Known weaknesses to set expectations on: a mild warm color bias and occasional trouble with multiple faces in one frame.
- **Midjourney:** parameters go at the end. `--ar 16:9` aspect ratio, `--stylize` for stylization strength, `--no` to exclude things. Natural-language prose works well.
- **Stable Diffusion:** comma-separated tags and weights `(keyword:1.3)` work; a negative prompt is a separate field, so offer one.
- **Firefly:** keep it descriptive and moderate length; supports style reference pickers in-app, so the text prompt carries the subject and scene.

If the user didn't name a model, produce the universal comma-stacked version and mention you can adapt it to a specific tool.

Note: image-model lineups change fast. If a user names a model or version not covered here, or asks about "the newest" one, web-search to confirm current behavior before tailoring the prompt rather than relying on these notes.
