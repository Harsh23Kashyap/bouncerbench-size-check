"""Surface features a bouncer could see without reading the code: sizes of the patch and the ticket."""
import math

NAMES = ["log_patch_chars", "log_lines_added", "log_lines_removed", "log_files", "log_hunks", "touches_tests",
         "log_issue_words"]


def patch_features(patch, problem_statement):
    added = removed = files = hunks = 0
    touches_tests = 0
    for line in patch.splitlines():
        if line.startswith("diff --git"):
            files += 1
            if "test" in line.lower():
                touches_tests = 1
        elif line.startswith("@@"):
            hunks += 1
        elif line.startswith("+") and not line.startswith("+++"):
            added += 1
        elif line.startswith("-") and not line.startswith("---"):
            removed += 1
    return [math.log1p(len(patch)), math.log1p(added), math.log1p(removed), math.log1p(files), math.log1p(hunks),
            float(touches_tests), math.log1p(len(problem_statement.split()))]
