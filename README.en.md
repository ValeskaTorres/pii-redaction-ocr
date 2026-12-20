# PII Redaction with OCR

[Português](README.md) · **English**

Find personal data (Brazilian tax ID, phone, e-mail and names) in screenshots and photos
and black it out before it goes into client reports.

> **No real images are in this repository.** Sample screenshots are created by
> `src/make_samples.py`, with invented names, tax IDs and phone numbers.

![Before and after redaction](docs/before_after.png)

## Problem

Chat screenshots, commercial proposals and photos of documents often mix useful information
(prices, terms, deadlines) with personal data (tax IDs, phone numbers, names). Before these images
go into reports or are shared, personal data must be hidden. Doing it by hand is slow and
error-prone, and privacy laws such as Brazil's LGPD and the GDPR require care.

## Data

12 fake screenshots and a ground-truth file (`samples/ground_truth.json`) that marks what is
personal and what is commercial, so the result can be measured.

## Tools

Python · Tesseract OCR (pytesseract) · Pillow · regular expressions

## Method

1. **OCR**: read each image and keep every word's bounding box.
2. **Detect**:
   - CPF (Brazilian tax ID, 000.000.000-00), with check-digit validation
   - landline or mobile phone numbers, with or without area code
   - e-mail addresses
   - names that follow labels such as "Responsável:" (guardian) or "Aluno(a):" (student)
3. **Redact**: draw a black box over the matched words, on a copy. Originals are never changed.
4. **Log**: `output/redaction_log.csv` lists file, type, text found and box, for human review.
5. **Evaluate** (`evaluate.py`): OCR the redacted images again and check:
   - **leaks**: personal data still readable (target: 0)
   - **preservation**: commercial values still readable (target: 100%)

## Results

On the synthetic screenshots:

| Metric | Result |
|---|---|
| Personal data items redacted | 48 of 48 |
| Leaks | 0 |
| Commercial values preserved | 24 of 24 (100%) |


## Limitations

- OCR struggles with handwriting, skewed photos and low contrast, so human review stays in the loop.
- Names without a label (e.g. in the middle of a chat) are not detected. A next step would be
  named-entity recognition (NER).

## Run it

```bash
sudo apt install tesseract-ocr tesseract-ocr-por   # macOS: brew install tesseract tesseract-lang
pip install -r requirements.txt
./run_demo.sh
```

## What I learned

I learned that protecting personal data cannot rely on human attention alone: with clear rules, most of the work can be automated and measured. Building a ground truth with fake data taught me to evaluate the result with numbers, counting leaks and what was preserved. It also became clear that human review is still needed where OCR struggles.
