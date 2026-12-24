# MOROOVA — Design System

## Color Tokens (`apps/web/src/styles/tokens.css`)
- **Terracotta / Rust Red:** `--color-terracotta: #b84a32` (primary identity, CTAs, active highlights)
- **Warm Gold:** `--color-gold: #c9973e` (premium accents, badges, subtle borders)
- **Black / Midnight:** `--color-midnight: #10212b`, `--color-black: #0f1417` (dark surfaces, high-contrast ink)
- **Warm Ivory:** `--color-ivory: #faf6ef` (primary light canvas)
- **Sand:** `--color-sand: #eee4d3`, `--color-sand-deep: #e2d3ba` (secondary surfaces & cards)
- **Restrained Turquoise:** `--color-turquoise: #2f7f82` (map/travel accents, subtle status indicators)

## Rules
- **CSS Modules only** — zero Tailwind.
- Strong visual hierarchy, generous whitespace, editorial serif display + clean sans body pairing.
- Restrained Moroccan geometric feeling through warm tonal layering rather than heavy ornamental clichés.
- Full keyboard focus outlines (`:focus-visible`) and `@media (prefers-reduced-motion: reduce)` respected.
