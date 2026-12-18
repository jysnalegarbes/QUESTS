# Workonek v2 (demo for the portfolio)

Rebuild of Workonek from the new Figma frame (file `Ifu458qJ8IK9rbs1AYCQSa`, node 143:16129, export in `14_Workonek/ref/v2/`) with the revised copy PDF (`Workonek_Revised_Website_Copy.pdf`). The first build stays in `14_Workonek` until Jayson decides to replace it.

- Plain HTML/CSS/JS, no build step; vendored GSAP + ScrollTrigger + SplitText + Lenis. Serve over http (`python -m http.server 4420 --bind 127.0.0.1`); `?shot` / `?shot=<id>` = no loader/reveals, jump to a section.
- One font family: Poppins (self-hosted latin woff2 in `assets/fonts`). One icon family: inline sprite in `index.html` (24px, 1.75 stroke, round, currentColor); tiles use `.ic`. The Figma mixed Lexend, Lato, Didact Gothic, Plus Jakarta Sans, Rubik and Poppins, plus multicoloured icons: all normalised.
- Palette = the wine palette Jayson picked for Workonek (2026-12-04), as tokens at the top of `css/style.css` (`--dark`, `--brand`, `--accent`). The Figma frame itself is black + yellow + brown-gold: ask before switching.
- Copy rules from the PDF: no unverified claims. So the statistics row (`.stats`, `hidden`) stays off until real figures exist, and "15+ Years", "5k+ candidates", "Enterprise-Grade Security", the "Watch How We Work" video pill, real company logos on the job cards, salaries, dates and the industry tag chips were all left out. Roles and articles are sample content. Contact details are Jayson's own (on purpose, as in v1); the footer says it is a portfolio demo.
- Photos: current ones are v1's ChatGPT images as placeholders (`assets/img/`); real replacements come from the prompts in `Desktop\Generated\PROMPTS.md`, section "Workonek v2". Slot sizes: hero 1920x718 (shown ~1820x700), about-1 4:3, about-2 3:2, why 5:5.6, industries 4:3.2, blogs 16:10, map = v1 world map (blended).
- Contact section uses `mix-blend-mode: screen` on the map; the form only validates (nothing is sent).
