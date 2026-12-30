# CivicVoice AI

A voice assistant that answers Tamil, Hindi, English and code-mixed questions about 8 Indian government schemes, the RTI Act 2005 and the Consumer Protection Act 2019. It answers only from retrieved official text, cites its sources, and refuses when they do not support an answer.

**Contribution:** a measured ablation (LLM only -> +RAG -> +re-ranker -> +guardrail) and a Tamil/Hindi/code-mixed test set. We do not claim to be the first voice assistant.

**Team:** Priyadarshini K and Sowmiya R. **Budget:** Rs 0. **Plan:** PHASE_PROMPTS.md, one phase per session.

## Rules

- Never invent a result, citation, scheme fact or metric. Leave unmeasured cells as TODO.
- Scheme and legal facts come only from files in `data/raw`.
- Never tell a user they are eligible. Explain the published criteria.
- Never commit `.env`, voice recordings or participant data.
- Heavy models run in Colab. Local tests use small fakes and run without a GPU or network.
- Never tune anything on the test set (`eval/test.jsonl`).
- Record important decisions, with reasons, in `docs/decisions.md`.
- Do not bypass sites that block automated access (myScheme returns 403). The team saves those pages by hand.

## Stack

| Part | Choice |
|---|---|
| ASR | `ai4bharat/indic-conformer-600m-multilingual` (gated), fallback `openai/whisper-large-v3-turbo` |
| Retrieval | `BAAI/bge-m3` dense + sparse, FAISS `IndexFlatIP`, `BAAI/bge-reranker-v2-m3` |
| LLM, experiments | `google/gemma-4-E4B-it`, 4-bit, Colab T4 |
| LLM, demo | larger Gemma 4 through the Gemini API |
| TTS | gTTS |
| UI | Gradio on a Hugging Face ZeroGPU Space |

## Layout

- `data/raw/` official documents; `data/sources.csv` one row per document
- `civicvoice/` pipeline package (starts in Phase 1)
- `notebooks/` Colab notebooks; their outputs go in `results/`
- `eval/` question sets and metric scripts (starts in Phase 1)
- `hf_spaces/` Hugging Face Space files
- `tests/`, `docs/`

## Commands (PowerShell)

    .venv\Scripts\python -m pip install -r requirements-local.txt
    .venv\Scripts\python -m pytest -q
    .venv\Scripts\python hf_spaces\hello\app.py
