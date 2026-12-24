"""Shows how one missing quote silently destroys rows."""
import csv
import io

# [region trap]
TEXT = """\
4711;01.02.2026;"Müller GmbH;12,50
4712;02.02.2026;Schmidt;13,00
4713;03.02.2026;"Bau AG";14,00
4714;04.02.2026;Lang;15,00
"""

if __name__ == "__main__":
    for row in csv.reader(io.StringIO(TEXT), delimiter=";"):
        print(f"order {row[0]}: {len(row)} columns, amount {row[3]}, "
              f"{row[2].count(chr(10))} line breaks in the name")
# [end trap]
