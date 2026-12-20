# Asset Generation Playbook (Google AI Studio & Google Flow)

> **Core Truth: Footage & imagery are 80% of a cinema-grade site.**
> No amount of WebGL or CSS polish can rescue muddy lighting, cramped negative space, shifting cameras, or mismatched backdrops. Never settle for ugly placeholder shapes or skip missing media — generate (or have the owner generate) hero-grade stills and clips **first**, verify them visually, and only then wire the code.

---

## 1. Mandatory Agent Rule: Never Skip Missing Media Tools

Different AI sessions have different capabilities: some agents have built-in image tools, almost none have built-in video tools, and any tool can hit rate limits or quotas.

**Follow this protocol strictly in every session:**

1. **Audit your tools before planning code:** Check whether you can generate photoreal images and/or AI videos in this environment.
2. **If you lack an image tool, lack a video tool, or hit a quota limit — DO NOT SKIP, FAKE, OR SUBSTITUTE CSS/SVG PLACEHOLDERS.**
   - Pause before writing final hero code.
   - Tell the user plainly:
     > *"I don't have an [image / video] generation tool available in this session (or it hit a limit). Because cinema-grade visuals are the heart of this design, please generate the assets in **Google AI Studio** (images) and **Google Flow** (videos). Here is the complete, numbered prompt pack with exact aspect ratios, hex colours, and framing rules."*
   - If the project needs more than 2–3 prompts, write them cleanly into a dedicated **`ASSET-PROMPTS.md`** file in the project folder so the user can copy-paste every prompt without hunting through chat history.
   - Ask the user to drop/attach the generated files when ready (or ask whether they want a clean code scaffold prepared in parallel while they generate).
3. **If you DO have an image or video generation tool:** Follow the exact shot-planning rules, negative-space locks, and prompt structures below yourself — and if any generation fails or looks off-brief, hand off only the missing/failed prompts to the owner rather than shipping subpar art.

---

## 2. The Golden Generation Workflow (Stills First → Clips Second)

Never generate hero scroll/tour videos from text alone. Always work in this exact order:

```text
Step 1: Lock Colour Palette & Exact Hex Codes
   ↓
Step 2: Generate ALL Master Keyframe Stills in Google AI Studio (Imagen / Gemini Image)
   ↓  (Inspect every still: clean negative space? zero embedded text? exact flat backdrop?)
Step 3: Generate Pixel-Aligned Edit Variants (Grammar A only) in Google AI Studio (Image-to-Image)
   ↓
Step 4: Generate Transition Clips in Google Flow (Frames-to-Video: Start Still → End Still)
   ↓  (Inspect every clip: smooth physics? locked camera? no flicker/text?)
Step 5: Run scripts/prep_assets.py + scripts/analyze_clip.py -> Write Code
```

### Key Platform Notes (Google AI Studio & Google Flow)
- **Google AI Studio (Images):** Best for studio hero stills, 21:9 rooms, pixel-aligned switch edits (attach the base still as reference and specify *"keep every untouched pixel, camera angle, and crop identical"*), and clean product cutouts.
- **Google Flow (Videos):**
  - Use **Frames-to-Video** (attach Start Frame image + End Frame image) for Grammar A walk clips and Grammar B morph clips so every clip starts and ends on exact keyframe geometry.
  - Use **Image-to-Video** (attach Scene 1 or Product Box still) for single-shot animations (Grammar C vertical pour or hover-play product boxes).
  - **Important Flow limitation:** Video clips generally cannot be attached as visual references to generate a brand-new clip. Never write *"match the attached video"* — instead describe every second-by-second beat, camera motion, backdrop hex, and subject movement explicitly in text alongside the attached **image** reference(s).
  - Always explicitly state **"Zero text, zero typography, zero watermarks, zero UI overlays, silent ambient studio footage"** in every prompt.

---

## 3. Copy-Paste Prompt Blueprints by Grammar

Replace bracketed `[PLACEHOLDERS]` with the new product's real details, materials, and hex colours.

### Grammar A — Spatial Dollhouse & Eye-Level Room Tour

**Asset Inventory:** `1` Top-down Plan (`16:9`) + `1` Isometric Dollhouse (`16:9`) + `N` Ultra-Wide Eye-Level Rooms (`21:9`) + Pixel-Aligned Switch Variants (`Image-to-Image`) + `N+1` Walk Clips (`16:9`, 5s, 25fps).

