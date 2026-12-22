// Shrinks the images in public/ in place. Run `npm run compress` after adding
// or re-exporting any. PNGs keep every pixel; SVG coordinates are rounded to
// three decimals. A file is only replaced when the result is smaller.
// sharp and svgo come with Astro.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';
import { optimize } from 'svgo';

const pixels = (f) => sharp(f).ensureAlpha().raw().toBuffer();
const files = fs.readdirSync('public', { recursive: true }).map((f) => path.join('public', f));
let before = 0;
let after = 0;
for (const f of files) {
  const ext = path.extname(f);
  if (ext !== '.svg' && ext !== '.png') continue;
  const old = fs.readFileSync(f);
  let best = old;
  if (ext === '.svg') {
    const out = Buffer.from(optimize(old.toString(), { path: f, multipass: true, floatPrecision: 3 }).data);
    if (out.length < best.length) best = out;
  } else {
    const want = await pixels(old);
    for (const palette of [true, false]) {
      for (const adaptiveFiltering of [true, false]) {
        const out = await sharp(old).png({ compressionLevel: 9, palette, adaptiveFiltering, ...(palette && { quality: 100, effort: 10, dither: 0 }) }).toBuffer();
        // A palette holds 256 colors, so check that nothing changed.
        if (out.length < best.length && want.equals(await pixels(out))) best = out;
      }
    }
  }
  before += old.length;
  after += best.length;
  if (best !== old) fs.writeFileSync(f, best);
}
console.log(`${Math.round(before / 1024)} KB -> ${Math.round(after / 1024)} KB`);
