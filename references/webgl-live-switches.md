# WebGL Live Switches, 21:9 Look-Around & Spatial Navigation

This reference documents the complete **Grammar A** (Spatial Dollhouse & Eye-Level Room Tour) graphics and interaction engine. Every switch blends pixel-aligned photoreal renders live at 60–120 fps on a single full-screen WebGL 1 triangle.

---

## 1. Single Full-Screen Triangle Setup

Skip 2-triangle quads and index buffers. One oversized clip-space triangle `[-1,-1, 3,-1, -1,3]` covers the entire viewport with zero seam along the diagonal:

```js
const gl = cv.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'high-performance' });
const VS = `
  attribute vec2 p;
  varying vec2 v;
  void main() {
    v = vec2(p.x * 0.5 + 0.5, 0.5 - p.y * 0.5);
    gl_Position = vec4(p, 0.0, 1.0);
  }
`;
```

Bind textures with `CLAMP_TO_EDGE` + `LINEAR` (required for non-power-of-two textures in WebGL 1) and initialize a 1×1 blank texture filled with the page's ground colour (e.g., `new Uint8Array([244, 233, 207])`) so unbound samplers never read black.

---

## 2. Multi-Switch Fragment Shader (Zero Ghosting, Any Combination)

Each interactive switch has an eased float weight `w[i]` from `0.0` (ON / default) to `1.0` (OFF), animated at rate `7/s` turning off and `9/s` turning on.

There are **three physical categories of switch**, and mixing them correctly is the secret to photorealism:

1. **Physical Geometry Swaps (`mix` + feathered spatial mask `dbox`):**
   - Example: *Fresh bread gone* (`v3`) and *Front door closed* (`v4`).
   - On an overview/dollhouse shot where both door and interior shelves coexist, restrict the door swap to its bounding rectangle `dbox = [x0, y0, x1, y1]` (feathered by `±0.006` UV) and apply the shelf swap strictly outside `dbox`. On the front-door close-up, set `dbox = [-1, -1, 2, 2]` so the door swap covers the full frame.
2. **Ambient Room Lighting + Anti-Ghosting `lx` Pass (`v0` + `lx`):**
   - Example: *Lights off* (`v0`).
   - If the user turns **both** Lights OFF and Fresh bread OFF, naively mixing `v0` (dark room *with* bread) over `v3` (bright room *without* bread) creates faint ghostly bread!
   - **Solution:** Compute the local physical-swap factor `k = max(w[3]*(1-D), w[4]*D)`. When `w[0] > 0`, first blend the dark photo `v0` toward the combined dark-empty photo `lx` by `k`, and THEN blend `q` toward that result by `w[0]`.
3. **Independent Additive/Emissive Light Sources (Multiplicative Ratio):**
   - Example: *Ovens off* (`v1`) and *Street lamps off* (`v2`).
   - Because light adds linearly on dark or bright rooms alike, compute each source's local luminance ratio relative to the base photo with an epsilon floor (`+0.012`) to prevent division blow-up in deep shadows:
     ```glsl
     vec3 ratio(sampler2D t, vec2 u, vec3 b, float k) {
       return mix(vec3(1.0), (texture2D(t, u).rgb + 0.012) / (b + 0.012), k);
     }
     ```
   - Multiply all independent light ratios together into `m`, then apply `clamp((q + 0.012) * m - 0.012, 0.0, 1.0)`. Result: turning room lights off leaves the deck ovens glowing realistically in the dark!

### Complete Fragment Shader
```glsl
precision highp float;
varying vec2 v;
uniform vec4 cam;   // (sx, sy, cx, cy) in 16:9 core space
uniform vec4 core;  // (x0, y0, w, h) of 16:9 core inside the still photo
uniform float S;    // 0 = film only, 1 = sharp still only (0.2s settle)
uniform float dim;  // 0..1 night-tint multiplier while walking with lights off
uniform float ab;   // fractional frame mix between fa and fb
uniform float w[5]; // [light, glowA, glowB, propSwap, doorSwap]
uniform sampler2D base, fa, fb, v0, v1, v2, v3, v4, lx;
uniform vec4 dbox;  // [x0, y0, x1, y1] feathered spatial mask for doorSwap

vec3 ratio(sampler2D t, vec2 u, vec3 b, float k) {
  return mix(vec3(1.0), (texture2D(t, u).rgb + 0.012) / (b + 0.012), k);
}

void main() {
  vec2 c = (v - 0.5) * cam.xy + cam.zw;
  vec3 o = vec3(0.0);

  if (S > 0.0) {
    vec2 u = c * core.zw + core.xy;
    vec3 b = texture2D(base, u).rgb;
    vec3 q = b;
    float k = 0.0;

    vec2 e = smoothstep(dbox.xy - 0.006, dbox.xy + 0.006, u)
           * (1.0 - smoothstep(dbox.zw - 0.006, dbox.zw + 0.006, u));
    float D = e.x * e.y;

    if (w[3] > 0.0) { k = w[3] * (1.0 - D); q = mix(q, texture2D(v3, u).rgb, k); }
    if (w[4] > 0.0) { k = max(k, w[4] * D); q = mix(q, texture2D(v4, u).rgb, w[4] * D); }

    if (w[0] > 0.0) {
      vec3 l = texture2D(v0, u).rgb;
      if (k > 0.0) l = mix(l, texture2D(lx, u).rgb, k);
      q = mix(q, l, w[0]);
    }

    vec3 m = vec3(1.0);
    if (w[1] > 0.0) m *= ratio(v1, u, b, w[1]);
    if (w[2] > 0.0) m *= ratio(v2, u, b, w[2]);
    o = clamp((q + 0.012) * m - 0.012, 0.0, 1.0);
  }

  if (S < 1.0) {
    vec3 f = mix(texture2D(fa, c).rgb, texture2D(fb, c).rgb, ab);
    // Carry darkness from room to room while walking with ambient lights off
    f *= mix(vec3(1.0), vec3(0.42, 0.50, 0.66), dim);
    o = mix(f, o, S);
  }

  // Seamless paper/ground edge fade outside model frame (replace vec3 with ground RGB)
  vec2 g = max(-c, c - 1.0);
  float z = S < 0.5 || core.z > 0.9 ? max(g.x, g.y) : 0.0;
  o = mix(o, vec3(0.955, 0.910, 0.820), smoothstep(0.0, 0.14, z));

  gl_FragColor = vec4(o, 1.0);
}
```