#### A1. Google AI Studio — Isometric Roofless Dollhouse (Node 1)
```text
Photorealistic architectural miniature cutaway dollhouse of [BRAND / SPACE, e.g. a sunlit Tokyo matcha roastery], three-quarter elevated isometric view with the roof completely removed so all interior rooms are clearly visible. Warm architectural materials: [MATERIALS]. Placed centered on a completely seamless, flat solid [PAPER HEX, e.g. #F4E9CF] studio backdrop with soft natural contact shadow and generous empty backdrop margin around all four sides. Interior ceiling lights ON, [SIGNATURE GLOW, e.g. roasting drum embers] glowing warmly, shelves fully stocked with [PRODUCTS], front door wide open. Architectural photography, tilt-shift crisp focus, 16:9 landscape, zero text, zero labels, zero UI overlays.
```
*(For Node 0 Plan: attach Node 1 dollhouse as reference and request a strictly orthographic 90-degree straight-top-down architectural floorplan of the exact same miniature on the exact same `[PAPER HEX]` backdrop.)*

#### A2. Google AI Studio — Ultra-Wide 21:9 Eye-Level Room (Nodes 2..N)
```text
Ultra-wide 21:9 eye-level architectural interior photograph inside [ROOM NAME] of [BRAND / SPACE], matching the exact architecture, materials, and warm sunlit lighting of the reference dollhouse. Camera at natural human eye height facing straight toward [CENTRAL FOCAL POINT], centered cleanly inside the middle 16:9 safe zone. Place secondary discoverable details ([LEFT WING PROP] on the far left 15% edge and [RIGHT WING PROP] on the far right 15% edge) so panning horizontally reveals them. Rich tactile materials, natural depth, crisp focus, zero people blocking center, zero text overlays, zero watermarks.
```

#### A3. Google AI Studio — Pixel-Aligned Live Switch Variants (Image-to-Image)
Attach the exact Base Room or Dollhouse still and prompt:
```text
Edit the attached image while keeping the EXACT camera position, lens perspective, framing, crop, and every untouched object 100% pixel-identical. Make ONLY this single physical change: [CHOOSE ONE: turn OFF all interior ceiling lights so the room is softly lit only by cool dusk/ambient shadows | turn OFF the warm glow inside the ovens/lamps | remove all [PRODUCTS] from the display shelves leaving clean empty wooden/marble trays | close the front glass entrance door completely]. Do not move the camera, do not shift any furniture, do not alter framing.
```
> **Anti-Ghosting Mandatory Pass (`lx`):** On any node that has BOTH a *Lights Off* switch AND a *Props Gone / Door Closed* switch, run one combined edit from the base image: *"Turn OFF all interior ceiling lights AND remove all [PRODUCTS] / close the door — keep every other pixel identical."*

#### A4. Google Flow — Walk Clip `i` (Frames-to-Video, 16:9, 5s)
Attach Node `i`'s central 16:9 frame as **Start Frame** and Node `i+1`'s central 16:9 frame as **End Frame**:
```text
Continuous, steady, single-take steadicam architectural walk moving smoothly from the start frame to the end frame at constant walking speed. [DESCRIBE PATH: e.g. the upper stone floors and roof lower gently onto the cutaway model as the camera swoops smoothly down to street level / glides straight through the open doorway toward the marble counter]. Photorealistic lighting consistency, zero sudden jumps, zero cuts, zero slow-motion stalls, zero text or overlays.
```

---

### Grammar B — Monochrome Studio Scroll-Scrubbed Product Film

**Asset Inventory:** `3` Landscape Stills (`16:9`) + `2` Landscape Clips (`16:9`, 5s) + `3` Portrait Stills (`9:16`) + `2` Portrait Clips (`9:16`, 5s). All on ONE exact saturated studio colour.

