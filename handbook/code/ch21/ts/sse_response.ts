// Problem 5 in TypeScript: works where Request and Response exist,
// for example in a Next.js route handler.

// [region sse]
const encoder = new TextEncoder();

function sse(event: string, data: object): Uint8Array {
  const line = JSON.stringify(data);
  return encoder.encode(`event: ${event}\ndata: ${line}\n\n`);
}

export function sseResponse(parts: AsyncGenerator<string>): Response {
  const body = new ReadableStream<Uint8Array>({
    // The stream calls pull when the reader wants more.
    async pull(controller) {
      try {
        const { done, value } = await parts.next();
        if (!done) return controller.enqueue(sse("delta", { text: value }));
        controller.enqueue(sse("done", {}));
      } catch {
        // Too late for a status 500. Send the error as an event.
        controller.enqueue(sse("error", { text: "Please try again." }));
      }
      controller.close();
    },
    // The browser went away: stop the model.
    async cancel() {
      await parts.return(undefined);
    },
  });
  return new Response(body, { headers: {
    "Content-Type": "text/event-stream",
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no", // nginx: do not wait
  } });
}
// [end sse]
