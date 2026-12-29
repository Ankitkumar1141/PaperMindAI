import test from "node:test";
import assert from "node:assert/strict";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "esbuild";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const formatTsPath = path.resolve(__dirname, "../src/utils/format.ts");
const demoDataTsPath = path.resolve(__dirname, "../src/data/demoData.ts");

async function loadHelpers() {
  const combined = await build({
    stdin: {
      contents: `
        export * from ${JSON.stringify(formatTsPath)};
        export * from ${JSON.stringify(demoDataTsPath)};
      `,
      resolveDir: path.dirname(formatTsPath),
      loader: "ts",
    },
    bundle: true,
    write: false,
    format: "esm",
  });
  return import(
    `data:text/javascript;base64,${Buffer.from(combined.outputFiles[0].text).toString("base64")}`
  );
}

test("formatBytes formats bytes, KB, and MB cleanly", async () => {
  const { formatBytes } = await loadHelpers();
  assert.equal(formatBytes(0), "0 B");
  assert.equal(formatBytes(512), "512 B");
  assert.equal(formatBytes(2048), "2.0 KB");
  assert.equal(formatBytes(15 * 1024 * 1024), "15.0 MB");
});

test("formatDate and formatDateTime handle empty and ISO timestamps", async () => {
  const { formatDate, formatDateTime } = await loadHelpers();
  assert.equal(formatDate(""), "");
  assert.equal(formatDateTime(""), "");
  assert.ok(formatDate("2026-12-10T09:30:00Z").includes("2026"));
  assert.ok(formatDateTime("2026-12-10T09:30:00Z").length > 0);
});

test("demo dataset maintains referential integrity across papers, summaries, comparisons, and gaps", async () => {
  const mod = await loadHelpers();
  const paperIds = new Set(mod.DEMO_PAPERS.map((p) => p.id));
  assert.ok(mod.DEMO_COMPARISONS.length >= 1);
  assert.ok(mod.DEMO_RESEARCH_GAPS.length >= 1);
  assert.ok(mod.DEMO_REPORTS.length >= 1);

  for (const s of mod.DEMO_SUMMARIES) {
    assert.ok(paperIds.has(s.paper_id), `Summary ${s.id} references unknown paper`);
  }
  for (const c of mod.DEMO_COMPARISONS) {
    assert.ok(c.paper_ids.length >= 2);
    for (const pid of c.paper_ids) {
      assert.ok(paperIds.has(pid), `Comparison ${c.id} references unknown paper`);
    }
  }
  assert.equal(mod.searchDemoChunks("nonexistent-xyz-token-12345").length, 0);
});
