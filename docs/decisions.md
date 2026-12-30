# Decisions

## 2026-12-29: Phase 0

- **Python 3.14 stays.** Current releases of all libraries we need, including torch and faiss-cpu, support it on Windows.
- **Model IDs checked on Hugging Face.** Licences: IndicConformer, Whisper turbo and BGE-M3 are MIT; the BGE re-ranker and Gemma 4 are Apache 2.0. IndicConformer is gated, so its terms must be accepted first.
- **Hosting:** Gradio on ZeroGPU. Free accounts must be over 30 days old. The 2 minutes of daily GPU time for signed-out visitors is a real limit for the demo.
- **myScheme pages are not downloaded by script.** The site returns 403 to automated requests.
- **kmut.tn.gov.in is not downloaded by script.** Its security certificate has expired.
- **Tamil Nadu schemes may have changed.** The state government changed in May 2026. News sites report a possible new name and amount for the women's scheme; this is not confirmed by an official source.
- **Space files live in `hf_spaces/`, not `spaces/`.** A folder named `spaces` hides Hugging Face's `spaces` library when running from the project root.

## 2026-12-29: Document check (7 of 10 collected)

- **All 7 downloaded files were opened.** Each is the right document and has readable text, with no scanned pages. Both Acts show every section number (RTI 1-31, Consumer Protection 1-107).
- **RTI Act:** as on 18 November 2025. Includes the 2019 amendment and the 2023 change to section 8(1)(j) on personal information, in force from 13 November 2025. Older summaries of this clause are out of date.
- **Consumer Protection Act:** as on 1 September 2026. Includes the 2021 and 2026 Tribunals Reforms changes.
- **PM-KISAN:** guidelines revised as on 29 March 2020. Later changes may be missing.
- **Pudhumai Penn:** the page only mentions Government schools. Our project guide says it was extended to Tamil-medium aided schools from 2024-25. Find an official source before relying on this eligibility rule.
- **No date is printed** on the Pudhumai Penn, Tamil Pudhalvan, PMAY-U 2.0 and PMUY pages, so `as_on` is blank. The app should show the retrieved date instead.
- **For Phase 1:** each Act PDF ends with the original Bill's Statement of Objects and Reasons. It is not law, so keep it out of the section chunks. Footnotes and the "IndiaCode" page mark also need removing.
- **Still to collect by hand:** kmut, cmchis, pmjay.

## To decide after the notebook

- Is Tamil speech recognition usable? TODO
- Is Tamil answer generation usable? TODO
- Hello app link and GPU result: TODO
