# WebCodecs Frame-Sequence Engine

Why never use `<video>.currentTime` for scroll-scrubbed or interactive-walk hero films? Because keyframe GOP seeking on H.264/HEVC causes 80–300 ms stalls, backward-scrub freezing, and dropped frames.

Instead, fetch each compact MP4 **once**, demux and decode every frame inside an inline Blob Web Worker using **MP4Box.js 0.5.2 + WebCodecs `VideoDecoder` + `OffscreenCanvas`**, store compact JPEG blobs in RAM, and promote only a sliding window around the playhead into GPU-ready `ImageBitmap`s (or reusable WebGL textures).

---

## 1. Inline Blob Worker (Production Pattern)

This exact worker pattern works identically across all three grammars (2D Canvas and WebGL 1). It supports H.264 (`avcC`), HEVC (`hvcC`), AV1 (`av1C`), and VP9 (`vpcC`), throttles decode backpressure so mobile browsers never OOM, and sorts frames by presentation timestamp (`cts`) so B-frames never appear out of order.

```js
const WORK = `onmessage = async e => {
  const { url, W, H, quality = 0.88 } = e.data;
  try {
    importScripts('https://unpkg.com/mp4box@0.5.2/dist/mp4box.all.min.js');
    const buf = await (await fetch(url)).arrayBuffer();
    buf.fileStart = 0;

    const f = MP4Box.createFile();
    let tr, desc;
    const sm = [];

    f.onReady = info => {
      tr = info.videoTracks[0];
      const entry = f.getTrackById(tr.id).mdia.minf.stbl.stsd.entries[0];
      const box = entry.avcC || entry.hvcC || entry.av1C || entry.vpcC;
      if (box) {
        const s = new DataStream(undefined, 0, DataStream.BIG_ENDIAN);
        box.write(s);
        // Strip the 8-byte MP4 box header (size + fourcc) for WebCodecs description
        desc = new Uint8Array(s.buffer, 8);
      }
      f.setExtractionOptions(tr.id, null, { nbSamples: 1e5 });
      f.start();
    };
    f.onSamples = (_id, _user, samples) => sm.push(...samples);
    f.appendBuffer(buf);
    f.flush();

    // Map presentation timestamp (microseconds) -> sequential display index
    const cts = sm.map(s => s.cts).sort((a, b) => a - b);
    const ix = new Map(cts.map((c, i) => [Math.round(c * 1e6 / sm[0].timescale), i]));
    postMessage({ n: sm.length });

    const cv = new OffscreenCanvas(W, H);
    const x = cv.getContext('2d', { alpha: false });
    x.imageSmoothingQuality = 'high';

    let chain = Promise.resolve();
    let pend = 0;

    const decoder = new VideoDecoder({
      output: frame => {
        pend++;
        const i = ix.get(frame.timestamp);
        chain = chain.then(async () => {
          x.drawImage(frame, 0, 0, W, H);
          frame.close();
          const blob = await cv.convertToBlob({ type: 'image/jpeg', quality });
          postMessage({ i, blob });
          pend--;
        });
      },
      error: err => postMessage({ err: '' + err })
    });

    decoder.configure({
      codec: tr.codec,
      codedWidth: tr.video.width,
      codedHeight: tr.video.height,
      ...(desc ? { description: desc } : {})
    });

    for (const s of sm) {
      // Backpressure guard: prevent GPU VideoFrame buildup on mobile
      while (pend > 6 || decoder.decodeQueueSize > 8) {
        await new Promise(r => setTimeout(r, 4));
      }
      decoder.decode(new EncodedVideoChunk({
        type: s.is_sync ? 'key' : 'delta',
        timestamp: Math.round(s.cts * 1e6 / s.timescale),
        duration: Math.round(s.duration * 1e6 / s.timescale),
        data: s.data
      }));
    }

    await decoder.flush();
    await chain;
    postMessage({ done: 1 });
  } catch (err) {
    postMessage({ err: '' + err });
  }
};`;
```

