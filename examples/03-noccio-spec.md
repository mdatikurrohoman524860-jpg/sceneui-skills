> **Grammar C Reference — Two-Tone Poster Vertical Pour + Hover-Video Shop**
> Full production specification for *Noccio* (paired with [03-noccio-source.html](03-noccio-source.html)).
> Adapt this architecture for food, sauces, coffee, chocolate, olive oil, or bold D2C drops by committing to two flat high-contrast colours, measuring `S`/`E1`/`E2` via `scripts/analyze_clip.py --mode bands`, and blending hover-play product videos seamlessly via `mix-blend-mode`.

# Peanut butter pasta site: one long pour you scroll down, in red and butter yellow (rebuild prompt)

Build a one-page shop for a fictional pasta brand, **Noccio** (peanut butter pasta). The top of the page is a pinned, full-screen film scrubbed by scrolling: a single unbroken stream of peanut butter sauce pours from a tilted glass jar at the top of a deep red screen, the camera follows it straight down as the background flips to butter yellow where the stream winds through a floating spiral of spaghetti surrounded by peanuts, a chilli, garlic and salt, then back to red where it lands on a white bowl of pasta. Three huge condensed headlines ride with the picture, each locked to its own colour band, and the nav switches colour as the band edge passes under it. Below the film: a butter-yellow shop with three red pasta boxes whose lids pop open and the pasta jumps out when you hover them, a red "Dinner in nine minutes" timeline, a butter-yellow allergen footer, and a slide-in bag. Two flat colours only, everywhere.

One HTML file, inline CSS and JS. The film is an image sequence drawn on a 2D canvas; the frames are decoded from one hosted clip in the browser. The only external script is mp4box.js 0.5.2, loaded inside a worker. Recreate it exactly as specified.

## 1. Fonts and colours

- **Anton** 400 (ultra-condensed display): headlines, wordmark, nav, buttons, labels, prices, times. Always uppercase.
- **Noto Serif Display** italic 500 and 600: all running text.
- Google Fonts: `https://fonts.googleapis.com/css2?family=Anton&family=Noto+Serif+Display:ital,wght@1,500;1,600&display=swap`
- Stacks: `"Anton",Impact,"Arial Narrow",sans-serif` and `"Noto Serif Display",Georgia,serif`. The standalone embeds the latin woff2 files as base64.

| Token | Value | Use |
|---|---|---|
| `--red` | `#9B1013` (155, 16, 19) | page background, type on yellow, buttons on yellow |
| `--butter` | `#FDE9AE` (253, 233, 174) | type on red, buttons on red, shop and footer background, bag panel |
| `--deep` | `#5E070B` | hover of the red button |
| `--peanut` | `#C67A2B` | declared, not used by any rule |
| button hover | `#fff6d8` | hover of the butter button |
| dialog backdrop | `#3d0306b3` | behind the bag |

`--pad: clamp(20px, 4vw, 64px)`. `theme-color` `#9B1013`. `body`: Noto Serif Display italic 500, 20px/1.35, butter on red. Headlines and the wordmark: letter-spacing −.005em, line-height 1.04. Small Anton labels (buttons, nav, tags, footer links, quantities): 17px, letter-spacing .025em. Focus ring: 3px solid currentColor, offset 4px.

**Button** (`.btn`): pill, min-height 52px, padding 0 28px, radius 99px, butter fill with red text (hover `#fff6d8`); the `.red` variant is red with butter text (hover `--deep`).

## 2. Assets (use these exact URLs)

**The pour clip** (1920 × 1080, 24 fps, 193 frames, 8 s, no sound): https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_092544_4e2e4cd2-4881-422d-baca-4092fef88295.mp4

The page does not play this clip in a `<video>`. It fetches the file (3.5 MB) once, decodes all 193 frames in a worker and keeps them as images, numbered 1 to 193 (see 4.2). Library, worker only: `https://unpkg.com/mp4box@0.5.2/dist/mp4box.all.min.js`. In the clip the camera moves only straight down, and the background is three flat bands: red, butter yellow, red, with hard horizontal edges.

