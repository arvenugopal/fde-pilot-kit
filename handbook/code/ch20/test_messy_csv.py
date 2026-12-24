from datetime import date
from decimal import Decimal

import pytest

from messy_csv import (number_readings, parse_amount, parse_date,
                       parse_orders, print_report)

HEAD = b"order_id;date;customer;amount\n"


# [region sample]
def make_sample() -> bytes:
    utf8 = """\
order_id;date;customer;amount
4711;01.02.2026;"Müller GmbH;12,50
4712;2026-02-02;Schmidt;1.234,56
4713;03.02.2026;"Bau "Nord" AG";1.500
4714;31/12/2026;"Lang
Zweite Zeile";99,90-
4715;03/04/2026;Weber;15,00
4716;05.02.2026;Koch;12.50
4717;05.02.2026;Koch;zwölf
4712;02.02.2026;Schmidt;1.234,56
4718;06.02.2026;Ott
""".encode("utf-8")
    old = "4719;07.02.2026;Größe & Söhne;5,00 €\n".encode("cp1252")
    return b"\xef\xbb\xbf" + utf8.replace(b"\n", b"\r\n") + old
# [end sample]


# [region test]
def test_sample():
    result = parse_orders(make_sample(), number_style="german")
    amounts = {row["order_id"]: row["amount"] for row in result.rows}
    assert amounts == {
        "4711": Decimal("12.50"), "4712": Decimal("1234.56"),
        "4713": Decimal("1500"), "4714": Decimal("-99.90"),
        "4716": Decimal("12.50"), "4719": Decimal("5.00")}
    assert result.repaired_lines == [2, 4]
    assert [e["line"] for e in result.errors] == [7, 9, 10, 11]


@pytest.mark.parametrize("text, style, expected", [
    ("1.234,56", None, "1234.56"), ("1,234.56", None, "1234.56"),
    ("12,5", "english", "12.5"), ("0.12", "german", "0.12"),
    ("1.234", "german", "1234"), ("1,234", "english", "1234"),
    ("1.234.567", None, "1234567"), ("-5,00 €", None, "-5"),
    ("5,00-", None, "-5"), ("\u00a07,10\u00a0EUR", None, "7.10")])
def test_good_amounts(text, style, expected):
    assert parse_amount(text, style) == Decimal(expected)


@pytest.mark.parametrize("text, style", [
    ("1.234", None), ("1,234", "german"), ("12.500", "english"),
    ("12 50", "german"), ("1.23.456", "german"), ("", None),
    ("-", None), ("-5-", None), ("12.50 USD", None), ("1e5", None),
    ("١٢", None), ("NaN", None), ("1,2,3", "english")])
def test_bad_amounts_are_not_guessed(text, style):
    with pytest.raises(ValueError):
        parse_amount(text, style)
# [end test]


def test_reasons_and_names():
    result = parse_orders(make_sample(), number_style="german")
    reasons = [error["reason"] for error in result.errors]
    assert reasons == [
        "date: ambiguous date: '03/04/2026'",
        "amount: not a number: 'zwölf'",
        "order_id already on line 3",
        "3 columns, expected 4"]
    names = {row["order_id"]: row["customer"] for row in result.rows}
    assert names["4711"] == "Müller GmbH"
    assert names["4713"] == 'Bau "Nord" AG'
    assert names["4714"] == "Lang\nZweite Zeile"
    assert names["4719"] == "Größe & Söhne"


def test_mixed_styles_in_one_file_are_not_guessed():
    # without a configured style the file has both 12,50 and 12.50
    result = parse_orders(make_sample())
    bad = {e["line"]: e["reason"] for e in result.errors}
    assert bad[4] == "amount: ambiguous number: '1.500'"


def test_style_is_learned_from_the_file():
    rows = "1;01.02.2026;A;1.234\n2;01.02.2026;B;0,99\n"
    result = parse_orders(HEAD + rows.encode())
    assert [row["amount"] for row in result.rows] == [
        Decimal("1234"), Decimal("0.99")]


def test_no_row_is_ever_lost():
    """Every input line is a row, an error, or part of a repair."""
    good = [f"{n};01.02.2026;Name {n};1,00" for n in range(200)]
    for position in (0, 1, 100, 198, 199):
        for damage in ('{n};01.02.2026;"Name;1,00',
                       '{n};01.02.2026;Name";1,00',
                       '{n};01.02.2026;"Name "x" y";1,00',
                       '"{n};01.02.2026;Name;1,00'):
            lines = list(good)
            lines[position] = damage.format(n=position)
            data = HEAD + "\n".join(lines).encode()
            result = parse_orders(data)
            assert len(result.rows) + len(result.errors) == 200
            assert len(result.rows) == 200, damage


def test_two_open_quotes_in_neighbour_rows():
    rows = '1;01.02.2026;"A;1,00\n2;01.02.2026;"B";2,00\n'
    result = parse_orders(HEAD + rows.encode())
    assert [row["customer"] for row in result.rows] == ["A", "B"]


def test_repaired_lines_lists_only_rows_that_were_accepted():
    rows = '1;01.02.2026;"A;1,00\n2;01.02.2026;"B;zwei\n'
    result = parse_orders(HEAD + rows.encode())
    assert result.repaired_lines == [2]
    assert [e["line"] for e in result.errors] == [3]


