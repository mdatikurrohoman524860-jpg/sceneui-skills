> **Grammar B Reference — Monochrome Studio Scroll-Scrubbed Product Film**
> Full production specification for *KOKO* (paired with [02-koko-source.html](02-koko-source.html)).
> Adapt this architecture for drinks, perfume, sneakers, skincare, or consumer hardware by locking one saturated studio backdrop, generating dual 16:9 + 9:16 keyframe/clip sets, and calibrating `skip` + border RGBs via `scripts/analyze_clip.py`.

# Coconut water scroll film: a coconut cracks open and becomes a bottle (rebuild prompt)

Build a one-page product site for a fictional coconut water brand, **KOKO**. The whole page is a single pinned, full-screen film that is scrubbed by scrolling, on one saturated turquoise studio backdrop. It holds on three scenes joined by two continuous slow-motion moves: (1) a whole brown coconut floating in mid-air; (2) the coconut cracked into two halves flying apart with a frozen splash of clear coconut water, shell fragments and white flakes; (3) the water gathered into a clear glass bottle with the two halves resting beside it. Over the film sits a simple interface in white condensed capitals: a logo, three nav links, an outlined "Order now" button, one big headline and one sentence per scene, three statistics on the second scene, a price and a filled button on the third, a scene counter and a thin progress line. The film always covers the entire window, so no edge of the video is ever visible, and there are two sets of footage: a 16:9 set for landscape windows and a 9:16 set for phones. There is nothing after the film and no footer. One HTML file with inline CSS and JS. The only external script is mp4box.js 0.5.2, loaded inside a worker. Recreate it exactly as specified below.

## 1. Fonts

- **Bebas Neue** 400: logo wordmark, headlines, statistic numbers, price.
- **Barlow Condensed** 400, 500, 600: everything else (nav, buttons, sentences, labels, counter).
- Google Fonts: `https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow+Condensed:wght@400;500;600&display=swap`
- Fallbacks: `'Bebas Neue','Arial Narrow',Impact,sans-serif` and `'Barlow Condensed','Arial Narrow',sans-serif`. The standalone embeds the latin woff2 files as base64.

`body`: Barlow Condensed 500, 15px/1.45, letter-spacing .04em, white, antialiased, `overflow-x: clip`. Headings have weight 400.

## 2. Colours

| Token | Value | Use |
|---|---|---|
| `--bg` | `#0b8f8a` | page and stage background, `theme-color`, text on the white button, text selection colour |
| `--ink` | `#fff` | all headlines, nav, buttons, numbers |
| `--soft` | `rgba(255,255,255,.82)` | sentences, statistic labels, counter and hint |
| `--line` | `rgba(255,255,255,.35)` | track of the progress line |
| canvas clear | vertical gradient `rgb(1,131,135)` (top) → `rgb(1,134,139)` (middle) → `rgb(1,151,154)` (bottom) | painted behind the film before any image has loaded |

`--pad: clamp(18px, 3.4vw, 56px)`. `--ease: cubic-bezier(.2,.7,.2,1)`. `::selection`: white background, `--bg` text. Focus ring: 2px solid white, offset 4px.

**Button** (`.btn`): inline-flex, centred, min-height 44px, padding 0 26px, 2px solid white border, Barlow Condensed 600, 15px, letter-spacing .12em, uppercase, transparent. Hover: white fill, `--bg` text, lifted 2px (background and colour .25s, transform .35s `--ease`). **Filled variant** (`.btn.fill`): white fill and `--bg` text at rest; on hover transparent with white text. The nav button is smaller: min-height 36px, padding 0 16px, 14px.

## 3. Assets (use these exact URLs)

Stills are requested through the resizer `https://images.higgs.ai/?default=1&output=webp&url=<encodeURIComponent(still URL)>&w=1920&q=88` (`w=1280` when the phone set is used). Clips are fetched directly. Both hosts send open CORS headers. The stills are only a stand-in while the clips decode (and the whole experience when clips cannot be decoded); once a clip is ready the page shows only clip frames, because the stills have a slightly different tint from the footage.

### 3.1 Landscape set (16:9), used on windows wider than 820px that are not portrait

