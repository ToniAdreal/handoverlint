# HandoverLint

A small local checker for shift-handover records. It reads a JSON handoff, flags missing or inconsistent fields, checks that every quoted piece of evidence really appears in the source text, and writes an audit report with a SHA-256 fingerprint of the input. A human reviewer decides what to do with the findings.

Built for Arbiter Hacks V1, General Track. Python 3 standard library only. No API keys, no network calls, no model.

## What it checks

- Required metadata (author, record ID, document type, timestamps with timezone)
- Explicit `unknown` and `not_recorded` states. A blank allergy or medication field is never read as "none"
- Category completeness for each handoff
- Exact quote lookup: the evidence quote must appear in the cited source
- Numeric values carry units
- Duplicate IDs
- Overdue actions relative to the handoff creation time, and pending actions with no owner
- A state that says `unknown` or `not_recorded` but also carries a value

## Run it

```
python -m unittest discover -s tests -v
python checker.py fixtures/review.json
python server.py        # then open http://127.0.0.1:8765
```

The web page is a local editor: load the complete example or the flawed example, edit the JSON, run the checks, read the findings and the audit report.

## Results

- 26 unit tests pass (`outputs/test-results-v1.1.txt`).
- A separate 16-case challenge suite written by the author gives 16/16 expected-code matches after fixes. It started at 11/16 and exposed four missing checks, which were then added (`outputs/adversarial-notes.txt`). This is a self-written suite, not an independent benchmark.

## Limits

- All fixtures are invented. No patient data was used.
- A quote match shows traceability, not truth. A wrong quote can still match a wrong source.
- Not a medical device. It makes no diagnosis, dosage or treatment suggestion, and passing the checks does not mean a record is clinically correct.
- No language model, no semantic checking, no EHR or FHIR integration, no authentication. Local use only.

## What was built when

The first version was written on 7 November 2026 (inside the Oct 20 to Dec 20 hackathon period) as a private prototype. The code in this repository is that version plus the v1.1 fixes from the same day. Nothing was added to the checker for this submission beyond the rename and documentation.

AI coding assistance was used to write the code. The design reuses the general idea of deterministic checks and review gates; no third-party code, data or logos were copied.

## License

MIT, see `LICENSE`.
