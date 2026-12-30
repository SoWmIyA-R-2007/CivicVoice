"""Writes notebooks/00_risk_check.ipynb. Edit here, then run this file again."""
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

CELLS = [
("md", """# CivicVoice AI: Phase 0 risk check

Tests whether Tamil speech recognition and Tamil answers are good enough to build on.

**Before you start**
1. **Runtime > Change runtime type > T4 GPU**
2. Open https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual while signed in and accept the terms.
3. Click the key icon on the left, add a secret named `HF_TOKEN` (a *read* token), and allow this notebook to use it.
4. Record 5 short Tamil questions. Any common audio format works. Do not say names, phone numbers or ID numbers.

Run the cells from top to bottom. A model that fails is recorded and the notebook carries on."""),
("code", """!pip install -q -U transformers accelerate bitsandbytes onnxruntime jiwer"""),
("code", """import gc, importlib.metadata as md, json, os, subprocess, time, traceback
import numpy as np
import torch

assert torch.cuda.is_available(), "No GPU. Choose Runtime > Change runtime type > T4 GPU."

try:
    from google.colab import userdata
    os.environ["HF_TOKEN"] = userdata.get("HF_TOKEN")
except Exception as e:
    print("HF_TOKEN not found, so IndicConformer will fail:", type(e).__name__)

report = {
    "gpu": torch.cuda.get_device_name(0),
    "versions": {p: md.version(p) for p in ["torch", "transformers", "accelerate", "bitsandbytes", "onnxruntime"]},
    "asr": {}, "llm": {},
}

def free_gpu():
    gc.collect()
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

def used_gb():
    \"\"\"Memory in use on the whole GPU, including ONNX Runtime.\"\"\"
    free, total = torch.cuda.mem_get_info()
    return round((total - free) / 1e9, 2)

print(json.dumps(report, indent=2))"""),
("md", """## 1. Upload the 5 recordings"""),
("code", """from google.colab import files
uploaded = files.upload()
clips = sorted(uploaded)

def load_audio(path):
    \"\"\"Any format to 16 kHz mono float32.\"\"\"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

audio = {c: load_audio(c) for c in clips}
for c, a in audio.items():
    print(c, round(len(a) / 16000, 1), "seconds")"""),
("md", """**Type exactly what was said in each clip**, in Tamil script and in the order printed above."""),
("code", """references = [
    "",  # clip 1
    "",  # clip 2
    "",  # clip 3
    "",  # clip 4
    "",  # clip 5
]
assert len(references) == len(clips), f"{len(clips)} clips but {len(references)} transcripts"
assert all(r.strip() for r in references), "Fill in every transcript first"
report["clips"] = [{"clip": i + 1, "seconds": round(len(audio[c]) / 16000, 1), "reference": r}
                   for i, (c, r) in enumerate(zip(clips, references))]"""),
("md", """## 2. Speech recognition"""),
("code", """import jiwer

def run_asr(name, load):
    free_gpu()
    entry = {}
    try:
        t = time.time()
        transcribe = load()
        entry["load_s"] = round(time.time() - t, 1)
        entry["outputs"], entry["seconds"] = [], []
        for c in clips:
            t = time.time()
            entry["outputs"].append(transcribe(audio[c]).strip())
            entry["seconds"].append(round(time.time() - t, 2))
        entry["gpu_gb"] = used_gb()
        # Raw text, no normalisation: a rough guide only with 5 clips.
        entry["wer"] = round(jiwer.wer(references, entry["outputs"]), 3)
        entry["cer"] = round(jiwer.cer(references, entry["outputs"]), 3)
    except Exception as e:
        entry["error"] = f"{type(e).__name__}: {e}"[:1500]
        traceback.print_exc()
    report["asr"][name] = entry
    print(json.dumps(entry, ensure_ascii=False, indent=2))

def load_whisper():
    from transformers import pipeline
    p = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo",
                 dtype=torch.float16, device=0)
    return lambda a: p({"raw": a, "sampling_rate": 16000},
                       generate_kwargs={"language": "tamil", "task": "transcribe"})["text"]

run_asr("whisper-large-v3-turbo", load_whisper)"""),
("code", """def load_conformer():
    from transformers import AutoModel
    m = AutoModel.from_pretrained("ai4bharat/indic-conformer-600m-multilingual", trust_remote_code=True)
    def transcribe(a):
        out = m(torch.from_numpy(a).unsqueeze(0), "ta", "ctc")
        return out if isinstance(out, str) else out[0]
    return transcribe

run_asr("indic-conformer-600m", load_conformer)"""),
("md", """If IndicConformer failed, compare the call above with the usage example on its model page. The page is only visible after you accept the terms, so this call could not be checked in advance."""),
("md", """## 3. Tamil answers with Gemma 4 E4B

The passages are quoted from the Tamil Nadu Social Welfare Department website (read on 29 December 2026). They test the model, not whether the schemes are still current. Question 5 is **not** answered in its passage, so the right reply is `INSUFFICIENT`."""),
("code", """TP = ("[Scheme: Tamil Pudhalvan] All boy students who studied from Classes 6 to 12 in Government schools and "
      "Government aided schools in tamil medium will be paid Rs.1,000/- per month directly into their bank account "
      "till the uninterrupted completion of their undergraduate degree, diploma and ITI courses.")
PP = ("[Scheme: Pudhumai Penn] The girl students availing other scholarships are also eligible to enroll in this scheme. "
      "This scheme activity is implemented through online portal 'Penkalvi' wherein the girl students themselves can "
      "apply for the scheme directly.")

questions = [
    ("தமிழ்ப் புதல்வன் திட்டத்தில் மாதம் எவ்வளவு பணம் கிடைக்கும்?", TP, True),
    ("தமிழ்ப் புதல்வன் திட்டம் எந்த மாணவர்களுக்கு?", TP, True),
    ("புதுமைப் பெண் திட்டத்திற்கு எந்த இணையதளத்தில் விண்ணப்பிக்க வேண்டும்?", PP, True),
    ("வேறு உதவித்தொகை பெறும் மாணவிகளும் புதுமைப் பெண் திட்டத்தில் சேரலாமா?", PP, True),
    ("புதுமைப் பெண் திட்டத்திற்கு விண்ணப்பிக்க கடைசி தேதி என்ன?", PP, False),
]

PROMPT = \"\"\"Answer ONLY using the numbered passage. Put [1] at the end of every sentence.
If the passage does not contain the answer, reply exactly: INSUFFICIENT
Answer in Tamil, in short simple sentences.

[1] {passage}

Question: {question}\"\"\"

free_gpu()
entry = {"answers": []}
try:
    from transformers import AutoModelForMultimodalLM, AutoProcessor, BitsAndBytesConfig
    MODEL = "google/gemma-4-E4B-it"
    t = time.time()
    # bfloat16 is slower than float16 on a T4 but avoids float16 overflow.
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                               bnb_4bit_compute_dtype=torch.bfloat16)
    processor = AutoProcessor.from_pretrained(MODEL)
    model = AutoModelForMultimodalLM.from_pretrained(MODEL, quantization_config=quant,
                                                     dtype=torch.bfloat16, device_map={"": 0})
    entry["load_s"] = round(time.time() - t, 1)
    for q, passage, answerable in questions:
        inputs = processor.apply_chat_template(
            [{"role": "user", "content": PROMPT.format(passage=passage, question=q)}],
            tokenize=True, return_dict=True, return_tensors="pt",
            add_generation_prompt=True, enable_thinking=False).to(model.device)
        t = time.time()
        with torch.inference_mode():
            out = model.generate(**inputs, max_new_tokens=300, do_sample=False)
        text = processor.decode(out[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True).strip()
        entry["answers"].append({"question": q, "answerable": answerable, "answer": text,
                                 "seconds": round(time.time() - t, 1)})
        print("Q:", q, "\\nA:", text, "\\n")
    entry["gpu_gb"] = used_gb()
except Exception as e:
    entry["error"] = f"{type(e).__name__}: {e}"[:1500]
    traceback.print_exc()
report["llm"]["gemma-4-E4B-it-4bit"] = entry"""),
("md", """## 4. Your judgement

A Tamil speaker fills this in. For speech, count clips whose **meaning** survived, not perfect spelling."""),
("code", """report["human"] = {
    "whisper_clips_understandable": None,    # 0 to 5
    "conformer_clips_understandable": None,  # 0 to 5
    "gemma_correct": [None] * 5,             # True or False per question
    "gemma_natural_tamil": None,             # 1 (poor) to 5 (natural)
    "notes": "",
}
h = report["human"]
assert None not in h["gemma_correct"] and None not in h.values(), "Fill in every value first"

with open("phase0.json", "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
files.download("phase0.json")"""),
("md", """Put `phase0.json` in the project's `results` folder. Then tell Claude: *I ran the Phase 0 notebook and put the outputs in results/.*"""),
]

nb = new_notebook(
    cells=[(new_markdown_cell if kind == "md" else new_code_cell)(src, id=f"cell-{i:02d}")
           for i, (kind, src) in enumerate(CELLS)],
    metadata={"accelerator": "GPU", "colab": {"gpuType": "T4", "provenance": []},
              "kernelspec": {"display_name": "Python 3", "name": "python3"},
              "language_info": {"name": "python"}},
)
nbformat.validate(nb)
out = Path(__file__).resolve().parents[1] / "notebooks" / "00_risk_check.ipynb"
nbformat.write(nb, out)
print("wrote", out)