---

## 3. 21:9 Ultra-Wide Core Coordinates & Drag Look-Around

All pins, walk clips, and camera math live in **16:9 normalized space** (`0..1` horizontal and vertical):

- **Model views (Plan = node 0, Dollhouse = node 1):** Full 16:9 still (`core: [0, 0, 1, 1]`).
  - Shift camera slightly right on desktop (`off: [-0.045, 0]` / `[-0.05, 0]`) so the model clears the left-hand HUD heading and switch card.
  - On narrow/tall windows, shrink `frameW` (`min(cover, W / 0.66)` up to 820px, `W / 0.8` above) so the whole architectural cutaway remains visible without clipping walls.
  - Dragging on model views adds a subtle spring-back tilt (`look.x * 0.06`, `look.y * 0.04`) that returns to `0` on `pointerup`.
- **Eye-level rooms (nodes 2..N):** Shoot at **21:9 (`3840 × 1648`)** with `core: [0.15, 0.04126, 0.70, 0.9175]`.
  - The centre 70% width × 91.75% height matches the 16:9 walk clip's exact end frame.
  - Compute pan bounds automatically from `core` and current viewport ratios (`sx = W / fw`, `sy = H / (fw * 9/16)`):
    ```js
    const mx = Math.max(0, core[0] / core[2] + 0.5 - sx / 2);
    const my = Math.max(0, core[1] / core[3] + 0.5 - sy / 2);
    const cx = 0.5 + ox + clamp(look.x, -mx, mx);
    const cy = 0.5 + oy + clamp(look.y, -my, my);
    ```
  - Pins placed at `x < 0` (e.g., `-0.029`) or `x > 1` (e.g., `1.05`) live naturally in the hidden outer wings and slide into view as the visitor drags or presses `A / D`!
  - Project any normalized `(x, y)` pin into screen pixels with:
    ```js
    const toScreen = (v, x, y) => [((x - v.cx) / v.sx + 0.5) * W, ((y - v.cy) / v.sy + 0.5) * H];
    ```

---

## 4. Idle-Only Texture Uploads (`pump`)

Uploading a 3K `ImageBitmap` via `texImage2D` during a walk causes a 12–25 ms GPU stall. Queue decoded bitmaps into `upq` and upload **one per frame only when standing still** (or when it belongs to the current node):

```js
const upq = [];
function pump(busy) {
  if (!upq.length || (busy && upq[0].n !== near())) return;
  const job = upq.shift();
  job.s.tex = newTex();
  put(job.s.tex, job.b);
  if (job.b.close) job.b.close();
  job.ok();
  dirty = true;
}
```
After the initial hero photo (`node 1 / base`) and fonts are ready, wipe the loader upward (`clip-path: inset(0 0 100% 0)`) and prefetch remaining node photos in small background batches of 3.

---

## 5. Walking Physics, Auto-Snap & Live Minimap

Represent spatial position as a single continuous float `pos ∈ [0, LAST]`, where integers are stops:

- **Click navigation (`go(n)`):**
  1. Ease `look` and switch weights back toward neutral (`prep` up to `0.45s`) before starting the walk clip so transitions never snap abruptly.
  2. Duration: single hop `max(0.9, 3.5 * sqrt(d))`; multi-room trip `min(6.5, 2.1 * d + 0.9)`.
  3. Easing: `mix(quadInOut(t), smoothstep(t), 0.55)` — glides gently off each stop without dragging too long in the middle.
  4. **Physical sanity hook:** If the route crosses a doorway (e.g., between nodes 2 and 3, `pos` crosses `2.5`), automatically switch the door back ON so the visitor never walks through a closed door!
- **Velocity walking (`W/S`, `Up/Down`, Scroll Wheel):**
  - Holding `W`/`S` eases `vel` toward `±0.34 stops/sec`.
  - Wheel adds `clamp(vel + e.deltaY * 0.0011, -0.42, 0.42)` with a short `0.12s` coast timer.
  - On release, `vel *= Math.exp(-dt * 5)`. When within `0.16` of any stop and slowing down (`|vel| < 0.12`), auto-glide into the nearest integer stop (`go(Math.round(pos))`).
- **Animated Minimap (`path` table):**
  - Crop the top-down Plan photo to `[x, y, w, h]` inside a `3:2` card and overlay an SVG (`viewBox="0 0 300 200"`) with a dot + directional view cone.
  - Interpolate `[x, y, heading]` linearly along a short waypoint table `[[pos, x, y, deg], ...]`, and add `look.x * 110` degrees to the cone rotation so turning your head rotates the cone live!
- **Edge-Aware Pop Cards:**
  - Flip card left when `screenX > W * 0.62` (`.left`) and downward when `screenY < H * 0.36` (`.down`).
  - On phones (`W <= 820`), tapping any dot pans `look.tx = pin.x - 0.5` so the subject centers cleanly under its pop card.