| Asset | URL |
|---|---|
| Scene 1 keyframe: the jar (the clip was generated between these three stills; also the panel background when the film cannot run, loaded as `https://images.higgs.ai/?default=1&output=webp&url=<encoded URL>&w=1600&q=85`) | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_091847_dab2d687-6e8e-4ed5-b92b-5e5ebd219567.png |
| Scene 2 keyframe: the spaghetti spiral (the clip was generated between these three stills; also the panel background when the film cannot run, loaded as `https://images.higgs.ai/?default=1&output=webp&url=<encoded URL>&w=1600&q=85`) | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_091850_ebd2b979-19da-4e77-9170-52d67ee7d696.png |
| Scene 3 keyframe: the bowl (the clip was generated between these three stills; also the panel background when the film cannot run, loaded as `https://images.higgs.ai/?default=1&output=webp&url=<encoded URL>&w=1600&q=85`) | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_091848_59932bdd-b3f6-478c-816e-0ace4d17340d.png |
| Spaghetti box clip (640 × 1000, 4.2 s, no sound, butter-yellow background) | https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/b7964d5c-8321-4f4d-b439-3f36d1a3a441.mp4 |
| Rigatoni box clip (640 × 1000, 4.2 s, no sound, butter-yellow background) | https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/8473a97f-f435-44a4-b391-1ea3ca80027b.mp4 |
| Fusilli box clip (640 × 1000, 4.2 s, no sound, butter-yellow background) | https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/80d3d778-181d-47ea-ae73-447321c03700.mp4 |
| Spaghetti box still (source for the poster frame and the bag thumbnail) | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_094431_393f1149-78e8-49ab-b711-9df801ba0f3d.png |
| Rigatoni box still (source for the poster frame and the bag thumbnail) | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_094425_9e80cfc8-33b5-40a8-aad9-c713428ea7d4.png |
| Fusilli box still (source for the poster frame and the bag thumbnail) | https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261219_094427_bf077ca7-221f-4dd8-9833-9e1deb4f7ac0.png |

Each box clip shows a tall red carton with the butter wordmark "NOCCIO", a round window showing the pasta in peanut sauce, and the shape name at the bottom. The lid flips open, the pasta leaps out of the top and drops back in. Posters are the first frame of each clip (640 × 1000 WebP); bag thumbnails are small cut-outs of the boxes (WebP, shown at 48 × 68px, `object-fit: contain`).

## 3. Page structure

```
a.skip                      "Skip to the pasta"
header.track#top            height 520vh
  div.stage                 sticky, 100svh, overflow hidden
    canvas                  the pour (role="img" with a description)
    div.nav                 wordmark · Pasta · Cook · Bag (n)
    section.beat.b1         h1 + sentence
    section.beat.b2         h2 + sentence
    ul.tags                 three ingredient labels
    section.beat.b3         h2 + sentence + button
main
  section.shop#shop         h2 + three boxes
  section.cook#cook         h2 + four timed steps
footer.end                  h2 + sentence + button + footer row
dialog#bag                  the bag
```

The script adds class `scrub` to `<html>` unless reduced motion is on. Without it the three beats are ordinary stacked full-height panels, each with its own background still (the three scene keyframes as `<img>`, `object-fit: cover`, anchored right). The same happens in browsers without `VideoDecoder` or `OffscreenCanvas`.

## 4. The film

### 4.1 Copy

| Beat | Colour of its type | Headline | Sentence | Extra |
|---|---|---|---|---|
| 1 | butter | FOLLOW / THE DRIP. | Peanut butter pasta. It starts with a jar and a little patience. | none |
| 2 | red | IT PICKS / THINGS / UP. | Roasted peanuts, Calabrian chilli, garlic and sea salt. | three tags |
| 3 | butter | THEN / IT LANDS. | On bronze-cut pasta, nine minutes after you got hungry. | butter button "Shop the pasta" → shop |

