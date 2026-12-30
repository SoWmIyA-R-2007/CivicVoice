# CivicVoice AI: start here

This one file has the steps, the phase plan and an Antigravity prompt for every phase.
It replaces the prompts in `PHASE_PROMPTS.md`.

**Who does what:** Antigravity writes the code. Claude plans and reviews. Your team does the recordings, accounts, labelling and GitHub.

**Git rule:** nothing is committed or pushed by any AI. You do that yourself, only when you want to.

## What to do first

1. Open your project folder in a terminal. Using an empty folder? Copy this file into it. To reuse the 7 official documents already collected, also copy the `data` folder.
2. Install the Antigravity CLI:

```powershell
winget install Google.AntigravityCLI
```

3. Open a new terminal in the project folder and run:

```powershell
agy
```

4. Paste the **Common rules** block, then the **Phase 0** prompt.
5. When it finishes, tell Claude: `review Phase 0`.
6. Move to the next phase only when its **Done when** list is true.

## Phase plan

| Phase | Weeks | Antigravity builds | Your team does |
|---|---|---|---|
| 0. Setup and risk check | 1 | Structure, documents, Tamil test notebook, test app | Accounts, 5 recordings, run Colab, save 3 pages |
| 1. Knowledge base | 2-3 | `ingest.py`, chunks, 40 development questions | Check 20 chunks and every question |
| 2. Retrieval | 3-4 | Hybrid search, re-ranker, Recall@5 | Run Colab |
| 3. Answers and guardrail | 5-6 | LLM, citations, refusal, 120 test questions | Label 20 answers, review test questions |
| 4. Voice | 6-7 | Speech in, speech out, WER | Record 50 clips with consent |
| 5. App and deployment | 8 | Gradio app | Create the Space, test on a phone, record video |
| 6. Evaluation | 9-10 | Ablation and metrics | Label answers, user study with 10-20 people |
| 7. Report and viva | 11-12 | Report draft, slide fixes | Rewrite in your words, rehearse |

---

## Common rules (paste once at the start of every Antigravity session)

```text
PROJECT: CivicVoice AI, a voice assistant for Tamil, Hindi, English and code-mixed questions about 8 Indian government schemes, the RTI Act 2005 and the Consumer Protection Act 2019. It answers only from retrieved official text, cites sources, and refuses when the sources do not support an answer. Contribution: a measured ablation (LLM only -> +RAG -> +re-ranker -> +guardrail) and a Tamil/Hindi/code-mixed test set. Do not claim it is the first voice assistant.

RULES
- If CLAUDE.md or docs/decisions.md exist, read them first.
- Do NOT run git commit, git push, git init or change any remote.
- Never invent a result, citation, scheme fact or metric. Write TODO for anything unmeasured.
- Scheme and legal facts come only from files in data/raw.
- Never tell a user they are eligible. Explain the published criteria.
- Never write API keys into files or logs. Never save voice recordings or personal data to tracked files.
- This laptop has no NVIDIA GPU. Models run in Colab; local tests use small fakes, with no network.
- Check model names and library APIs against current official docs before using them.
- Do not get around sites that block automated access. Tell me which page to save by hand.
- Do only the phase I give you. Show real test output. Never weaken a test to make it pass.
- Finish by listing: done, not done, and what I must do.
```

## Phase 0: Setup and risk check

```text
Phase 0.
1. Create: civicvoice/, eval/, notebooks/, tests/, docs/, data/raw/, results/, hf_spaces/hello/. Add README.md, CLAUDE.md (project summary and the rules above), .gitignore (.env, audio files, .venv, data/index), .env.example and requirements files for local and Colab. Keep any files that already exist.
2. Collect official documents for: RTI Act 2005, Consumer Protection Act 2019 (both from India Code), PM-KISAN, PM-JAY, PMAY-Urban 2.0, PM Ujjwala, Pudhumai Penn, Tamil Pudhalvan, Tamil Nadu CM health insurance, and Magalir Urimai Thogai. Show me the URLs and wait for my OK before downloading. Reuse files already in data/raw.
3. Write data/sources.csv: doc_id, doc_type, title, jurisdiction, path, source_url, source_org, as_on, retrieved_on, licence_note.
4. Create notebooks/00_risk_check.ipynb (Colab T4): transcribe my 5 Tamil clips with ai4bharat/indic-conformer-600m-multilingual and openai/whisper-large-v3-turbo, ask google/gemma-4-E4B-it (4-bit) 5 Tamil questions with a source passage, one of them unanswerable, and save results/phase0.json.
5. Create a minimal Gradio app for a ZeroGPU Space in hf_spaces/hello/ with deployment steps. Do not name a folder "spaces": it hides the Hugging Face library.
6. Add tests and run them.
```

**Done when:** 10 documents are saved and checked, the Tamil results are recorded in `docs/decisions.md`, and the test app is live.

## Phase 1: Knowledge base

```text
Phase 1.
1. Inspect the text of every file in data/raw first and report headers, footers, menus and footnotes.
2. Write civicvoice/ingest.py: data/sources.csv -> data/chunks.jsonl.
   - Acts: one chunk per section with its sub-sections. Skip the cover, the contents pages and the Statement of Objects and Reasons. Remove page marks and amendment footnotes, keep the amended text. RTI has sections 1-31, Consumer Protection 1-107. Keep Schedules separately.
   - Schemes: remove menus; split by the headings the document really uses; one chunk per FAQ question.
   - Split over 350 words at a sub-section, paragraph or sentence, never mid-sentence.
   - Header on each chunk: [Act: title | Section N: heading] or [Scheme: title | Section: heading].
   - Fields: chunk_id, doc_id, doc_type, title, jurisdiction, section_id, section_title, language, source_url, source_org, as_on, retrieved_on, licence_note, text, sha1.
3. Tests: unique IDs, no empty chunks, no missing sections, no footnote or contents text, the word limit.
4. Write docs/chunk_review.md with 20 random chunks (fixed seed) for me to check.
5. Draft eval/dev.jsonl: 40 questions, 10 each in Tamil, Hindi, English, code-mixed; 24 answerable, 16 unanswerable (scheme not in corpus, false premise, personal decision, legal strategy). Fields: id, lang, question, answerable, unanswerable_type, gold_chunk_ids, reference_answer, reviewed=false.
```

