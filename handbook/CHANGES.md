# Changes made in this edition

The CC BY-NC-SA 4.0 licence asks that changes to the original are marked. This file lists them.

**Original:** The Forward Deployed Engineer Interview Handbook by Lilyan Aldimashki,
https://github.com/lilyanAhmetoglu/fde-interview-handbook, commit `a50d8dd` (23 December 2026).
**This edition:** enhanced and polished for the community by Venugopal A.R., 24 December 2026.

## Original chapters (`chapters/01-*.md` to `29-*.md`, `19b`, `A`, `B`)

- One box added to each chapter, right after its first paragraph, marked
  `::: {.added title="Start here"}` and printed as "Added in this edition". It holds plain words, reading
  time, the first command to run from the chapter's code folder, the output to expect and links to new chapters.
- No other text in these chapters was changed.

## Original code (`code/`, MIT)

- `code/chB/check_glossary.py`: skips boxes, so the added Start here box does not count as a glossary entry.
- `code/ch25/out/`: the four output files the take-home chapter prints are now included. They are generated
  by `python3 -m council eval` and `python3 -m council run E-2027-005 / E-2027-007` and checked by
  `tests/test_ch25_printed_output.py`. The original repository ignores this folder.
- No other code was changed.

## Original build (`build/`, MIT; art and diagrams CC BY-NC-SA 4.0)

- `build/build.py`: a new box type `added`, the edition title, the output file name, and no attempt to render
  new diagrams when Mermaid is not installed.
- `build/book.css`: a style for the added boxes and the edition page.
- `build/book.json`: nine parts and two appendices, with the new chapters in place.
- `build/front.html`, `build/back.html`: edition title, credits and licence on the cover pages.
- New: `build/site.py` (website), `build/deck.py` (overview deck), `build/test_original_code.sh` (test runner).
- `build/art/` and `build/mmd/` (cover art and rendered diagrams) are unchanged.

## New in this edition

- 24 chapters: `00`, `00b`, `10a` to `10d`, `12a` to `12h`, `13a`, `14a` to `14c`, `24a`, `30a`, `31a` to `31d`.
- 24 lab folders in `labs/` (MIT), with `labs/conftest.py`.
- `requirements.txt`, `pytest.ini`, `README.md`, this file, the overview deck in `deck/` and the PDF.
- The chapters are ordered in nine parts instead of six. Chapter numbers in the PDF follow the new order;
  references between original chapters are renumbered by the build, as in the original.
