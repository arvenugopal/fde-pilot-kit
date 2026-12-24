import assert from "node:assert/strict";
import { test } from "node:test";
import { readEvents, type ServerEvent } from "./read_events.ts";

// [region test]
/** Cuts the bytes into pieces, as a bad network would. */
function inPieces(text: string, size: number) {
  const bytes = new TextEncoder().encode(text);
  let at = 0;
  return new ReadableStream<Uint8Array>({
    pull(controller) {
      if (at >= bytes.length) return controller.close();
      controller.enqueue(bytes.slice(at, (at += size)));
    },
  });
}

async function all(body: ReadableStream<Uint8Array>) {
  const events: ServerEvent[] = [];
  for await (const event of readEvents(body)) events.push(event);
  return events;
}

test("the size of the pieces does not matter", async () => {
  const text = ": keep-alive\r\n\r\n"
    + "event: token\r\ndata: Grüße \u{1F44B}\r\n\r\n"
    + "data: line 1\r\ndata: line 2\r\n\r\nevent: done\r\ndata: {}\r\n\r\n";
  for (const version of [text, text.replaceAll("\r\n", "\n")]) {
    for (let size = 1; size <= 200; size++) {
      assert.deepEqual(await all(inPieces(version, size)), [
        { event: "token", data: "Grüße \u{1F44B}" },
        { event: "message", data: "line 1\nline 2" },
        { event: "done", data: "{}" },
      ]);
    }
  }
});

test("leaving the loop early closes the connection", async () => {
  let cancelled = false;
  const body = new ReadableStream<Uint8Array>({
    start(c) { c.enqueue(new TextEncoder().encode("data: a\n\n")); },
    cancel() { cancelled = true; },
  });
  for await (const event of readEvents(body)) {
    assert.equal(event.data, "a");
    break;
  }
  assert.ok(cancelled);
});
// [end test]

test("small rules of the format", async () => {
  const cases: [string, ServerEvent[]][] = [
    ["", []],
    ["\n\n\n", []],
    ["data: cut off", []],
    ["data: cut off\n", []],
    ["event: x\nevent:\ndata: a\n\n", [{ event: "message", data: "a" }]],
    ["data: a\n\nevent: done\n\n", [{ event: "message", data: "a" }]],
    ["data:no space\n\n", [{ event: "message", data: "no space" }]],
    ["data:  two\n\n", [{ event: "message", data: " two" }]],
    ["data\n\n", [{ event: "message", data: "" }]],
    ["data: a: b\n\n", [{ event: "message", data: "a: b" }]],
    ["event: x\n\ndata: a\n\n", [{ event: "message", data: "a" }]],
    ["id: 1\nretry: 5\nfoo: x\ndata: a\r\r",
      [{ event: "message", data: "a" }]],
    ["\uFEFFdata: a\n\n", [{ event: "message", data: "a" }]],
    ["data: a\u2028b\n\n", [{ event: "message", data: "a\u2028b" }]],
  ];
  for (const [text, expected] of cases) {
    for (const size of [1, 2, 1000]) {
      assert.deepEqual(await all(inPieces(text, size)), expected, text);
    }
  }
});

test("a network error reaches the caller", async () => {
  const body = new ReadableStream<Uint8Array>({
    start(c) { c.error(new Error("connection lost")); },
  });
  await assert.rejects(all(body), /connection lost/);
});
