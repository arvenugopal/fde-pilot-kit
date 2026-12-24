"""Lab 1: the dataset is reproducible, clean and split without leaks."""

import json
from pathlib import Path

from track31c_pipeline import data
from track31c_pipeline.schema import parse_ticket

HERE = Path(__file__).resolve().parent.parent


def test_generator_is_deterministic():
    assert data.generate() == data.generate()
    assert data.generate(seed=1) != data.generate(seed=2)


def test_build_matches_shipped_files(tmp_path):
    report = data.build(tmp_path)
    assert report["kept"] >= 120
    for split in ("train", "val", "test"):
        assert (tmp_path / f"{split}.jsonl").read_bytes() == \
            (HERE / "data" / f"{split}.jsonl").read_bytes()


def test_no_leaks_and_every_category_in_test(tmp_path):
    report = data.build(tmp_path)
    assert report["leaks"] == 0
    assert len(report["categories"]["test"]) == 6
    assert sum(report["sizes"].values()) == report["kept"]


def test_scrub_pii_masks_each_kind():
    text, found = data.scrub_pii(
        "Call 9123 4567 or +65 8123-4567, mail a.b@example.com, "
        "card 4111 1111 1111 1111, account 123-456789-0.")
    assert "9123" not in text and "example.com" not in text
    assert "4111" not in text and "456789" not in text
    assert found["PHONE"] == 2 and found["EMAIL"] == 1
    assert found["CARD"] == 1 and found["ACCOUNT"] == 1


def test_scrub_keeps_amounts():
    text, found = data.scrub_pii("A fee of SGD 2,400 and SGD 45.")
    assert text == "A fee of SGD 2,400 and SGD 45."
    assert sum(found.values()) == 0


def test_dedupe_uses_normalised_text():
    rows = [{"text": "Lost my card!"}, {"text": "  LOST my card "},
            {"text": "Lost my card today"}]
    kept, removed = data.dedupe(rows)
    assert removed == 1 and len(kept) == 2


def test_split_is_stable_for_the_same_text():
    assert data.split_of("Hello there") == data.split_of(" HELLO there!")


def test_shipped_lines_are_valid_chat_rows():
    for line in data.read_jsonl(HERE / "data" / "train.jsonl"):
        roles = [m["role"] for m in line["messages"]]
        assert roles == ["system", "user", "assistant"]
        assert parse_ticket(line["messages"][2]["content"]) is not None
        assert "@" not in line["messages"][1]["content"]


def test_dataset_card_is_written(tmp_path):
    data.build(tmp_path)
    card = (tmp_path / "dataset_card.md").read_text()
    assert "Leaks between splits: 0" in card
    assert "invented" in card.lower()


def test_round_trip_chat_format():
    row = data.generate()[0]
    back = data.from_chat(json.loads(json.dumps(data.to_chat(row))))
    assert back["ticket"] == row["ticket"]


def test_prompt_completion_format():
    row = data.generate()[0]
    pc = data.to_prompt_completion(row)
    assert set(pc) == {"prompt", "completion"}
    assert parse_ticket(pc["completion"]) == row["ticket"]