### Resolution & Quality Targets
- **Landscape desktop:** `1600 × 900`, JPEG quality `0.87–0.90` (sharp on HiDPI while staying fast to re-decode).
- **Small landscape / narrow screens:** `1120 × 630` or `960 × 540`.
- **Dedicated 9:16 portrait clips:** `720 × 1280`, JPEG quality `0.88`.
- **Concurrency cap:** Run **at most 2 workers simultaneously** (`running >= 2`). Terminate each worker immediately on `done || err` so its decoded buffers are reclaimed.
- **Priority queue (multi-clip tours):** Maintain an `order` array starting from the first likely move (`[1, 2, 3, 4, 5, 0]`). When the user clicks a distant destination, `prio(clipIdx)` moves needed clips to the front of `order`.

---

## 2. Feature Detection & Instant First Paint

Always gate the film cleanly and paint a sharp keyframe still immediately while clips decode in the background:

```js
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const canFilm = !calm.matches && 'VideoDecoder' in window && 'OffscreenCanvas' in window;
```

- **First paint:** Load Still 0 immediately (with `crossOrigin = 'anonymous'` if drawing to WebGL or reading pixels). Start clip workers right after Still 0 arrives (or after a `600ms` safety timeout) so hero LCP never competes with multi-megabyte MP4 downloads.
- **Graceful fallback when `!canFilm`:**
  - *Grammar A (Tour):* Skip workers completely; cut directly between high-res node stills (`sharp = 1`). All switches, pins, drag look-around, and cart remain 100% live.
  - *Grammar B (Monochrome Scroll):* Snap scroll position `p` to nearest whole scene (`Math.round(where(s))`) and draw the 3 cropped stills; disable blur/slide on text.
  - *Grammar C (Two-Tone Pour):* Do **not** add `.scrub` to `<html>`. The semantic `<section class="beat">` panels naturally stack at `min-height: 100vh` with their `<img>` keyframe stills intact.

---

## 3. Main-Thread Frame Caches & Prefetch

### Pattern 3A — Bounded LRU `ImageBitmap` Cache (Multi-Clip 2D Canvas or WebGL)
Holding 300+ uncompressed `ImageBitmap`s in GPU memory crashes mobile Safari/Chrome. Keep only `40–44` bitmaps live and close evicted ones explicitly:

```js
const bmp = new Map();
const MAX_BMP = 44;

function want(segIdx, frameIdx) {
  const S = segs[segIdx];
  if (!S || frameIdx == null || !S.fr[frameIdx]) return null;
  const k = segIdx + ':' + frameIdx;
  if (bmp.has(k)) {
    const entry = bmp.get(k);
    bmp.delete(k);
    bmp.set(k, entry); // refresh LRU position
    return entry.b;
  }
  const entry = { b: null };
  bmp.set(k, entry);
  createImageBitmap(S.fr[frameIdx]).then(b => {
    if (bmp.get(k) === entry) { entry.b = b; dirty = true; }
    else b.close(); // evicted before decode finished
  }).catch(() => bmp.delete(k));

  while (bmp.size > MAX_BMP) {
    const [oldestKey, oldestVal] = bmp.entries().next().value;
    bmp.delete(oldestKey);
    if (oldestVal.b) oldestVal.b.close();
  }
  return null;
}
```

**Directional Prefetch:** On every draw frame, request `6–7` frames ahead in `dir` (`+1` scrolling down/forward, `-1` scrolling up/back):
```js
for (let k = 1; k < 7; k++) {
  want(clipIdx, S.ix[clamp((dir > 0 ? b : a) + k * dir, 0, maxIdx)]);
}
```
If the exact frame isn't ready yet, search outward (`±1..±12` frames) for the nearest ready bitmap so the canvas never flashes blank.

### Pattern 3B — 6-Texture WebGL Ring Buffer (Grammar A)
Upload each needed `ImageBitmap` once into a 6-slot LRU WebGL texture pool so `texImage2D` never repeats on consecutive 120 Hz frames:

