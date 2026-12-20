---
name: cinematic-web-craft
description: Designs and builds cinema-grade interactive product websites, scroll-scrubbed brand films, and WebGL spatial tours using bold eye-catching colour fields, WebCodecs frame-sequence playback, measured video-sync tables, and standalone single-file HTML. Use when suggesting bold interactive website concepts, designing high-contrast product showcases or 3D dollhouse tours, planning AI video/photo shots for scroll-driven pages, or building fluid canvas/WebGL video-scrubbed sites for any product or brand.
---

# Cinematic Web Craft

Build unforgettable, tactile, cinema-grade product websites where full-viewport motion footage, live photoreal lighting switches, and bold colour-field typography fuse into a single zero-framework HTML experience.

This playbook distills three proven production architectures into reusable creative grammars, shot-direction rules, calibration scripts, and WebCodecs/WebGL engineering patterns that transfer cleanly to **any** product, food, beverage, fashion, fragrance, hardware, hospitality, or architectural brand.

## Core Philosophy & Mandatory Media Handoff Rule

**Visuals and footage are 80% of the website.** A cinema-grade scroll or spatial tour lives or dies on crisp negative space, flat colour-locked studio backdrops, pixel-aligned switches, and smooth physical footage. Code alone cannot rescue weak or missing visuals.

**Never skip, fake, or silently replace missing imagery/video with ugly CSS/SVG placeholders:**

- **If you lack an image tool, lack a video tool, or hit a generation quota limit in the current session:**
  1. **Pause before building final hero code** and tell the user clearly: *"I don't have an image/video generation tool available in this session (or hit a limit). Please generate these assets in **Google AI Studio** (images) and **Google Flow** (videos) — here are the exact prompts and framing specs."*
  2. **Generate a complete, numbered prompt pack** (saved as `ASSET-PROMPTS.md` when there are 3+ prompts) with exact aspect ratios, hex colours, negative-space rules, and keyframe order (**Phase 1: Stills in Google AI Studio → Phase 2: Frames-to-Video Clips in Google Flow**) using [references/asset-generation-playbook.md](references/asset-generation-playbook.md).
  3. **Wait for the user to supply the generated files** (or ask if they want a scaffolded HTML shell built while they generate), then inspect and calibrate every received file with `scripts/prep_assets.py` and `scripts/analyze_clip.py`.
- **If you DO have image/video generation tools:** Follow the exact same shot-planning, negative-space, and prompt blueprints in [references/asset-generation-playbook.md](references/asset-generation-playbook.md) — and if any single asset fails or hits quota, pause and hand off only the missing prompt(s) to the user.

## When Suggesting Designs First

When the user asks for design ideas or brings a new product, propose **2–3 concrete concepts** before writing code:

1. Name the **Grammar** (A, B, or C below) that best reveals the product's physical magic.
2. Pitch a **high-conviction colour field** (exact hex pairs—never safe black/grey/purple SaaS defaults).
3. Name the **Typography pairing** (condensed display + tight utility sans or high-contrast italic serif).
4. Describe the **signature physical shot** (e.g., an unbroken vertical pour, a slow-motion crack/explosion-to-bottle morph, or a roofless isometric cutaway that swoops into eye-level rooms).
5. List the **exact asset inventory** needed (still count, clip count, aspect ratios) so the user can generate or supply footage cleanly.

## Step 1: Choose One Signature Grammar

Never mix two grammars in the same hero. Pick the one that fits the product's physical story:

| Grammar | Best For | Interaction & Architecture | Reference |
|---|---|---|---|
| **A. Spatial Dollhouse & Room Tour** | Architecture, bakeries, cafés, retail flagships, hotels, showrooms, car interiors, studio spaces | Zero-scroll fixed **WebGL 1** full-screen canvas navigating linear nodes (`Plan → 3D Dollhouse → Rooms`). Live pixel-aligned switches (lights, heat/glow, props, doors), 21:9 drag look-around, clickable product pins + cart, animated minimap. | [references/webgl-live-switches.md](references/webgl-live-switches.md), [examples/01-maison-levain-spec.md](examples/01-maison-levain-spec.md) |
| **B. Monochrome Studio Scroll Film** | Drinks, skincare, fragrance, sneakers, audio gear, consumer hardware, hero drops | Single pinned `440svh` scroll film on **2D Canvas** with **nothing after the final scene** (no footer). 3 held stills joined by 2 slow-motion transformation clips on one saturated studio colour. Dedicated 16:9 desktop + 9:16 mobile sets. | [references/grammars-and-art-direction.md](references/grammars-and-art-direction.md), [examples/02-koko-spec.md](examples/02-koko-spec.md) |
| **C. Two-Tone Vertical Pour + Shop** | Food & pantry, sauces, coffee/tea, chocolate, craft spirits, cosmetics, tactile D2C brands | Strict **two flat colours only** across the whole site. `520vh` pinned vertical-pan film crossing hard horizontal colour bands, headlines locked to measured camera travel (`S`) and band edges (`E1`/`E2`), followed by hover-play `mix-blend-mode` product cards, sticky timeline, footer, and `<dialog>` bag. | [references/motion-and-responsive.md](references/motion-and-responsive.md), [examples/03-noccio-spec.md](examples/03-noccio-spec.md) |

