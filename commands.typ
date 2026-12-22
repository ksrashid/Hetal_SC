= Running the Experiments
All commands are run from the `HETAL` root directory. The included HEaaN wheels require Linux x86_64 and Python 3.8.

== Setup
Install pipenv locally, then the project dependencies and the HEaaN wheels:
```bash
python3.8 -m venv .tools/pipenv
.tools/pipenv/bin/pip install pipenv
.tools/pipenv/bin/pipenv install
.tools/pipenv/bin/pipenv run pip install ./heaan-0.1.0+cpu-cp38-cp38-linux_x86_64.whl ./heaan_sdk-0.2.0-cp38-cp38-linux_x86_64.whl
```

== Data
Clean up the old `.npy` files:
```bash
rm -f src/hetal/data/speechcommands/*.npy
```

Download Speech Commands, select the keywords and save the `.npy` files:
```bash
.tools/pipenv/bin/pipenv run python src/hetal/data/speechcommands.py
```

== Plaintext training
```bash
.tools/pipenv/bin/pipenv run python src/hetal/run.py --data speechcommands --batch_size 128 --num_epoch 20
```

== Encrypted training
This took about 9.6 hours on a CPU in our run.
```bash
.tools/pipenv/bin/pipenv run python src/hetal/run.py --data speechcommands --encrypted_train --batch_size 128 --num_epoch 20
```

== Learning rate sweep (plaintext)
```bash
for lr in 1.0 0.5 0.3 0.2 0.15 0.1 0.05 0.03 0.02; do
  echo "=== lr $lr ==="
  .tools/pipenv/bin/pipenv run python src/hetal/run.py --data speechcommands --lr $lr --num_epoch 40 --batch_size 128 2>&1 | grep -E "EPOCH 40 VALIDATION LOSS|Test accuracy"
done
```
