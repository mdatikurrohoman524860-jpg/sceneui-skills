#!/usr/bin/env node
/**
 * verify_build.mjs — Static architecture, WebCodecs, accessibility, and hygiene auditor
 * for single-file HTML builds crafted with cinematic-web-craft.
 *
 * Usage:
 *   node scripts/verify_build.mjs path/to/index.html
 *
 * Exit codes:
 *   0 = All required checks passed (warnings may still be printed)
 *   1 = One or more hard failures found
 *   2 = Usage / file read error
 */

import fs from 'node:fs';
import path from 'node:path';

const target = process.argv[2];
if (!target || target === '--help' || target === '-h') {
  console.log('Usage: node scripts/verify_build.mjs <path/to/index.html>');
  process.exit(target ? 0 : 2);
}

const fullPath = path.resolve(target);
if (!fs.existsSync(fullPath)) {
  console.error(`ERROR: File not found: ${fullPath}`);
  process.exit(2);
}

const html = fs.readFileSync(fullPath, 'utf8');
const sizeKB = (Buffer.byteLength(html, 'utf8') / 1024).toFixed(1);

const results = [];
const check = (level, name, ok, detail) => {
  results.push({ status: ok ? 'PASS' : level, name, detail });
};

// 1. Core standalone document structure
check('FAIL', 'HTML5 doctype', /<!doctype\s+html>/i.test(html), 'Missing <!doctype html>');
check('FAIL', 'Viewport meta', /<meta[^>]+name=["']viewport["']/i.test(html), 'Missing viewport meta tag');
check('WARN', 'Safe-area viewport-fit', /viewport-fit=cover/i.test(html), 'Consider adding viewport-fit=cover for notched phones');
check('FAIL', 'Title & description', /<title>[^<]+<\/title>/i.test(html) && /name=["']description["']/i.test(html), 'Missing <title> or meta description');

// 2. Hosted media URL hygiene (no broken local/localhost or insecure http media URLs)
const badLocalMedia = /(?:src|href|url)\s*[:=]\s*["'](?:file:\/\/|http:\/\/localhost|http:\/\/127\.0\.0\.1)/i.test(html);
check('FAIL', 'No hardcoded local/localhost media URLs', !badLocalMedia, 'Replace local/localhost URLs with CORS-enabled HTTPS CDN URLs');

// 3. Single-file purity (no heavy external JS frameworks)
const extScripts = [...html.matchAll(/<script[^>]+src=["']([^"']+)["']/gi)].map(m => m[1]);
check(
  'WARN',
  'Zero blocking external <script src>',
  extScripts.length === 0,
  `External script tags found (${extScripts.join(', ')}); prefer inline JS + worker-only mp4box`
);

// 4. WebCodecs Worker Engine checks
const usesWebCodecs = /VideoDecoder/.test(html);
if (usesWebCodecs) {
  check(
    'FAIL',
    'WebCodecs feature detection',
    /'VideoDecoder'\s*in\s*window/.test(html) && /'OffscreenCanvas'\s*in\s*window/.test(html),
    "Gate film loading behind `'VideoDecoder' in window && 'OffscreenCanvas' in window`"
  );
  check(
    'FAIL',
    'VideoFrame disposal (.close())',
    /\.close\(\)/.test(html),
    'Always call frame.close() inside VideoDecoder output callback to prevent GPU OOM'
  );
  check(
    'WARN',
    'Decode backpressure throttling',
    /decodeQueueSize/.test(html),
    'Add decodeQueueSize guard inside decode loop to prevent mobile memory spikes'
  );
  check(
    'WARN',
    'MP4Box inside Blob Worker',
    /mp4box/i.test(html) && /new\s+Worker\s*\(/i.test(html),
    'Demux MP4 inside an inline Blob Worker rather than blocking the main thread'
  );
} else {
  check('WARN', 'WebCodecs engine detected', false, 'No VideoDecoder found — confirm whether this is a static/CSS-only variant');
}

// 5. Anti-pattern: direct <video>.currentTime scrubbing on scroll
const badScrollScrub = /addEventListener\(\s*['"]scroll['"][^)]*currentTime/is.test(html);
check(
  'FAIL',
  'No scroll-linked <video>.currentTime scrub',
  !badScrollScrub,
  'Never scrub <video>.currentTime on scroll; decode frame sequences via WebCodecs'
);

// 6. Motion, Accessibility & Responsive checks
check(
  'FAIL',
  'Reduced-motion support (CSS + JS)',
  /prefers-reduced-motion:\s*reduce/i.test(html),
  'Missing prefers-reduced-motion: reduce handling'
);
check(
  'FAIL',
  'Focus-visible keyboard ring',
  /:focus-visible/.test(html),
  'Add explicit high-contrast :focus-visible outline'
);
const hasCanvas = /<canvas\b/i.test(html);
if (hasCanvas) {
  const canvasAccessible = /<canvas[^>]+aria-label=/i.test(html);
  check('FAIL', 'Accessible <canvas> label', canvasAccessible, 'Add descriptive aria-label (and role="img" if descriptive) on <canvas>');
}
check(
  'WARN',
  'Mobile / tall-screen media query',
  /@media\s*\([^)]*(max-width|max-aspect-ratio)/i.test(html),
  'Missing responsive @media breakpoint for phones/tall screens'
);
check(
  'WARN',
  'Headless QA debug hook (__film / __tour)',
  /window\.__(film|tour|scene)/.test(html),
  'Consider exposing window.__film or window.__tour for automated visual verification'
);

// 7. Report
const fails = results.filter(r => r.status === 'FAIL');
const warns = results.filter(r => r.status === 'WARN');
const passes = results.filter(r => r.status === 'PASS');

console.log(`\n=== cinematic-web-craft Audit: ${path.basename(fullPath)} (${sizeKB} KB) ===`);
for (const r of results) {
  const icon = r.status === 'PASS' ? '[PASS]' : r.status === 'WARN' ? '[WARN]' : '[FAIL]';
  const note = r.status === 'PASS' ? '' : ` — ${r.detail}`;
  console.log(`${icon} ${r.name}${note}`);
}
console.log(`\nSummary: ${passes.length} passed, ${warns.length} warnings, ${fails.length} failed.\n`);

process.exit(fails.length > 0 ? 1 : 0);
