"""Count tokens with a real tokenizer. Needs: pip install tiktoken."""
import tiktoken

TEXTS = {
    "English": "Your order was shipped yesterday. The delivery will "
               "arrive two days late because of the storm. We will "
               "refund the shipping costs. If you need help, please "
               "write to our customer service.",
    "German": "Ihre Bestellung wurde gestern verschickt. Die Lieferung "
              "kommt wegen des Sturms zwei Tage später an. Wir "
              "erstatten Ihnen die Versandkosten. Wenn Sie Hilfe "
              "brauchen, schreiben Sie bitte unserem Kundenservice.",
    "Arabic": "تم شحن طلبك أمس. ستصل الشحنة متأخرة يومين بسبب العاصفة. "
              "سنعيد لك تكاليف الشحن. إذا كنت بحاجة إلى مساعدة، فاكتب "
              "إلى خدمة العملاء لدينا.",
}


# [region pieces]
def pieces(text: str, encoding: str = "o200k_base") -> list[str]:
    """Cut a text into its tokens and show each token as text."""
    enc = tiktoken.get_encoding(encoding)
    return [enc.decode([number]) for number in enc.encode(text)]
# [end pieces]


def count(text: str, encoding: str) -> int:
    return len(tiktoken.get_encoding(encoding).encode(text))


def main() -> None:
    for text in ("The invoice is overdue.",
                 "Die Rechnung ist überfällig.",
                 "Lebensversicherungsgesellschaft",
                 "How many r's are in strawberry?",
                 "12345678"):
        cut = pieces(text)
        print(f"{len(cut)} tokens: " + "|".join(cut))
    print()
    print(f"{'same message in':<16}{'words':>6}{'o200k':>7}"
          f"{'vs English':>12}{'cl100k':>8}{'vs English':>12}")
    base_new = count(TEXTS["English"], "o200k_base")
    base_old = count(TEXTS["English"], "cl100k_base")
    for lang, text in TEXTS.items():
        new, old = count(text, "o200k_base"), count(text, "cl100k_base")
        print(f"{lang:<16}{len(text.split()):>6}{new:>7}"
              f"{new / base_new:>11.2f}x{old:>8}{old / base_old:>11.2f}x")


if __name__ == "__main__":
    main()