`h1`: `min(11.4vw, 22vh)`; `h2`: `min(8.6vw, 16.5vh)`. Sentences: `clamp(18px, 1.6vw, 26px)`, line-height 1.28, max-width 15em (12.5em in beat 2), 22px below the headline; the button 26px below that. Text sits at the left with `--pad`.

**Nav** (absolute at the top of the stage, padding `20px var(--pad)`, gap `clamp(20px, 3.4vw, 52px)`): wordmark "NOCCIO" in Anton `clamp(34px, 3.4vw, 52px)`; links "Pasta" and "Cook"; "Bag (0)" pushed to the far right (a button that opens the bag). Links underline on hover (2px, offset 5px). The nav is butter by default and switches to red (`.on-butter`) while the yellow band is under it.

**Tags** (wide screens only): three red Anton labels, each a 2px line that grows from the left followed by text, placed at fractions of the video frame so they point at the food:

| Label | x | y | line length |
|---|---|---|---|
| ROASTED / PEANUTS | .785 | .165 | .105 |
| CALABRIAN / CHILLI | .838 | .385 | .052 |
| SEA SALT | .822 | .81 | .068 |

Font `clamp(15px, 1.2vw, 20px)`; the line draws in .45s (`cubic-bezier(.2,.7,.2,1)`) and the text fades in .3s after a .2s delay, while the playhead is between frames 82 and 130.

### 4.2 Loading

Seeking a `<video>` is far too slow to scrub, so the clip is turned into images once:
1. A worker `importScripts` mp4box, fetches the mp4, demuxes every sample and builds the decoder description from the `avcC` box (written to a DataStream, first 8 bytes removed).
2. A `VideoDecoder` decodes every chunk. Each frame is drawn to an `OffscreenCanvas` of 1600 × 900 (960 × 540 on screens under 600px wide), converted to a JPEG blob at quality .9 and posted with its index (frames are indexed by sorted timestamp). No more than about 6 frames wait at once.
3. On the main thread each blob becomes an `Image` through an object URL and is marked ready.
4. Until the first frames arrive, the scene 1 still stands in as frame 1, so the jar is on screen at once. Whatever frame is wanted, the nearest ready one is drawn.

### 4.3 Scroll to frame

Progress p = how far the 520vh track has scrolled (0 to 1). On wide screens the wanted frame is `p × 192`. The shown position eases toward it: `cur += (goal − cur) × (1 − e^(−dt/85ms))`, snapping within .05. The canvas is sized to the stage at `min(devicePixelRatio, 2)`; the 16:9 frame is cover-fitted with its **right edge kept** (the food is on the right, the text on the left).

### 4.4 Measured tables

Three arrays with one value per frame, measured from the clip, tie the HTML to the picture. Values between frames are interpolated linearly.

- **S**: how far the camera has travelled down by each frame, in frame heights (0 at the start, 2.718 at the end).
- **E1**: where the red-to-yellow edge sits in each frame (0 = top of the frame, 1 = bottom; values above 1 or below 0 mean it is off screen).
- **E2**: the same for the yellow-to-red edge.