**Done when:** tests pass, you have checked the 20 chunks, and all 40 questions are reviewed.

## Phase 2: Retrieval

```text
Phase 2.
1. civicvoice/index.py: BGE-M3 dense + sparse, FAISS IndexFlatIP, saved in data/index with the model name and a hash of chunks.jsonl.
2. civicvoice/retrieve.py: search dense and sparse separately over all chunks and merge them (0.6 dense + 0.4 sparse), keep top 20, re-rank with BAAI/bge-reranker-v2-m3, return top 4. Modes: dense, sparse, hybrid, hybrid+rerank.
3. eval/retrieval_metrics.py: Recall@1/3/5/20 and MRR, overall and per language. Evaluate on at least 5 results.
4. notebooks/02_retrieval.ipynb: run all modes on the development set and save results/retrieval_dev.json.
5. After I return results, explain each missed question. If Recall@5 is below 0.8, try one change at a time.
```

**Done when:** all four modes have real scores and the chosen setting is recorded.

## Phase 3: Answers and guardrail

```text
Phase 3.
1. civicvoice/generate.py: prompt that uses only numbered passages, cites [n] after every sentence, replies INSUFFICIENT if unsupported, never decides eligibility, answers in the user's language. Backends: Gemma 4 E4B local and the Gemini API.
2. civicvoice/guardrail.py: (a) refuse if the top re-ranker score is below tau, (b) handle INSUFFICIENT, (c) check every sentence has a valid citation and every number appears in the cited passage, (d) a judge model checks each claim.
   Test: "Sentence. [1]" keeps its citation; "6" must not match "16"; Tamil and Hindi digits and the Hindi danda.
3. civicvoice/pipeline.py with switches for RAG, re-ranker and guardrail. Refusals in Tamil, Hindi, English with NALSA 15100. Show as_on and retrieved_on.
4. notebooks/03_generation.ipynb: tune tau on the development set only.
5. Draft eval/test.jsonl: 120 questions, 30 per language group, 72 answerable and 48 unanswerable, not paraphrases of dev questions. Do not run the system on it.
```

**Done when:** typed questions get cited answers or refusals in all three languages, and the test set is reviewed.

## Phase 4: Voice

```text
Phase 4.
1. docs/consent_form.md in English, Tamil and Hindi.
2. A recording sheet of 50 questions (not from the test set) and eval/asr_refs.jsonl format with anonymous speaker IDs.
3. civicvoice/asr.py: IndicConformer for Tamil and Hindi, Whisper for English and code-mixed; 16 kHz mono; handle silence and long clips; audio stays in memory.
4. civicvoice/tts.py: gTTS; strip citations and URLs before speaking; still return text if speech fails.
5. eval/wer.py (jiwer, WER and CER, documented normalisation) and notebooks/04_voice.ipynb.
```

**Done when:** voice in and voice out work, and real WER is recorded.

## Phase 5: App and deployment

```text
Phase 5.
1. app_gradio.py over the pipeline: language choice, consent before the microphone, EDITABLE transcript before answering, answer, audio, citations with dates, disclaimer. Usable at 375 px.
2. Privacy wording must match what the code does. Do not log questions or audio.
3. Prepare ZeroGPU Space files and deployment steps. Do not upload anything without asking.
4. A backup Colab demo notebook and a 3-minute demo script.
```

**Done when:** someone outside the team has used the link on a phone.

## Phase 6: Evaluation

```text
Phase 6. No tuning after seeing test results.
1. Record the frozen versions (code file hashes, prompt, tau, config) in docs/freeze.md.
2. eval/run_ablation.py: LLM only, +RAG, +re-ranker, +guardrail on 120 test questions with the same LLM; save every output; resume after disconnects.
3. A blind, shuffled labelling sheet with written rules and a shared set of 50.
4. Metrics with tests: Recall@5, MRR, faithfulness, citation accuracy, refusal accuracy, over-refusal, latency, Cohen's kappa, 95% bootstrap intervals, per language.
5. User study: tasks, System Usability Scale, consent, anonymous CSV.
6. From real results only, write docs/results.md with an error analysis of 15 failures.
```

**Done when:** every number can be regenerated from saved files.

## Phase 7: Report and viva

```text
Phase 7.
1. Draft the report in my college format (ask me for it). Numbers come only from result files. Check every reference.
2. Architecture diagram and charts from real data.
3. List slide corrections and recheck scheme facts against official pages.
4. Finish README.md, write 20 viva questions with answers and a 5-minute demo script.
```

**Done when:** numbers match the files and you have rehearsed twice.

---

## Things already found (tell Antigravity if they come up)

Checked on 29 December 2026:

- myScheme returns 403 to scripts. Save the CM health insurance, PM-JAY and Magalir Urimai pages by hand.
- kmut.tn.gov.in had an expired certificate. Do not click past the warning.
- Tamil Nadu schemes may have changed after the May 2026 change of government. Confirm them.
- The Pudhumai Penn official page mentions only Government schools.
- RTI section 8(1)(j) was replaced from 13 November 2025.
- PM-KISAN guidelines are dated 29 March 2020.
- A free Hugging Face account must be over 30 days old to host a ZeroGPU app.
