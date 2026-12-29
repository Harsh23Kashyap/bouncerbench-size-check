# Analysis tests

The original suite contains 23 pytest tests: 15 for metrics, the cohort split, controls and runner guards, plus eight for the amendment’s code. Some tests fit models or generate statistical resamples; the full suite is not required to build the saved-data website.

From the repository root, using the external locked Python 3.12 environment described in environment/README.md:

```sh
PYTHONPATH=vendor /absolute/path/to/bouncer-analysis-env/bin/python -B -m pytest -q -p no:cacheprovider tests
```

The archived run reported 23 passes. That is a historical result, not a claim that a fresh run has been performed on the current machine. For the ordinary website projection check and exported-card verification, use website/README.md.