```
S  = [0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.001,0.002,0.003,0.005,0.008,0.011,0.015,0.019,0.024,0.03,0.036,0.042,0.049,0.057,0.067,0.077,0.087,0.099,0.11,0.122,0.135,0.146,0.158,0.171,0.184,0.197,0.211,0.225,0.24,0.255,0.269,0.284,0.298,0.313,0.327,0.34,0.354,0.368,0.384,0.402,0.419,0.438,0.457,0.478,0.499,0.518,0.538,0.559,0.58,0.602,0.625,0.649,0.674,0.699,0.726,0.753,0.781,0.809,0.838,0.867,0.896,0.925,0.958,0.99,1.022,1.054,1.084,1.114,1.142,1.165,1.187,1.208,1.228,1.246,1.264,1.281,1.297,1.312,1.326,1.34,1.353,1.366,1.378,1.39,1.402,1.414,1.427,1.441,1.454,1.467,1.479,1.492,1.505,1.516,1.526,1.537,1.548,1.559,1.57,1.582,1.593,1.605,1.616,1.628,1.64,1.653,1.665,1.678,1.69,1.704,1.719,1.735,1.752,1.769,1.787,1.806,1.826,1.844,1.863,1.883,1.904,1.926,1.948,1.972,1.996,2.02,2.045,2.07,2.095,2.12,2.145,2.171,2.197,2.222,2.252,2.281,2.31,2.339,2.367,2.395,2.422,2.444,2.465,2.485,2.504,2.522,2.538,2.553,2.567,2.581,2.593,2.605,2.616,2.626,2.635,2.644,2.653,2.661,2.668,2.676,2.682,2.688,2.693,2.698,2.702,2.705,2.708,2.71,2.712,2.714,2.715,2.716,2.717,2.718,2.718,2.718,2.718,2.718,2.718,2.718,2.718,2.718,2.718,2.718,2.718,2.718]
E1 = [1.341,1.341,1.341,1.341,1.341,1.341,1.341,1.34,1.339,1.338,1.335,1.333,1.329,1.326,1.321,1.317,1.311,1.305,1.299,1.291,1.284,1.274,1.264,1.253,1.242,1.231,1.218,1.206,1.194,1.182,1.17,1.157,1.144,1.13,1.115,1.101,1.086,1.071,1.056,1.042,1.028,1.014,1.0,0.987,0.973,0.959,0.946,0.931,0.898,0.879,0.862,0.843,0.824,0.803,0.783,0.762,0.74,0.717,0.694,0.669,0.643,0.616,0.589,0.561,0.532,0.502,0.474,0.446,0.416,0.386,0.358,0.33,0.272,0.244,0.221,0.197,0.173,0.15,0.131,0.111,0.093,0.073,0.058,0.042,0.028,0.012,-0.001,-0.015,-0.027,-0.04,-0.052,-0.064,-0.076,-0.089,-0.102,-0.115,-0.128,-0.141,-0.154,-0.166,-0.177,-0.188,-0.199,-0.21,-0.221,-0.232,-0.243,-0.255,-0.266,-0.278,-0.29,-0.302,-0.314,-0.327,-0.339,-0.352,-0.365,-0.381,-0.397,-0.413,-0.431,-0.449,-0.468,-0.488,-0.506,-0.525,-0.545,-0.566,-0.588,-0.61,-0.633,-0.657,-0.682,-0.706,-0.731,-0.756,-0.782,-0.807,-0.833,-0.858,-0.884,-0.913,-0.943,-0.972,-1.001,-1.029,-1.057,-1.084,-1.106,-1.127,-1.147,-1.166,-1.183,-1.2,-1.215,-1.229,-1.242,-1.255,-1.266,-1.277,-1.287,-1.297,-1.306,-1.314,-1.322,-1.33,-1.337,-1.344,-1.35,-1.355,-1.359,-1.363,-1.367,-1.369,-1.372,-1.374,-1.376,-1.377,-1.378,-1.379,-1.379,-1.379,-1.379,-1.379,-1.379,-1.379,-1.379,-1.379,-1.379,-1.379,-1.379,-1.379,-1.379]
E2 = [2.709,2.709,2.709,2.709,2.709,2.709,2.709,2.709,2.708,2.706,2.704,2.701,2.698,2.694,2.69,2.685,2.68,2.674,2.667,2.66,2.652,2.643,2.633,2.622,2.611,2.599,2.587,2.575,2.563,2.551,2.538,2.526,2.512,2.498,2.484,2.469,2.454,2.44,2.425,2.411,2.397,2.383,2.369,2.355,2.341,2.325,2.308,2.29,2.271,2.252,2.232,2.211,2.191,2.171,2.151,2.129,2.107,2.084,2.06,2.035,2.01,1.984,1.956,1.928,1.9,1.872,1.842,1.813,1.785,1.752,1.719,1.687,1.655,1.625,1.595,1.567,1.544,1.522,1.501,1.482,1.463,1.445,1.428,1.412,1.397,1.383,1.369,1.356,1.343,1.331,1.319,1.307,1.295,1.282,1.269,1.255,1.242,1.23,1.217,1.205,1.194,1.183,1.172,1.161,1.15,1.139,1.128,1.116,1.105,1.093,1.081,1.069,1.056,1.044,1.032,1.019,1.006,0.99,0.977,0.962,0.931,0.914,0.9,0.882,0.863,0.843,0.824,0.804,0.782,0.758,0.736,0.711,0.687,0.66,0.638,0.612,0.586,0.56,0.536,0.51,0.483,0.457,0.432,0.407,0.354,0.329,0.306,0.282,0.26,0.238,0.218,0.2,0.182,0.166,0.15,0.137,0.123,0.111,0.1,0.089,0.079,0.069,0.06,0.052,0.044,0.037,0.03,0.024,0.014,0.01,0.007,0.003,0.0,-0.002,-0.005,-0.007,-0.009,-0.01,-0.011,-0.012,-0.012,-0.012,-0.012,-0.012,-0.012,-0.012,-0.012,-0.012,-0.012,-0.012,-0.012,-0.012,-0.012]
```

