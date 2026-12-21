"""Verify a Fisherking checkout against the archived playtest without running BG3."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "tools/armour/out"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))


def check_bundle():
    bundle = ROOT / "release/Fisherking-Court-Playtest.zip"
    require(zipfile.is_zipfile(bundle), "Missing or invalid playtest ZIP. Run git lfs pull.")
    with zipfile.ZipFile(bundle) as archive:
        index = "SHA256SUMS.txt"
        lines = archive.read(index).decode("utf-8").splitlines()
        members = archive.namelist()
        names = {}
        for line in lines:
            expected, name = line.split("  ", 1)
            path = (ROOT / name).resolve()
            require(path.is_relative_to(ROOT) and name not in names, f"Bad entry {name}")
            names[name] = expected
            with archive.open(name) as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
            require(actual == expected, f"Archive mismatch in {name}")
            require(digest(path) == expected, f"Checkout differs from playtest in {name}")
        require(len(members) == len(names) + 1 and set(members) == names.keys() | {index},
                "Unexpected or missing ZIP members")
        require({"Fisherking.pak", "evidence/armour.json", "evidence/dialogue.json"} <= names.keys(),
                "Missing package or test records")
        for report in ("evidence/armour.json", "evidence/dialogue.json"):
            require(read(report)["packageSha256"] == names["Fisherking.pak"],
                    f"{report} belongs to another package")
    print(f"Verified {len(names)} files in the playtest and checkout.")


def check_armour(report):
    models = report["models"]
    exports = [*OUT.glob("FK_*.GR2"), *(OUT / "equipment").glob("FK_*.GR2")]
    by_name = {path.name: path for path in exports}
    require(len(by_name) == len(exports) == len(models), "Unexpected model count")
    fits = Counter()
    for model in models:
        name = model["mesh"]
        path = by_name.pop(name)
        require(digest(path) == model["sha256"], f"Model mismatch in {name}")
        part = model["part"]
        fits[model["path"], model["body"], part] += 1
        folder = "game" if part == "Body" else "equipment"
        for source in (OUT, OUT / folder):
            require((source / (path.stem + ".glb")).is_file(), f"Missing mesh for {name}")
        if part == "Body":
            require((OUT / folder / (path.stem + ".json")).is_file(),
                    f"Missing cloth mapping for {name}")
    expected = {(m["path"], m["body"], part) for m in models
                for part in ("Body", "Boots", "Head", "Legs")}
    require(fits == Counter(expected), "Incomplete armour fits")
    print(f"Verified {len(models)} armour exports and located both sets of source meshes.")


def check_dialogue(report):
    fields = ("scene", "option", "source", "choice", "text")

    def choices(rows):
        return Counter(tuple(row[k] for k in fields) for row in rows)

    lines = read("Dialogue/lines.json")
    recorded = choices(o for scene in report["scenes"] for o in scene["options"])
    require(choices(lines) == recorded, "Dialogue source differs from the playtest")
    print(f"Verified {len(lines)} choices in {len(report['scenes'])} conversations.")


if __name__ == "__main__":
    check_bundle()
    check_armour(read("evidence/armour.json"))
    check_dialogue(read("evidence/dialogue.json"))
