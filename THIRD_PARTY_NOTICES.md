# Third-party notices

## This study

Code and text written for this study are MIT licensed (LICENSE). Python dependencies: numpy, scipy and scikit-learn (BSD 3-Clause), pytest (MIT), installed from environment/uv.lock, not vendored. The AMENDMENT-1 embedding environment adds torch (BSD 3-Clause), transformers, tokenizers and safetensors (Apache 2.0), installed from environment/embed/uv.lock, not vendored. Website build tools: Vite (MIT) and TypeScript (Apache 2.0), installed from website/package-lock.json, not vendored.

## Code and assets shipped with the website

- Moments loader and the pinned-chapters moment, from tasteskill 2.5.1 by Leonxlnx (https://github.com/Leonxlnx/taste-skill), MIT licence. Copied unchanged into the website's public folder: website/public/kit/moments/moments.js, website/public/kit/moments/lib.js, website/public/kit/moments/pinned-chapters/moment.js, website/public/kit/moments/pinned-chapters/moment.css and website/public/kit/moments/pinned-chapters/meta.json. The licence text ships beside them in website/public/kit/LICENSE.txt.
- Zilla Slab, copyright 2017 The Mozilla Foundation, SIL Open Font License 1.1, self-hosted through the @fontsource/zilla-slab package.
- Karla, copyright 2019 The Karla Project Authors, SIL Open Font License 1.1, self-hosted through the @fontsource-variable/karla package.
- Lucide icons (download, play, pause, rotate-ccw, pin, file-diff, arrow-down, x), ISC licence, https://lucide.dev, written into the page source as inline SVG.

## Methods used without shipping their code

- unslop by Damir Sokolovsky (https://github.com/heydamir/unslop), CC BY 4.0: its nine passes, signs list and token rules guided the design review recorded in website/UNSLOP_REVIEW.md. No unslop text or code ships with the site.

## Data and papers

- Qwen3-Embedding-0.6B and Qwen2.5-7B-Instruct by the Qwen team, Apache 2.0, run locally for AMENDMENT-1 (control C and the stretch bouncer). Weights are not shipped.

- N. S. Mathews and M. Nagappan, "Is Your Automated Software Engineer Trustworthy?", arXiv 2506.17812 v1, arXiv default distribution licence. Cited, not redistributed.
- uw-swag/BouncerBench at commit 94c157d (https://github.com/uw-swag/BouncerBench). The repository has no licence file, so none of its code or text is copied into public files; the site shows only labels, counts and file paths re-computed from its released outputs, and cites the repository.
