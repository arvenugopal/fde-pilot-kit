"""A small command line to look inside the RAG service, step by step.

    python3 handbook/labs/31a-production-rag/rag.py ingest
    python3 handbook/labs/31a-production-rag/rag.py chunks leave-policy
    python3 handbook/labs/31a-production-rag/rag.py search "hotel limit"
    python3 handbook/labs/31a-production-rag/rag.py prompt "hotel limit"
    python3 handbook/labs/31a-production-rag/rag.py ask "hotel limit"
    python3 handbook/labs/31a-production-rag/rag.py safety "some text"

Add --groups hr,ops to ask as a user of other groups.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from service.answer import render_prompt  # noqa: E402
from service.config import DEFAULT_CORPUS, Principal, Settings  # noqa: E402
from service.engine import RagService  # noqa: E402
from service.ingest import DocumentStore  # noqa: E402
from service.retrieve import HybridIndex  # noqa: E402
from service.safety import mask_pii, screen  # noqa: E402


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["ingest", "chunks", "search",
                                        "prompt", "ask", "safety"])
    ap.add_argument("text", nargs="?", default="")
    ap.add_argument("--groups", default="staff")
    ap.add_argument("--k", type=int, default=5)
    args = ap.parse_args(argv)
    groups = frozenset(args.groups.split(",")) | {"all"}
    store = DocumentStore()
    report = store.sync(DEFAULT_CORPUS)
    if args.command == "ingest":
        chunks = store.all_chunks()
        print(f"documents {len(store.docs)}, chunks {len(chunks)}, "
              f"failed {len(report.failed)}")
        print(f"index version {store.version()}")
        for doc_id, doc in sorted(store.docs.items()):
            print(f"  {doc_id:<20} acl={','.join(sorted(doc.acl)):<12} "
                  f"chunks={len(store.chunks[doc_id])} "
                  f"hash={doc.doc_hash[:10]}")
        again = store.sync(DEFAULT_CORPUS)
        print(f"second sync: unchanged {len(again.unchanged)}, "
              f"added {len(again.added)}, changed {len(again.changed)}")
    elif args.command == "chunks":
        for c in store.chunks[args.text]:
            print(f"{c.chunk_id:<16} {c.text[:58]}")
    elif args.command == "search":
        index = HybridIndex(store.all_chunks())
        for h in index.search(args.text, groups, args.k):
            print(f"{h.chunk.chunk_id:<22} fused={h.fused:.4f} "
                  f"support={h.support:.2f}")
    elif args.command == "prompt":
        index = HybridIndex(store.all_chunks())
        print(render_prompt(args.text, index.search(args.text, groups, 2)),
              end="")
    elif args.command == "ask":
        env = {"RAG_API_KEYS": json.dumps({"cli-key-000000000001": {}}),
               "RAG_LOG_LEVEL": "WARNING"}
        svc = RagService(Settings.from_env(env))
        svc.reindex()
        logging.getLogger("rag").setLevel(logging.WARNING)
        out = svc.ask(args.text, Principal("cli", groups), args.k)
        print(json.dumps({k: out[k] for k in ("answer", "refused", "reason",
                                              "citations")}, indent=2))
    elif args.command == "safety":
        print("masked :", mask_pii(args.text))
        print("screen :", screen(args.text) or "clean")


if __name__ == "__main__":
    main()
