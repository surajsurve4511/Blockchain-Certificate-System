"""Unit tests for blockchain hashing, chain validation, and tamper detection."""
import unittest

from blockchain import (
    Block,
    certificate_fingerprint,
    create_genesis_block,
    is_chain_valid,
)


class TestBlockchainCore(unittest.TestCase):
    def test_deterministic_certificate_fingerprint(self):
        h1 = certificate_fingerprint("CERT-001", "Alice", "Cybersecurity", "2026-12-01")
        h2 = certificate_fingerprint("CERT-001", "Alice", "Cybersecurity", "2026-12-01")
        h3 = certificate_fingerprint("CERT-001", "Alice!", "Cybersecurity", "2026-12-01")
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, h3)
        self.assertEqual(len(h1), 64)

    def test_valid_chain_passes(self):
        g = create_genesis_block()
        b1 = Block(1, {"certificate_id": "CERT-001", "certificate_hash": "abc"}, g.hash)
        b2 = Block(2, {"certificate_id": "CERT-002", "certificate_hash": "def"}, b1.hash)
        valid, msg = is_chain_valid([g, b1, b2])
        self.assertTrue(valid, msg)

    def test_tampered_block_data_detected(self):
        g = create_genesis_block()
        b1 = Block(1, {"certificate_id": "CERT-001", "certificate_hash": "abc"}, g.hash)
        b1.data["certificate_hash"] = "tampered"
        valid, msg = is_chain_valid([g, b1])
        self.assertFalse(valid)
        self.assertIn("Block #1", msg)

    def test_broken_previous_hash_link_detected(self):
        g = create_genesis_block()
        b1 = Block(1, {"certificate_id": "CERT-001", "certificate_hash": "abc"}, "wrong-prev-hash")
        valid, msg = is_chain_valid([g, b1])
        self.assertFalse(valid)
        self.assertIn("not correctly linked", msg)


if __name__ == "__main__":
    unittest.main()
