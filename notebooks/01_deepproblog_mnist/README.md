# DeepProbLog MNIST Addition Experiment

This experiment checks that DeepProbLog can train a digit network through an
addition rule using only the final sum as supervision.

## Run

From the project root:

```powershell
C:\dpl-venv\Scripts\python.exe notebooks\01_deepproblog_mnist\small_subset_experiment.py
```

## Verified result

- Training pairs: 200
- Test pairs: 200
- Epochs: 1
- Inference: exact
- Random seed: 0
- Addition accuracy: 14.5%
- Verified: 3 December 2026 on CPU

The intentionally small dataset keeps the learning exercise quick. The low
accuracy is expected and is not a model-quality claim; the result verifies that
the neural network, logic program, training loop, and evaluation path work
together.

The PySwip warning is harmless for this experiment because PySwip is only
needed by the approximate engine. This experiment uses `ExactEngine`.
