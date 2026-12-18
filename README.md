# Cross-Lingual Sentiment and Intent Alignment for Low-Resource Languages

Hindi (hi), Bengali (bn), Marathi (mr), Assamese (as). One shared multilingual encoder (MuRIL or XLM-R) with two heads:
**sentiment** (negative / positive) and **intent** (inquiry / opinion / factual). The model is trained on Hindi only and
evaluated zero-shot and few-shot on the other three languages. Every prediction comes with per-class softmax probabilities.
Designed to run on a free-tier Kaggle or Colab GPU (FP16 + gradient accumulation, peak memory about 6 GB).

## Status
| Week | Scope | State |
|---|---|---|
| 1 | Data curation, preprocessing, intent labeling, tokenizer fertility | done |
| 2 | Model selection (XLM-R vs MuRIL), shared encoder with two heads, FP16 + accumulation | done |
| 3 | Learning-rate tuning, softmax confidence, zero-shot and few-shot evaluation, accuracy and macro/micro F1 | done |
| 4 | Final modular notebook, evaluation report, analytical summary | to follow |

## Repository layout
```
.
├── README.md
├── requirements.txt
├── docs/                      problem statement and implementation plan (PDF)
├── Notebooks/
│   ├── week-1.ipynb           data acquisition, cleaning, intent projection, splits, fertility
│   ├── week-2.ipynb           model, FP16 training, XLM-R vs MuRIL, multi-seed check
│   ├── week-3.ipynb           LR sweep, zero-shot test evaluation, baselines, confidence, few-shot
│   └── intent_rules_v3.py     rule-based English intent labeler (final version, v3)
├── Data/                      train/val/test parquet files per language and task, intent audit, fertility
├── Results/
│   ├── fertility.csv
│   ├── audit/                 intent-label audit (v1 pilot and v3)
│   ├── week2/                 model comparison, training histories, multi-seed results
│   └── week3/                 LR sweep, test metrics, predictions, baselines, confidence, few-shot, figures
└── Checkpoints/               trained weights (NOT in git: see Checkpoints/README.md)
```

## Data
- **Sentiment:** IndicSentiment product reviews, 998 per language, the same reviews translated into each language, aligned 70/15/15 splits (698 / 150 / 150).
- **Intent:** English-Indic translation pairs (Samanantar). The English side is labeled by `Notebooks/intent_rules_v3.py` and the label is copied to the translation (annotation projection). A "?" agreement filter keeps a pair only if the translation contains "?" exactly when the label is *inquiry*. Intent labels are therefore **silver** (about 86% agreement in an audit, lower for Assamese).
- Sentiment is **binary**: the data has no neutral class.

## Results so far (test sets, macro-F1, trained on Hindi)
| | hi | bn | mr | as |
|---|---|---|---|---|
| Sentiment, MuRIL | 0.953 | 0.886 | 0.907 | 0.887 |
| Sentiment, XLM-R (tuned, lr 3e-5) | 0.940 | 0.933 | 0.913 | 0.846 |
| Intent, MuRIL | 0.926 | 0.928 | 0.926 | 0.818 |
| Intent, XLM-R (tuned, lr 3e-5) | 0.922 | 0.938 | 0.910 | 0.850 |

Full tables (accuracy, micro-F1, macro-F1, per-class F1) are in `Results/week3/week3_test_metrics.csv`.
Sentiment test sets have only 150 reviews per language (about 2.5 points of standard error), so small differences are not reliable.

## Running the notebooks
The notebooks were written for Kaggle (GPU T4, Internet on, an `HF_TOKEN` secret). Run them in order:
1. `week-1.ipynb` builds the data (already provided in `Data/`).
2. `week-2.ipynb` trains the Hindi models; attach the week-1 data as an input.
3. `week-3.ipynb` needs the week-1 data and the week-2 checkpoints (`best_muril.pt`, `best_xlmr.pt`) as inputs.

Locally: `pip install -r requirements.txt`.

## Checkpoints
Weights are about 1 GB each, above GitHub's 100 MB file limit, so they are not stored here. See `Checkpoints/README.md`.
