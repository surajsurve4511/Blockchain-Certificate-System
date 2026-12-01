"""Simple blockchain logic: hashing, blocks, and chain validation."""
import hashlib
import json
from datetime import datetime, timezone


def calculate_hash(data):
    """Return the SHA-256 hash of any JSON-serialisable data."""
    text = json.dumps(data, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def certificate_fingerprint(certificate_id, student_name, course, issue_date):
    """SHA-256 fingerprint of a certificate's details."""
    return calculate_hash({
        "certificate_id": certificate_id,
        "student_name": student_name,
        "course": course,
        "issue_date": issue_date,
    })


class Block:
    def __init__(self, index, data, previous_hash, timestamp=None, hash=None):
        self.index = index
        self.data = data
        self.timestamp = timestamp or datetime.now(timezone.utc).isoformat()
        self.previous_hash = previous_hash
        # When loading from the database, keep the STORED hash so that
        # tampering can be detected by recalculating and comparing.
        self.hash = hash if hash is not None else self.calculate_block_hash()

    def calculate_block_hash(self):
        return calculate_hash({
            "index": self.index,
            "data": self.data,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
        })


def create_genesis_block():
    return Block(0, {"message": "Genesis Block"}, "0")


def is_chain_valid(blocks):
    """Return (True, message) or (False, reason)."""
    if not blocks:
        return False, "The blockchain is empty."
    for i, block in enumerate(blocks):
        if block.hash != block.calculate_block_hash():
            return False, f"Block #{block.index} has been modified (its hash does not match its data)."
        if i > 0 and block.previous_hash != blocks[i - 1].hash:
            return False, f"Block #{block.index} is not correctly linked to Block #{blocks[i - 1].index}."
    return True, "All blocks are intact and correctly linked."
