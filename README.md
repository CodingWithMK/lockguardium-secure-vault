# LockGuardium – Local-First Password Manager

[![License: MIT]](#license) [![Build Status: WIP]](#development) [![Coverage: WIP]](#testing)

## Overview
**LockGuardium** is a local-first, offline password manager for **Windows / macOS / Linux**.  
It is designed with a **security-by-default** philosophy, focusing on strong local cryptography, a clean desktop UX, and zero reliance on cloud services.

- **No cloud dependency**: By design, no outbound network calls.  
- **Defense-in-depth roadmap**: gradually introducing stronger primitives (KDF, at-rest DB encryption, hardware keys).  
- **Password hygiene**: Clipboard auto-clear, masked fields, and password strength checks.  

> **One-liner:** A cross-platform, local-first password manager built with Python and ttkbootstrap, designed for offline security and future-proof cryptography.

---

## Currently Implemented
- **UI:** `ttkbootstrap` (Themed Tkinter) + initial `PySide6` exploration (planned for future)  
- **Database:** SQLite (unencrypted for prototyping)  
- **Cryptography:** Python `cryptography` library (PBKDF2, Fernet-based envelope encryption)  
- **Project Setup:** [`uv`](https://github.com/astral-sh/uv) for modern dependency and environment management  

---

## Planned Enhancements
- **Argon2id KDF** – configurable memory & time cost for master password derivation  
- **SQLCipher** – full at-rest database encryption with per-vault keys  
- **OS Keyring integration** – securely storing derived keys via system-provided secrets API  
- **zxcvbn** – password strength estimation & audit tooling  
- **YubiKey / U2F support** – optional hardware-based second factor  
- **Audit features** – weak/reused/old password detection  

---

## Key Features (WIP)
- [ ] Secure vault (initial SQLite, migrating to SQLCipher)  
- [ ] Master password with PBKDF2 → Argon2id (planned)  
- [ ] UI: **ttkbootstrap dashboard** with sidebar navigation, CRUD functionality
- [ ] Clipboard auto-clear, masked fields, strength meter, secure password generation
- [ ] Import/Export (encrypted), basic audit reports  

---

## Architecture
- **App Layers:** UI → Services → Crypto → Storage  
- **Storage:** `data/vault.db` (prototype), future: `vault.enc` with SQLCipher  
- **Threat Model (short):**  
  - Attacker has filesystem access → mitigate with DB encryption (SQLCipher)  
  - Attacker has runtime access → mitigate with auto-lock & clipboard clearing  
- **Security Decisions:**  
  - KDF: PBKDF2 (prototype), Argon2id (planned)  
  - DB: SQLite (prototype), SQLCipher (planned)  
  - Key Management: File-based (prototype), OS keyring (planned)  

---

## Getting Started

### Requirements
- Python 3.11+  
- OS: macOS / Windows / Linux  
- Optional (for later stages): SQLCipher, OpenSSL  

### Installation
```bash
git clone https://github.com/CodingWithMK/lockguardium-secure-vault.git
cd lockguardium-secure-vault

# Setup with uv
uv init .
uv venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt
