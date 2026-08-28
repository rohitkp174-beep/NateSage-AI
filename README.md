# NetSage AI

## AI-Assisted Network Troubleshooting System

NetSage AI is an AI-assisted troubleshooting system for Cisco-style network lab problems.

The system analyzes network symptoms, topology information, show-command evidence, and deterministic rule-checker findings to identify likely network faults and recommend safe troubleshooting steps.

A human reviewer remains responsible for accepting, editing, or rejecting the AI recommendation.

## Main Workflow

Network Case
→ Evidence Analysis
→ Rule Checker
→ AI Diagnosis
→ Human Review
→ Audit Log
→ Dashboard

## Main Features

- Network troubleshooting case selection
- Evidence and topology display
- Deterministic Python rule checker
- AI-assisted diagnosis
- Root-cause identification
- OSI layer identification
- Confidence score
- Evidence-based reasoning
- Recommended next Cisco command
- Recommended remediation steps
- Human Accept/Edit/Reject review
- Review audit logging
- Responsible AI review records
- Network issue statistics

## Technology Stack

- Python
- Streamlit
- Pandas
- Google Gemini API
- CSV
- JSON
- Markdown

## Project Structure

```text
NetSage-AI/
│
├── data/
│   └── project_cases.csv
│
├── prompts/
│   └── diagnose_prompt.md
│
├── src/
│   ├── app.py
│   ├── checker.py
│   ├── engine.py
│   └── audit.py
│
├── logs/
│   └── audit_log.csv
│
├── docs/
│   └── responsible_ai_log.md
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md