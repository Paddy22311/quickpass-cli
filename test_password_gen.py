import unittest
from password_gen import generate_password, generate_passphrase, estimate_strength

class TestQuickPass(unittest.TestCase):
    def test_password_length(self):
        pwd = generate_password(length=24)
        self.assertEqual(len(pwd), 24)

    def test_no_symbols(self):
        pwd = generate_password(length=50, use_symbols=False)
        self.assertTrue(pwd.isalnum())

    def test_no_ambiguous(self):
        pwd = generate_password(length=100, exclude_ambiguous=True)
        for char in "0O1lI":
            self.assertNotIn(char, pwd)

    def test_passphrase_word_count(self):
        phrase = generate_passphrase(words=5, separator="-")
        self.assertEqual(len(phrase.split("-")), 5)

    def test_strength_estimator(self):
        weak = estimate_strength("abc")
        strong = estimate_strength("aB3$xY9!pQ2@mN7#")
        self.assertIn("Weak", weak)
        self.assertIn("Strong", strong)

if __name__ == "__main__":
    unittest.main()
