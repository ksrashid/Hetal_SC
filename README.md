# HETAL on Speech Commands: A Modified Version

![Overall protocol of HETAL](hetal_protocol.png "HETAL")

This project is a modified version of the official repository for **HETAL: Efficient Privacy-preserving Transfer Learning with Homomorphic Encryption (ICML'23 Oral)** by [Seewoo Lee](https://seewoo5.github.io/)<sup>1*</sup>, Garam Lee<sup>2</sup>, [Jung Woo Kim](https://www.linkedin.com/in/jung-woo-kim-9a522469/)<sup>2</sup>, [Junbum Shin](https://www.linkedin.com/in/junbum-shin-8bb3a3247/)<sup>2</sup>, and [Mun-Kyu Lee](http://ucs.inha.ac.kr/)<sup>3**</sup>.

<sup>1</sup>University of California, Berkeley <sup>2</sup>[CryptoLab](https://www.cryptolab.co.kr/en/home/) <sup>3</sup>Inha University

\* Work done at CryptoLab

\*\* Corresponding author

Paper: [PMLR](https://proceedings.mlr.press/v202/lee23m.html). For updates after publication, see the [arXiv version](https://arxiv.org/abs/2403.14111).

**This version adds an experiment comparing plaintext and encrypted training on 10 keywords from Google Speech Commands. HETAL itself is the work of the authors above.**

**This repository uses the CPU version of the HEaaN library. To use GPU acceleration, please contact stat@cryptolab.co.kr.**

## Installation

### Requirements

* OS: Linux (x86_64)
* Python: 3.8
* Recommended memory: 32GB (minimum: 16GB)

Run all commands from the repository root.

If you don't have Python 3.8, [uv](https://docs.astral.sh/uv/) can install it without changing your system Python:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh   # skip if you already have uv
source ~/.local/bin/env
uv python install 3.8
```

Install pipenv locally, then the project dependencies:

```bash
uv venv --python 3.8 --seed .tools/pipenv
.tools/pipenv/bin/pip install pipenv
mkdir -p .tools/wheels
cp heaan_sdk-0.2.0-cp38-cp38-linux_x86_64.whl .tools/wheels/   # path expected by Pipfile
.tools/pipenv/bin/pipenv install --python "$(uv python find 3.8)"
```

If you already have Python 3.8 and don't want uv, create the environment with `python3.8 -m venv .tools/pipenv` and drop the `--python` option from the last command.

## Speech Commands experiment

### Prepare the data

Remove any old `.npy` files:

```bash
rm -f src/hetal/data/speechcommands/*.npy
```

Download Speech Commands, select the keywords and save the `.npy` files:

```bash
.tools/pipenv/bin/pipenv run python src/hetal/data/speechcommands.py
```

### Generate keys (first run only)

A fresh clone has no HEaaN keys. Plaintext runs need them too, so add `--generate_keys` to your first run:

```bash
.tools/pipenv/bin/pipenv run python src/hetal/run.py --data speechcommands --batch_size 128 --num_epoch 20 --generate_keys
```

The keys are saved in `keys/`, and later runs load them without the flag. This folder contains your secret key, so do not commit it.

### Plaintext training

```bash
.tools/pipenv/bin/pipenv run python src/hetal/run.py --data speechcommands --batch_size 128 --num_epoch 20
```

### Encrypted training

This took about 9.6 hours on a CPU in our run.

```bash
.tools/pipenv/bin/pipenv run python src/hetal/run.py --data speechcommands --encrypted_train --batch_size 128 --num_epoch 20
```

### Learning rate sweep (plaintext)

```bash
for lr in 1.0 0.5 0.3 0.2 0.15 0.1 0.05 0.03 0.02; do
  echo "=== lr $lr ==="
  .tools/pipenv/bin/pipenv run python src/hetal/run.py --data speechcommands --lr $lr --num_epoch 40 --batch_size 128 2>&1 | grep -E "EPOCH 40 VALIDATION LOSS|Test accuracy"
done
```

## Other experiments

See the `README.md` files in `src/hetal` and `src/benchmark`.

## Citation

Use the following BibTeX entry for citation.

```bibtex
@article{lee2023hetal,
  title={HETAL: Efficient Privacy-preserving Transfer Learning with Homomorphic Encryption},
  author={Lee, Seewoo and Lee, Garam and Kim, Jung Woo and Shin, Junbum and Lee, Mun-Kyu},
  journal={ICML},
  year={2023}
}
```

## License

This is available for non-commercial purposes only. See `LICENSE` for details.

## AutoFHE

HETAL is now integrated into CryptoLab's new product, **AutoFHE**. It is available at [autofhe.com](https://autofhe.com/).
