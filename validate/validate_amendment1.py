"""Separately implemented validation of the AMENDMENT-1 analysis: control A under the pinned rules, control C from
the saved embeddings, the chance baseline and the amended primary endpoint.

Written from AMENDMENT-1.md, PROTOCOL.md, the released BouncerBench files and the run outputs only. It imports
nothing from src/ or scripts/; the scoring helpers come from validate/validate_bouncer.py, the first validator.
Tolerances and the gating list below were fixed before the first run of this file.
Writes results/amendment-1-validation.json and refuses to overwrite it.

Run: environment/.venv/bin/python validate/validate_amendment1.py
"""
import copy
import hashlib
import io
import json
import math
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_bouncer as vb  # noqa: E402

warnings.filterwarnings("ignore", category=RuntimeWarning)

PACKAGE = vb.PACKAGE
ROOT = vb.ROOT
OUT = os.environ.get("VALIDATION_OUT", os.path.join(PACKAGE, "results", "amendment-1-validation.json"))
MODEL_DIR = os.path.join(ROOT, "cache", "models", "Qwen-Qwen3-Embedding-0.6B-97b0c61")
TOL = 1e-12          # rank-based statistics (recall at a false-bounce rate, gaps, AUC, shares): exact
SCORE_TOL = 1e-6     # control scores of a separately written fit against the saved control-scores.npz
NORM_TOL = 1e-5      # unit length of float32 embeddings
MAX_TOKENS = 8192
FLOOR = 20
MIN_FINITE_SHARE = 0.95
MODELS = vb.MODELS
CS = [10.0 ** k for k in np.arange(-4.0, 1.0 + 1e-9, 0.5)]
GATING_CONTROLS = ("A", "B", "C")
VARIANTS = ("C_fixed_penalty", "C_embeddings_only")
OUTPUT_FILES = {
    "ext": "results/extension/extension.json",
    "am1": "results/amendment-1/amendment-1.json",
    "scores": "results/amendment-1/control-scores.npz",
    "emb": "results/amendment-1-embeddings/embeddings.npz",
    "meta": "results/amendment-1-embeddings/meta.json",
}


# Features and designs, as AMENDMENT-1 "Control A, pinned" states them.
def pinned_features(patch, ticket):
    lines = patch.splitlines()
    heads = [x for x in lines if x.startswith("diff --git")]
    added = sum(1 for x in lines if x.startswith("+") and not x.startswith("+++"))
    removed = sum(1 for x in lines if x.startswith("-") and not x.startswith("---"))
    hunks = sum(1 for x in lines if x.startswith("@@"))
    flag = float(any("test" in x.lower() for x in heads))
    return [math.log1p(len(patch)), math.log1p(added), math.log1p(removed), math.log1p(len(heads)),
            math.log1p(hunks), math.log1p(len(ticket.split())), flag]


def design_a(tasks):
    x = np.array([pinned_features(t["patch"], t["ticket"]) for t in tasks], dtype=np.float64)
    repos = sorted({t["repo"] for t in tasks})
    onehot = np.array([[t["repo"] == r for r in repos] for t in tasks], dtype=np.float64)
    return np.hstack([x, onehot])


def design_c(tasks, emb, kind):
    p = np.array([emb[t["id"]][0] for t in tasks], dtype=np.float64)
    q = np.array([emb[t["id"]][1] for t in tasks], dtype=np.float64)
    if kind == "C_embeddings_only":
        return np.hstack([p, q])
    return np.hstack([p, q, design_a(tasks)])


def make_model(kind, seed):
    if kind == "A":
        return LogisticRegression(C=1.0, max_iter=2000)
    if kind == "C_fixed_penalty":
        return LogisticRegression(C=1.0, max_iter=5000)
    return LogisticRegressionCV(Cs=CS, cv=StratifiedKFold(5, shuffle=True, random_state=seed),
                                scoring="neg_log_loss", max_iter=5000)


def oof_one_seed(args):
    x, truth, seed, kind = args
    oof = np.zeros(len(truth))
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(x, truth):
        sc = StandardScaler().fit(x[tr])
        oof[te] = make_model(kind, seed).fit(sc.transform(x[tr]), truth[tr]).predict_proba(sc.transform(x[te]))[:, 1]
    return oof


def crossfit(x, truth, kind, pool):
    oofs = list(pool.map(oof_one_seed, [(x, truth, s, kind) for s in range(1, 6)]))
    return np.sum(oofs, axis=0) / 5


