# Motion Choreography, World-Sync Tables & Responsive Craft

This reference covers every scroll-pacing equation, measured-video synchronization technique, responsive tall-screen transformation, seamless hover-play product card trick, and accessibility safeguard across Grammars B and C.

---

## 1. Frame-Rate-Independent Damping & Dirty-Flag Rendering

Never run raw `scrollY` straight into frame indices (mouse wheel notches will visibly stutter) and never redraw an idle canvas 120 times per second:

```js
const dt = Math.min((now - last) / 1000, 0.05);
last = now;
const alpha = 1 - Math.exp(-dt / 0.1); // tau = 0.10s (KOKO) or 0.085s (Noccio)
s = Math.abs(goal - s) < 0.0004 ? goal : s + (goal - s) * alpha;
if (s !== cur || dirty) {
  cur = s;
  dirty = false;
  draw(p);
  words(p, s);
}
```

- **Canvas DPR clamp:** Cap canvas pixel density at `Math.min(devicePixelRatio || 1, 1.5)` on desktop (up to `2` on phones) so 4K/Retina laptops stay locked at 120 fps.

---

## 2. Hold-and-Glide Scroll Pacing (`STOPS`) & Velocity `warp` LUT

### Hold-and-Glide Plateaus (Grammar B)
Give every reading moment a flat plateau where the hero image holds still while headlines breathe, then glide smoothly through the transformation between plateaus:

```js
// [scrollScreens, filmPosition]
const STOPS = [[0, 0], [0.22, 0], [1.25, 1], [1.75, 1], [2.80, 2], [3.40, 2]];

function where(s) {
  let i = 0;
  while (i < STOPS.length - 2 && s > STOPS[i + 1][0]) i++;
  const [sa, pa] = STOPS[i], [sb, pb] = STOPS[i + 1];
  const k = clamp((s - sa) / (sb - sa));
  // 45% linear + 55% smoothstep: crisp response without sluggish middle
  return mix(pa, pb, 0.45 * k + 0.55 * smooth(k));
}
```

### Velocity-Equalizing `warp` LUT (Grammar A)
AI video clips naturally accelerate slowly at frame 0 and crawl to a stop before the final frame. When scrubbing or walking continuously through multiple rooms, those built-in stalls feel broken.
1. Generate a 17-point LUT per clip via `python scripts/analyze_clip.py clip.mp4 --mode warp --points 17`.
2. Sample linearly at runtime:
   ```js
   const warp = (clipIdx, f) => {
     const w = C.warp[clipIdx];
     const x = f * (w.length - 1);
     const a = Math.min(Math.floor(x), w.length - 2);
     return mix(w[a], w[a + 1], x - a);
   };
   ```

### Staggered Line Reveal Choreography (Grammar B)
Wrap every headline line, sentence, stat, price, and button in `.ln`. Drive entrance and exit strictly from distance `d = p - sceneIndex` so scrolling forward and backward are perfectly reversible:

```js
const on = Math.abs(d) < 0.46;
el.style.visibility = on ? 'visible' : 'hidden';
if (!on) return;
lines.forEach((line, k) => {
  const leave = calm.matches ? 0 : seg(d, 0.03 + k * 0.02, 0.26 + k * 0.02);
  const enter = calm.matches || (n === 0 && s < 0.05) ? 1
              : d < 0 ? easeOutCubic(1 - seg(-d, 0.04, 0.34 - k * 0.04)) : 1;
  line.style.opacity = enter * (1 - leave);
  line.style.transform = `translateY(${(1 - enter) * 26 - leave * 30}px)`;
  line.style.filter = enter < 1 || leave > 0
    ? `blur(${((1 - enter) * 10 + leave * 8).toFixed(1)}px)` : 'none';
});
```

---

## 3. World-Locked Video Sync (`S`, `E1`, `E2`) — Grammar C

When a camera pans continuously downward across flat horizontal colour bands, HTML headlines and callout tags should feel **physically printed onto the video wall**—moving at the exact pixel speed of the footage and flipping navbar ink colour the exact millisecond a colour boundary crosses under the header.

Run `python scripts/analyze_clip.py pour.mp4 --mode bands --band-colors "#HEX1,#HEX2,#HEX1"` to measure three per-frame arrays:
- `S[i]`: Cumulative vertical camera travel in frame heights (`0.0` at frame 0 → e.g. `2.718` at last frame).
- `E1[i]`: Normalized vertical position (`0 = top`, `1 = bottom`, `<0` / `>1` offscreen) of the Band 1 → Band 2 seam.
- `E2[i]`: Normalized vertical position of the Band 2 → Band 3 seam.

### Wide-Screen World Projection
```js
const a = Math.floor(cur);
const frac = cur - a;
const interp = arr => arr[a] + (arr[Math.min(a + 1, N - 1)] - arr[a]) * frac;

const s = interp(S);
const e1 = r.y + interp(E1) * r.h;
const e2 = r.y + interp(E2) * r.h;
const worldToY = world => r.y + (world - s) * r.h;

// Lock each headline beat to its world-space vertical anchor
const CENTRE = [0.5, 1.95, S[N - 1] + 0.46];
beats.forEach((beat, k) => {
  const y = worldToY(CENTRE[k]);
  const opacity = clamp((y / H - 0.20) / 0.14);
  beat.style.transform = `translate3d(0, ${y}px, 0)`;
  beat.style.opacity = opacity;
  beat.style.visibility = opacity ? 'visible' : 'hidden';
});

// Flip navbar colour polarity cleanly when Band 2 passes behind it
nav.classList.toggle('on-butter', e1 < 46 && e2 > 46);

// Anchor ingredient callout tags to a reference frame (e.g., frame 96)
tags.style.transform = `translate3d(0, ${r.y + (S[96] - s) * r.h}px, 0)`;
tags.classList.toggle('show', cur > 82 && cur < 130);
```

