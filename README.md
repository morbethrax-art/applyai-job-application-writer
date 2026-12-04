---
title: ApplyAI
emoji: ✉️
sdk: gradio
app_file: app.py
---
# ApplyAI — Tailored Cover Letters & Cold Emails

Paste a resume and a job description. ApplyAI scores how well they match, lists the skills you have and the ones you're missing, then uses Google Gemini to draft a **cover letter, cold email or LinkedIn message** grounded only in facts from the resume.

## Features
- Offline skill extraction across 150+ tech / creative skills, including symbols (`C++`, `C#`, `Node.js`, `CI/CD`) and multi-word phrases (`motion graphics`, `machine learning`)
- Match score with matched / missing breakdown
- Prompt engineered against hallucination: never invent experience, don't claim missing skills, lead with the most relevant project
- Three formats × four tones, editable output
- Unit tests for extraction, scoring and prompt rules

## Run
```bash
pip install -r requirements.txt
export GEMINI_API_KEY=your_key   # free: https://aistudio.google.com/apikey
python app.py
python -m pytest
```
Deploy free as a Gradio Space on Hugging Face (add the key as a Secret).
