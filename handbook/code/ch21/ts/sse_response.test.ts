import assert from "node:assert/strict";
import { test } from "node:test";
import { sseResponse } from "./sse_response.ts";

async function* model(texts: string[], log: string[], fail = false) {
  try {
    for (const text of texts) {
      log.push(text);
      yield text;
    }
    if (fail) throw new Error("secret key 123");
  } finally {
    log.push("closed");
  }
}

test("sends every part and then done", async () => {
  const response = sseResponse(model(["Guten ", "Tag\n\n"], []));
  assert.equal(response.headers.get("content-type"), "text/event-stream");
  assert.equal(response.headers.get("cache-control"), "no-cache");
  assert.equal(
    await response.text(),
    'event: delta\ndata: {"text":"Guten "}\n\n' +
      'event: delta\ndata: {"text":"Tag\\n\\n"}\n\n' +
      "event: done\ndata: {}\n\n",
  );
});

test("an error in the middle becomes an event without details", async () => {
  const text = await sseResponse(model(["a"], [], true)).text();
  assert.match(text, /event: error/);
  assert.doesNotMatch(text, /secret|event: done/);
});

test("closes the model when the reader leaves", async () => {
  const log: string[] = [];
  const reader = sseResponse(model(["a", "b", "c", "d"], log)).body!
    .getReader();
  await reader.read();
  await reader.cancel();
  assert.equal(log.at(-1), "closed");
  assert.ok(!log.includes("d"));
});