### Right-Anchored Cover Framing
On wide screens where the food/product sits on the right and giant display type sits on the left, **pin the video's right edge** (`x = W - w`) instead of centering it so narrower laptops crop excess empty colour on the left rather than slicing off the product!

---

## 4. Tall-Screen Band-Wipe Stage (`max-aspect-ratio: 3/2`)

When a 16:9 vertical-pan clip must shine on tall phones (`390×844`) **without** shooting a separate 9:16 video:

1. **Split the stage vertically:** Reserve top `37%` (`P = Math.round(H * 0.37)`) as pure headline canvas and place the cover-fitted video in the lower `63%`, horizontally centered on the focal stream (`x = clamp(W/2 - w * 0.645, W - w, 0)`).
2. **Continue band colours seamlessly upward:** Extend the measured `E1` / `E2` edges from the video frame up into the top 37% (`past(exitFrame)` carries the seam smoothly to `y = 0` over 11 frames after it exits the video), and paint a 5-stop soft fade gradient across the top `24%` of the video (`P` to `P + r.h * 0.24`) so the pour melts out of the solid colour field under the headline.
3. **Physical `clip-path` band wipe between headlines:** Stack all three `.beat` headlines in the same top box (`top: 66px; bottom: 58%`) and clip each beat to its colour band's `[from, to]` vertical slice:
   ```js
   const spans = [[-1e4, y1], [y1, y2], [y2, 1e4]];
   beats.forEach((b, k) => {
     const t = b.offsetTop, h = b.offsetHeight, [from, to] = spans[k];
     const ct = Math.max(0, from - t);
     const cb = Math.max(0, t + h - to);
     const on = ct + cb < h;
     b.style.visibility = on ? 'visible' : 'hidden';
     b.style.clipPath = on && (ct || cb) ? `inset(${ct}px 0 ${cb}px 0)` : '';
     b.inert = ct + cb > h / 2; // prevents keyboard focus on clipped-away CTAs
   });
   ```
4. **Custom mobile `PACE` curve:** Add a piecewise-linear `[progress, frame]` curve that lingers on readable scenes and speeds rapidly across colour transitions so thumb scrolling feels crisp and deliberate.

---

## 5. Seamless Hover-Play Product Videos (`mix-blend-mode`)

Give e-commerce product grids tactile life without heavy canvas overhead or visible rectangular boxes:

1. **Shoot/generate each product video (`640×1000`) on the exact flat background hex** of the Shop section (e.g., `#FDE9AE` butter yellow).
2. **Oversize & bleed beyond column boundaries:** Draw the `<video>` at `width: 126%; margin-left: calc(var(--left) * -126%)` with `mix-blend-mode: darken` (for light grounds) or `mix-blend-mode: lighten` (for dark grounds). The video's solid background vanishes completely so animated contents (jumping pasta, popping caps, rising steam) break outside the column!
3. **Lazy preload + crisp once-per-hover trigger:**
   - Start every card `<video>` with `muted playsinline preload="none"` and an inline WebP `poster` extracted from frame 0 (`scripts/prep_assets.py poster-webp`).
   - Use an `IntersectionObserver` with `rootMargin: '600px'` to flip `preload = 'auto'` before the user reaches the shop.
   - On desktop mouse `pointerenter` (or touch card `click`, ignoring clicks on `<button>`), play once from `currentTime = 0` at `playbackRate = 1.8` if paused/ended and reduced motion is off.

---

## 6. Accessibility, Safe Areas & Verification Hooks

Every build must include these safeguards out of the box:

- **Reduced motion (`prefers-reduced-motion: reduce`):** Disable smoothing/blur/transitions, never decode hero video clips, never autoplay hover videos, and render crisp static stills/panels where every control still works.
- **Keyboard & Screen Readers:**
  - Skip link (`.skip`) for multi-section pages.
  - `role="img"` + vivid plain-English `aria-label` on `<canvas>`.
  - `role="switch"` + `aria-checked`, `aria-pressed` on mode tabs, `aria-current` on active room/scene nav links.
  - Visually hidden `aria-live="polite"` status region announcing bag additions.
  - Native `<dialog>` opened with `showModal()`, closing on Escape, Close button, or backdrop click (`if (e.target === dlg) dlg.close()`), restoring focus after quantity updates.
  - `min-height: 44px` on all interactive targets; high-contrast `:focus-visible` outline (`2–3px`, `offset: 3–4px`).
- **Safe Areas & Overflow:** `viewport-fit=cover`, `overflow-x: clip` on `body` / shop, `env(safe-area-inset-bottom)` on bottom-pinned bars and chips.
- **Headless QA Hook:** Expose a tiny read-only handle (`window.__film` or `window.__tour`) returning decode readiness (`ready()`), active position (`s` or `pos`), and settled state so automated verification scripts can screenshot exact scenes deterministically.