## Step 2: Lock Colour-Field Conviction & Typography

Eye-catching craft comes from **restraint and saturation**, not visual clutter:

- **Pick one colour system and hold the line:**
  - *Monochrome Chroma Field (Grammar B):* One rich studio colour (`#0B8F8A` turquoise, `#1A47D6` cobalt, `#D94E28` vermilion, `#2E6F40` botanical green) + crisp `#FFFFFF` ink and `rgba(255,255,255,.82)` secondary copy. Match the canvas clear gradient (`TOPC → SIDE → BOTC`) to the encoded MP4's actual outer pixels so zero seam ever appears.
  - *Strict Two-Tone Poster (Grammar C):* Literally two flat colours everywhere (e.g., `#9B1013` crimson + `#FDE9AE` butter; `#14261C` forest + `#F6E27F` lemon; `#2A154D` plum + `#FFD5C2` peach). Zero gradients, zero drop shadows, zero third accent colours.
  - *Warm Tactile Paper (Grammar A):* Sunlit paper ground (`#F4E9CF`), translucent cream cards (`rgba(251,244,226,.95)`), deep cocoa/espresso ink (`#5A3418` / `#2A1C12`), plus subtle radial/top/bottom dark scrims (`.shade`) only while walking inside rooms.
- **Pair high-impact condensed display with disciplined body type:**
  - *Display:* Variable condensed sans (`Archivo` 900 at `font-stretch: 65%`, `Bebas Neue` 400, `Anton` 400, `Syne`, `Oswald`) set tight (`line-height: 0.9–1.04`, `letter-spacing: -0.005em` to `0.035em`, uppercase).
  - *Body / UI:* Clean geometric sans (`Figtree`, `Barlow Condensed`) or contrasting editorial italic serif (`Noto Serif Display` italic 500/600).
- **Refuse generic AI defaults:** No `#0B0F19` dark-navy hero with cyan/purple neon blobs, no floating glassmorphic frosted cards over busy footage, no uncalibrated stock gradients, no carousel sliders.

For 12 ready-to-adapt industry colour-field palettes and typography pairings, read [references/grammars-and-art-direction.md](references/grammars-and-art-direction.md).

## Step 3: Direct Footage Before Writing Code

Code cannot rescue badly framed footage. Lock shot geometry **before** generating or shooting stills and clips:

1. **Compose for negative space first:**
   - *Grammar B:* Keep the top 33% empty for Scene 1 & 2 headlines, bottom 15% clean (floor shadow only) for stats, and left 45% open on Scene 3 so headline + price + CTA sit beside the product with zero overlap.
   - *Grammar C:* Anchor the hero subject/pour on the right half (`x ≈ 60%–85%`) so giant left-aligned headlines ride cleanly down the left column without colliding with the food/product.
   - *Grammar A:* Shoot eye-level rooms in **21:9 ultra-wide** (`3840×1648`) with the walk-clip's 16:9 endpoint locked to the exact centre (`core: [0.15, 0.04126, 0.7, 0.9175]`), reserving outer left/right wings for drag look-around discovery pins (`x < 0` or `x > 1`).
2. **Generate keyframes first, animate between them:** Produce crisp hero stills for every stop first, then generate transition clips strictly from Start Keyframe → End Keyframe so every node boundary aligns.
3. **Lock camera discipline:**
   - *Grammar B:* Tripod-locked camera (only the product moves/transforms); generate separate 16:9 and 9:16 sets for zero awkward cropping.
   - *Grammar C:* Pure straight-down vertical camera pan across hard horizontal colour seams; product hover clips shot on the exact hex of the shop section so `mix-blend-mode: darken` erases the video rectangle.
   - *Grammar A:* Generate pixel-aligned edit variants from the exact same camera frame for each live switch (ambient light off, glow source off, prop removed, door closed, plus combined dark+empty `lx` pass to eliminate ghost props).

Detailed AI image/video prompting blueprints, **Google AI Studio** & **Google Flow** templates, and troubleshooting fix-prompts live in [references/asset-generation-playbook.md](references/asset-generation-playbook.md).

## Step 4: Calibrate Footage with Scripts (Never Guess Numbers)

AI-generated clips routinely contain frame-0 tint shifts, repeated/frozen frames (~1/sec), start/end camera stalls, and subtle YCbCr colour shifts. Run the bundled calibration scripts in `scripts/` to measure exact tables from the real MP4 files:

