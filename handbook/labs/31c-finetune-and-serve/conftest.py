"""Test helpers for Track 3.

Other tracks also have a package folder. To keep them apart in one
pytest run, we load pipeline/ under the unique name track31c_pipeline.
Your own code still says `from pipeline import data` (see demo.py).
"""

import importlib.util
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
NAME = "track31c_pipeline"

if NAME not in sys.modules:
    _spec = importlib.util.spec_from_file_location(
        NAME, HERE / "pipeline" / "__init__.py",
        submodule_search_locations=[str(HERE / "pipeline")])
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules[NAME] = _mod
    _spec.loader.exec_module(_mod)


@pytest.fixture(scope="session")
def built(tmp_path_factory):
    """Run Labs 1 to 5 once into a temp folder. Returns the paths."""
    from track31c_pipeline import data, evaluate, quantize, train

    out = tmp_path_factory.mktemp("track31c")
    data.build(out / "data")
    tr, va, te = [data.load_split(out / "data", s)
                  for s in ("train", "val", "test")]
    r = train.train(tr, va, train.TrainConfig(), out)
    cats = {"fraud": 1}
    train.save_model(out / "models" / "v0", r["vocab"], r["w0"],
                     r["bias"] * 0, {"version": "v0",
                                     "train_categories": cats})
    train.save_model(out / "models" / "v1", r["vocab"], r["merged"],
                     r["bias"], {"version": "v1",
                                 "train_categories": cats})
    quantize.save_int8(out / "models" / "v2", r["vocab"], r["merged"],
                       r["bias"], {"version": "v2",
                                   "train_categories": cats})
    metrics = {v: evaluate.evaluate(
        train.load_model(out / "models" / v, v), te)
        for v in ("v0", "v1", "v2")}
    return {"out": out, "train": tr, "val": va, "test": te,
            "result": r, "metrics": metrics}
