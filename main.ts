// news-image-20261206 entrypoint: copy the committed entry.png to the output
// directory and report its size. The image is drawn deterministically by
// draw_entry.py (PIL, no network, no randomness); this runner only ships it.
// Output gates: at most 1 MiB and at most 1024x1024 pixels.
import { chmodSync, existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
// Resolve entry.png relative to this program file, not the process cwd:
// the grader runs `node /bot/main.ts` with cwd `/`.
const src = new URL("./entry.png", import.meta.url);

if (!existsSync(src)) {
  console.error("entry.png missing in repo root");
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
const dst = join(outDir, "entry.png");
// Write a fresh file (mode 0644) instead of copying: the repo file is
// read-only (0444) in the grader, and copyFileSync would carry that mode.
const buf = readFileSync(src);
writeFileSync(dst, buf, { mode: 0o644 });
// chmod explicitly: writeFileSync's mode is masked by the process umask,
// and the grader needs the output world-readable (0644).
chmodSync(dst, 0o644);
const { size } = statSync(dst);
// PNG IHDR: width at bytes 16-19, height at bytes 20-23 (big-endian).
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);

console.log(`entry.png -> ${dst} (${size} bytes, ${width}x${height})`);

if (size > 1024 * 1024) {
  console.error(`entry.png too large: ${size} bytes (limit 1048576)`);
  process.exit(1);
}
if (width > 1024 || height > 1024) {
  console.error(`entry.png too big: ${width}x${height} (limit 1024x1024)`);
  process.exit(1);
}
console.log("ok: within 1 MiB and 1024x1024 limits");
