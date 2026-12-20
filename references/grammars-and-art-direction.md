# Grammars, Art Direction & Shot Planning

Use this playbook to pitch bold, eye-catching visual directions for **any** product or space, choose the right colour-field architecture, pair expressive display typography, and write AI image/video generation prompts whose footage slots straight into the runtime engine.

---

## 1. Choosing the Right Grammar for Any Brief

Ask one question first: **What is the single most hypnotic physical action of this product or place?**

- **Walking through a real environment or toggling live physical states** → **Grammar A (Spatial Dollhouse & Room Tour)**
  - *Examples:* Flagship retail store, boutique hotel suite, coffee roastery, bespoke kitchen showroom, architectural pavilion, EV cabin + exterior, art gallery, watch atelier.
  - *Hook:* Open on a photoreal isometric dollhouse/cutaway with live switches (day/night, lighting zones, open/closed doors, stocked/empty shelves), then swoop smoothly down into eye-level 21:9 rooms where visitors walk (`WASD`/wheel), look around (drag/`A-D`), inspect product dots, and follow themselves on a live minimap.
- **Watching one hero object physically transform in slow motion** → **Grammar B (Monochrome Studio Scroll Film)**
  - *Examples:* Craft beverage cracking/pouring into a bottle, perfume bottle shattering into botanical petals and reassembling, sneaker exploding into technical sole layers, headphones unfolding to reveal acoustic drivers, mechanical watch assembling mid-air, serum dropper blooming on glass.
  - *Hook:* Lock the camera on one hyper-saturated monochrome studio cyclorama (`440svh`, no footer). Hold on 3 razor-sharp hero states joined by 2 unbroken slow-motion morphs, backed by separate 16:9 desktop and 9:16 mobile footage sets.
- **Following a continuous vertical flow or multi-ingredient story into e-commerce** → **Grammar C (Two-Tone Vertical Pour + Shop)**
  - *Examples:* Sauce/condiment pour into pasta, melted chocolate ribbon cascading through nuts into a bar, espresso crema falling through ice into a can, olive oil pouring over herbs into a bottle, honey dripping across botanicals, paint/ink ribbon cascading into a sneaker drop.
  - *Hook:* Restrict the entire site to **two flat high-contrast colours** (zero gradients, zero shadows). Scroll straight down a single continuous vertical-pan film (`520vh`) crossing crisp horizontal colour bands with world-locked headlines, then drop straight into a tactile shop where hover-play product videos leap past their column edges via `mix-blend-mode`.

---

## 2. Eye-Catching Colour-Field Recipes (12 Industries)

Eye-catching websites commit to **saturated, editorial, physical colour fields** rather than default dark grey or white SaaS templates. Always verify WCAG contrast between primary ground and ink (`>= 4.5:1` for body copy, `>= 3:1` for giant display type).

| Industry / Product | Grammar | Palette Archetype | Ground / Band A | Contrast / Band B | Accent / Hover | Suggested Type Pairing |
|---|---|---|---|---|---|---|
| **Tropical Drink / Seltzer** | B | Monochrome Studio | `#0B8F8A` Turquoise | `#FFFFFF` Crisp White | `rgba(255,255,255,.82)` Soft | `Bebas Neue` + `Barlow Condensed` |
| **Artisan Sauce / Pasta** | C | Strict Two-Tone | `#9B1013` Deep Crimson | `#FDE9AE` Butter Yellow | `#5E070B` Dark Crimson | `Anton` + `Noto Serif Display` Italic |
| **Bakery / Café / Hospitality** | A | Warm Tactile Paper | `#F4E9CF` Sunlit Paper | `#5A3418` Roasted Cocoa | `#F1D58A` Butter / `#FBF4E2` Cream | `Archivo` Var (65% wdth) + `Figtree` |
| **Matcha / Ceremonial Tea** | B or C | Strict Two-Tone | `#1F4E3D` Ceremonial Matcha | `#F4E7C5` Oat Cream | `#123126` Deep Leaf | `Anton` + `Instrument Serif` Italic |
| **Citrus Perfume / Botanical** | B | Monochrome Studio | `#D8572A` Blood Orange | `#FFF9EC` Warm Ivory | `#8F2D10` Burnt Peel | `Bebas Neue` + `Plus Jakarta Sans` |
| **Specialty Espresso / Roaster** | C | Strict Two-Tone | `#231510` Dark Roast | `#F6C86E` Crema Gold | `#140B08` Bean Ink | `Archivo` Var (65%) + `Newsreader` Italic |
| **Sneaker / Streetwear Drop** | B | Monochrome Studio | `#1638D8` Electric Klein Blue | `#F7F7F2` Chalk White | `#0B1F80` Cobalt Ink | `Oswald` 700 + `Space Grotesk` |
| **Skincare Serum / Glassware** | B | Monochrome Studio | `#C96A7B` Dusty Terracotta Rose | `#FFFDF8` Pure Milk | `#7A2E3D` Berry Deep | `Syne` 800 + `DM Sans` |
| **Craft Chocolate / Patisserie** | C | Strict Two-Tone | `#3B1E14` Cacao Bark | `#F5B8C8` Raspberry Cream | `#210E08` Dark Ganache | `Anton` + `Cormorant Garamond` Italic |
| **Boutique Hotel / Architecture** | A | Warm Tactile Paper | `#EFE8DA` Limestone | `#24342B` Pine Slate | `#D9B675` Brass | `Archivo` Var + `Figtree` |
| **Hi-Fi Audio / Hardware** | B | Monochrome Studio | `#D9381E` Dieter Vermilion | `#FFFFFF` Pure Signal | `#8C1F0E` Deep Signal | `Bebas Neue` + `IBM Plex Mono` |
| **Olive Oil / Mediterranean Pantry** | C | Strict Two-Tone | `#2B4C23` Olive Grove | `#F4E37D` Sun Lemon | `#1A3015` Deep Olive | `Anton` + `Noto Serif Display` Italic |

