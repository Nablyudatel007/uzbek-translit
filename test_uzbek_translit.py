from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from uzbek_translit import to_cyrillic, to_latin


SCRIPT = Path(__file__).with_name("uzbek_translit.py")


class TransliterationTest(unittest.TestCase):
    def test_new_alphabet(self):
        self.assertEqual(
            to_latin("Ўзбекистон, ғоя, шаҳар, чой ва санъат."),
            "Özbekiston, ğoya, şahar, çoy va sanʼat.",
        )

    def test_old_alphabet(self):
        self.assertEqual(
            to_latin("Ўзбекча ШАҲАР, ҒИШТ ва ЧОЙ", "1995"),
            "Oʻzbekcha SHAHAR, GʻISHT va CHOY",
        )

    def test_new_alphabet_uppercase(self):
        self.assertEqual(to_latin("ЧЎЛ ВА ҒИШТ"), "ÇÖL VA ĞIŞT")

    def test_context_for_e_and_ts(self):
        self.assertEqual(
            to_latin("ер, кел, поезд, экин, лицей, концерт"),
            "yer, kel, poyezd, ekin, litsey, konsert",
        )

    def test_to_latin_preserves_layout_and_latin(self):
        self.assertEqual(
            to_latin("ABC\t(Ўзбекча) — 2026\r\n🌿"),
            "ABC\t(Özbekça) — 2026\r\n🌿",
        )
        self.assertEqual(to_latin(""), "")

    def test_to_cyrillic_accepts_both_alphabets(self):
        for spelling in ("Yölda ğişt va çoy.", "Yoʻlda gʻisht va choy.", "Yo'lda g’isht va choy."):
            with self.subTest(spelling=spelling):
                self.assertEqual(to_cyrillic(spelling), "Йўлда ғишт ва чой.")

    def test_to_cyrillic_preserves_case_and_tutuq(self):
        self.assertEqual(
            to_cyrillic("ÖZBEKÇA, Shahar, sanʼat, 'salom'"),
            "ЎЗБЕКЧА, Шаҳар, санъат, 'салом'",
        )

    def test_stdin_preserves_line_endings(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "to-latin"],
            input="Ўзбекча\r\nчой".encode("utf-8"),
            capture_output=True,
            check=True,
        )
        self.assertEqual(result.stdout.decode("utf-8"), "Özbekça\r\nçoy")

    def test_file_conversion_uses_utf8_and_protects_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory, "kirill.txt")
            target = Path(directory, "lotin.txt")
            source.write_bytes("Шаҳар\r\n".encode("utf-8-sig"))
            command = [sys.executable, str(SCRIPT), "to-latin", "-i", str(source), "-o", str(target)]

            subprocess.run(command, check=True)
            self.assertEqual(target.read_bytes(), "Şahar\r\n".encode("utf-8"))
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(target.read_bytes(), "Şahar\r\n".encode("utf-8"))


if __name__ == "__main__":
    unittest.main()
