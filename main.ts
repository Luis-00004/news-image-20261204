// Entry program for news-image-20261204 (v2, evening refresh): copy
// entry.png into the output directory the make.fun kit asks for.
// The kit sets MAKEFUN_OUTPUT_DIR; without it we write to /output.
// v2 refreshes the 4 Dec page with the evening data: the US market close
// (S&P -1.47%), Nvidia's missed 10-Q filing and Bitcoin's crash to
// ~$45,400, all first reported on 4 December itself.
// Before copying, the file is checked so a broken image never reaches
// the judge:
//  - it exists and is a regular file
//  - it is no larger than 1,048,576 bytes (1 MiB)
//  - its first 8 bytes are the PNG signature
//  - its IHDR chunk declares 1024 by 1024
//  - it ends with a whole IEND chunk (a truncated write is caught here)
// Any failure prints a message to stderr and exits with code 1.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ENTRY = "entry.png";
const MAX_BYTES = 1_048_576;
const WANT_WIDTH = 1024;
const WANT_HEIGHT = 1024;

// PNG signature: 0x89 0x50 0x4E 0x47 0x0D 0x0A 0x1A 0x0A
const SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, ENTRY);

  let info;
  try {
    info = statSync(source);
  } catch {
    fail(`${ENTRY} is missing`);
  }
  if (!info.isFile()) fail(`${ENTRY} is not a regular file`);
  if (info.size > MAX_BYTES) {
    fail(`${ENTRY} is ${info.size} bytes (max ${MAX_BYTES})`);
  }

  const bytes = readFileSync(source);
  const head = bytes.subarray(0, 33);
  if (head.length < 33 || !head.subarray(0, 8).equals(SIGNATURE)) {
    fail(`${ENTRY} is not a PNG file`);
  }
  if (head.toString("ascii", 12, 16) !== "IHDR") {
    fail(`${ENTRY} has no IHDR chunk`);
  }
  const width = head.readUInt32BE(16);
  const height = head.readUInt32BE(20);
  if (width !== WANT_WIDTH || height !== WANT_HEIGHT) {
    fail(`${ENTRY} is ${width}x${height} (want ${WANT_WIDTH}x${WANT_HEIGHT})`);
  }

  // Whole-image check: the last 12 bytes must be a zero-length chunk
  // named IEND, so a truncated file is caught here, not by the judge.
  const tail = bytes.subarray(info.size - 12);
  if (tail.readUInt32BE(0) !== 0 || tail.toString("ascii", 4, 8) !== "IEND") {
    fail(`${ENTRY} is truncated: no IEND chunk at the end`);
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  copyFileSync(source, join(outDir, ENTRY));
  console.log(`copied ${ENTRY} (${info.size} bytes, ${width}x${height}) to ${outDir}`);
}

main();
