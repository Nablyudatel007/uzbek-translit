"""Convert Uzbek text between Cyrillic and the 1995 or 2026 Latin alphabet."""

import argparse
from pathlib import Path
import re
import sys


BASIC_CYRILLIC = "абвгджзийклмнопрстуфхқҳ"
BASIC_LATIN = "abvgdjziyklmnoprstufxqh"

TUTUQ = "ʼ"
CYRILLIC_TO_LATIN = {
    **dict(zip(BASIC_CYRILLIC, BASIC_LATIN, strict=True)),
    "ё": "yo",
    "щ": "shch",
    "ъ": TUTUQ,
    "ы": "i",
    "ь": "",
    "э": "e",
    "ю": "yu",
    "я": "ya",
}
LATIN_ALPHABETS = {
    "1995": {"ў": "oʻ", "ғ": "gʻ", "ш": "sh", "ч": "ch"},
    "2026": {"ў": "ö", "ғ": "ğ", "ш": "ş", "ч": "ç", "щ": "şç"},
}
LATIN_TO_CYRILLIC = {
    **dict(zip(BASIC_LATIN, BASIC_CYRILLIC, strict=True)),
    "ö": "ў",
    "ğ": "ғ",
    "ş": "ш",
    "ç": "ч",
    "sh": "ш",
    "ch": "ч",
    "yo": "ё",
    "yu": "ю",
    "ya": "я",
    "ye": "е",
}
APOSTROPHES = "'ʻʼ‘’"
APOSTROPHE_LETTERS = {"o": ("ў", "ö"), "g": ("ғ", "ğ")}
LATIN_DIGRAPHS = {"sh", "ch", "yo", "yu", "ya", "ye"}
CYRILLIC_VOWELS = "аеёиоуўыэюя"
LATIN_VOWELS = "aeiouö"
CYRILLIC_WORD = re.compile(r"[А-Яа-яЁёЎўҚқҒғҲҳ]+")
LATIN_LETTER = r"[A-Za-zÖöĞğŞşÇç]"
LATIN_WORD = re.compile(
    rf"{LATIN_LETTER}+(?:[{APOSTROPHES}]{LATIN_LETTER}+)*(?:[{APOSTROPHES}])?"
)


def to_latin(text: str, alphabet: str = "2026") -> str:
    """Transliterate the Cyrillic words in text using the chosen Latin alphabet."""
    letters = CYRILLIC_TO_LATIN | LATIN_ALPHABETS[alphabet]

    def convert(match: re.Match[str]) -> str:
        word = match[0]
        uppercase = len(word) > 1 and word.isupper()
        previous = ""
        result = []
        for char in word:
            letter = char.lower()
            if letter == "е":
                latin = "ye" if not previous or previous in CYRILLIC_VOWELS + "ъь" else "e"
            elif letter == "ц":
                latin = "ts" if previous and previous in CYRILLIC_VOWELS else "s"
            else:
                latin = letters.get(letter, letter)

            if char.isupper():
                latin = latin.upper() if uppercase else latin.capitalize()
            result.append(latin)
            previous = letter

        return "".join(result)

    return CYRILLIC_WORD.sub(convert, text)


def to_cyrillic(text: str) -> str:
    """Transliterate the Latin words in text, accepting both Uzbek alphabets."""

    def convert(match: re.Match[str]) -> str:
        word = match[0]
        result = []
        index = 0
        previous = ""
        while index < len(word):
            char = word[index]
            letter = char.lower()
            next_char = word[index + 1 : index + 2]
            pair = letter + next_char.lower()
            following = word[index + 2 : index + 3]

            if letter in APOSTROPHE_LETTERS and next_char and next_char in APOSTROPHES:
                cyrillic, previous = APOSTROPHE_LETTERS[letter]
                width = 2
            # In yoʻl, the o belongs to oʻ, so parse it on the next iteration.
            elif pair in LATIN_DIGRAPHS and not (pair == "yo" and following and following in APOSTROPHES):
                cyrillic = LATIN_TO_CYRILLIC[pair]
                previous = pair[-1]
                width = 2
            else:
                if letter == "e":
                    cyrillic = "э" if not previous or previous in LATIN_VOWELS else "е"
                elif letter in APOSTROPHES and (next_char or letter == TUTUQ):
                    cyrillic = "ъ"
                else:
                    cyrillic = LATIN_TO_CYRILLIC.get(letter, char)
                previous = letter
                width = 1

            result.append(cyrillic.upper() if char.isupper() else cyrillic)
            index += width

        return "".join(result)

    return LATIN_WORD.sub(convert, text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Oʻzbekcha matnni kirill va lotin yozuvlarida oʻgirish.")
    parser.add_argument("direction", choices=("to-latin", "to-cyrillic"), help="oʻgirish yoʻnalishi")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("-t", "--text", help="oʻgiriladigan matn")
    source.add_argument("-i", "--input", type=Path, help="UTF-8 kirish fayli")
    parser.add_argument("-o", "--output", type=Path, help="UTF-8 natija fayli")
    parser.add_argument("--alphabet", choices=LATIN_ALPHABETS, help="lotin alifbosi (standart: 2026)")
    args = parser.parse_args()

    if args.alphabet is not None and args.direction == "to-cyrillic":
        parser.error("--alphabet faqat to-latin yoʻnalishida ishlatiladi")

    try:
        if args.text is not None:
            text = args.text
        elif args.input is not None:
            text = args.input.read_bytes().decode("utf-8-sig")
        else:
            text = sys.stdin.buffer.read().decode("utf-8-sig")

        if args.direction == "to-latin":
            result = to_latin(text, args.alphabet or "2026")
        else:
            result = to_cyrillic(text)

        if args.output is not None:
            # Exclusive creation protects an existing file, including the input.
            with args.output.open("xb") as output:
                output.write(result.encode("utf-8"))
        else:
            ending = "\n" if args.text is not None and not result.endswith("\n") else ""
            sys.stdout.buffer.write((result + ending).encode("utf-8"))
    except (OSError, UnicodeError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