```js
const ring = Array.from({ length: 6 }, () => ({ k: '', t: newTex(), u: 0 }));
let tick = 0;

function ftex(segIdx, frameIdx) {
  const k = segIdx + ':' + frameIdx;
  let slot = ring.find(r => r.k === k);
  if (!slot) {
    const bitmap = want(segIdx, frameIdx);
    if (!bitmap) return null;
    slot = ring.reduce((oldest, cur) => (cur.u < oldest.u ? cur : oldest));
    put(slot.t, bitmap);
    slot.k = k;
  }
  slot.u = ++tick;
  return slot.t;
}
```

### Pattern 3C — Single Short Clip `Image` Array (Grammar C, ~150–200 frames)
When the entire hero is **one** short clip (`<= 200` frames at `1600×900` / `960×540`), turning each JPEG blob into an `Image` via `URL.createObjectURL(m.blob)` gives instant random access with minimal code. Remember to still hold Still 0 as `imgs[0]` until frame 0 decodes, and search `nearest(Math.round(cur))` while decoding streams in.

---

## 4. Eliminating Flicker, Hitches & Clip Seams

1. **Drop defective frames via `skip` (Grammar B):**
   Run `python scripts/analyze_clip.py clip.mp4 --mode skip` to build `SET.skip[i]`. Filter the clip's index list once `m.n` arrives:
   ```js
   s.ix = [...Array(m.n).keys()].filter(k => !SET.skip[i].includes(k));
   ```
   This removes frame 0's colour tint jump and every periodic duplicate/frozen frame.
2. **Fractional frame blending (120 Hz slow-scrub polish):**
   ```js
   // 2D Canvas: draw floor(x), then ceil(x) at fractional alpha
   cx.globalAlpha = 1;
   cx.drawImage(frameA, v.x, v.y, v.w, v.h);
   if (frac > 0.02 && frameB !== frameA) {
     cx.globalAlpha = frac;
     cx.drawImage(frameB, v.x, v.y, v.w, v.h);
     cx.globalAlpha = 1;
   }
   ```
   (In WebGL, bind `fa` and `fb` and run `mix(texture2D(fa, c).rgb, texture2D(fb, c).rgb, ab)` in the fragment shader.)
3. **Multi-clip handoff dissolve (`JOIN = 12` frames):**
   AI clips rarely align identically across two separate generations. Overlay the **last kept frame** of clip `i - 1` across the first `12` kept frames of clip `i`:
   ```js
   // Pre-warm both sides whenever playhead is within 0.3 of any boundary j
   for (let j = 1; j < LAST; j++) {
     if (Math.abs(p - j) < 0.3) {
       const prev = segs[j - 1];
       want(j - 1, prev.ix[prev.ix.length - 1]);
       for (let k = 0; k < 4; k++) want(j, segs[j].ix[k]);
     }
   }
   // During draw:
   if (clipIdx > 0 && localFrameX < JOIN) {
     const prev = segs[clipIdx - 1];
     const endBmp = want(clipIdx - 1, prev.ix[prev.ix.length - 1]);
     if (endBmp) {
       cx.globalAlpha = 1 - smooth(localFrameX / JOIN);
       cx.drawImage(endBmp, v.x, v.y, v.w, v.h);
       cx.globalAlpha = 1;
     }
   }
   ```
4. **Clip-to-still focus handoff (Grammar A):**
   When a walk finishes arriving at node `r`, ramp uniform `sharp` from `0 → 1` over `0.2s` (`sharp = Math.min(1, sharp + dt * 5)`) ONLY once `stills[r + '/base'].tex` is uploaded. Because the clip's end frame matches the still's `core` crop, it reads like camera autofocus settling rather than a cut.
5. **Never mix stills and clips once clips are decoded (Grammar B):**
   AI stills and AI-encoded MP4s have slightly different colour grading. Use stills only before clips decode (and for reduced motion); once a clip frame exists, stay in clip space continuously.
