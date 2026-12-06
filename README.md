# THREATWISE

THREATWISE is an explainable, privacy-conscious cyber-safety companion for everyday internet users. It helps people assess suspicious messages, emails, links, and offers; understand observable warning signals; and take safer next steps.

> THREATWISE provides an automated risk assessment, not verified threat intelligence or proof that a sender, organisation, or URL is malicious.

## Why it matters

Built-in spam filters help block known threats. THREATWISE focuses on the decision moment when a convincing, unfamiliar request asks for money, credentials, identity data, or immediate action. It explains its evidence, avoids opening submitted links, and provides recovery guidance if an interaction has already happened.

## Features

- **Threat Scanner** for pasted messages, emails, links, and offers.
- **Explainable rules** for pressure tactics, money requests, credential requests, account pressure, suspicious URL structure, advance-fee jobs, and investment claims.
- **Optional local Ollama context** for a short defensive explanation; deterministic rules remain the primary risk signal.
- **Incident Recovery** checklists for clicked links, credential sharing, payments, and account-takeover concerns.
- **Local-only dashboard** with opt-in SQLite history, CSV export, and permanent deletion.
- **Safety by design:** submitted URLs are parsed as text and never fetched.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For optional local AI context:

```powershell
ollama pull llama3.1
ollama serve
```

If Ollama is unavailable, THREATWISE still provides its deterministic assessment.

## Test

```powershell
python -m unittest discover -s tests
```

## PromptWars build notes

This repository was created for PromptWars 2026 on 6 December 2026. `PROMPTS.md` describes the AI and prompting approach used in the project. Never commit `.env` files, provider credentials, or user scan history.

## Inspiration and attribution

THREATWISE is a new PromptWars implementation informed by the author's earlier ScamLens prototype. It has separate source control, code structure, product identity, and documentation.
