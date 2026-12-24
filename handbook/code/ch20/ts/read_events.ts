// [region read]
export type ServerEvent = { event: string; data: string };

/** Reads server-sent events from the body of a fetch response. */
export async function* readEvents(
  body: ReadableStream<Uint8Array>,
): AsyncGenerator<ServerEvent> {
  const reader = body.getReader();
  const decoder = new TextDecoder(); // remembers half characters
  let buffer = "";
  let event = "message";
  let data: string[] = [];
  try {
    while (true) {
      const { done, value } = await reader.read();
      buffer += decoder.decode(value, { stream: !done });
      // A "\r" at the end may be the first half of "\r\n": keep it.
      const end = buffer.length - (!done && buffer.endsWith("\r") ? 1 : 0);
      const lines = buffer.slice(0, end).split(/\r\n|\r|\n/);
      buffer = (lines.pop() ?? "") + buffer.slice(end);
      for (const line of lines) {
        if (line === "") { // an empty line ends the event
          if (data.length > 0) yield { event, data: data.join("\n") };
          event = "message";
          data = [];
          continue;
        }
        const [, name, text] = /^([^:]*):? ?(.*)$/s.exec(line) ?? [];
        if (name === "data") data.push(text ?? "");
        if (name === "event") event = text || "message";
      }
      if (done) return; // an unfinished event is dropped
    }
  } finally { // also runs when the caller leaves the loop early
    await reader.cancel().catch(() => {});
  }
}
// [end read]