| Scene | Still URL | Crop used (x, y, w, h as fractions of the image) | What it shows |
|---|---|---|---|
| 1 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_092541_92acf7d0-6cb6-4550-b7e2-eaef3ea9b018.png | 0, 0, 1, 1 | One whole brown hairy coconut with its three eyes, floating centred, a soft oval floor shadow low in the frame |
| 2 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_093935_977f45d8-b5b5-41b9-aecb-837ce518adb8.png | 0.1154, 0.1754, 0.7692, 0.7692 | The coconut cracked in two: both halves with bright white flesh flying apart left and right, a splash of clear water bridging them, shell fragments, white flakes and droplets, all inside the middle of the frame; the top third is empty |
| 3 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_093934_7088d7a6-a271-4b3e-86cf-113c05103dee.png | 0, 0, 1, 1 | A clear glass bottle of coconut water with a white cap and a small white label (a tiny coconut icon, no words) standing at about two thirds of the width, a ring of water around its base, one coconut half on each side; the left 45% is empty |

| Clip | URL | Move | Frames to leave out (counted from 0) |
|---|---|---|---|
| 1 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_094040_0fcb2250-0091-4fad-b466-81966414b098.mp4 | The coconut trembles, a crack runs round its middle, and it splits into two halves that fly apart while water bursts out between them with fragments, flakes and droplets | 0, 19, 73, 98, 129 |
| 2 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_094040_ce169eb1-828a-4769-b278-f648a5f77650.mp4 | The splash gathers and spins up into a column that becomes the glass bottle on the right, a white cap drops onto it, the halves drift to rest beside it and the leftover water circles its base | 0, 24, 48, 49, 74, 99, 129 |

### 3.2 Portrait set (9:16), used at 820px and narrower or in any portrait window

| Scene | Still URL | Crop | What it shows |
|---|---|---|---|
| 1 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_093932_12cc46f7-7492-444a-9668-2bd8e96a35f4.png | 0, 0, 1, 1 | The whole coconut centred at about half the height, about 45% of the width wide, top third empty |
| 2 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_093933_df9a6263-a598-49f2-8d0b-075065caef07.png | 0, 0, 1, 1 | The burst recomposed for a tall frame: the halves, splash, fragments and flakes inside the middle 88% of the width, between about 36% and 68% of the height |
| 3 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_093934_6fff8751-ec3a-4f9a-be72-728d874e859d.png | 0, 0, 1, 1 | The bottle centred, from about 38% to 72% of the height, water ring at its base, one half at lower left and one at lower right |

| Clip | URL | Move | Frames to leave out |
|---|---|---|---|
| 1 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_094323_5d807679-5ece-455e-8ff5-eadb4064d9cb.mp4 | The same crack-and-burst move in a tall frame | 0, 24, 64, 102, 129 |
| 2 | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_094324_a05a81dd-7e1f-493d-9239-4b6790e51d8a.mp4 | The same water-to-bottle move in a tall frame, the bottle forming in the centre | 0, 24, 73, 99, 129 |

All four clips are H.264, 25 fps, 130 frames, no sound: 1920 × 1080 for the landscape set and 1080 × 1920 for the portrait set. Clip 1 starts on scene 1 and ends on scene 2; clip 2 starts on scene 2 and ends on scene 3. The camera never moves; only the subject does.

Two kinds of frame are dropped from every clip's index list: **frame 0** (its tint differs from the rest of the clip, which shows as a colour jump) and the **repeated frames** the clips contain about once a second (they make the scrub hitch).

Library (worker only): `https://unpkg.com/mp4box@0.5.2/dist/mp4box.all.min.js`

## 4. Page structure

```
header.nav (fixed, z 20)       logo · Home / Fresh / Drinks · "Order now" button
main
  div#top (height 440svh)
    div.stage (sticky, top 0, 100svh, overflow hidden, bg --bg)
      canvas#film              the film (role="img" with a text description)
      div.scene#s0             headline + sentence
      div.scene#s1             headline + sentence, and a row of three statistics
      div.scene#s2             headline + sentence + price and filled button
      div.base                 "01 / 03" · "Scroll" · progress line
```

The film scrolls for 3.4 screens and the page is exactly one screen longer than that, so the last scene is the end of the page.

## 5. Interface

- **Nav:** fixed, flex row, centred vertically, padding `18px var(--pad)`, Barlow Condensed 600, 15px, letter-spacing .1em, uppercase, transparent background. Logo at the left: a 26px line icon (a circle of radius 11 with a 2px stroke, a concentric circle of radius 6.5 with a 1.5px stroke, and three 1px-radius dots arranged like the eyes of a coconut) followed 9px later by "KOKO" in Bebas Neue 26px, letter-spacing .06em. The three links are pushed to the right (`margin-left: auto`, gap `clamp(18px, 3.4vw, 52px)`, right margin `clamp(18px, 3vw, 44px)`); each has 8px vertical padding and a 2px transparent bottom border that turns white on hover and for the current scene. The outlined "Order now" button is last.
- **Base row:** left/right `--pad`, bottom 20px, 12px, letter-spacing .18em, uppercase, `--soft`, gap 16px: the counter "01 / 03" (the scene number in white, weight 600, tabular numerals), the hint "Scroll", and at the far right a 2px line `min(26vw, 220px)` wide in `--line` with a white fill that grows from the left (`scaleX(s / 3.4)`). The hint is emptied once `s > 3.1`.

