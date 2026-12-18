# Checkpoints (not stored in git)

Each `.pt` file is a PyTorch `state_dict` of `MultiTaskNLU` (about 0.95 GB for MuRIL, 1.1 GB for XLM-R), larger than GitHub allows.

| File | Model | Learning rate | Notes |
|---|---|---|---|
| `best_muril.pt` | `google/muril-base-cased` | 2e-5 | Week 2, trained on Hindi, seed 42 |
| `best_xlmr.pt` | `xlm-roberta-base` | 2e-5 | Week 2 |
| `best_xlmr_lr3e-05.pt` | `xlm-roberta-base` | 3e-5 | Week 3, selected on Hindi validation ("tuned") |
| `best_muril_lr5e-05.pt` | `google/muril-base-cased` | 5e-5 | Week 3 sweep |

Regenerate them by running `Notebooks/week-2.ipynb` and `Notebooks/week-3.ipynb` on a GPU, or host them on Hugging Face Hub / a GitHub Release and place them in this folder.
