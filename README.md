# Blockchain-Certificate-System — Free Open-Source Tamper-Proof Certificate & Credential Verification

[![License: AGPL v3](https://img.shields.io/badge/License-AGPLv3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Flask 3.0+](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com/)
[![Cryptography: SHA-256](https://img.shields.io/badge/Hash-SHA--256-orange.svg)](https://en.wikipedia.org/wiki/SHA-2)

![Blockchain Certificate Verification System Architecture](docs/architecture.png)

**Blockchain-Certificate-System** is a **free, self-hosted, open-source academic and professional certificate verification platform** built with **Python, Flask, SHA-256 cryptographic hash chaining, and atomic SQLite persistence**.

It enables universities, colleges, coding bootcamps, training institutes, and employers to **issue, store, audit, and verify tamper-proof digital certificates** with **zero blockchain gas fees, zero third-party SaaS subscriptions, and zero vendor lock-in**.

---

## Problem Statement & Why This Product Exists

### The Problem
1. **Fake Degrees & Certificate Forgery:** Paper and standard PDF certificates are trivially forged, and traditional relational databases (`SQL`/`NoSQL`) allow silent administrative tampering (`UPDATE certificates SET ...`) with no cryptographic proof of alteration.
2. **Expensive Verification SaaS & Gas Fees:** Commercial credential platforms charge recurring per-certificate or per-seat fees, while public-chain dApps require cryptocurrency wallets, gas fees, and complex smart-contract ops.

### The Open-Source Solution
**Blockchain-Certificate-System** solves both problems by providing a **lightweight, self-hosted cryptographic ledger** that any institution can deploy in under 60 seconds:
- Every issued certificate is reduced to a **deterministic SHA-256 fingerprint** (`certificate_fingerprint`).
- Each fingerprint is sealed into an **immutable hash-linked block** (`Block`) chained to its predecessor (`previous_hash`), starting from an auto-initialized Genesis Block (`Block #0`).
- Both **record-level tampering** (altering a student's name, course, or date) and **ledger-level tampering** (modifying a block hash or breaking chain links) are **instantly detected** in $O(N)$ verification time.

---

## Theoretical Foundations & Cryptographic Security Model

1. **SHA-256 Collision & Pre-Image Resistance:**
   Uses `hashlib.sha256` (256-bit digest) so finding two distinct certificates with the same fingerprint is computationally infeasible ($2^{128}$ birthday bound).
2. **Deterministic Canonical Serialization:**
   `calculate_hash(data)` serializes payloads with `json.dumps(data, sort_keys=True, separators=(",", ":"))` before hashing, guaranteeing identical digests across platforms and key orderings.
3. **Avalanche Effect & Hash-Chain Invariant:**
   Each block computes `SHA256({index, data, timestamp, previous_hash})`. Changing a single bit in any historical record invalidates both that block's fingerprint and every downstream `previous_hash` link.
4. **3-Tier Verification Invariant (`verify_certificate`):**
   1. **Stored Record Integrity:** Recomputes `certificate_fingerprint()` from the stored `certificates` row and compares it against `block.data["certificate_hash"]`.
   2. **Claimant Detail Matching:** If the verifier supplies `student_name`, `course`, or `issue_date`, recomputes the fingerprint and verifies an exact cryptographic match.
   3. **Full-Chain Ledger Audit (`is_chain_valid`):** Walks every block from Genesis (`#0`) to tip, verifying both `block.hash == block.calculate_block_hash()` and `block.previous_hash == blocks[i - 1].hash`.
5. **Atomic ACID Persistence (`add_certificate_and_block`):**
   Writes both the certificate metadata and its corresponding blockchain block inside a single SQLite transaction so partial/orphan states cannot occur.

---

## Issuance & Verification Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Issuer as Institution / Admin
    participant Flask as Flask App (app.py)
    participant Chain as SHA-256 Engine (blockchain.py)
    participant DB as SQLite Ledger (database.py)
    actor Verifier as Employer / Verifier

    Issuer->>Flask: POST /add (cert_id, student_name, course, issue_date)
    Flask->>Chain: certificate_fingerprint(...)
    Chain-->>Flask: 64-char SHA-256 digest
    Flask->>DB: get_last_block()
    Flask->>Chain: Block(index+1, {cert_id, hash}, prev_hash)
    Flask->>DB: add_certificate_and_block() [Atomic TX]
    DB-->>Issuer: Block #N Sealed

    Verifier->>Flask: POST /verify (cert_id + optional details)
    Flask->>DB: Fetch certificate + block + full chain
    Flask->>Chain: Verify stored hash, submitted details, & is_chain_valid()
    Chain-->>Verifier: Certificate Verified / Tampering Detected
```

---

## Feature Map & Implemented Capabilities

| Feature | Implementation | File |
| :--- | :--- | :--- |
| **Certificate Issuance & Duplicate Guard** | Rejects empty fields & duplicate `certificate_id`, seals SHA-256 fingerprint into new block | [`app.py`](app.py) |
| **3-Tier Certificate Verification** | Verifies DB record integrity, submitted claimant details, and full chain health | [`app.py`](app.py) |
| **SHA-256 Block & Chain Validator** | Canonical JSON hashing, `Block`, `create_genesis_block()`, `is_chain_valid()` | [`blockchain.py`](blockchain.py) |
| **Atomic SQLite Ledger** | Auto-creates `certificates` & `blocks` tables + Genesis Block `#0` | [`database.py`](database.py) |
| **Live Tamper Simulation Tool** | CLI script (`tamper_demo.py record|block <id>`) for live security demos & audits | [`tamper_demo.py`](tamper_demo.py) |
| **Web Dashboard & Ledger Explorer** | Responsive HTML/CSS views for dashboard, issuance, verification, and block explorer | [`templates/`](templates/) |
| **Automated Unit Tests** | Tests deterministic hashing, chain validation, and tamper detection | [`tests/test_blockchain.py`](tests/test_blockchain.py) |

---

## Comparison: Traditional DB vs Paid SaaS vs This Open-Source System

| Capability | Traditional SQL DB | Paid SaaS / Public Chain | Blockchain-Certificate-System |
| :--- | :---: | :---: | :---: |
| **Zero Cost / No Gas Fees** | Yes | No | **Yes (100% Free & Self-Hosted)** |
| **Detects Silent Admin DB Edits** | No | Yes | **Yes (SHA-256 Hash Chain)** |
| **Full Data Privacy & Ownership** | Yes | Often No | **Yes (Local SQLite / On-Prem)** |
| **Setup Time** | Medium | High | **< 60 Seconds** |

---

## Quickstart & Live Tamper Demo

```bash
# 1. Clone the repository
git clone https://github.com/surajsurve4511/Blockchain-Certificate-System.git
cd Blockchain-Certificate-System

# 2. Create virtual environment & install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Run unit tests
python -m unittest discover -s tests -v

# 4. Start the web application
python app.py
# Open http://127.0.0.1:5000 in your browser
```

### Simulate & Detect Tampering
```bash
# Issue a certificate (e.g., CERT-101) in the web UI, then simulate a DB attack:
python tamper_demo.py record CERT-101
# Now verify CERT-101 in the UI -> immediately flags: "Certificate record has been altered (hash mismatch)."
```

---

## Pending Work & Roadmap (Call for Contributors)

We invite students, security engineers, and EdTech builders to contribute:
- [ ] **Asymmetric Digital Signatures (Ed25519 / ECDSA):** Sign blocks with an institution's private key for multi-party public key verification.
- [ ] **QR Code & PDF Certificate Embedding:** Generate printable PDF certificates with embedded verification QR codes.
- [ ] **JSON REST API (`/api/v1/issue`, `/api/v1/verify`):** Headless endpoints for LMS, Moodle, and HR systems.
- [ ] **PostgreSQL & Docker Support:** Production `Dockerfile` and `docker-compose.yml` with PostgreSQL backend option.

See [CONTRIBUTING.md](CONTRIBUTING.md) to get involved.

---

## Frequently Asked Questions (FAQ)

- **Does this require Ethereum, MetaMask, or cryptocurrency?**
  No. It implements a self-hosted cryptographic hash-chain ledger using Python's standard `hashlib` (SHA-256) and SQLite—zero wallets or gas fees required.
- **Can someone silently edit the SQLite database?**
  No. Any modification to `certificates` or `blocks` breaks either the certificate fingerprint check or the `previous_hash` chain invariant, which is caught immediately on `/verify` or `/validate-chain`.

---

## Legal, Licensing & Attribution

- **Open-Source License:** Licensed under the **GNU Affero General Public License v3.0 or later (`AGPL-3.0-or-later`)** — see [LICENSE](LICENSE).
  - Free to use, study, modify, and deploy for educational, societal, and open-source purposes.
  - Any distributed derivative or network-hosted SaaS verification service must remain open-source under AGPL-3.0 with full attribution to **Suraj Prakash Surve**.
- **Research & Prior Art Citation:** See [CITATION.cff](CITATION.cff) (or click **"Cite this repository"** on GitHub).
- **Commercial / Proprietary Licensing:** For closed-source commercial licensing, institutional white-labeling, or enterprise consulting without AGPL-3.0 obligations, please contact **Suraj Prakash Surve** (`@surajsurve4511` / [surajsurve4511.github.io](https://surajsurve4511.github.io)).

---

**Topics & Tags:** `#blockchain-certificate-verification` `#tamper-proof-credentials` `#sha256` `#flask` `#python` `#open-source-edtech` `#credential-verification` `#cybersecurity` `#cryptography` `#self-hosted`