### 1. Inspect and optimize media (`scripts/prep_assets.py`)
Requires `ffmpeg`, `ffprobe`, and Python `Pillow`.
```bash
python scripts/prep_assets.py inspect path/to/clip.mp4
python scripts/prep_assets.py optimize-mp4 raw.mp4 web-ready.mp4 --height 1080 --crf 20
python scripts/prep_assets.py poster-webp box-clip.mp4 poster.webp --width 640 --data-uri
python scripts/prep_assets.py inline-font Archivo.woff2 --family "Archivo" --weight "100 900" --stretch "62% 125%"
```

### 2. Measure `skip`, `warp`, `S / E1 / E2`, and border RGBs (`scripts/analyze_clip.py`)
Requires Python 3.10+, `opencv-python-headless`, and `numpy`.
```bash
# Detect frame-0 tint jump and duplicate/frozen frames (Grammar B)
python scripts/analyze_clip.py clip.mp4 --mode skip

# Build 17-point velocity-equalizing warp LUT to remove start/end stalls (Grammar A)
python scripts/analyze_clip.py walk-clip.mp4 --mode warp --points 17

# Sample seamless top/mid/bottom border RGBs for zero-seam canvas clear (Grammar B)
python scripts/analyze_clip.py clip.mp4 --mode colors

# Measure vertical camera travel S[] and horizontal band edges E1[], E2[] (Grammar C)
python scripts/analyze_clip.py pour.mp4 --mode bands --band-colors "#9B1013,#FDE9AE,#9B1013"

# Run skip + warp + colors together into one JSON manifest
python scripts/analyze_clip.py clip.mp4 --mode all --out calibration.json
```

### 3. Audit the generated single-file HTML (`scripts/verify_build.mjs`)
Requires Node.js 18+.
```bash
node scripts/verify_build.mjs path/to/index.html
```

## Step 5: Engineer the Single-File Cinema Runtime

Keep the deliverable to **one self-contained HTML file** (inline CSS and JS, zero framework/bundler overhead, optional base64 subset WOFF2 fonts). Only load `https://unpkg.com/mp4box@0.5.2/dist/mp4box.all.min.js` inside an inline Blob Web Worker.

### Core Non-Negotiables

1. **Never scrub `<video>.currentTime` for hero films.** Always decode MP4 clips once inside a Blob Worker (`MP4Box` + `VideoDecoder` + `OffscreenCanvas` → JPEG blobs at `0.87–0.90` quality), throttled to `<= 6` pending canvases and `<= 8` queued chunks, indexed by sorted presentation timestamp (`cts`). See [references/webcodecs-engine.md](references/webcodecs-engine.md).
2. **Protect GPU memory & eliminate hitching:**
   - Maintain a bounded LRU `ImageBitmap` cache (`40–44` entries) and call `bitmap.close()` on eviction.
   - Prefetch `6–7` frames ahead in the active scroll/walk direction (`dir`).
   - Blend neighboring fractional frames (`mix(fa, fb, fract)` or `globalAlpha = fract` above `0.02`) so slow motion stays silk-smooth at 120 Hz.
   - Use a `JOIN = 12`-frame dissolve at clip boundaries so clip `i` hands off to clip `i+1` with zero jump.
   - Upload still textures one at a time only while idle (`pump(busy)`) so walking never stutters.
3. **WebGL Live Switches (Grammar A):**
   - Draw one oversized full-screen triangle (`[-1,-1, 3,-1, -1,3]`) with a single fragment shader.
   - Combine physical swaps via `mix` + feathered `dbox`, combined dark-empty `lx` pass to stop ghost objects, and independent lights via multiplicative ratios `(photo + .012) / (base + .012)`. See [references/webgl-live-switches.md](references/webgl-live-switches.md).
4. **Damped Motion & Tall-Screen Craft:**
   - Apply exponential frame-rate-independent damping (`1 - Math.exp(-dt / tau)` with `tau ≈ 0.085–0.1s`) and draw only when `dirty` or position changed.
   - On tall/portrait screens (`max-aspect-ratio: 3/2` or `max-width: 820px`), either swap to a dedicated 9:16 footage set (Grammar B), apply the lower-63% + upper-37% band-wipe `clip-path` layout with scene-resting `PACE` curve (Grammar C), or fit the dollhouse model with horizontal pill rows above `env(safe-area-inset-bottom)` (Grammar A). See [references/motion-and-responsive.md](references/motion-and-responsive.md).
