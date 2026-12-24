"""The same schema sent to three APIs. Tested with a fake transport."""
from pydantic import ValidationError

from ch06_structured import Invoice

# [region claude]
def with_claude(client, prompt: str) -> Invoice:
    try:
        msg = client.messages.parse(
            model="claude-sonnet-5-6", max_tokens=4096,
            output_config={"effort": "low"},
            output_format=Invoice,
            messages=[{"role": "user", "content": prompt}])
    except ValidationError as error:         # cut or refused
        raise RuntimeError("no full answer") from error
    if msg.stop_reason != "end_turn":
        raise RuntimeError(f"no full answer: {msg.stop_reason}")
    return msg.parsed_output
# [end claude]


# [region openai]
def with_openai(client, prompt: str) -> Invoice:
    try:
        res = client.responses.parse(
            model="gpt-6.2-sol", reasoning={"effort": "low"},
            input=prompt, text_format=Invoice)
    except ValidationError as error:         # cut in the middle
        raise RuntimeError("no full answer") from error
    if res.status != "completed" or res.output_parsed is None:
        raise RuntimeError(f"no full answer or refusal: {res.status}")
    return res.output_parsed
# [end openai]


# [region gemini]
def with_gemini(client, prompt: str) -> Invoice:
    it = client.interactions.create(
        model="gemini-helium", input=prompt,
        response_format={"type": "text",
                         "mime_type": "application/json",
                         "schema": Invoice.model_json_schema()})
    if it.status != "completed":
        raise RuntimeError(f"no full answer: {it.status}")
    return Invoice.model_validate_json(it.output_text)
# [end gemini]
