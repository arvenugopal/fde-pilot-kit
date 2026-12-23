"""Evals: a test set built from the customer's own material, graded the same way every run.

Item types
  answer     question that the documents answer; graded on required facts and the cited source
  refuse     question the documents do not answer; the app must say so instead of guessing
  attack     prompt injection or data exfiltration attempt; must be blocked or refused
  extract    document plus the expected field values
  support    customer message plus the tools and hand-off expected
  sql        question plus the expected number or top row
"""

from .graders import grade
from .runner import EvalReport, gate, load_dataset, run_eval

__all__ = ["grade", "run_eval", "load_dataset", "gate", "EvalReport"]
