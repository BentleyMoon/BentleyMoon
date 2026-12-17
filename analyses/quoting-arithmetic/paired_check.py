"""Recompute the item-level arithmetic comparison using the unmodified Zenodo 1.1.0 release."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import re
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verified_problems(root):
    manifest = (root / "MANIFEST.json").read_bytes()
    require(hashlib.sha256(manifest).hexdigest() == "48f4d27e690850d5cb091cd61f3f7f7b07c1259df03b06c6f136db106b63b19b",
            "Use the extracted 1.1.0 archive, including its original manifest.")
    files = json.loads(manifest)["files"]
    require(len(files) == 162, "Unexpected file count.")
    for item in files:
        path = root / item["path"]
        require(hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"], str(path))
    sys.path.insert(0, str(root / "code"))
    from exp_d_recovery import eval_items_d5
    questions = {i: p for i, p in enumerate(eval_items_d5()) if p["family"] == "held"}
    require(len(questions) == len({p["q"] for p in questions.values()}) == 60, "Question identity")
    return questions


def scores(root, directory, seed, questions):
    path = root / "replies" / directory / f"chain_mixed_seed{seed}.json"
    r = json.loads(path.read_bytes())
    require(r["seed"] == seed, str(path))
    lookup = {}
    for e in r["eval"]:
        if e["family"] != "held" or e["mode"] != "solve":
            continue
        index = e["i"]
        require(index in questions and index not in lookup, f"Bad index {index} in {path}")
        require(len(e["text"]) < 1200, f"Possibly clipped reply in {path}")
        matches = re.findall(r"Answer: (-?\d+)", e["text"])
        score = int(bool(matches) and int(matches[-1]) == questions[index]["answer"])
        require(score == e["correct"], f"Cannot reproduce {index} in {path}")
        lookup[index] = score
    require(lookup.keys() == questions.keys(), f"Incomplete set in {path}")
    return lookup


def sign(n):
    return "+" if n > 0 else "-" if n < 0 else "="


def describe(data, held):
    outcomes = {}
    for label, seeds in [("0-2", range(3)), ("3-5", range(3, 6)), ("0-5", range(6))]:
        pairs = [data[i, s] for i in held for s in seeds]
        net = [sum(data[i, s][1] - data[i, s][0] for s in seeds) for i in held]
        counts = Counter(map(sign, net))
        outcomes[label] = dict(baseline=sum(b for b, q in pairs), quoted=sum(q for b, q in pairs),
                               n=len(pairs), improved=counts["+"], tied=counts["="], worse=counts["-"],
                               paired_changes={f"{a}{b}": pairs.count((a,b)) for a in (0,1) for b in (0,1)})
    gap = lambda i, s: data[i, s][1] - data[i, s][0]
    both = Counter(sign(sum(gap(i, s) for s in range(3))) + sign(sum(gap(i, s) for s in range(3,6))) for i in held)
    outcomes["by_block"] = {x + y: both[x + y] for x in "+=-" for y in "+=-"}
    for omit, key in [(range(6), "seed"), (held, "problem")]:
        nums = [sum(gap(i, s) for i, s in data if (i if key == "problem" else s) != exclude) for exclude in omit]
        outcomes["omit_one_" + key] = dict(minimum=min(nums), maximum=max(nums), n=len(data)-len(data)//len(omit))
    return outcomes


def main():
    root = Path(sys.argv[1]).resolve()
    dest = Path(sys.argv[2]).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    items = verified_problems(root)
    results, lines = {}, []
    for name, slug, first, expected in [
            ("Qwen", "qwen", ("D5_reading","D11_quote"), [(114,163),(119,165)]),
            ("SmolLM", "smol", ("D12_base_smollm","D12_quote_smollm"), [(13,86),(19,92)])]:
        data = {}
        for seed in range(6):
            dirs = first if seed < 3 else [f"DX_{slug}_{variant}_400_s345" for variant in ["base","quote"]]
            plain, quoted = [scores(root, d, seed, items) for d in dirs]
            for i in items:
                data[i, seed] = plain[i], quoted[i]
                lines.append([name, i, seed, plain[i], quoted[i]])
        result = describe(data, items)
        totals = [(result[k]["baseline"], result[k]["quoted"]) for k in ("0-2","3-5")]
        require(totals == expected, f"Unexpected totals for {name}")
        results[name] = result
    with (dest / "pairs.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["model","problem_id","seed","baseline_correct","quoted_correct"])
        w.writerows(lines)
    (dest / "results.json").write_bytes((json.dumps(results, indent=2) + "\n").encode())
    print("Verified 1,440 responses in 720 matched pairs on 60 distinct questions.")
    for name, entry in results.items():
        print(name, entry)


if __name__ == "__main__":
    main()