#### B1. Google AI Studio — Scene 1, 2, 3 Stills (`16:9` Desktop & `9:16` Phone)
```text
[ASPECT: 16:9 landscape / 9:16 vertical portrait] commercial studio product photograph on a completely seamless, evenly lit solid matte [COLOUR NAME + HEX, e.g. saturated studio turquoise #0B8F8A] cyclorama background with ZERO horizon line, ZERO vignette, ZERO gradients, and ZERO text or typography anywhere in the frame.

- Scene 1 (Hero Rest): A single [RAW / CLOSED PRODUCT] floating effortlessly in mid-air, centered horizontally at mid-lower height with a subtle soft oval shadow far below. CRITICAL COMPOSITION: Leave the ENTIRE top 33% of the frame completely empty solid [HEX] studio background for headline typography.
- Scene 2 (Frozen Burst / Deconstruction): The exact same [PRODUCT] dynamically split open / deconstructed mid-air with frozen slow-motion [LIQUID SPLASH / PETALS / TECHNICAL LAYERS / FRAGMENTS] suspended cleanly inside the middle band (35%–72% height). CRITICAL COMPOSITION: Keep the top 33% completely empty and the bottom 18% clear solid [HEX] background for three statistics.
- Scene 3 (Final Product Hero): The finished retail [BOTTLE / SNEAKER / DEVICE] standing [DESKTOP: on the right two-thirds at x=66%, leaving the ENTIRE left 45% completely empty solid [HEX] background | PHONE: centered between 38%–74% height, leaving the ENTIRE top 34% completely empty solid [HEX] background], accompanied by [SECONDARY ACCENT PROPS] at its base.

Hyper-crisp commercial advertising photography, studio softbox highlights, authentic surface condensation/texture, exact same colour grade across all three scenes.
```

#### B2. Google Flow — Slow-Motion Transformation Clips (Frames-to-Video, 5s)
Attach Still 1 → Still 2 (Clip 1), then Still 2 → Still 3 (Clip 2):
```text
Ultra-smooth commercial high-speed slow-motion studio product transformation from the exact start frame to the exact end frame on a completely static, solid [COLOUR NAME + HEX] studio background. LOCKED TRIPOD CAMERA: the camera does NOT move, pan, tilt, or zoom at all — ONLY the subject moves smoothly in mid-air. [DESCRIBE PHYSICS: e.g. the whole coconut trembles gently, splits cleanly down its center into two halves flying apart as crystal-clear liquid droplets and flakes burst into mid-air / the suspended splash spirals smoothly inward to form the clear glass bottle as the cap lowers cleanly onto the neck]. Even studio lighting, zero background colour flicker, zero cuts, zero text or logos added.
```

---

### Grammar C — Two-Tone Vertical Pour + Hover-Play Shop

**Asset Inventory:** `3` Keyframe Stills (`16:9`) + `1` Continuous Vertical-Pan Pour Clip (`16:9`, 8s, 24fps) + `3` Product Box Stills (`640×1000` portrait) + `3` Hover-Play Product Clips (`640×1000`, ~4s).

#### C1. Google AI Studio — 3 Vertical Pour Keyframes (`16:9`)
```text
Bold graphic commercial food/product photography in a strict two-colour poster palette: flat matte [BAND A HEX, e.g. #9B1013] and flat matte [BAND B HEX, e.g. #FDE9AE].

- Keyframe 1 (Top / Band A): Pure flat solid [BAND A HEX] background. On the RIGHT side (x=62%–88%), a tilted [JAR / VESSEL] pours a rich, glossy, continuous vertical ribbon of [SAUCE / ESPRESSO / CHOCOLATE] straight downward past the bottom edge. The ENTIRE left 55% of the frame is empty flat [BAND A HEX].
- Keyframe 2 (Middle / Band B): Pure flat solid [BAND B HEX] background. The exact same unbroken glossy stream falls straight down the right half (x=60%–85%), weaving through floating [HERO INGREDIENTS / OBJECTS] arranged cleanly with small clear gaps on the right side for callout pointers. The ENTIRE left 52% is empty flat [BAND B HEX].
- Keyframe 3 (Bottom / Band A): Pure flat solid [BAND A HEX] background. The exact same vertical stream lands neatly into a [BOWL / CUP / VESSEL] at lower-right (x=58%–88%). The ENTIRE left 55% is empty flat [BAND A HEX].

Crisp hard studio lighting, zero gradients, zero vignetting, zero text, zero watermarks.
```

