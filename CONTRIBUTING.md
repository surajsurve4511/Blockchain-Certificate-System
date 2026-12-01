# Contributing to Blockchain-Certificate-System

Thank you for contributing to **Blockchain-Certificate-System**! Our goal is to provide universities, training institutes, bootcamps, and employers with a **free, self-hosted, tamper-proof credential verification platform** without vendor lock-in or per-certificate fees.

## Development Setup

```bash
git clone https://github.com/surajsurve4511/Blockchain-Certificate-System.git
cd Blockchain-Certificate-System
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python app.py
```

## Priority Areas for Contributors
- **Asymmetric Digital Signatures (Ed25519 / ECDSA):** Sign each issued block with an institution's private key.
- **QR Code Generation & Scanning:** Embed verifiable QR codes on PDF certificates.
- **JSON REST API (`/api/v1/verify`, `/api/v1/issue`):** Enable headless integration with LMS and HR platforms.
- **PostgreSQL Backend:** Optional production database adapter alongside SQLite.

## Licensing & Commercial Inquiries
This project is licensed under the **GNU Affero General Public License v3.0 or later (`AGPL-3.0-or-later`)**.
- Any modified version or hosted verification SaaS must remain open-source under AGPL-3.0 with attribution to **Suraj Prakash Surve**.
- For **commercial/proprietary licensing** (without AGPL-3.0 obligations), custom institutional deployment, or research collaboration, please contact **Suraj Prakash Surve** (`@surajsurve4511` / [surajsurve4511.github.io](https://surajsurve4511.github.io)).
