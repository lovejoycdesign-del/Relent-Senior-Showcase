from pathlib import Path

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
before = (OUT / "_locked_hashes_before.txt").read_text(encoding="utf-8").splitlines()
after = (OUT / "_locked_hashes_after.txt").read_text(encoding="utf-8").splitlines()

def rows(lines):
    data = []
    for line in lines:
        if line.startswith("checked ") or line.startswith("Gate 1"):
            continue
        parts = line.split("\t")
        # drop mtime so a touch without content change is still compared by hash
        if len(parts) >= 2:
            key = parts[0] if parts[0] != "extract" else parts[0] + "\t" + parts[1]
            digest = parts[1] if parts[0] != "extract" else parts[2]
            data.append((key if parts[0] != "extract" else parts[1], digest, line))
    return data

b = {(r[0] if not r[2].startswith("extract\t") else "extract:" + r[2].split("\t")[1]): r[2].split("\t")[1 if not r[2].startswith("extract\t") else 2] for r in [(None, None, line) for line in before if "\t" in line and not line.startswith("checked")]}
# rebuild cleanly
def index(lines):
    idx = {}
    for line in lines:
        if "\t" not in line:
            continue
        parts = line.split("\t")
        if parts[0] == "extract":
            idx["extract:" + parts[1]] = parts[2]
        elif parts[0] in {"zip", "bg_review", "layered_approved", "checkpoint", "gate1_shot07", "gate1_shot09", "gate1_corrected"}:
            idx[parts[0] + ":" + parts[1]] = parts[2]
        else:
            idx[parts[0]] = parts[1]
    return idx

bi, ai = index(before), index(after)
missing = sorted(set(bi) - set(ai))
extra = sorted(set(ai) - set(bi))
changed = sorted(k for k in bi if k in ai and bi[k] != ai[k])
print("before entries", len(bi))
print("after entries", len(ai))
print("missing", len(missing))
print("extra", len(extra))
print("changed", len(changed))
for k in changed[:30]:
    print("CHANGED", k)
for k in missing[:10]:
    print("MISSING", k)
print("before header", before[0])
print("after header", after[0])
# key locks
for key in [
    r"assets\layered_approved\shot07-bg.png",
    r"assets\layered_approved\shot12-bg.png",
    r"assets\shot07-plate.png",
    r"assets\shot12-plate.png",
    r"ae\RELENT_Batch02.aep",
    "zip",
]:
    # keys may use backslash from relative_to on Windows
    hits = [k for k in bi if key.replace("\\", "/") in k.replace("\\", "/") or k.endswith(key.split("\\")[-1]) and key.split("\\")[-1] in k]
    print("lookup", key, "matches", len([k for k in bi if key.split("\\")[-1] in k and (key.split("\\")[0] in k or key == "zip" and k == "zip")]))
print("aep before", [bi[k] for k in bi if k.endswith("RELENT_Batch02.aep")])
print("aep after ", [ai[k] for k in ai if k.endswith("RELENT_Batch02.aep")])
print("zip before", bi.get("zip"))
print("zip after ", ai.get("zip"))
print("bg07 before", [bi[k] for k in bi if k.endswith("shot07-bg.png") and "layered_approved" in k.replace("/", "\\")])
print("bg12 after hash match", bi.get(next(k for k in bi if k.endswith("shot12-bg.png") and "layered_approved" in k)) == ai.get(next(k for k in ai if k.endswith("shot12-bg.png") and "layered_approved" in k)))
