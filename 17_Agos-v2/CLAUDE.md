# Agos v2 (QUESTS/17_Agos-v2)

New layout for the fictional "Agos Plumbing & Fire Co." (plumbing + fire protection contractor, Philippines), built 2026-12-18 from Figma node 143:15259 (file `Ifu458qJ8IK9rbs1AYCQSa`, the new 8,324 px frame, export in `Desktop\Figma Exports\ppci-143-15259`). The first Agos demo (`QUESTS/13_Agos`, live in the portfolio) is untouched: this is a separate build.

- Plain HTML/CSS/JS, GSAP + ScrollTrigger + SplitText + Lenis (vendored), hand-written WebGL (`js/flow-gl.js`, hero only, one context), 2D canvas dots (`js/dots.js`).
- Fonts: Mulish + Mrs Saint Delafield (signature only), from the original Agos. Palette: teal / navy, copper (one action colour), cream. Never the original client's name, logo, orange/brown palette, copy or contacts.
- Serve with `python -m http.server 4410 --bind 127.0.0.1` in this folder (never :4321). `?shot` = no loader/reveals, `?shot=<section id>` jumps to a section.
- One button family (`.btn` + `.link-arrow` + `.round-btn`, one `#i-arrow` symbol). Keep it consistent.
- Images: 20 slots, prompts in `Desktop\Generated\PROMPTS.md` ("Agos ... NEW layout v2"). `tools/make-placeholders.py` makes labelled placeholders; `tools/ingest.py` + `tools/image-map.json` turn the real ChatGPT images into the webp slots.
- Content rules: fictional brand, so numbers are the company's own offer ("24/7", "1 contract", "Est. 1968") and the project notes are labelled samples; compliance tiles cite real Philippine laws (RA 9514 Fire Code, RA 1378 Plumbing Law, BFP FSIC): re-check wording before any real use. No fake testimonials, avatars or reviews.
- Antislop mode chosen: AFTER. Audit in `anti-slop/`.
