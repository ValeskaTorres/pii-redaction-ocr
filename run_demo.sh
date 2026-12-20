#!/usr/bin/env bash
# Generate fake samples, redact them and measure the result.
set -euo pipefail
python src/make_samples.py
python src/redact.py
python src/evaluate.py