#### C2. Google Flow — Single Continuous Vertical Pour Clip (`16:9`, 8s)
Attach Keyframe 1 as reference and describe the continuous vertical descent explicitly:
```text
Single unbroken 8-second vertical studio tracking shot following one continuous glossy downward pour of [LIQUID / SAUCE] positioned along the right third (x=65%–75%) of the frame. Pure straight-down vertical camera pan ONLY (no zoom, no horizontal camera drift, no cuts). The flat matte background is divided into three hard-edged horizontal colour bands that scroll smoothly upward as the camera descends:
- Seconds 0–2.5: Flat solid [BAND A HEX] background with the tilted [VESSEL] pouring from top right; left side completely empty flat [BAND A HEX].
- Seconds 2.5–5.5: A crisp, razor-sharp horizontal edge wipes from [BAND A HEX] into flat solid [BAND B HEX] as the unbroken stream winds through floating [INGREDIENTS]; left side completely empty flat [BAND B HEX].
- Seconds 5.5–8.0: A second crisp horizontal edge wipes back to flat solid [BAND A HEX] as the stream lands smoothly into a [FINAL BOWL / VESSEL] at lower right and settles.
Zero text, zero overlays, flat even studio lighting with consistent hex colours.
```

#### C3. Google AI Studio + Google Flow — Seamless Hover-Play Product Cards (`640×1000` Vertical)
1. **Still (Google AI Studio):**
   ```text
   Front-facing upright commercial studio photograph of [PRODUCT BOX / PACK] centered in the lower 65% of a vertical 640x1000 frame, leaving generous empty headroom in the top 35% above the lid. Background MUST be completely uniform, shadow-free flat solid [SHOP BACKGROUND HEX, e.g. #FDE9AE] matching edge-to-edge so it blends seamlessly with CSS mix-blend-mode. Crisp studio lighting, sharp packaging detail, zero extra text overlays.
   ```
2. **Hover Clip (Google Flow Image-to-Video, ~4s):**
   ```text
   Locked tripod studio product animation starting from the exact attached product still on a completely flat, solid, unchanged [SHOP BACKGROUND HEX] background. At 0.3s the top lid/cap flips briskly open, [CONTENTS, e.g. sauced pasta / roasted beans / botanical petals] burst playfully upward into the empty top headroom and fall cleanly back inside as the lid snaps shut, returning to the exact calm resting pose by the end. Camera 100% static, background colour completely solid and uniform, zero shadows touching the frame edges, zero text.
   ```

---

## 4. Delivering an Owner-Ready `ASSET-PROMPTS.md` Pack

Whenever the agent asks the owner to generate assets, output a structured file (`ASSET-PROMPTS.md`) containing:

1. **Asset Table:** Filename, Tool (`Google AI Studio` or `Google Flow`), Aspect Ratio / Resolution, Reference Input (None / Still #), and Exact Save Path (e.g., `assets/stills/scene-1.png`, `assets/clips/clip-1.mp4`).
2. **Colour Lock Box:** Exact primary hexes + RGB values to paste into prompts.
3. **Numbered Copy-Paste Prompts:** Grouped clearly into **Phase 1: Stills (Google AI Studio)** and **Phase 2: Clips (Google Flow)** so the owner can run them sequentially in one sitting.
4. **Fix-Prompt Cheat Sheet:** Remind the owner how to quickly correct common AI video glitches:
   - *Unwanted camera zoom / drift:* Add `"strictly locked tripod camera, zero dolly, zero zoom, background completely frozen"` and lower motion intensity.
   - *Missing a second motion beat (e.g. skipped right look or final turn):* Write explicit timestamped beats (`0–2s ... 2–4.5s ... 4.5–8s ...`) and confirm total duration is `8s` rather than cramming 3 actions into `4s`.
   - *Text or watermark hallucinated:* Add `"completely blank clean studio backdrop, zero letters, zero logos, zero UI icons, zero subtitles"`.
   - *Frame-0 tint jump or repeated frozen frames:* Don't re-roll a great take for this — `scripts/analyze_clip.py --mode skip` and `--mode colors` fix both automatically!

---

## 5. Pre-Code Visual Quality Gate

Before running `scripts/prep_assets.py` and coding the page, verify every received still and clip:

- [ ] **Negative space is genuinely clean** where headlines, stats, price, and CTAs will sit — zero subject collisions.
- [ ] **Backdrop colour is flat and consistent** with zero dark vignetting in corners (for Grammars B & C).
- [ ] **Zero baked-in AI text, garbled labels, or watermarks** anywhere on the video frames.
- [ ] **Start & End frames line up** with the matching stills (or `JOIN = 12` dissolve covers minor motion differences cleanly).
- [ ] **Switch variants (Grammar A) are truly pixel-aligned** (flip rapidly between base and variant — walls/furniture must not shift by even 2 pixels).
- [ ] **Clip inspected & calibrated** via `python scripts/prep_assets.py inspect` and `python scripts/analyze_clip.py`.