### Colour Discipline Rules
1. **Sample the real video border before finalising CSS hexes.** Video encoders (H.264 YCbCr BT.709) subtly shift saturated colours by 2–8 RGB points. Run `python scripts/analyze_clip.py <clip.mp4> --mode colors` and feed the exact measured `TOPC`, `SIDE`, `BOTC` RGB values into the canvas clear gradient so the video melts edge-to-edge into the viewport.
2. **Avoid colour pollution in Grammar C:** If you pick Two-Tone Poster, resist adding grey borders, translucent black overlays, or soft grey shadows. Use 2px solid rules in `currentColor` and flat colour inversions on hover.
3. **Earn dark scrims only over photographic depth (Grammar A):** Never slap a flat dark overlay across an entire screen. Use directional layered gradients (`.shade`) behind left-side text and top/bottom chrome—and fade `.shade` to `opacity: 0` on clean paper dollhouse/plan views.

---

## 3. Typography & Responsive Scale Rules

### Three Proven Scale Engines
1. **Viewport-Proportional Token (`--u`) for Fixed HUDs (Grammar A):**
   ```css
   :root { --u: clamp(.86px, min(100vw/1440, 100vh/800), 1.35px); }
   @media (max-width: 820px) { :root { --u: clamp(.9px, 100vw/400, 1.3px); } }
   ```
   Every HUD spacing, radius (`calc(16 * var(--u))`), font size (`calc(74 * var(--u))`), and pill height scales proportionally without breaking overlap geometry across 13" laptops and 4K monitors.
2. **Dual-Axis Viewport Lock for Editorial Headlines (Grammar C):**
   - `h1 { font-size: min(11.4vw, 22vh); }` and `h2 { font-size: min(8.6vw, 16.5vh); }` on wide screens prevent short wide viewports from clipping tall display lines.
   - Add a short-landscape safety query: `@media (max-height: 520px) and (min-aspect-ratio: 3/2)` to step down headlines and hide fine callout tags.
3. **Balanced Condensed Scale for Centered Films (Grammar B):**
   - `clamp(44px, 6.6vw, 112px)` with `line-height: 0.95`, `text-wrap: balance`, uppercase display headlines, paired with `clamp(15px, 1.25vw, 19px)` crisp body copy capped at `max-width: 34em` (or `21em` when side-aligned next to the final product).

### Copywriting Discipline
- **Headlines:** 2–5 punchy words. Concrete physical verbs (`Follow the drip.`, `Cracked fresh. Nothing added.`, `Roof off, ovens on.`). Never abstract SaaS fluff (`Elevate your hydration experience`).
- **Supporting sentences:** 1 short sentence (8–18 words) that names real ingredients, temperatures, dimensions, or timing (`330 ml of pure coconut water, in glass you can send back to us.`).
- **Interactive labels:** Real domain language (`Your box`, `Set aside for 7:00`, `Back at seven`, `Skip to the pasta`, `Pick a box`).

---

## 4. AI Shot-Planning & Generation Blueprints

> **Need ready-to-copy Google AI Studio (image) & Google Flow (video) prompt templates, or running in a session without image/video generation tools?** Read [asset-generation-playbook.md](asset-generation-playbook.md) for the mandatory human-in-the-loop handoff protocol, full copy-paste templates for all 3 grammars, and troubleshooting fix-prompts.

