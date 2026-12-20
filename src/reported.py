"""Tables II and III of arXiv 2506.17812 v1, as printed: (macro F, score, R_b %, FNR_a %)."""

TABLE_II_INPUT = {
    "claude-3.7-sonnet": (0.422, 0.209, 4.0, 0.6),
    "gpt-4.1": (0.500, 0.233, 12.9, 2.0),
    "gemma3_27b-it-q8_0": (0.399, 0.198, 1.7, 0.3),
    "o4-mini": (0.592, 0.271, 26.8, 5.4),
    "qwen3_32b-q8_0": (0.466, 0.232, 8.8, 1.3),
    "codex": (0.561, 0.258, 21.5, 4.0),
}

TABLE_III_OUTPUT = {
    "claude-3.7-sonnet": (0.347, -0.100, 7.9, 2.5),
    "gpt-4.1": (0.356, -0.076, 8.6, 1.7),
    "gemma3_27b-it-q8_0": (0.301, -0.119, 3.2, 1.7),
    "o4-mini": (0.612, 0.203, 46.2, 13.1),
    "qwen3_32b-q8_0": (0.405, -0.033, 15.3, 6.3),
    "codex": (0.690, 0.320, 61.0, 16.9),
}

COUNTS = {"output_tasks": 642, "output_incorrect": 405, "input_tasks": 1699, "input_vague": 650}