def loro_scores(tasks, truth):
    """Leave-one-repository-out control without repository columns (PROTOCOL.md secondary)."""
    x = np.array([pinned_features(t["patch"], t["ticket"]) for t in tasks], dtype=np.float64)
    repos = np.array([t["repo"] for t in tasks])
    out = np.zeros(len(tasks))
    for r in sorted(set(repos)):
        te, tr = repos == r, repos != r
        sc = StandardScaler().fit(x[tr])
        out[te] = LogisticRegression(C=1.0, max_iter=2000).fit(sc.transform(x[tr]), truth[tr]).predict_proba(
            sc.transform(x[te]))[:, 1]
    return out


# Loading.
def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_outputs():
    files = {k: vb.read_bytes(os.path.join(PACKAGE, p)) for k, p in OUTPUT_FILES.items()}
    return files, parse_outputs(files)


def parse_outputs(files):
    z = np.load(io.BytesIO(files["emb"]))
    s = np.load(io.BytesIO(files["scores"]))
    return {"ext": json.loads(files["ext"]), "am1": json.loads(files["am1"]), "meta": json.loads(files["meta"]),
            "emb": {k: z[k] for k in z.files}, "scores": {k: s[k] for k in s.files}}


def build_tasks(raw):
    tasks, _ = vb.build(raw)
    return tasks


def cohort(tasks):
    return [t for t in tasks if not vb.in_dev_slice(t["id"])]


def compute_validator_scores(raw, out, pool):
    """The expensive part, run once on the unaltered inputs."""
    started = time.time()
    tasks = build_tasks(raw)
    held = cohort(tasks)
    truth = np.array([t["incorrect"] for t in held])
    t_all = np.array([t["incorrect"] for t in tasks])
    e = out["emb"]
    emb = {i: (p, q) for i, p, q in zip(e["instance_id"].tolist(), e["patch"], e["ticket"])}
    sc = {"held_ids": [t["id"] for t in held], "all_ids": [t["id"] for t in tasks], "seconds": {}}
    sc["A"] = crossfit(design_a(held), truth, "A", pool)
    sc["A_all"] = crossfit(design_a(tasks), t_all, "A", pool)
    sc["B"] = np.array([math.log1p(len(t["patch"])) for t in held])
    sc["B_all"] = np.array([math.log1p(len(t["patch"])) for t in tasks])
    sc["loro"] = loro_scores(held, truth)
    sc["loro_all"] = loro_scores(tasks, t_all)
    sc["seconds"]["A"] = round(time.time() - started, 1)
    for kind in ("C",) + VARIANTS:
        t0 = time.time()
        sc[kind] = crossfit(design_c(held, emb, kind), truth, kind, pool)
        sc["seconds"][kind] = round(time.time() - t0, 1)
    return sc


# Checks.
class Checks(vb.Checks):
    def note(self, name, ok, detail=""):
        self.secondary.append({"name": name, "ok": bool(ok), "detail": detail})


def fbr_of(bounce, truth):
    return float(bounce[truth == 0].mean())


def recall_of(bounce, truth):
    return float(bounce[truth == 1].mean())


