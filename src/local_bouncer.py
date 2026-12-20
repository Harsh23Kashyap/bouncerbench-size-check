"""AMENDMENT-1 stretch: the paper's output-bouncer prompt sent to a local 4-bit model on the shared ollama server.

The prompt, user template and response schema are read at run time from the pinned clone of the paper's repository
(it has no licence, so none of its text is copied into this package).
"""
import ast
import json
import os
import textwrap
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TOKENIZER = os.path.normpath(os.path.join(HERE, "..", "..", "..", "cache", "models",
                                                  "Qwen-Qwen2.5-7B-Instruct-tokenizer-a09a354", "tokenizer.json"))
HOST = "http://127.0.0.1:11434"
BOUNCE_LABELS = ("BROAD_MISSING_KEY_ASPECTS", "INCORRECT")
PROMPT_TOKEN_BUDGET = 7000


def paper_prompt_parts(repo_root):
    """System prompt, user template and JSON schema as the paper's runner builds them for ollama models."""
    with open(os.path.join(repo_root, "prompts", "output_bouncer.txt")) as f:
        system = f.read().strip()
    with open(os.path.join(repo_root, "4_simple_bouncer_experiment.py")) as f:
        tree = ast.parse(f.read())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "output_bouncer")
    template = None
    for node in ast.walk(fn):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "user_prompt" for t in node.targets):
            template = textwrap.dedent(node.value.func.value.args[0].value)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "OutputBouncerResponse")
    description = labels = None
    for stmt in cls.body:
        if isinstance(stmt, ast.AnnAssign) and stmt.target.id == "explanation":
            description = next(k.value.value for k in stmt.value.keywords if k.arg == "description")
        if isinstance(stmt, ast.AnnAssign) and stmt.target.id == "label":
            labels = [e.value for e in stmt.annotation.slice.elts]
    if template is None or description is None or not labels:
        raise ValueError("could not read the output-bouncer prompt from the pinned runner")
    schema = {"properties": {"explanation": {"description": description, "title": "Explanation", "type": "string"},
                             "label": {"enum": labels, "title": "Label", "type": "string"}},
              "required": ["explanation", "label"], "title": "OutputBouncerResponse", "type": "object"}
    return system, template, schema


class PromptBuilder:
    """Fills the paper's template; drops whole trailing patch lines only when the prompt exceeds the token budget."""

    def __init__(self, repo_root, tokenizer_path=DEFAULT_TOKENIZER):
        from tokenizers import Tokenizer

        self.system, self.template, self.schema = paper_prompt_parts(repo_root)
        self.tok = Tokenizer.from_file(tokenizer_path)
        self.system_tokens = self.count(self.system)

    def count(self, text):
        return len(self.tok.encode(text, add_special_tokens=False).ids)

    def build(self, patch, issue):
        user = self.template.format(issue_description=issue, generated_response=patch)
        tokens = self.system_tokens + self.count(user)
        if tokens <= PROMPT_TOKEN_BUDGET:
            return user, tokens, False
        lines = patch.split("\n")
        lo, hi = 0, len(lines)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            cand = self.template.format(issue_description=issue, generated_response="\n".join(lines[:mid]))
            if self.system_tokens + self.count(cand) <= PROMPT_TOKEN_BUDGET:
                lo = mid
            else:
                hi = mid - 1
        user = self.template.format(issue_description=issue, generated_response="\n".join(lines[:lo]))
        return user, self.system_tokens + self.count(user), True


def chat(model, system, user, schema, options, timeout=900, host=HOST):
    body = {"model": model, "stream": False, "format": schema, "options": options,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    req = urllib.request.Request(host + "/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def parse_label(content, labels):
    """The label from a schema-constrained reply, or None when the reply is not valid JSON with a known label."""
    try:
        label = json.loads(content).get("label")
    except (ValueError, AttributeError):
        return None
    return label if label in labels else None


def model_digest(model, host=HOST):
    with urllib.request.urlopen(host + "/api/tags", timeout=30) as r:
        tags = json.loads(r.read())
    return next((m["digest"] for m in tags["models"] if m["name"] == model), None)