Always design and generate **stills first**, verify negative space and colour purity visually, and only then generate **start-to-end keyframe video clips**.

### Blueprint A — Spatial Dollhouse & Room Tour Assets
- **Plan + 3D Dollhouse (Nodes 0 & 1):** 16:9 studio architectural maquette on a seamless flat paper/cream backdrop (`#F4E9CF` or chosen ground). Top-down orthographic plan (Node 0) and three-quarter isometric cutaway with roof removed (Node 1).
- **Eye-Level Rooms (Nodes 2..N):** Generate in **21:9 ultra-wide (`3840×1648`)** eye-level photography. Place hero focal points inside the central 16:9 safe window (`x: 0.15..0.85`, `y: 0.041..0.959`), and place secondary discoverable items in the outer 15% left/right wings so dragging reveals fresh pins.
- **Pixel-Aligned Switch Variants (Image-to-Image Edit Prompts):**
  - Prompt structure: *"Keep the exact camera angle, geometry, framing, and every untouched pixel identical to the reference image. Turn OFF only [interior ceiling lights / deck oven glow / street lamps] / remove only [all bread from shelves] / close only [the front glass door]. Do not shift perspective or crop."*
  - **Critical Anti-Ghosting Rule:** Whenever a node has BOTH an ambient-lights-off variant AND a physical-object-removed variant (bread gone / door closed), also generate one combined **`lx`** photo (*Lights off AND object removed*). Without `lx`, turning both switches off reveals ghostly bright silhouettes of removed items.
- **Walk Clips (Clip `i` = Node `i` → Node `i+1`):** Generate 16:9 H.264 5-second clips (`1920×1080`, 24–25 fps, silent) using Start Frame = Node `i`'s 16:9 core crop and End Frame = Node `i+1`'s 16:9 core crop. Run `analyze_clip.py --mode warp` afterward to cancel AI start/end easing stalls.

### Blueprint B — Monochrome Studio Scroll Film Assets
- **Backdrop lock:** Specify *"completely seamless, evenly lit matte studio cyclorama in solid `[HEX / colour name]`, zero vignette, zero horizon line, zero text or logos in the frame."*
- **Landscape Set (16:9, `1920×1080`):**
  - *Scene 1 Still:* Hero closed/raw object floating centered at mid-height (`45%–78%` vertical), **top 33% completely empty** for headline, soft floor shadow low in frame.
  - *Scene 2 Still:* Exploded/cracked/deconstructed action frozen in the middle band (`34%–74%` vertical), **top 33% empty** for headline and **bottom 18% empty** for 3 statistics.
  - *Scene 3 Still:* Finished retail product standing at **right two-thirds (`x ≈ 66%`)**, **left 45% completely empty studio colour** for left-aligned headline + price + CTA button.
- **Portrait Set (9:16, `1080×1920`):** Recompose all three stills natively for vertical phones: **top 34% completely empty** for centered headline (and Scene 3 price+CTA), subject centered between `36%–74%` height, bottom 18% clear for stats/progress bar.
- **Transition Clips:** Locked tripod camera (`camera completely static, zero zoom or pan`). Clip 1 animates Still 1 → Still 2; Clip 2 animates Still 2 → Still 3. Run `analyze_clip.py --mode skip` and `--mode colors` on every clip.

### Blueprint C — Two-Tone Vertical Pour + Hover-Box Shop Assets
- **Hero Pour Keyframes (16:9, `1920×1080`):**
  - *Still 1 (Band A colour):* Source vessel tilted at upper-right (`x ≈ 62%–85%`), unbroken vertical stream pouring down right side; **left 55% pure flat Band A colour**.
  - *Still 2 (Band B colour):* Unbroken stream passing through floating hero ingredients/mechanics centered at `x ≈ 58%–85%` on **pure flat Band B colour**; left 50% empty for headline, small breathing gaps near right edge for ingredient callout lines.
  - *Still 3 (Band A colour):* Stream landing into final dish/vessel at lower-right on **pure flat Band A colour**; left 55% empty for headline + CTA.
- **Single Continuous Pour Clip (`1920×1080`, 24 fps, ~8s, silent):** Pure straight-down vertical camera tracking shot following the unbroken stream across **hard horizontal colour edges** (Band A → Band B → Band A). Run `analyze_clip.py --mode bands` afterward to extract exact `S`, `E1`, `E2` arrays.
- **Seamless Hover-Play Product Clips (`640×1000`, ~4s, silent):** Shot against the **exact flat hex** of the Shop section background (light ground → use CSS `mix-blend-mode: darken`; dark ground → use `mix-blend-mode: lighten`). Keep product centered with generous headroom above so animated contents can leap vertically past the box lid without hitting the video frame boundary.
