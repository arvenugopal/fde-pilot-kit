"""OPTIONAL: a real LoRA run with Hugging Face PEFT on your own machine.

Not part of the tests. Not run in CI. It downloads a 0.5B model
(about 1 GB) and needs:  pip install torch transformers peft
Run from the repo root:
    python3 handbook/labs/10a-lora/on_your_machine_peft.py
"""

import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
MODEL = "Qwen/Qwen2.5-0.5B-Instruct"   # Apache-2.0, 0.49B parameters


def main():
    try:
        import torch
        from peft import LoraConfig, TaskType, get_peft_model
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError:
        print("Install first: pip install torch transformers peft")
        return 1

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL)
    # [region peft]
    config = LoraConfig(task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=16,
                        lora_dropout=0.05, target_modules="all-linear")
    model = get_peft_model(model, config)
    model.print_healthcheck()               # trainable vs total weights
    # [end peft]

    rows = [json.loads(x) for x in open(DATA / "train.jsonl") if x.strip()]
    texts = [tok.apply_chat_template(r["messages"], tokenize=False)
             for r in rows]
    optim = torch.optim.AdamW(model.parameters(), lr=2e-4)
    model.train()
    for epoch in range(3):
        total = 0.0
        for text in texts:
            batch = tok(text, return_tensors="pt")
            out = model(**batch, labels=batch["input_ids"])
            out.loss.backward()
            optim.step()
            optim.zero_grad()
            total += out.loss.item()
        print(f"epoch {epoch + 1}: mean loss {total / len(texts):.3f}")

    model.save_pretrained("lora-adapter")    # only the small A and B
    merged = model.merge_and_unload()        # one model for serving
    merged.save_pretrained("merged-model")
    tok.save_pretrained("merged-model")
    return 0


if __name__ == "__main__":
    sys.exit(main())
