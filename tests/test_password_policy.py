"""Dependency-free checks run in the standard quality workflow."""
import sys
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from app.password_policy import password_bytes

class PasswordPolicyTests(unittest.TestCase):
    def test_byte_boundaries(self):
        self.assertEqual(len(password_bytes("a"*72)),72)
        self.assertEqual(len(password_bytes("é"*36)),72)
        self.assertEqual(len(password_bytes("🔐"*18)),72)
        for invalid in ["a"*73,"é"*37,"🔐"*19]:
            with self.assertRaises(ValueError):
                password_bytes(invalid)