def test_known_limits_go_to_the_report_and_not_into_the_data():
    """A correct record whose two halves both look like full rows."""
    head = b"order_id,date,customer,amount\n"
    text = '1,01.02.2026,",x\n,","791,76"\n'
    result = parse_orders(head + text.encode())
    assert result.rows == [] and len(result.errors) == 2
    six_lines = '1;01.02.2026;"a\nb\nc\nd\ne\nf";1,00\n'
    result = parse_orders(HEAD + six_lines.encode())
    assert result.rows == [] and result.errors


def test_encodings():
    text = "order_id;date;customer;amount\n1;01.02.2026;Jörg;1,00\n"
    for encoding in ("utf-8", "utf-8-sig", "utf-16", "cp1252"):
        result = parse_orders(text.encode(encoding))
        assert result.rows[0]["customer"] == "Jörg", encoding


def test_rare_cp1252_pair_that_looks_like_utf8():
    """A known limit: two old letters are one valid UTF-8 letter."""
    assert len("ß€".encode("cp1252").decode("utf-8")) == 1
    for word in ("Müller", "Größe", "Übung", "Straße 5", "Jörg", "é€"):
        with pytest.raises(UnicodeDecodeError):
            word.encode("cp1252").decode("utf-8")


def test_undefined_cp1252_byte_is_reported():
    result = parse_orders(HEAD + b"1;01.02.2026;J\x81rg;1,00\n")
    assert result.rows == []
    assert result.errors[0]["reason"] == "broken characters"


def test_unicode_line_separator_does_not_split_a_row():
    text = "1;01.02.2026;A\u2028B\x85C;1,00\n"
    result = parse_orders(HEAD + text.encode("utf-8"))
    assert len(result.rows) == 1


def test_other_delimiters_and_header_errors():
    for delimiter in ",\t|":
        text = ('order_id;Date ; customer;amount\n'
                '1;2026-02-01;"A B";"1.00"\n').replace(";", delimiter)
        assert len(parse_orders(text.encode()).rows) == 1
    with pytest.raises(ValueError, match="header"):
        parse_orders(b"id;date\n1;2\n")
    with pytest.raises(ValueError, match="empty"):
        parse_orders(b"")
    assert parse_orders(HEAD).rows == []


def test_german_decimal_in_comma_file_is_an_error():
    text = b"order_id,date,customer,amount\n1,01.02.2026,A,12,50\n"
    result = parse_orders(text)
    assert result.errors[0]["reason"] == "5 columns, expected 4"


def test_empty_lines_and_total_line():
    text = "1;01.02.2026;A;1,00\n\n;;;\n;;Summe;1,00\n"
    result = parse_orders(HEAD + text.encode())
    assert len(result.rows) == 1
    assert [e["reason"] for e in result.errors] == ["order_id: empty"]


def test_dates():
    formats = ("%d/%m/%Y", "%m/%d/%Y")
    assert parse_date("31/12/2026", formats) == date(2026, 12, 31)
    assert parse_date("12/31/2026", formats) == date(2026, 12, 31)
    assert parse_date("05/05/2026", formats) == date(2026, 5, 5)
    for bad in ("03/04/2026", "31.02.2026", "", "01/02/26"):
        with pytest.raises(ValueError):
            parse_date(bad, formats)


def test_readings():
    assert number_readings("1.234") == {
        "german": Decimal("1234"), "english": Decimal("1.234")}


def test_what_one_missing_quote_does_to_the_csv_module():
    import csv
    import io

    from csv_trap import TEXT
    rows = list(csv.reader(io.StringIO(TEXT), delimiter=";"))
    assert [(r[0], len(r), r[3]) for r in rows] == [
        ("4711", 4, "14,00"), ("4714", 4, "15,00")]
    with pytest.raises(csv.Error):
        list(csv.reader(io.StringIO(TEXT), delimiter=";", strict=True))
    result = parse_orders(HEAD + TEXT.encode())
    assert [str(r["amount"]) for r in result.rows] == [
        "12.50", "13.00", "14.00", "15.00"]


def test_report_prints(capsys):
    print_report(parse_orders(make_sample(), "german"))
    assert "6 of 10 rows are good" in capsys.readouterr().out


def test_double_encoded_text_can_be_repaired():
    broken = "Müller".encode("utf-8").decode("cp1252")
    assert broken == "MÃ¼ller"
    assert broken.encode("cp1252").decode("utf-8") == "Müller"


def test_valid_csv_is_read_like_the_csv_module_reads_it():
    """Random but correct files must come back exactly as written."""
    import csv
    import io
    import random
    rng = random.Random(7)
    parts = ["A", "b c", '"', ";", ",", "ü", "'", "\n", "x"]
    for _ in range(400):
        rows = [[str(n), "2026-02-01",
                 ("N" + "".join(rng.choices(parts, k=rng.randint(0, 5)))
                  ).strip(), "1.50"] for n in range(rng.randint(1, 6))]
        out = io.StringIO()
        writer = csv.writer(out, delimiter=";", lineterminator="\n",
                            quoting=rng.choice([csv.QUOTE_ALL,
                                                csv.QUOTE_MINIMAL]))
        writer.writerows(rows)
        result = parse_orders(HEAD + out.getvalue().encode())
        assert [r["customer"] for r in result.rows] == [r[2] for r in rows]
        assert result.errors == []


def test_random_bytes_never_crash_with_a_strange_error():
    import random
    rng = random.Random(3)
    for _ in range(500):
        noise = bytes(rng.choices(b'\x00\r\n;"\xfc\xc3,.1a', k=60))
        result = parse_orders(HEAD + noise)
        assert result.rows == [] or result.rows[0]["order_id"]
