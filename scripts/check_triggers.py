"""Check that each skill description wins the phrases it should and loses the ones it should not.

Every skill keeps its phrases in skills/<name>/evals/triggers.json: five a user would type that
should load it, and three that should not, each with the skill that should load instead.

    python scripts/check_triggers.py build out/                 writes out/prompt.txt
    claude -p --tools "" --disable-slash-commands < out/prompt.txt > out/answer.txt
    python scripts/check_triggers.py score out/ out/answer.txt

The prompt shows a fresh model only the skill names and descriptions, as when Claude picks a skill,
and asks it to route every phrase in a shuffled order. Standard library only. Run from the repo root.
"""
import glob, json, os, random, re, sys

def load():
    skills, cases = {}, []
    for path in sorted(glob.glob("skills/*/SKILL.md")):
        text = open(path, encoding="utf-8").read()
        name = re.search(r"^name:\s*(.+)$", text, flags=re.M).group(1).strip()
        skills[name] = re.search(r"^description:\s*(.+)$", text, flags=re.M).group(1).strip()
    for path in sorted(glob.glob("skills/*/evals/triggers.json")):
        d = json.load(open(path, encoding="utf-8"))
        for phrase in d["should_trigger"]:
            cases.append((phrase, d["skill_name"], "should load " + d["skill_name"]))
        for item in d["should_not_trigger"]:
            better = item["better_skill"]
            cases.append((item["phrase"], "none" if better.startswith("none") else better, "must not load " + d["skill_name"]))
    random.Random(20261223).shuffle(cases)
    return skills, cases

mode, out = sys.argv[1], sys.argv[2]
skills, cases = load()
os.makedirs(out, exist_ok=True)
if mode == "build":
    lines = ["You decide which installed skill, if any, to load for a user's message, the way Claude Code does it: from the skill names and descriptions alone.", "",
             "Installed skills:"]
    for name, desc in skills.items():
        lines.append("- %s: %s" % (name, desc))
    lines += ["", "For each numbered user message below, name the one skill you would load first, or none when no skill in the list fits the message.",
              "Reply with only a JSON object that maps each number to a skill name or to none. No other text.", ""]
    for i, (phrase, _, _) in enumerate(cases, 1):
        lines.append("%d. %s" % (i, phrase))
    open(os.path.join(out, "prompt.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("skills", len(skills), "phrases", len(cases), "prompt chars", sum(len(l) + 1 for l in lines))
else:
    raw = open(sys.argv[3], encoding="utf-8").read()
    answer = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
    wrong = 0
    for i, (phrase, expected, kind) in enumerate(cases, 1):
        got = str(answer.get(str(i), "missing")).strip()
        if got != expected:
            wrong += 1
            print("MISS %-34s expected %-28s got %-28s | %s" % (kind, expected, got, phrase))
    print("phrases %d, right %d, wrong %d" % (len(cases), len(cases) - wrong, wrong))
