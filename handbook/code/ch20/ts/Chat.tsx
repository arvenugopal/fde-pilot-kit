// [region chat]
import { type FormEvent, useEffect, useReducer, useRef, useState }
  from "react";
import { chatReducer } from "./chat_state.ts";
import { readEvents } from "./read_events.ts";

export function Chat({ url }: { url: string }) {
  const [messages, dispatch] = useReducer(chatReducer, []);
  const [draft, setDraft] = useState("");
  const running = useRef<AbortController | null>(null);
  const busy = messages.at(-1)?.status === "streaming";

  // Close the connection when the user leaves the page.
  useEffect(() => () => running.current?.abort(), []);

  async function send(event: FormEvent) {
    event.preventDefault();
    const text = draft.trim();
    if (!text || running.current) return; // the ref changes at once
    const controller = new AbortController();
    running.current = controller;
    setDraft("");
    dispatch({ type: "send", text });
    let status: "done" | "failed" = "failed";
    try {
      const response = await fetch(url, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ text }),
        signal: controller.signal,
      });
      if (!response.ok || !response.body) throw new Error("bad answer");
      for await (const { event, data } of readEvents(response.body)) {
        if (event === "token") {
          dispatch({ type: "token", text: JSON.parse(data) });
        }
        if (event === "done") status = "done";
      }
    } catch { /* stopped by the user or network error: "failed" */ }
    running.current = null;
    dispatch({ type: "end", status });
  }

  return (
    <form onSubmit={send}>
      <ol aria-live="polite">
        {messages.map((message, index) => (
          <li key={index} data-role={message.role}>
            {message.text}
            {message.status === "failed" && " (not complete)"}
          </li>
        ))}
      </ol>
      <input aria-label="Message" value={draft}
        onChange={(change) => setDraft(change.target.value)} />
      {busy
        ? <button type="button"
            onClick={() => running.current?.abort()}>Stop</button>
        : <button type="submit">Send</button>}
    </form>
  );
}
// [end chat]
