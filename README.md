# CivicVoice AI

A student project: a voice assistant for Tamil, Hindi, English and code-mixed questions about selected Indian government schemes, the RTI Act 2005 and the Consumer Protection Act 2019. It is designed to answer only from official documents, show its sources, and refuse when they do not support an answer.

**Status:** Phase 0 (setup and risk check). There is no working assistant yet.

This will give general information, not legal advice or eligibility decisions.

## Setup

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements-local.txt
    .venv\Scripts\python -m pytest -q

The AI models need a GPU and run in Google Colab. See `notebooks/`.