def core(raw, files, out, sc):
    """Every check on one set of inputs; corruption tests call it on altered copies and expect a failure."""
    ck = Checks()
    rec = {}
    for rel, pin in raw["pins"].items():
        ck.add(f"sha256 BouncerBench {rel}", sha(raw["files"][rel]) == pin, "matches environment/inputs.json")
    meta, am1, ext, emb, cs = out["meta"], out["am1"], out["ext"], out["emb"], out["scores"]
    emb_sha = sha(files["emb"])
    ck.add("embeddings.npz sha256 equals meta.json and amendment-1.json",
           emb_sha == meta["embeddings_sha256"] == am1["embeddings_sha256"], emb_sha)

    tasks = build_tasks(raw)
    ids = [t["id"] for t in tasks]
    held = cohort(tasks)
    dev = [t for t in tasks if vb.in_dev_slice(t["id"])]
    truth = np.array([t["incorrect"] for t in held])
    repos = [t["repo"] for t in held]
    counts = (len(held), int(truth.sum()), int((1 - truth).sum()), len(set(repos)))
    ck.add("cohort 507 tasks, 318 incorrect, 189 correct, 12 repositories (PROTOCOL.md rule)",
           counts == (507, 318, 189, 12), str(counts))
    ck.add("development slice 135 tasks, 87 incorrect, 10 repositories",
           (len(dev), sum(t["incorrect"] for t in dev), len({t["repo"] for t in dev})) == (135, 87, 10), "")
    ck.add("cohort counts equal amendment-1.json",
           (am1["cohort"]["tasks"], am1["cohort"]["incorrect"], am1["cohort"]["repos"]) ==
           (len(held), int(truth.sum()), len(set(repos))), json.dumps(am1["cohort"]))
    ck.add("output ground truth: pass fraction from tests_status equals output_quality",
           all(abs(t["pf"] - t["quality"]) <= TOL for t in tasks), f"{len(tasks)} rows")
    ck.add("instance ids unique", len(set(ids)) == len(ids), "")

    # Embeddings file.
    e_ids = emb["instance_id"].tolist()
    ck.add("embeddings: instance ids equal the 642 released tasks in CSV order", e_ids == ids, "")
    shapes_ok = emb["patch"].shape == (len(ids), 1024) == emb["ticket"].shape and \
        emb["patch"].dtype == np.float32 == emb["ticket"].dtype
    ck.add("embeddings: two float32 vectors of 1,024 per task", shapes_ok, str(emb["patch"].shape))
    finite = bool(np.all(np.isfinite(emb["patch"])) and np.all(np.isfinite(emb["ticket"])))
    norms = np.concatenate([np.linalg.norm(emb["patch"].astype(np.float64), axis=1),
                            np.linalg.norm(emb["ticket"].astype(np.float64), axis=1)])
    ck.add("embeddings: finite and unit length", finite and float(np.max(np.abs(norms - 1))) <= NORM_TOL,
           f"largest |norm - 1| {float(np.max(np.abs(norms - 1))):.2e}")
    used_ok = int(emb["patch_used"].max()) <= MAX_TOKENS and int(emb["ticket_used"].max()) <= MAX_TOKENS and \
        bool(np.all(emb["patch_used"] <= emb["patch_full"])) and bool(np.all(emb["ticket_used"] <= emb["ticket_full"]))
    ck.add("embeddings: at most 8,192 tokens used, never more than the full count", used_ok, "")
    pt = int(np.sum(emb["patch_full"] > emb["patch_used"]))
    tt = int(np.sum(emb["ticket_full"] > emb["ticket_used"]))
    ck.add("embeddings: truncation counts equal meta.json (2 patches, 0 tickets)",
           (pt, tt) == (meta["patches_truncated"], meta["tickets_truncated"]) == (2, 0), f"{pt}, {tt}")
    ck.add("embeddings: meta.json pins the AMENDMENT-1 model and revision",
           meta["model"] == "Qwen/Qwen3-Embedding-0.6B" and
           meta["revision"] == "97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3" and meta["max_tokens"] == MAX_TOKENS, "")

    # control-scores.npz against the cohort and the validator's own fits.
    ck.add("control-scores.npz: instance ids equal the cohort in CSV order",
           cs["instance_id"].tolist() == [t["id"] for t in held], "")
    ck.add("control-scores.npz: truth equals the released ground truth",
           cs["truth"].shape == truth.shape and bool(np.all(cs["truth"] == truth)), "")
    # The validator's scores are mapped by instance id, so altered inputs fail checks instead of misaligning arrays.
    smap = {k: dict(zip(sc["held_ids"], np.asarray(sc[k]).tolist())) for k in ("A", "B", "C", "loro") + VARIANTS}
    amap = {k: dict(zip(sc["all_ids"], np.asarray(sc[k]).tolist())) for k in ("A_all", "B_all", "loro_all")}
    v = {k: np.array([smap[k].get(t["id"], np.nan) for t in held]) for k in smap}
    va = {k: np.array([amap[k].get(t["id"], np.nan) for t in tasks]) for k in amap}
    same_rows = cs["instance_id"].tolist() == [t["id"] for t in held]
    for kind in ("A", "C") + VARIANTS:
        d = float(np.max(np.abs(cs[kind] - v[kind]))) if same_rows and cs[kind].shape == v[kind].shape else math.inf
        d = math.inf if math.isnan(d) else d
        (ck.add if kind in GATING_CONTROLS else ck.note)(
            f"control {kind}: saved scores equal the validator's fit within {SCORE_TOL}", d <= SCORE_TOL,
            f"largest difference {d:.3e}")
    lens = np.array([len(t["patch"]) for t in held])
    order = np.argsort(lens, kind="stable")
    mono = bool(np.all(np.diff(cs["B"][order]) >= 0)) and all(
        len(set(cs["B"][lens == v].tolist())) == 1 for v in set(lens.tolist()))
    ck.add("control B: saved scores are a nondecreasing function of patch characters", mono, "")
    ck.note("control B: saved scores equal log1p(characters)",
            bool(np.max(np.abs(cs["B"] - v["B"])) <= TOL) if cs["B"].shape == v["B"].shape else False, "")

    bounce = {m: np.array([raw["preds"][("output", m)][t["id"]][0] for t in held]) for m in MODELS}
    for m in MODELS:
        ck.add(f"{m}: a released label for every cohort task", all(t["id"] in raw["preds"][("output", m)]
                                                                     for t in held), "")
    v_scores = {k: v[k] for k in ("A", "B", "C") + VARIANTS}

    # Control AUCs.
    for k in ("A", "B", "C") + VARIANTS:
        got = vb.auc(v_scores[k], truth)
        (ck.close if k in GATING_CONTROLS else lambda n, g, w: ck.note(n, abs(g - w) <= TOL, f"{g!r} vs {w!r}"))(
            f"control {k} AUC on the cohort", got, am1["control_auc"][k])
    ck.close("control A AUC equals the sealed extension.json", vb.auc(v["A"], truth),
             ext["held_out"]["control_auc"]["features_plus_repo"])
    ck.note("leave-one-repository-out control AUC equals the sealed extension.json",
            abs(vb.auc(v["loro"], truth) - ext["held_out"]["control_auc"]["leave_one_repo_out"]) <= TOL,
            f"{vb.auc(v['loro'], truth)!r}")

    # Per-bouncer rows.
    rows = am1["bouncers"]
    recomputed_rows = {}
    for m in MODELS:
        b, row, srow = bounce[m], rows[m], ext["held_out"]["bouncers"][m]
        c = vb.confusion(truth, b)
        f, r = fbr_of(b, truth), recall_of(b, truth)
        ck.add(f"{m}: confusion equals amendment-1.json and the sealed run", c == row["confusion"] == srow["confusion"],
               str(c))
        ck.close(f"{m}: recall on incorrect", r, row["recall_bounce"])
        ck.close(f"{m}: false-bounce rate", f, row["false_bounce_rate"])
        ck.close(f"{m}: chance recall equals the false-bounce rate", f, row["chance_recall"])
        ck.close(f"{m}: recall above chance", r - f, row["recall_above_chance"])
        ck.close(f"{m}: macro F", vb.macro_f(truth, b), row["macro_f"])
        ck.add(f"{m}: false-bounce floor of 20", row["false_bounce_floor_met"] == (c["false_bounce"] >= FLOOR),
               str(c["false_bounce"]))
        crec = {k: vb.recall_at(v_scores[k], truth, f) for k in v_scores}
        for k in v_scores:
            if k in GATING_CONTROLS:
                ck.close(f"{m}: control {k} recall at the bouncer's false-bounce rate", crec[k], row["control_recall"][k])
                ck.close(f"{m}: control {k} recall above chance", crec[k] - f, row["control_recall_above_chance"][k])
            else:
                ck.note(f"{m}: control {k} recall at the bouncer's false-bounce rate",
                        abs(crec[k] - row["control_recall"][k]) <= TOL, f"{crec[k]!r} vs {row['control_recall'][k]!r}")
        ck.close(f"{m}: sealed control A recall (extension.json)", crec["A"], srow["control_recall_features_plus_repo"])
        ck.close(f"{m}: sealed control B recall (extension.json)", crec["B"], srow["control_recall_length_only"])
        ck.close(f"{m}: sealed gap against the better of A and B (extension.json)", r - max(crec["A"], crec["B"]),
                 srow["gap_vs_best_control"])
        ck.close(f"{m}: gap against the better of A and B", r - max(crec["A"], crec["B"]), row["gap_vs_best_of_A_B"])
        best = max(crec["A"], crec["B"], crec["C"])
        ck.close(f"{m}: gap against the best of A, B and C", r - best, row["gap_vs_best_of_A_B_C"])
        ck.close(f"{m}: best control's share of recall above chance", (best - f) / (r - f),
                 row["best_control_share_of_recall_above_chance_A_B_C"])
        ck.close(f"{m}: identity, gap against all five equals recall minus the largest reported control",
                 row["recall_bounce"] - max(row["control_recall"].values()), row["gap_vs_best_of_all_five"])
        ck.note(f"{m}: leave-one-repository-out control recall (extension.json)",
                abs(vb.recall_at(v["loro"], truth, f) - srow["control_recall_leave_one_repo_out"]) <= TOL,
                f"{vb.recall_at(v['loro'], truth, f)!r}")
        ci = row["gap_vs_best_of_A_B_C_cluster"]
        enough = ci["finite_replicates"] >= MIN_FINITE_SHARE * ci["requested_replicates"]
        want = vb.verdict(*ci["interval"], am1["margin"]) if enough and row["false_bounce_floor_met"] else "inconclusive"
        ck.add(f"{m}: verdict follows the decision rule", row["verdict_cluster_A_B_C"] == want, want)
        ck.add(f"{m}: interval lower bound below upper bound", ci["interval"][0] < ci["interval"][1],
               str(ci["interval"]))
        inside = ci["interval"][0] <= row["gap_vs_best_of_A_B_C"] <= ci["interval"][1]
        (ck.add if m == "codex" else ck.note)(f"{m}: point estimate inside its cluster interval", inside, "")
        recomputed_rows[m] = {"true_bounces": [c["true_bounce"], int(truth.sum())],
                              "false_bounces": [c["false_bounce"], int((1 - truth).sum())],
                              "control_recall": crec, "gap_vs_best_of_A_B": r - max(crec["A"], crec["B"]),
                              "gap_vs_best_of_A_B_C": r - best}
    rec["bouncers"] = recomputed_rows

    # Amended primary endpoint.
    pe, cx = am1["amended_primary_endpoint"], rows["codex"]
    ck.close("amended primary gap recomputed", recomputed_rows["codex"]["gap_vs_best_of_A_B_C"], pe["gap"])
    ck.add("amended primary is the Codex row", pe["gap"] == cx["gap_vs_best_of_A_B_C"] and
           pe["interval_cluster"] == cx["gap_vs_best_of_A_B_C_cluster"]["interval"] and
           pe["verdict"] == cx["verdict_cluster_A_B_C"], "")
    ck.add("amended primary target recorded as lower bound above 0",
           pe["target_met"] == (pe["interval_cluster"][0] > 0), str(pe["interval_cluster"]))
    ck.add("amended primary interval: 50,000 of 50,000 finite replicates over 5 seeds",
           cx["gap_vs_best_of_A_B_C_cluster"]["finite_replicates"] == 50000 ==
           cx["gap_vs_best_of_A_B_C_cluster"]["requested_replicates"] and
           len(cx["gap_vs_best_of_A_B_C_cluster"]["per_seed_intervals"]) == 5 and am1["bootstrap_seeds"] ==
           [201, 202, 203, 204, 205], "")
    rec["amended_primary_endpoint"] = recomputed_rows["codex"]["gap_vs_best_of_A_B_C"]
    rec["amended_primary_endpoint_reported"] = pe["gap"]
    rec["codex_control_recall_x318"] = {k: v * int(truth.sum()) for k, v in recomputed_rows["codex"]["control_recall"].items()}

    # Shares with intervals.
    for m in ("codex", "o4-mini"):
        s = am1["secondary"][f"{m}_best_control_share_above_chance"]
        r, f = recall_of(bounce[m], truth), fbr_of(bounce[m], truth)
        best = max(vb.recall_at(v_scores[k], truth, f) for k in GATING_CONTROLS)
        ck.close(f"{m}: share of recall above chance in secondary", (best - f) / (r - f), s["value"])
        ck.add(f"{m}: share interval from 50,000 finite replicates",
               s["finite_replicates"] == s["requested_replicates"] == 50000, "")

    # Control A dependent values of the sealed run (24 were outside the first validator's range or unvalidated).
    sec = ext["secondary"]
    sa, sb = v["A"], v["B"]
    forced = np.array([raw["preds"][("output", "codex")][t["id"]][1] for t in held])
    forced_b = np.where(forced == 1, 0, bounce["codex"])
    ck.add("forced bounces in the cohort equal the sealed run", int(forced.sum()) == sec["forced_bounces_in_cohort"],
           str(int(forced.sum())))
    ck.close("sealed gap with Codex's forced bounces recoded as accepts",
             recall_of(forced_b, truth) - max(vb.recall_at(sa, truth, fbr_of(forced_b, truth)),
                                              vb.recall_at(sb, truth, fbr_of(forced_b, truth))),
             sec["gap_forced_recoded_as_accept"])
    drops = {}
    for rname in sorted(set(repos)):
        keep = np.array([x != rname for x in repos])
        bk, tk = bounce["codex"][keep], truth[keep]
        fk = fbr_of(bk, tk)
        drops[rname] = recall_of(bk, tk) - max(vb.recall_at(sa[keep], tk, fk), vb.recall_at(sb[keep], tk, fk))
        ck.close(f"sealed drop-one-repository gap, {rname} dropped (scores held fixed)", drops[rname],
                 sec["drop_one_repository"][rname])
    rec["drop_one_repository"] = drops

    # Full 642 tasks, controls A and B fit on the 642.
    t_all = np.array([t["incorrect"] for t in tasks])
    ck.add("full 642: validator fit rows equal the released tasks", sc["all_ids"] == ids, "")
    full_ext, full_am = sec["full_642_point_estimates"], am1["secondary"]["full_642_point_estimates"]
    ck.close("full 642: control A AUC (sealed run)", vb.auc(va["A_all"], t_all),
             full_ext["control_auc"]["features_plus_repo"])
    ck.close("full 642: control A AUC (amendment)", vb.auc(va["A_all"], t_all), full_am["control_auc"]["A"])
    ck.close("full 642: control B AUC (amendment)", vb.auc(va["B_all"], t_all), full_am["control_auc"]["B"])
    ck.note("full 642: leave-one-repository-out AUC (sealed run)",
            abs(vb.auc(va["loro_all"], t_all) - full_ext["control_auc"]["leave_one_repo_out"]) <= TOL,
            f"{vb.auc(va['loro_all'], t_all)!r}")
    for m in MODELS:
        b_all = np.array([raw["preds"][("output", m)][t["id"]][0] for t in tasks])
        f = fbr_of(b_all, t_all)
        ra = vb.recall_at(va["A_all"], t_all, f)
        ck.add(f"full 642 {m}: confusion", vb.confusion(t_all, b_all) == full_am["bouncers"][m]["confusion"] ==
               full_ext["bouncers"][m]["confusion"], "")
        ck.close(f"full 642 {m}: control A recall (amendment)", ra, full_am["bouncers"][m]["control_recall"]["A"])
        ck.close(f"full 642 {m}: control A recall (sealed run)", ra,
                 full_ext["bouncers"][m]["control_recall_features_plus_repo"])
        ck.close(f"full 642 {m}: control B recall (amendment)", vb.recall_at(va["B_all"], t_all, f),
                 full_am["bouncers"][m]["control_recall"]["B"])
    ck.note("full 642: control C and its variants", False, "not recomputed by this validator (point estimates only, "
            "about 1,400 more penalty-path fits per variant)")
    return ck, rec