## 6. The three scenes

Every scene is an absolutely positioned layer over the film (`pointer-events: none`, links re-enabled). Headlines: Bebas Neue, `clamp(44px, 6.6vw, 112px)`, line-height .95, letter-spacing .035em, uppercase, `text-wrap: balance`. Sentences: `clamp(15px, 1.25vw, 19px)`, `--soft`, max-width 34em, 12px below the headline.

| # | Block position (landscape) | Headline | Sentence | Extra |
|---|---|---|---|---|
| 1 | full width, centred text, top `clamp(84px, 12.5vh, 130px)`, side padding `--pad` | THE PERFECT COCONUT WATER | One coconut. One bottle. Scroll to crack it open. | none |
| 2 | same as scene 1 | CRACKED FRESH. NOTHING ADDED. | We open young coconuts by hand and bottle the water the same day, cold and unfiltered. | a centred row of three statistics at bottom `clamp(54px, 9vh, 96px)`, gap `clamp(24px, 7vw, 120px)` |
| 3 | left `max(--pad, 7vw)`, vertically centred (`top: 50%; translateY(-62%)`), width `min(36vw, 560px)`, text left-aligned, sentence max 21em | STRAIGHT FROM THE SHELL (wraps to two lines) | 330 ml of pure coconut water, in glass you can send back to us. | 26px below the sentence, a left-aligned row with gap 22px: the price "€3.50" and the filled button "Order now" (`mailto:hello@example.com?subject=KOKO order`) |

**Statistics** (scene 2), each centred: a number in Bebas Neue `clamp(40px, 4.6vw, 76px)`, line-height .9, letter-spacing .03em, and 6px below it a label in 13px uppercase, letter-spacing .14em, `--soft`:

| Number | Label |
|---|---|
| 1 | Coconut per bottle |
| 0 g | Added sugar |
| 24 h | Tree to bottle |

**Price:** Bebas Neue `clamp(30px, 3vw, 46px)`, letter-spacing .04em.

Because the footage was composed for this, the text never sits on the subject: scene 1 and 2 headlines occupy the empty top third above the coconut, the statistics sit over the floor shadow, and scene 3's text sits in the empty left side of the frame beside the bottle.

## 7. The film

### 7.1 Choosing the set

At load, `matchMedia('(max-width:820px),(max-aspect-ratio:1/1)')` decides: if it matches, use the portrait set with a 9:16 frame; otherwise the landscape set with a 16:9 frame.

### 7.2 Decoding

Seeking a `<video>` is far too slow to scrub, so each clip is decoded once in a worker and kept as images:
1. The worker `importScripts` mp4box, fetches the mp4, demuxes every sample and builds the decoder description from the `avcC` box (written to a DataStream, first 8 bytes removed).
2. A `VideoDecoder` decodes every chunk. Each frame is drawn to an `OffscreenCanvas` (1600 × 900 for the landscape set, 720 × 1280 for the portrait set), converted to a JPEG blob at quality .88 and posted with its index (frames are indexed by sorted timestamp). Throttle so that no more than about 6 frames wait at once.
3. Both clips decode at the same time (two workers), starting about 600 ms after load or when the first still has arrived.
4. On the main thread the frames listed in section 3 are removed from each clip's index list.
5. Frames near the playhead become `ImageBitmap`s on demand: the two needed now plus 6 ahead in the direction of travel, in a least-recently-used cache of 44.

Without `VideoDecoder` or `OffscreenCanvas`, or with reduced motion, no clips load and the three stills carry the page.

### 7.3 Scroll to film position

`s = scrollY / stageHeight`, clamped to 0…3.8 and eased every frame: `s += (goal − s) × (1 − e^(−dt/0.1))`, snapping within .0004. The film position `p` runs from 0 to 2, whole numbers being the scenes. It follows these stops; between two stops, with `k = (s − a)/(b − a)`, `p = mix(pa, pb, .45k + .55·smoothstep(k))`:

