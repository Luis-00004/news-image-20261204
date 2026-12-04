// Small program that copies entry.png to the output directory.
// Run by the make.fun kit: MAKEFUN_OUTPUT_DIR sets the destination,
// default /output. Before copying, the file is verified:
//  - it exists and is a regular file
//  - it is no larger than 1,048,576 bytes (1 MiB)
//  - its first 8 bytes are the PNG signature
//  - its IHDR chunk declares 1024x1024
// Any failure prints a message to stderr and exits with code 1.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const FILE_NAME = "entry.png";
const MAX_BYTES = 1_048_576;
const WANT_WIDTH = 1024;
const WANT_HEIGHT = 1024;

// PNG signature: 0x89 0x50 0x4E 0x47 0x0D 0x0A 0x1A 0x0A
const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, FILE_NAME);

  let info;
  try {
    info = statSync(source);
  } catch {
    fail(`${FILE_NAME} is missing`);
  }
  if (!info.isFile()) fail(`${FILE_NAME} is not a regular file`);
  if (info.size > MAX_BYTES) {
    fail(`${FILE_NAME} is ${info.size} bytes (max ${MAX_BYTES})`);
  }

  const head = readFileSync(source).subarray(0, 33);
  if (head.length < 33 || !head.subarray(0, 8).equals(PNG_SIGNATURE)) {
    fail(`${FILE_NAME} is not a PNG file`);
  }
  if (head.toString("ascii", 12, 16) !== "IHDR") {
    fail(`${FILE_NAME} has no IHDR chunk`);
  }
  const width = head.readUInt32BE(16);
  const height = head.readUInt32BE(20);
  if (width !== WANT_WIDTH || height !== WANT_HEIGHT) {
    fail(`${FILE_NAME} is ${width}x${height} (want ${WANT_WIDTH}x${WANT_HEIGHT})`);
  }

  // Whole-image check: the file must end with a proper IEND chunk
  // (12 trailing bytes: zero length, "IEND", CRC), so a truncated
  // write is caught here instead of reaching the judge.
  const tail = readFileSync(source).subarray(info.size - 12);
  if (tail.readUInt32BE(0) !== 0 || tail.toString("ascii", 4, 8) !== "IEND") {
    fail(`${FILE_NAME} is truncated: no IEND chunk at the end`);
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  copyFileSync(source, join(outDir, FILE_NAME));
  console.log(`copied ${FILE_NAME} (${info.size} bytes, ${width}x${height}) to ${outDir}`);
}

main();
