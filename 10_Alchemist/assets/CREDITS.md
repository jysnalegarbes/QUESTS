# Ferrum demo: asset credits

Ferrum is a fictional brand made for a portfolio demo (formerly the "Alchemist" concept). Every brand, gym and product name on the site is invented.

## Made in code (Jayson Alegarbes)
- `img/partner-1..7.webp`: fictional partner-gym logos (Forge District Gym, Pulse 24 Fitness, Northline Fitness Center, Ironbark Strength Club, Bayside Boxing, Kettle & Co. Gym, Summit Athletics). Source: `tools/partner-logos.html` (SVG, each viewBox = the slot's pixel size), rendered with headless Chrome and converted to webp. Fonts: Archivo, Oswald, Playfair Display, Saira (all SIL Open Font License, via Google Fonts).
- Ferrum logo (`partials/header.html`, `#fe-logo` / `#fe-word`): outlined Saira Black Italic.

## Generated with ChatGPT (OpenAI image generation, Jayson's account, 2026-12)
Photos and product shots of the fictional brands (Ferrum, Northpeak, Ironvale, Voltra, Rush), all people fictional:
- `img/hero-1`, `hero-2`, `promo-left`, `blog-1..3`, `pdp-model-1..3`: photos, cropped to each slot.
- `img/video-frame`: the generated "Deadlift" poster, centred on a blurred copy of itself.
- Product shots (tubs, boxes, pouch, shakers, cap, white tee front/back, white shorts, the skull graphic tee): cut out locally with U²-Net (u2netp, Apache-2.0; the portfolio's `public/models/u2netp.onnx`), then placed in code.

## Composed in code from those shots (Jayson Alegarbes)
Source: `tools/ferrum-art.html` (inputs in the gitignored `assets/raw/gen/`).
- Tee and shorts colourways (`tee-*`, `shirt-*`, `shorts-*`, `pdp-main`): one white garment recoloured, with the Brave Always print and the Ferrum F mark.
- Printed product cards (`pdp-red/blue/black/white/olive`, `shorts-khaki`), `tee-shatter`.
- Supplement tiles (`sup-1..4`, `rec-*`, `prothin-whey`, `wake-grape`), `promo-nitro`, `promo-rule1`, `chip-1..5`, `acc-1..4`.
- Bundle posters `bundle-1..4`, the promo banner `promo-bg` and the shop banner `shop-banner`.

## Unchanged
`page-hero` (abstract geometric texture) and `footer-pattern` (dot grid): no branding.