### 4.5 Text that rides with the picture (wide screens)

Each beat has a centre in the film's own space, in frame heights from the top of frame 1: **.5**, **1.95** and **S[192] + .46 = 3.178**. Its screen position is `frameTop + (centre − S) × frameHeight`, applied as a `translate3d`, with the block vertically centred on that point. So the headlines scroll up exactly as fast as the picture and each stays inside its colour band. A beat fades out as it nears the top: opacity = clamp((y / H − .2) / .14), hidden at 0.

The tag list is translated the same way, anchored to frame 97 (`S[96]`). The nav gets `.on-butter` while E1 is above 46px and E2 is below 46px.

## 5. Tall screens (aspect ratio 3:2 or narrower)

- Track 460vh; tags hidden; nav padding 10px.
- The video occupies the lower 63% of the screen (cover-fitted there, centred on the stream at 64.5% of the frame width); the upper 37% is filled with the band colours, continued up from the edges in the frame, and the top 24% of the video is blended into them with a soft gradient, so the screen reads as one field of colour with the pour fading in under the headline.
- The three beats sit in the same place (top 66px, bottom 58%), vertically centred, and each is clipped to its own colour band, so the passing edge wipes one headline into the next. Headlines `min(21vw, 10.4svh)` and `min(18vw, 7.8svh)`; the third line break of beat 2 is removed.
- Scroll pacing rests on each scene and hurries through the colour changes. Progress → frame: 0 → 0, .1 → 14, .36 → 98, .6 → 117, .74 → 148, .85 → 182, 1 → 192, linear between.
- After the edge has left the video (frames 85 and 171), the colour above continues to slide off the top over the next 11 frames.

Landscape screens under 520px tall: smaller headlines (`min(9vw, 19vh)` and `min(8vw, 15.5vh)`), 17px sentences, no tags.

## 6. Shop (butter background, red type)

Padding `clamp(72px, 10vw, 150px) var(--pad) clamp(72px, 8vw, 120px)`. Headline "THREE SHAPES, / ONE SAUCE." at `clamp(50px, 9vw, 150px)`. A three-column grid (gap `clamp(24px, 5vw, 88px)`, pulled up 2.4vw so the boxes tuck under the headline):

| Shape | Price | Sentence |
|---|---|---|
| Spaghetti | $9 | The one to twirl. Takes a thin, even coat. |
| Rigatoni | $9 | Ridged outside, hollow inside. Carries the most sauce. |
| Fusilli | $9 | Catches crushed peanuts in every turn. |

