// CAPY CATCH — entry program for "The agent builds a game from one prompt".
//
// The entry itself is a post on X: a short video of an agent building the
// tiny browser game in game.html from a single prompt. This program's one
// job is to hand the judges that post's address. It reads POST.json from
// the repository root, checks the address is a well-formed X post URL, and
// writes an identical copy into the output directory the harness names
// with MAKEFUN_OUTPUT_DIR (falling back to ./out for a plain local run).
//
// The output directory may be a mount point, so it is never removed or
// renamed: the directory is created if missing, and the file inside it is
// written in place. Only Node's standard library is used, and nothing here
// touches the network.

import { mkdir, readFile, stat, writeFile } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const repoRoot = resolve(dirname(fileURLToPath(import.meta.url)));
const outputDir = process.env.MAKEFUN_OUTPUT_DIR
  ? resolve(process.env.MAKEFUN_OUTPUT_DIR)
  : join(repoRoot, "out");

interface PostFile {
  url: string;
}

function parsePost(raw: string): PostFile {
  let data: unknown;
  try {
    data = JSON.parse(raw);
  } catch {
    throw new Error("POST.json is not valid JSON");
  }
  if (typeof data !== "object" || data === null || !("url" in data)) {
    throw new Error("POST.json must be an object with a url field");
  }
  const url = (data as { url: unknown }).url;
  if (typeof url !== "string" || url.length === 0) {
    throw new Error("POST.json url must be a non-empty string");
  }
  const parsed = new URL(url);
  const hostOk = parsed.hostname === "x.com" || parsed.hostname === "twitter.com";
  const pathOk = /^\/[^/]+\/status\/\d+$/.test(parsed.pathname);
  if (parsed.protocol !== "https:" || !hostOk || !pathOk) {
    throw new Error(`POST.json url is not an X post address: ${url}`);
  }
  return { url };
}

async function deliver(): Promise<void> {
  const sourcePath = join(repoRoot, "POST.json");
  const raw = await readFile(sourcePath, "utf8");
  const post = parsePost(raw);

  await mkdir(outputDir, { recursive: true });
  const targetPath = join(outputDir, "POST.json");
  const payload = JSON.stringify({ url: post.url }, null, 2) + "\n";
  await writeFile(targetPath, payload, "utf8");

  // Read the delivered file back and compare it with what was intended,
  // so a short or corrupted write is caught here rather than at grading.
  const landed = await readFile(targetPath, "utf8");
  if (landed !== payload) {
    throw new Error("delivered POST.json does not match the intended bytes");
  }
  const info = await stat(targetPath);
  console.log(`delivered POST.json (${info.size} bytes) to ${targetPath}`);
  console.log(`post: ${post.url}`);
}

await deliver();
