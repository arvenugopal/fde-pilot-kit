import { test } from "node:test";
import assert from "node:assert/strict";
import { emptyRun, reduceRun } from "./runReducer.ts";
import type { Run, RunEvent } from "./runReducer.ts";

const play = (events: RunEvent[], from: Run = emptyRun): Run =>
  events.reduce(reduceRun, from);
const start = (runId: string): RunEvent => ({ type: "start", runId });
const chunk = (runId: string, seq: number, text: string): RunEvent =>
  ({ type: "chunk", runId, seq, text });

test("normal run", () => {
  const run = play([start("a"), chunk("a", 0, "Grüße "),
    chunk("a", 1, "👋"), { type: "end", runId: "a", chunks: 2 }]);
  assert.equal(run.status, "done");
  assert.equal(run.text, "Grüße 👋");
});
test("duplicate chunk is ignored", () => {
  const run = play([start("a"), chunk("a", 0, "x"), chunk("a", 0, "x"),
    chunk("a", 1, "y")]);
  assert.equal(run.text, "xy");
});
test("gap leads to broken, resume repairs it", () => {
  let run = play([start("a"), chunk("a", 0, "x"), chunk("a", 2, "z"),
    chunk("a", 3, "w")]);
  assert.equal(run.status, "broken");
  assert.equal(run.next, 1);
  run = play([{ type: "resume", runId: "a" }, chunk("a", 1, "y"),
    chunk("a", 2, "z"), { type: "end", runId: "a", chunks: 3 }], run);
  assert.deepEqual([run.status, run.text], ["done", "xyz"]);
});
test("stop and fail also work while the pane is broken", () => {
  const lost: RunEvent = { type: "lost", runId: "a" };
  const resume: RunEvent = { type: "resume", runId: "a" };
  const stopped = play([start("a"), chunk("a", 0, "x"), lost,
    { type: "stop", runId: "a" }, resume, chunk("a", 1, "y")]);
  assert.deepEqual([stopped.status, stopped.text], ["stopped", "x"]);
  const failed = play([start("a"), lost, { type: "fail", runId: "a" }]);
  assert.equal(failed.status, "failed");
});
test("missing last chunk is noticed at the end", () => {
  const run = play([start("a"), chunk("a", 0, "x"),
    { type: "end", runId: "a", chunks: 2 }]);
  assert.equal(run.status, "broken");
});
test("late events of an old run change nothing", () => {
  const before = play([start("a"), chunk("a", 0, "old"), start("b"),
    chunk("b", 0, "new")]);
  const after = play([chunk("a", 1, "old"), { type: "fail", runId: "a" },
    { type: "end", runId: "a", chunks: 2 }], before);
  assert.equal(after, before);
});
test("nothing arrives after stop", () => {
  const run = play([start("a"), chunk("a", 0, "x"),
    { type: "stop", runId: "a" }, chunk("a", 1, "y"),
    { type: "end", runId: "a", chunks: 2 }, { type: "resume", runId: "a" }]);
  assert.deepEqual([run.status, run.text], ["stopped", "x"]);
});
test("lost connection, empty answer, idle pane", () => {
  assert.equal(play([start("a"), { type: "lost", runId: "a" }]).status,
    "broken");
  assert.equal(play([start("a"), { type: "end", runId: "a", chunks: 0 }])
    .status, "done");
  assert.equal(play([chunk("a", 0, "x")]), emptyRun);
});
