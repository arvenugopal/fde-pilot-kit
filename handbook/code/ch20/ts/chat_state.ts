// [region state]
export type Message = {
  role: "user" | "assistant";
  text: string;
  status: "streaming" | "done" | "failed";
};
export type Action =
  | { type: "send"; text: string }
  | { type: "token"; text: string }
  | { type: "end"; status: "done" | "failed" };

/** Pure: never changes the old list. React may call it twice. */
export function chatReducer(list: Message[], action: Action): Message[] {
  if (action.type === "send") {
    return [...list,
      { role: "user", text: action.text, status: "done" },
      { role: "assistant", text: "", status: "streaming" }];
  }
  const last = list.at(-1);
  if (last?.status !== "streaming") return list; // late or doubled event
  const changed = action.type === "token"
    ? { ...last, text: last.text + action.text }
    : { ...last, status: action.status };
  return [...list.slice(0, -1), changed];
}
// [end state]
