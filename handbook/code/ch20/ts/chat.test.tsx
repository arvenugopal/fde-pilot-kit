import assert from "node:assert/strict";
import { afterEach, test } from "node:test";
import { JSDOM } from "jsdom";
import { chatReducer, type Message } from "./chat_state.ts";

const dom = new JSDOM("<!doctype html><div id=root></div>");
Object.assign(globalThis, {
  window: dom.window, document: dom.window.document,
  IS_REACT_ACT_ENVIRONMENT: true,
});
const { act, StrictMode } = await import("react");
const { createRoot } = await import("react-dom/client");
const { Chat } = await import("./Chat.tsx");

const encoder = new TextEncoder();
let stream: ReadableStreamDefaultController<Uint8Array>;
let requests: RequestInit[] = [];
let root: ReturnType<typeof createRoot>;
const box = document.getElementById("root")!;

function open(respond?: () => Response) {
  requests = [];
  globalThis.fetch = async (_url, options) => {
    requests.push(options!);
    if (respond) return respond();
    const body = new ReadableStream<Uint8Array>({
      start(controller) { stream = controller; },
    });
    options!.signal!.addEventListener("abort",
      () => stream.error(new Error("aborted")));
    return new Response(body);
  };
  root = createRoot(box);
  act(() => root.render(<StrictMode><Chat url="/chat" /></StrictMode>));
}
afterEach(() => act(() => root.unmount()));

const pause = () => new Promise((ok) => setTimeout(ok, 5));
const push = (text: string) => act(async () => {
  stream.enqueue(encoder.encode(text));
  await pause();
});
const lines = () => [...box.querySelectorAll("li")]
  .map((item) => item.textContent);
const button = () => box.querySelector("button")!;

async function type(text: string) {
  const input = box.querySelector("input")!;
  const setter = Object.getOwnPropertyDescriptor(
    dom.window.HTMLInputElement.prototype, "value")!.set!;
  await act(async () => {
    setter.call(input, text);
    input.dispatchEvent(new dom.window.Event("input", { bubbles: true }));
  });
}
async function submit(times = 1) {
  await act(async () => {
    for (let n = 0; n < times; n++) {
      box.querySelector("form")!.dispatchEvent(new dom.window.Event(
        "submit", { bubbles: true, cancelable: true }));
    }
    await pause();
  });
}

test("shows tokens while they arrive, once each", async () => {
  open();
  await type("Hi");
  await submit();
  await push('event: token\ndata: "Hel"\n\nevent: tok');
  assert.deepEqual(lines(), ["Hi", "Hel"]);
  assert.equal(button().textContent, "Stop");
  await push('en\ndata: "lo\\n👋"\n\nevent: done\ndata: {}\n\n');
  await act(async () => { stream.close(); await pause(); });
  assert.deepEqual(lines(), ["Hi", "Hello\n👋"]);
  assert.equal(button().textContent, "Send");
  assert.equal(requests[0]!.body, '{"text":"Hi"}');
});

test("a double click sends one request", async () => {
  open();
  await type("Hi");
  await submit(2);
  assert.equal(requests.length, 1);
  assert.deepEqual(lines(), ["Hi", ""]);
});

test("stop keeps the text and marks it as not complete", async () => {
  open();
  await type("Hi");
  await submit();
  await push('event: token\ndata: "Hel"\n\n');
  await act(async () => { button().click(); await pause(); });
  assert.deepEqual(lines(), ["Hi", "Hel (not complete)"]);
  await type("Again");
  await submit();
  assert.equal(requests.length, 2);
});

test("a stream that ends without 'done' is not complete", async () => {
  open();
  await type("Hi");
  await submit();
  await push('event: token\ndata: "Hel"\n\n');
  await act(async () => { stream.close(); await pause(); });
  assert.deepEqual(lines(), ["Hi", "Hel (not complete)"]);
});

test("server error, empty text and leaving the page", async () => {
  open(() => new Response("no", { status: 500 }));
  await type("   ");
  await submit();
  assert.equal(requests.length, 0);
  await type("Hi");
  await submit();
  assert.deepEqual(lines(), ["Hi", " (not complete)"]);
});

test("leaving the page aborts the request", async () => {
  open();
  await type("Hi");
  await submit();
  act(() => root.unmount());
  assert.equal(requests[0]!.signal!.aborted, true);
  root = createRoot(box);
});

test("the reducer is pure and ignores late events", () => {
  const start: Message[] = Object.freeze([]) as never;
  const sent = chatReducer(start, { type: "send", text: "Hi" });
  sent.forEach(Object.freeze);
  Object.freeze(sent);
  const once = chatReducer(sent, { type: "token", text: "a" });
  const twice = chatReducer(sent, { type: "token", text: "a" });
  assert.deepEqual(once, twice);
  const ended = chatReducer(once, { type: "end", status: "done" });
  assert.equal(chatReducer(ended, { type: "token", text: "b" }), ended);
  assert.equal(chatReducer(start, { type: "end", status: "done" }), start);
});
