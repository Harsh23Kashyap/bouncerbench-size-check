# Environment

Setup on a fresh machine (macOS or Linux, no GPU):

1. Install uv (https://docs.astral.sh/uv/).
2. Create the environment from the lock:
   ```
   cd environment
   uv sync --python 3.12 --frozen
   ```
3. Get the released BouncerBench outputs (the repository has no licence, so it is not redistributed here):
   ```
   git clone https://github.com/uw-swag/BouncerBench <clone_dir>
   git -C <clone_dir> checkout 94c157d7ed871852114061a064f216af67af4b7a
   export BOUNCERBENCH_REPO=<clone_dir>
   ```
   Without the variable the code looks for the clone at ../../cache/src/uw-swag-BouncerBench relative to the package.
4. Check the pinned inputs and run the tests:
   ```
   environment/.venv/bin/python -m pytest -q tests
   ```

5. For AMENDMENT-1 only: a second environment with torch and transformers (`cd environment/embed && uv sync --python 3.12 --frozen`), the embedding model Qwen/Qwen3-Embedding-0.6B at revision 97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3 in ../../cache/models/Qwen-Qwen3-Embedding-0.6B-97b0c61 (or EMBED_MODEL_DIR), and for the stretch run a local ollama server with qwen2.5:7b-instruct-q4_K_M and the Qwen2.5-7B-Instruct tokenizer.json. environment/amendment-1-inputs.json pins every one of these files by sha256.

Files:

- pyproject.toml and uv.lock: the locked Python dependencies.
- inputs.json: sha256 of the 14 repository files the runners read. A runner refuses to start if any differs.
- embed/pyproject.toml and embed/uv.lock: the AMENDMENT-1 environment (same numpy, scipy and scikit-learn pins, plus torch 2.7.1, transformers 4.53.2, tokenizers 0.21.2, safetensors 0.5.3).
- amendment-1-inputs.json: sha256 of the embedding model files, the two prompt files read from the paper's repository, the tokenizer, and the ollama model digest.

The sealed runners (scripts/run_reproduction.py, scripts/run_extension.py) also refuse to start unless results/freeze.json matches the sealed files, and they never write into an existing results directory.
