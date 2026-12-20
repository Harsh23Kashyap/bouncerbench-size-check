"""Code embeddings for AMENDMENT-1's control C: Qwen3-Embedding-0.6B, last-token pooling, unit length."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MODEL_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "..", "cache", "models",
                                                  "Qwen-Qwen3-Embedding-0.6B-97b0c61"))
MAX_TOKENS = 8192


def model_dir():
    return os.environ.get("EMBED_MODEL_DIR", DEFAULT_MODEL_DIR)


class Embedder:
    """One text per forward pass, so no padding enters any vector; float32 weights."""

    def __init__(self, root=None, device=None):
        import torch
        from transformers import AutoModel, AutoTokenizer

        self.torch = torch
        root = root or model_dir()
        self.device = device or ("mps" if torch.backends.mps.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(root, padding_side="left")
        self.model = AutoModel.from_pretrained(root, torch_dtype=torch.float32, attn_implementation="sdpa")
        self.model = self.model.to(self.device).eval()

    def embed(self, text):
        """Unit vector of the final token's hidden state, tokens used, and the untruncated token count."""
        full = len(self.tokenizer(text)["input_ids"])
        enc = self.tokenizer([text], truncation=True, max_length=MAX_TOKENS, return_tensors="pt")
        with self.torch.inference_mode():
            out = self.model(**{k: v.to(self.device) for k, v in enc.items()})
            vec = out.last_hidden_state[0, -1].to(self.torch.float32)
            vec = vec / vec.norm()
        return vec.cpu().numpy(), int(enc["input_ids"].shape[1]), full