| s | 0 | .22 | 1.25 | 1.75 | 2.8 | 3.4 |
|---|---|---|---|---|---|---|
| p | 0 | 0 | 1 | 1 | 2 | 2 |

The flat stretches are where each scene is held and read.

### 7.4 Drawing

- Canvas resolution: CSS size × `min(devicePixelRatio, 1.5)` (2 for the portrait set). First fill the canvas with the gradient from section 2.
- **Always cover:** the frame is scaled by `max(W / frameW, H / frameH)` and centred, in both sets. It is never drawn smaller than the window.
- In clip `min(floor(p), 1)` the fractional frame is `x = (p − clip) × (keptFrames − 1)`. Draw frame `floor(x)`, then frame `floor(x) + 1` over it with `globalAlpha = x − floor(x)` (skipped below .02), so slow scrubbing glides between frames. At `p = 2` this is the last kept frame of clip 2. If a bitmap is not ready use the nearest ready one.
- **The join between the two clips:** the first frames of clip 2 do not match the last frame of clip 1 exactly, which would show as a small jump. So while clip 2 is within its first 12 kept frames (`x < 12`), the last kept frame of clip 1 is drawn on top with `globalAlpha = 1 − smoothstep(x / 12)`. At `p = 1` exactly, the screen therefore shows precisely the last frame of clip 1, and it dissolves into clip 2 as the scroll continues. Whenever `|p − 1| < .3`, keep that last frame and the first four frames of clip 2 requested so they are ready.
- If no clip frame is available yet, draw the still for `round(p)` with its crop rectangle from section 3.
- Redraw only when `s` changed or a new image arrived.

### 7.5 Text timing

Every headline line, sentence, statistic, price and button is a `.ln` block (buttons stay inline-flex). With `d = p − n` for scene n and k the element's order in its scene:
- A scene is visible while `|d| < .46`.
- **Enter** as `d` goes from `−(.34 − .04k)` to `−.04`: `in = easeOutCubic(1 − seg(−d, .04, .34 − .04k))`. Scene 1 is already fully in at the top of the page.
- **Leave** as `d` goes from `.03 + .02k` to `.26 + .02k`: `out = seg(d, .03 + .02k, .26 + .02k)`.
- Style: `opacity = in × (1 − out)`; `translateY((1 − in) × 26px − out × 30px)`; `filter: blur(((1 − in) × 10 + out × 8)px)`, none when fully in.
- The counter shows `round(p) + 1` as "01", "02", "03".

## 8. Navigation

Links go to scenes, not sections. Rest positions in screens: scene 1 = 0, scene 2 = 1.5, scene 3 = 3.4.
- Logo and "Home" → scene 1. "Fresh" → scene 2. "Drinks" and the nav "Order now" button → scene 3.
- Smooth scrolling for jumps of up to 2.6 screens, instant beyond.
- The link for the current scene (`round(p)`) gets `aria-current` and the white underline.

## 9. Phones (820px and narrower, or portrait)

- The portrait footage is used and covers the screen exactly like the landscape set.
- Nav: padding 14px 18px, the three links are hidden, the outlined button stays at the right.
- Every text block: top 88px, side padding 18px, centred; headlines `clamp(46px, 14.5vw, 76px)`.
- Scene 3's block goes back to full width, centred text, at the top; its price and button row sits 16px under the sentence, centred, above the bottle.
- Statistics row: bottom 64px, side padding 18px, spread across the width (`space-between`, gap 18px); numbers `clamp(34px, 10vw, 48px)`, labels 11px with letter-spacing .1em.
- Base row: left/right 18px, bottom `calc(14px + env(safe-area-inset-bottom))`.

## 10. Reduced motion

No easing of `s`; the film position snaps to the nearest whole scene and only the three stills are shown; text appears without sliding or blur; button transitions are off.

## 11. Acceptance checks

- At the top: the coconut floats in the middle of a turquoise screen with "THE PERFECT COCONUT WATER" above it, and the film fills the window edge to edge.
- At no scroll position and at no window size is an edge of the video visible; there is no rectangle, band or seam around the footage.
- Scrolling slowly down and back up scrubs one unbroken shot in both directions. There is no colour jump when a clip starts and no jump where clip 1 hands over to clip 2.
- Scene 2 shows the burst between the headline and the three statistics without overlapping either. Scene 3 shows the bottle on the right and the text, price and button on the left.
- On a phone the portrait footage is used, all text fits, and there is no horizontal scroll.
- Nothing follows the last scene.
