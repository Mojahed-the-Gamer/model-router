# Model Router v0.1.0

A small offline advisory classifier, not an API gateway or autonomous agent. It turns
explicitly supplied metadata/evidence into task-specific candidate and HOLD labels.
It neither calls models nor measures live quota, speed, quality or price.

## Run

Python 3.10+ standard library only. From this directory:

    python -B model_router.py example.json --task text --as-of 100
    python -B -m unittest -v test_model_router

The example uses invented model IDs and timestamps. Supply a JSON catalog with
observed_at (integer Unix UTC seconds) and a models list. Each model has id
(provider/model), declared task list, verified (task -> UTC seconds),
price (catalog_zero boolean, attested_at integer or null), cooldown_until UTC
seconds (0 means none), and outcome (known, unknown, unverified). Unknown
fields and duplicate model IDs/JSON keys are rejected.

Tasks: text, code, reasoning, qa, image, video, audio. A declared modality is
not evidence for another task. The advisory candidate label requires fresh
catalog (6h), task-specific supplied verification (1h), known outcome, no
active cooldown, and zero-price catalog plus fresh supplied attestation (6h).
Candidates sort alphabetically, not by capability or performance. The tool
does not authenticate attestations, verify account quotas, infer true cost,
enforce permissions, dispatch, retry, or rank quality. Output always denies
execution. Explicit independent approval and verified actual provider terms
are necessary for separate execution. No guarantee of free usage.

All inputs remain local and should exclude confidential material. No telemetry,
automatic polling, dependency installation or network features.

License: MIT; see LICENSE. AI-assisted implementation, reviewed and tested locally.

