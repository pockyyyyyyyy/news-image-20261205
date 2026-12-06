// main.ts -- news-image-20261205 entry program.
//
// Verifies entry.png (1024x1024 PNG, at most 1 MiB) and copies it to the
// output directory the grader provides. Standard library only: no network,
// no npm packages, no randomness.
//
// Usage: node main.ts [output-dir]   (default output dir: /output)
import { chmodSync, copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const MAX_BYTES = 1048576;

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = resolve(process.argv[2] ?? "/output");
const out = join(outDir, "entry.png");

if (!existsSync(src)) {
  fail(`entry.png not found next to main.ts (${src})`);
}
const buf = readFileSync(src);

if (buf.length < 33) {
  fail(`entry.png too short (${buf.length} bytes) to be a PNG`);
}
for (let i = 0; i < PNG_SIGNATURE.length; i++) {
  if (buf[i] !== PNG_SIGNATURE[i]) {
    fail("entry.png does not start with the PNG signature");
  }
}
if (buf.toString("ascii", 12, 16) !== "IHDR") {
  fail("entry.png has no IHDR chunk where expected");
}
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  fail(`entry.png is ${width}x${height}, expected 1024x1024`);
}
if (buf.length > MAX_BYTES) {
  fail(`entry.png is ${buf.length} bytes, over the 1 MiB limit`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, out);
chmodSync(out, 0o644);
console.log(
  `copied entry.png (${buf.length} bytes, 1024x1024) to ${out}`,
);
