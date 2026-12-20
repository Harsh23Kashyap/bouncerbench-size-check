# Data and licences

| Source | Version | Licence | How it is used here |
|---|---|---|---|
| Paper: N. S. Mathews and M. Nagappan, "Is Your Automated Software Engineer Trustworthy?", arXiv 2506.17812 | v1 | arXiv default distribution licence | Read and cited; metric definitions reimplemented. Not redistributed. |
| github.com/uw-swag/BouncerBench | commit 94c157d7ed871852114061a064f216af67af4b7a | No licence file | 14 files (2 dataset CSVs, 12 bouncer output JSONs) read from a local clone, pinned by sha256 in environment/inputs.json. None of its code, text or traces is copied into this package. Public files hold only counts, labels, instance ids and metrics recomputed from it. |
| Hugging Face uw-swag/input-bouncer, output-bouncer, bouncerbench-lite | as listed on the dataset pages | MIT | Cited as the benchmark's data release; the runners read the repository copy above. |
| PatchDiff, Zenodo record 18251378 | as downloaded, md5 matched the record | CC BY 4.0 | Used once for an overlap check (11 of 237 test-passing patches matched); the extension built on it was dropped. Not redistributed. |
| Qwen/Qwen3-Embedding-0.6B (huggingface.co/Qwen/Qwen3-Embedding-0.6B) | revision 97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3, file hashes in environment/amendment-1-inputs.json | Apache 2.0 (model card) | AMENDMENT-1 control C: embeds each patch and ticket on this laptop. Weights not redistributed; the vectors stay private. |
| Qwen2.5-7B-Instruct, 4-bit build qwen2.5:7b-instruct-q4_K_M through ollama | ollama digest 845dbda0ea48, tokenizer revision a09a354 | Apache 2.0 (Qwen2.5-7B-Instruct model card) | AMENDMENT-1 stretch bouncer, 500 calls on 100 tasks. Weights and the raw replies are not redistributed; public files hold counts recomputed from them. |
| SWE-bench Verified instance ids and repository names | as carried in the BouncerBench files | MIT (SWE-bench) | Shown as identifiers in the site's patch inspector. |

Python dependencies (environment/uv.lock): numpy 2.2.6, scipy 1.15.3 and scikit-learn 1.6.1 (BSD 3-Clause), pytest 8.4.1 (MIT). AMENDMENT-1 embedding environment (environment/embed/uv.lock) adds torch 2.7.1 (BSD 3-Clause), transformers 4.53.2 and tokenizers 0.21.2 (Apache 2.0) and safetensors 0.5.3 (Apache 2.0). Website dependencies are listed in website/package-lock.json and THIRD_PARTY_NOTICES.md.

Getting the inputs: clone the repository and check out the commit above (environment/README.md). The runners refuse to start if any of the 14 pinned hashes differs.
