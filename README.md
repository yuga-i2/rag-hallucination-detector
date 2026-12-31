# RAG hallucination detector

Checks whether an answer is supported by a supplied passage. It returns
**Supported** or **Not supported**, with a confidence score. It checks answers;
it does not generate them.

## Features

- Gradio chat UI: provide a source, then submit answers for independent checks.
- Upload PDF, DOCX, or TXT source files (up to 10 MB); extracted text can be reviewed
  and edited before use. Long PDFs can be narrowed by page range.
- FastAPI endpoints: `POST /check`, `GET /stats`, and `GET /health`.
- SQLite stores check and evaluation metadata, not source or answer text.
- Docker Compose configuration for the API and UI is included, but Docker has not
  been tested for this project.

## How it works

Answers are split into sentences. The source is divided into overlapping 120-word
windows (90-word stride); each sentence is compared with its two closest windows.
The lowest sentence support score is used for the answer. Thresholds are selected
to maximise F1 on validation data. The API serves the method with the best
validation F1.

| Method | Model |
|---|---|
| similarity | all-MiniLM-L6-v2 cosine similarity |
| nli | nli-deberta-v3-xsmall entailment probability |
| finetuned | distilroberta-base trained on sentence pairs from span labels |

## Data and licences

The project uses RAGTruth, pinned in the code to commit
`c103204b9ce28d6bbad859304bf30de72b8ed8fe` under its MIT licence. Its response
labels are character spans; an answer is labelled not supported if it has any
labelled span, including `implicit_true`. Rows not marked `good` are dropped.
The official test split is retained; 15% of training passages are used for
validation (seed 42), with no passage shared across splits.

Model licences are separate; check each model card. Training and evaluation
download the dataset and models as needed.

## Setup

Use Python 3.10–3.12:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python check_system.py
```

On Linux or macOS, activate with `source .venv/bin/activate`. For an NVIDIA GPU
on Windows, install the CUDA build of torch 2.8.0 using the command provided by
pytorch.org.

## Run

Run tests and inspect the dataset split:

```text
pytest
python -m hd.data
```

Train and evaluate (full runs download data/models and training is intended for a
GPU):

```text
python -m hd.train
python -m hd.evaluate
```

For a smoke test, run `python -m hd.train --quick` and then
`python -m hd.evaluate --quick`. Quick-run numbers are not meaningful; the quick
model writes to `artifacts-quick/` and can be selected with
`ARTIFACTS_DIR=artifacts-quick`.

Start the API and UI in separate terminals after evaluation has produced model
artifacts:

```text
uvicorn app.api:app --no-access-log
python -m app.ui
```

The API docs are at `/docs`; the UI is at `http://127.0.0.1:7860`. The UI accepts
up to 50,000 source characters. Scanned PDFs without selectable text are not
processed with OCR.

## Results

<!-- RESULTS START -->
Device: cuda. Test answers: 2675. Positive class: not supported.

| Method | Precision | Recall | F1 | ms/answer | Cut off (test) | Threshold |
|---|---|---|---|---|---|---|
| similarity | 0.463 | 0.820 | 0.592 | 29.6 | 2509 | 0.291 |
| nli | 0.386 | 0.968 | 0.552 | 93.5 | 884 | 0.025 |
| finetuned | 0.551 | 0.866 | 0.674 | 60.9 | 841 | 0.944 |
<!-- RESULTS END -->

Flagging every answer gives precision 0.353, recall 1.000, and F1 0.521.
Timings are from the machine that ran `hd.evaluate`.

## Error analysis

On the fine-tuned model, 792 of 2,675 answers were mistakes: about 666 false
alarms and 126 misses. Mistakes by task were Data2txt 297/900, Summary 266/900,
and QA 229/875. There were 280 mistakes on cut-off inputs.

Examples from [`reports/errors.md`](reports/errors.md):

- **False alarm:** a bar-graph answer about gathering data and labeling axes was
  flagged despite having no annotated hallucination spans.
- **Miss:** an oven-drawer answer added that it was intended for warming food
  rather than storage.
- **Miss:** a summary said a worker sued the EEOC; the report's source says the
  EEOC sued Dollar General.

## Privacy

Source and answer text are not written to the database; SQLite records lengths,
verdicts, scores, model versions, timings, and evaluation metadata. Uploaded
temporary files are deleted after extraction. The upload name is shown in the
current UI only and is not logged or persisted. The API has no authentication,
so keep it on localhost.

## Limitations

- English only; RAGTruth is from 2023 and covers QA, Summary, and Data2txt.
- Correct short paraphrases can be rejected. Word-overlap retrieval can choose
  the wrong evidence window, particularly for paraphrases and JSON sources.
- Sentences are scored independently, so pronouns and cross-sentence reasoning
  are weak points; taking the minimum score makes long answers more likely to
  be flagged.
- Sentence splitting errors (for example, with lists or abbreviations) can
  change a verdict.
- Confidence measures distance from the selected threshold; it is not a
  calibrated probability. “Supported” means backed by the passage, not
  necessarily true in the real world.
