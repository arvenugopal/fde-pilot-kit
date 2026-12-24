"""Lab 4: the model card. One page that says what the model is for."""

from __future__ import annotations


def model_card(version: str, log: dict, base: dict, tuned: dict,
               report: dict, data_report: dict) -> str:
    keys = ["json_valid", "category_macro_f1", "priority_exact",
            "product_exact", "all_fields_exact"]
    lines = [
        f"# Model card: ticket-tagger {version}", "",
        "**Task.** Turn one bank customer message into a JSON ticket:",
        "category, priority, product, summary.", "",
        "**Intended use.** Pre-fill a ticket for a human agent to check.",
        "**Not for.** Automatic replies, credit decisions, or any",
        "decision about a customer without a person.", "",
        f"**Training.** LoRA-style adapter, rank {log['params']['rank']},"
        f" alpha {log['params']['alpha']}, seed {log['params']['seed']}."
        f" Best epoch {log['best_epoch']} of {log['stopped_epoch']}"
        " (early stopping).",
        f"Trainable parameters: {log['trainable_params']} of "
        f"{log['full_params']}.", "",
        f"**Data.** bank-tickets-v1, {data_report['kept']} invented rows,"
        f" test split {data_report['sizes']['test']} rows.", "",
        "| Metric (test) | Base | Tuned |", "|---|---|---|",
    ]
    for k in keys:
        lines.append(f"| {k} | {base[k]:.3f} | {tuned[k]:.3f} |")
    lines += [
        "", f"**Rows that got worse:** {', '.join(report['worse']) or '-'}",
        "", "**Known limits.** Small invented data. The summary is built",
        "from two fields, not written. Retest before any real use.",
        "", "**Owner.** The team that runs the support desk.", ""]
    return "\n".join(lines)
