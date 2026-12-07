# Cybersecurity Audit Checklist — Banking & Payments

BINF 711 course project. An interactive checklist for auditing the cybersecurity posture of a bank, available in English and Arabic.

## Standards
- PCI DSS v4.0.1
- NIST Cybersecurity Framework (CSF) 2.0
- ISO/IEC 27001:2022 (Annex A)

## Features
- 33 audit items grouped into 12 functional domains
- Each item has an audit question, action items, risk, urgency, responsible team, justification and standard references
- Items can be marked as satisfied and hidden
- Pop-ups show the referenced requirement with a link to the standard
- A prioritized report lists unresolved items by risk × urgency
- English / Arabic

## Files
- `app.py`: the Streamlit app
- `logic.py`: scoring and report generation
- `tools/build_data.py`: checklist items and standard references

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