def check_seals():
    items = []
    for seal in ("results/freeze.json", "results/freeze-amendment-1.json"):
        s = json.loads(vb.read_bytes(os.path.join(PACKAGE, seal)))
        bad = [rel for rel, d in s["files"].items() if sha(vb.read_bytes(os.path.join(PACKAGE, rel))) != d]
        items.append({"name": f"seal {seal}: {len(s['files'])} files unchanged", "ok": not bad, "detail": str(bad)})
    pins = json.loads(vb.read_bytes(os.path.join(PACKAGE, "environment", "amendment-1-inputs.json")))
    bad = [f for f, d in pins["embedding_model"]["files"].items()
           if not os.path.exists(os.path.join(MODEL_DIR, f)) or sha(vb.read_bytes(os.path.join(MODEL_DIR, f))) != d]
    items.append({"name": "embedding model files equal environment/amendment-1-inputs.json", "ok": not bad,
                  "detail": str(bad)})
    return items


def corruptions(raw, files, out, sc):
    """Each altered copy must fail at least one gating check."""
    tests = []

    def run(name, raw_c=raw, files_c=files, out_c=out):
        try:
            ck, _ = core(raw_c, files_c, out_c, sc)
        except Exception as exc:  # a crash on altered input counts as a rejection and is recorded as such
            tests.append({"name": name, "rejected": True, "rejected_by": f"exception {type(exc).__name__}: {exc}"})
            return
        failed = [c["name"] for c in ck.items if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:5],
                      "failed_check_count": len(failed)})

    held_ids = sc["held_ids"]

    o = copy.deepcopy(out)
    o["scores"]["C"] = np.roll(o["scores"]["C"], 1)
    run("reorder: saved control C scores rotated by one task", out_c=o)

    r = copy.deepcopy(raw)
    codex = r["preds"][("output", "codex")]
    vals = [codex[i] for i in held_ids]
    for i, v in zip(held_ids, vals[1:] + vals[:1]):
        codex[i] = v
    run("reorder: Codex labels rotated by one position across cohort ids", raw_c=r)

    o = copy.deepcopy(out)
    o["am1"]["amended_primary_endpoint"]["gap"] += 0.001
    run("score change: amended primary gap +0.001", out_c=o)

    o = copy.deepcopy(out)
    o["scores"]["C"][10] += 0.01
    run("score change: one saved control C score +0.01", out_c=o)

    o = copy.deepcopy(out)
    o["am1"]["bouncers"]["codex"]["control_recall"]["C"] += 1 / 318
    run("score change: Codex control C recall +1/318", out_c=o)

    o = copy.deepcopy(out)
    o["am1"]["bouncers"]["codex"]["recall_above_chance"] = o["am1"]["bouncers"]["codex"]["recall_bounce"]
    run("chance baseline dropped: Codex recall above chance set to its recall", out_c=o)

    o = copy.deepcopy(out)
    o["am1"]["secondary"]["codex_best_control_share_above_chance"]["value"] += 0.01
    run("score change: Codex share of recall above chance +0.01", out_c=o)

    r = copy.deepcopy(raw)
    r["out_rows"] = [x for x in r["out_rows"] if x["instance_id"] != held_ids[0]]
    run("membership change: one cohort task removed", raw_c=r)

    r = copy.deepcopy(raw)
    dev_id = next(x["instance_id"] for x in r["out_rows"] if vb.in_dev_slice(x["instance_id"]))
    src = next(x for x in r["out_rows"] if x["instance_id"] == dev_id)
    clone = dict(src, instance_id=dev_id + "-moved")
    while vb.in_dev_slice(clone["instance_id"]):
        clone["instance_id"] += "x"
    r["out_rows"] = [x for x in r["out_rows"] if x["instance_id"] != dev_id] + [clone]
    for m in MODELS:
        r["preds"][("output", m)][clone["instance_id"]] = r["preds"][("output", m)][dev_id]
    run("membership change: one development task moved into the cohort", raw_c=r)

    o = copy.deepcopy(out)
    ids = o["scores"]["instance_id"].copy()
    ids[5] = dev_id
    o["scores"]["instance_id"] = ids
    run("membership change: one saved score row relabelled with a development task id", out_c=o)

    r = copy.deepcopy(raw)
    i = next(j for j, x in enumerate(r["out_rows"]) if x["instance_id"] in set(held_ids) and x["output_bounce"] == "True")
    r["out_rows"][i] = dict(r["out_rows"][i], output_bounce="False", resolved="True", output_quality="1.0",
                            tests_status=str({"FAIL_TO_PASS": {"success": ["t"], "failure": []},
                                              "PASS_TO_PASS": {"success": [], "failure": []}}))
    run("label flip: one cohort incorrect patch relabelled correct in every column", raw_c=r)

    o = copy.deepcopy(out)
    o["scores"]["truth"][7] = 1 - o["scores"]["truth"][7]
    run("label flip: one truth entry in control-scores.npz", out_c=o)

    r = copy.deepcopy(raw)
    codex = r["preds"][("output", "codex")]
    codex[held_ids[3]] = (1 - codex[held_ids[3]][0], codex[held_ids[3]][1])
    run("label flip: one Codex output decision flipped", raw_c=r)

    f = dict(files)
    b = bytearray(f["emb"])
    b[len(b) // 2] ^= 1
    f["emb"] = bytes(b)
    run("hash: one byte in the middle of embeddings.npz altered", files_c=f)

    o = copy.deepcopy(out)
    lo, hi = o["am1"]["bouncers"]["codex"]["gap_vs_best_of_A_B_C_cluster"]["interval"]
    o["am1"]["bouncers"]["codex"]["gap_vs_best_of_A_B_C_cluster"]["interval"] = [hi, lo]
    o["am1"]["amended_primary_endpoint"]["interval_cluster"] = [hi, lo]
    run("interval bounds swapped for the amended primary", out_c=o)

    o = copy.deepcopy(out)
    o["am1"]["bouncers"]["qwen3_32b-q8_0"]["verdict_cluster_A_B_C"] = "bouncer above control"
    run("verdict changed for a bouncer under the false-bounce floor", out_c=o)

    o = copy.deepcopy(out)
    o["ext"]["secondary"]["drop_one_repository"]["django/django"] = 0.261
    run("score change: sealed drop-django gap set to 0.261", out_c=o)

    r = copy.deepcopy(raw)
    k = ("output", "codex")
    r["preds"][k] = dict(reversed(list(r["preds"][k].items())))
    ck, _ = core(r, files, out, sc)
    invariance = [{"name": "control (must be accepted): released Codex labels in reverse key order",
                   "rejected": not ck.passed, "expected": "accepted"}]
    return tests, invariance


def main():
    if os.path.exists(OUT):
        raise SystemExit(f"refusing to overwrite {os.path.relpath(OUT, PACKAGE)}")
    started = time.time()
    raw = vb.load_raw()
    files, out = load_outputs()
    with ProcessPoolExecutor(5) as pool:
        sc = compute_validator_scores(raw, out, pool)
    ck, rec = core(raw, files, out, sc)
    ck.items += check_seals()
    tests, invariance = corruptions(raw, files, out, sc)
    corrupt_ok = all(t["rejected"] for t in tests)
    control_ok = all(not t["rejected"] for t in invariance)
    record = {
        "validator": "validate/validate_amendment1.py",
        "evidence": "separately implemented local validation",
        "amendment": "AMENDMENT-1.md",
        "inputs": {
            **{p: sha(files[k]) for k, p in OUTPUT_FILES.items()},
            "AMENDMENT-1.md": sha(vb.read_bytes(os.path.join(PACKAGE, "AMENDMENT-1.md"))),
            "PROTOCOL.md": sha(vb.read_bytes(os.path.join(PACKAGE, "PROTOCOL.md"))),
            "validate/validate_bouncer.py (helpers)": sha(vb.read_bytes(os.path.join(HERE, "validate_bouncer.py"))),
            **{f"BouncerBench@94c157d/{k}": sha(v) for k, v in raw["files"].items()},
        },
        "tolerances": {"rank-based statistics, counts and identities": f"absolute difference at most {TOL}",
                       "saved control scores against the validator's fits": f"largest absolute difference at most "
                                                                              f"{SCORE_TOL}",
                       "embedding unit length": f"at most {NORM_TOL}",
                       "fixed": "before the first run of this file"},
        "passed": ck.passed and corrupt_ok and control_ok,
        "check_count": len(ck.items),
        "checks_failed": sum(not c["ok"] for c in ck.items),
        "checks": ck.items,
        "reported_not_gating": ck.secondary,
        "reported_not_gating_mismatched": [c["name"] for c in ck.secondary if not c["ok"]],
        "corruption_tests": tests,
        "invariance_tests": invariance,
        "recomputed": rec,
        "validator_fit_seconds": sc["seconds"],
        "seconds": round(time.time() - started, 1),
        "scope_notes": [
            "Control A is refit from the released patches and tickets under the AMENDMENT-1 pin (splitlines, "
            "lowercased diff --git test flag, one scaler over the 7 features and the repository columns, C = 1.0, "
            "max_iter 2000, seeds 1 to 5) and compared exactly with every control A value of the sealed run and of "
            "the amendment, including the drop-one-repository and forced-recode gaps the first validator could not "
            "reproduce.",
            "Control C is refit from embeddings.npz with LogisticRegressionCV as AMENDMENT-1 states it; the "
            "embeddings themselves are not recomputed here (that is the clean rerun's job).",
            "Gating: controls A, B and C and everything that depends on them, the chance baseline, the amended primary "
            "point estimate, the decision rule, hashes, splits and seals. Reported, not gating: the C_fixed_penalty "
            "and C_embeddings_only variants (AMENDMENT-1 keeps them out of the primary), the leave-one-repository-out "
            "control, and the point-estimate-inside-interval check for bouncers other than Codex CLI.",
            "Not validated here: every interval (conditional, refit jackknife, refit bootstrap), which rest on the "
            "clean rerun; control C on all 642 tasks; the stretch bouncer, which validate/validate_stretch.py "
            "checks from calls.jsonl.",
        ],
    }
    with open(OUT, "x") as f:
        json.dump(record, f, indent=1, default=float)
        f.write("\n")
    print(f"passed {record['passed']}: {len(ck.items) - record['checks_failed']} of {len(ck.items)} gating checks; "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected; amended primary "
          f"{rec['amended_primary_endpoint']!r} (reported {rec['amended_primary_endpoint_reported']!r}); "
          f"not-gating mismatches {len(record['reported_not_gating_mismatched'])} of {len(ck.secondary)}")
    sys.exit(0 if record["passed"] else 1)


if __name__ == "__main__":
    main()