Each card: the box clip; a row with the name left and price right (Anton 24px) above a 2px red rule; the sentence (max 20em); a red button "Add to bag" pinned to the bottom of the card.

**The box clips** are drawn 126% as wide as their column and shifted left (by 18.3%, 13.4% and 11.9% of that width for the three shapes) so the box itself sits on the column while the pasta can jump beyond it. `mix-blend-mode: darken` makes the clip's yellow background vanish into the page's yellow, so there is no visible edge. `pointer-events: none` on the clip. They are still until used: `preload="none"`, switched to `auto` when within 600px of the viewport. Hovering a card with a mouse (or tapping it, but not its button) plays its clip once from the start at **1.8× speed**; it does nothing while already playing or with reduced motion.

"Add to bag" adds one, announces "Spaghetti added to bag" to a live region, and reads "Added to bag" for 1.4 seconds.

## 7. Cook (red background, butter type)

Two columns (5fr 7fr, gap `clamp(40px, 6vw, 110px)`). Left: "DINNER IN NINE MINUTES." at `clamp(52px, 7.4vw, 124px)`, sticky at top 48px. Right: four rows separated by 2px rules, each a big time (Anton `clamp(42px, 5vw, 80px)`, column `clamp(110px, 14vw, 220px)`) and a step with an Anton 24px title and an italic line (21px, max 24em):

| Time | Title | Line |
|---|---|---|
| 0:00 | PASTA IN | Big pot, salted water, already boiling. |
| 8:00 | SAVE A LADLE | Scoop out some pasta water before you drain. It loosens the sauce. |
| 8:30 | STIR IT THROUGH | Pasta, sauce and a splash of that water, off the heat, until it shines. |
| 9:00 | CRUSH AND EAT | Peanuts on top. Forks out. |

## 8. End (butter background, red type)

"CONTAINS PEANUTS. OBVIOUSLY." at `clamp(50px, 9vw, 150px)`; "Also contains wheat. If either one is a problem for you or someone at your table, this isn't your pasta." (max 32em); red button "Pick a box" → shop. Then a footer row above a 2px rule: the wordmark left, links "Pasta", "Cook", "Back to the jar" right.

## 9. Bag

A native `<dialog>` opened with `showModal()`: a butter panel on the right edge, `min(440px, 100vw)` wide and full height, padding 28px, red type. Top row: "YOUR BAG" (Anton 54px) and an underlined "Close". Empty: "Nothing in here yet. Spaghetti is a good place to start." Otherwise one row per shape (2px rule, thumbnail, name, and a quantity control of two 44px round outlined buttons "−" and "+" around the number), a "Total" row (Anton 24px, $9 each) and the note "Checkout opens soon." Clicking the backdrop or "Close" shuts it. The nav counter shows the number of boxes.

## 10. Small screens and reduced motion

Up to 820px wide: the shop becomes one column (cards max 420px, gap 36px); the cook section is one column with a non-sticky headline and 96px time column.

Reduced motion (or no WebCodecs): no `scrub` class, so the film is three plain stacked panels with still frames; box clips do not play; all transitions are off.

## 11. Acceptance checks

- At the top: a deep red screen, "FOLLOW THE DRIP." at the left, the jar pouring at the top right.
- Scrolling moves straight down the pour with no cut; the yellow band rises from the bottom with "IT PICKS THINGS UP." inside it and the three ingredient tags drawing in; then red again with the bowl and "THEN IT LANDS."
- Each headline moves at exactly the speed of the picture and never crosses a band edge in the wrong colour; the nav turns red while yellow is behind it.
- In the shop, hovering a box plays its lid-open clip once, with no rectangle visible around the clip.
- The bag counts boxes, totals at $9 each, and closes on backdrop click.
- On a phone the pour sits in the lower part of the screen under the headline and the colours wipe through the text. No horizontal scroll.
