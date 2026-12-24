// Case 7: the state of one result pane in the playground.
// [region reducer]
export type Run = {
  id: string;
  status: "idle" | "streaming" | "done" | "stopped" | "failed" | "broken";
  text: string;
  next: number; // number of the chunk that we expect next
};

export type RunEvent = { runId: string } & (
  | { type: "start" | "stop" | "fail" | "lost" | "resume" }
  | { type: "chunk"; seq: number; text: string }
  | { type: "end"; chunks: number }
);

export const emptyRun: Run = { id: "", status: "idle", text: "", next: 0 };

export function reduceRun(run: Run, event: RunEvent): Run {
  if (event.type === "start")
    return { id: event.runId, status: "streaming", text: "", next: 0 };
  if (event.runId !== run.id) return run; // late event of an old run
  if (run.status === "broken") {
    if (event.type === "resume") return { ...run, status: "streaming" };
    if (event.type === "stop") return { ...run, status: "stopped" };
    if (event.type === "fail") return { ...run, status: "failed" };
    return run;
  }
  if (run.status !== "streaming") return run; // done, stopped, failed
  switch (event.type) {
    case "chunk":
      if (event.seq < run.next) return run; // seen before
      if (event.seq > run.next) return { ...run, status: "broken" }; // gap
      return { ...run, text: run.text + event.text, next: run.next + 1 };
    case "end": {
      const complete = event.chunks === run.next;
      return { ...run, status: complete ? "done" : "broken" };
    }
    case "lost": return { ...run, status: "broken" };
    case "fail": return { ...run, status: "failed" };
    case "stop": return { ...run, status: "stopped" };
    default: return run;
  }
}
// [end reducer]
