// News-image entry runner, v2 — the evening refresh of the 4 December
// page. The repository holds the finished picture as entry.png; this
// little program is what the grader executes. It copies the picture
// into the directory the kit points at, after proving the file is a
// whole, well-formed 1024x1024 PNG under one mebibyte. Anything off
// makes it fail loudly instead of handing the judge a broken image.
// v2's picture carries the evening news v1 missed: the Wall Street
// close, Nvidia's missed 10-Q filing and Bitcoin's crash to ~$45,400.
//
// The checks, in order: the file is there; it is a file, not a
// directory; it fits the size cap; it opens with the PNG magic bytes;
// its IHDR chunk says 1024 by 1024; and it closes with a proper IEND
// chunk, so a truncated write is caught here and not by the judge.

import * as fs from "node:fs";
import * as path from "node:path";
import { fileURLToPath as toPath } from "node:url";

const IMAGE = "entry.png";
const LIMIT = 1048576;
const SIDE = 1024;
const MAGIC = Buffer.from("89504e470d0a1a0a", "hex");

function die(why: string): never {
  console.error(`entry failed: ${why}`);
  process.exit(1);
}

function run(): void {
  const folder = path.dirname(toPath(import.meta.url));
  const file = path.join(folder, IMAGE);

  if (!fs.existsSync(file)) die(`cannot find ${IMAGE}`);
  const stat = fs.statSync(file);
  if (!stat.isFile()) die(`${IMAGE} is not a file`);
  if (stat.size > LIMIT) die(`${IMAGE} is ${stat.size} bytes, over ${LIMIT}`);

  const data = fs.readFileSync(file);
  if (data.length < 33 || !data.subarray(0, 8).equals(MAGIC))
    die(`${IMAGE} does not start with the PNG magic bytes`);
  if (data.toString("latin1", 12, 16) !== "IHDR")
    die(`${IMAGE} has no IHDR chunk`);
  const w = data.readUInt32BE(16);
  const h = data.readUInt32BE(20);
  if (w !== SIDE || h !== SIDE)
    die(`${IMAGE} is ${w}x${h}, want ${SIDE}x${SIDE}`);
  const end = data.subarray(data.length - 12);
  if (end.readUInt32BE(0) !== 0 || end.toString("latin1", 4, 8) !== "IEND")
    die(`${IMAGE} is cut off: the IEND chunk is missing`);

  const dest = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  fs.mkdirSync(dest, { recursive: true });
  fs.copyFileSync(file, path.join(dest, IMAGE));
  console.log(`wrote ${IMAGE} (${stat.size} bytes, ${w}x${h}) into ${dest}`);
}

run();
