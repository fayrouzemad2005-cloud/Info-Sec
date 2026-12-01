# Cybersecurity Audit Checklist — Banking & Payments (BINF 711)

Bilingual (English / العربية) interactive audit checklist built with Streamlit.

## Features
- Items grouped by functional domain and sorted by priority inside each domain
- Every item has a TL;DR, audit question, action items, risk, urgency, owner, justification and standards
- "📖" popovers show the requirement text and link to the official standard
- Tick individual action items and mark whole items as **satisfied**; satisfied items can be hidden
- Notes field per item to record what the client said and what evidence was shown
- **Prioritized report** tab: unresolved items ordered by score (risk × urgency), with CSV and Markdown download
- Save and resume a session (JSON) and an EN/AR toggle with right-to-left layout

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (must be online on grading day)
1. Push this folder to a **public GitHub repo**.
2. Go to https://share.streamlit.io → *New app* → pick the repo, branch `main`, file `app.py` → Deploy.
3. Open the URL on another device and check it. Apps on the free tier sleep when idle, so open the link a few minutes before your session to wake it up.

## Editing content
Items live in `tools/build_data.py`. Edit there, then run `python tools/build_data.py` to regenerate `data/checklist.json`.
Each standard reference has:
- `text`: the requirement wording. The NIST CSF 2.0 entries are already filled in (checked against NIST CSWP 29). **PCI DSS and ISO entries are blank.** Paste the exact text from your own copy of the standard.
- `verified`: set to `True` once a teammate has checked the control number and text against the official document.

## Team TO-DO before grading
- [ ] **Add at least 14 more items** (18 are included; the rubric needs 32 or more, so aim for about 40, at least 8 written by each member). Possible extra domains/items: secure software development (PCI DSS Req. 6), anti-malware (Req. 5), physical security (Req. 9), key management (Req. 3.6/3.7), governance/risk assessment (NIST CSF GV), and Egypt/MENA regulation (only if you can link to the exact article).
- [ ] **Use the full range of ratings**, including some Low-risk or 1–3 month items. Right now every item is High or Medium.
- [ ] **Verify every control number and paste exact text** for PCI DSS (free download from the PCI SSC library) and ISO 27001. Delete any reference you can't confirm. A single phantom citation means a zero.
- [ ] Have an Arabic speaker proofread the Arabic.
- [ ] Each member must be able to explain every item in their domains and answer "why does this matter for a bank?"
- [ ] Turn off *Team prep mode* before the session.