5. **Graceful Degradation & Accessibility:**
   - Feature-detect `'VideoDecoder' in window && 'OffscreenCanvas' in window` AND `matchMedia('(prefers-reduced-motion: reduce)')`.
   - When reduced motion is active or WebCodecs is unavailable, load zero clips and serve crisp keyframe stills (stacked panels for scroll films, instant-cut rooms for tours) with every button, switch, pin, and bag/cart fully working.
   - Always include `role="img"` + `aria-label` on `<canvas>`, `aria-live="polite"` feedback, `role="switch"` / `aria-checked`, `aria-current`, native `<dialog>` (`showModal()`), `44px` minimum tap targets, `:focus-visible` rings, and a lightweight `window.__film` or `window.__tour` verification hook.
6. **Asset Hosting Hygiene:** Always host final media on CORS-enabled CDN storage (such as Cloudflare R2 with `Cache-Control: public, max-age=31536000, immutable`). Never rely on non-CORS URLs for WebGL textures or worker fetches.

## Step 6: Verification Checklist

Before declaring any build finished, run `node scripts/verify_build.mjs <file.html>` and verify in a real browser across desktop (`1440×900`), mobile (`390×844`), and `prefers-reduced-motion: reduce`:

- [ ] **Zero seams:** At no scroll position or window aspect ratio is a rectangular video edge, band mismatch, or colour fringe visible.
- [ ] **Zero scrub hitches:** Scrolling slowly down and up scrubs cleanly in both directions; clip handoffs dissolve smoothly; frame-0 tint jump is gone.
- [ ] **Text legibility & world sync:** Headlines occupy planned negative space, never collide with hero subjects, and stay strictly inside their matching colour band (nav polarity flips cleanly at band edges).
- [ ] **Switch & pin accuracy (Grammar A):** Any combination of switches produces clean lighting with zero ghost props; off-center drag reveals hidden pins; pins follow pans accurately and open edge-aware cards.
- [ ] **Hover video polish (Grammar C):** Product cards stay still until hovered/tapped (`preload="none"` → `auto` within `600px`), play once at `1.8×`, and melt seamlessly into the background via `mix-blend-mode`.
- [ ] **Mobile & reduced motion:** Zero horizontal overflow, `env(safe-area-inset-bottom)` respected, tap targets ≥ 44px, and static fallback works with zero console errors.

## Reference & Example Map

| File | Contents |
|---|---|
| [references/grammars-and-art-direction.md](references/grammars-and-art-direction.md) | Deep breakdown of Grammars A/B/C, 12-industry bold colour-field matrix, typography pairings, and visual copy discipline |
| [references/asset-generation-playbook.md](references/asset-generation-playbook.md) | Mandatory no-skip media handoff protocol, copy-paste **Google AI Studio** (image) & **Google Flow** (video) prompt templates for all 3 grammars, `ASSET-PROMPTS.md` format, and fix-prompt troubleshooting |
| [references/webcodecs-engine.md](references/webcodecs-engine.md) | Complete MP4Box + WebCodecs Worker pattern, `avcC` description extraction, backpressure throttling, LRU `ImageBitmap` cache, WebGL texture ring, and clip-join dissolves |
| [references/webgl-live-switches.md](references/webgl-live-switches.md) | Full-screen triangle WebGL 1 setup, multi-switch fragment shader (`dbox`, `lx`, multiplicative lighting ratios), 21:9 `core` crop math, velocity walking, and minimap interpolation |
| [references/motion-and-responsive.md](references/motion-and-responsive.md) | Hold-and-glide `STOPS`, `warp` LUT sampling, world-locked `S`/`E1`/`E2` choreography, tall-screen band-wipe `clip-path`, `mix-blend-mode` hover cards, and accessibility patterns |
| [scripts/analyze_clip.py](scripts/analyze_clip.py) | CLI to measure `skip` frames, 17-point `warp` LUTs, `S`/`E1`/`E2` tables, and edge RGB gradients from real MP4 clips |
| [scripts/prep_assets.py](scripts/prep_assets.py) | CLI to audit codecs, transcode silent `+faststart` MP4s, export WebP posters/cutouts, and generate base64 `@font-face` blocks |
| [scripts/verify_build.mjs](scripts/verify_build.mjs) | Automated static QA script validating WebCodecs gating, reduced-motion fallback, ARIA, layout hygiene, and hooks |
| [examples/01-maison-levain-spec.md](examples/01-maison-levain-spec.md) & [examples/01-maison-levain-source.html](examples/01-maison-levain-source.html) | Complete Grammar A reference: interactive Paris bakery dollhouse & eye-level WebGL tour |
| [examples/02-koko-spec.md](examples/02-koko-spec.md) & [examples/02-koko-source.html](examples/02-koko-source.html) | Complete Grammar B reference: monochrome turquoise coconut-water scroll-scrubbed film |
| [examples/03-noccio-spec.md](examples/03-noccio-spec.md) & [examples/03-noccio-source.html](examples/03-noccio-source.html) | Complete Grammar C reference: strict two-tone red/butter vertical pour film + hover-video shop |
