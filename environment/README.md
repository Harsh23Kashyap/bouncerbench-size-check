# Research environment

The website build and saved-data checks do not need this environment. For inspection of the Python analysis, use uv and CPython 3.12, pinned by pyproject.toml and uv.lock. Keep the environment outside the tracked release tree. From the repository root:

```sh
UV_PROJECT_ENVIRONMENT=/absolute/path/to/bouncer-analysis-env uv sync --project environment --python 3.12 --frozen
```

This installs the analysis dependencies; it does not acquire the research inputs or run a study. Use that environment’s Python executable for the selected checks. Tests include fitting and resampling routines; a full test run is separate from building the website.

The main runners need a separately acquired BouncerBench checkout at commit `94c157d7ed871852114061a064f216af67af4b7a`. Set `BOUNCERBENCH_REPO` to its absolute path. The loader checks 14 files against environment/inputs.json before a sealed run starts. Without the variable it looks at `../../cache/src/uw-swag-BouncerBench` relative to the package. The upstream repository had no licence statement at acquisition and is not redistributed here.

The original seals match their referenced public files, but the public source does not include the upstream dataset clone. Do not replace input hashes, rewrite seals or treat a missing-input failure as a new scientific result.

AMENDMENT-1 additionally requires the pinned Qwen3-Embedding-0.6B checkpoint, tokenizer and model files described in amendment-1-inputs.json, a separate locked environment under environment/embed, and retained embeddings for analysis. The stretch runner requires its pinned Ollama model and tokenizer. These are not installed by the main environment command. Its original 500 replies are represented publicly by saved summaries; the raw replies and embedding vectors remain private.

`vendor/prt` supplies only integrity and receipt helpers. It does not supply the historical `python -m prt heavy` scheduler. See scripts/README.md and validate/README.md before executing any retained runner.
