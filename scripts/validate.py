"""Check that this repo installs, reads and runs cleanly. Standard library only.

    python scripts/validate.py          checks files, links, wording and private data
    python scripts/validate.py --run    also runs every tool script on small made up inputs

Exit code 0 means every check passed.
"""
import csv
import json
import py_compile
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SAFE_MAIL = re.compile(r"@(?:[\w-]+\.)*example\.(?:com|org|net)$|@[\w.-]+\.(?:test|example|invalid)$", re.I)
errors = []


def fail(msg):
    errors.append(msg)


def read(path):
    return path.read_text(encoding="utf-8")


def rel(path):
    return path.relative_to(ROOT).as_posix()


def frontmatter(path):
    text = read(path)
    if not text.startswith("---\n"):
        fail("%s: no frontmatter" % rel(path))
        return {}, text
    end = text.find("\n---", 4)
    if end == -1:
        fail("%s: frontmatter is not closed" % rel(path))
        return {}, text
    meta = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            meta[m.group(1)] = m.group(2).strip()
    return meta, text[end + 4:]


def check_manifests():
    plugin = json.loads(read(ROOT / ".claude-plugin" / "plugin.json"))
    market = json.loads(read(ROOT / ".claude-plugin" / "marketplace.json"))
    for key in ("name", "description", "version", "license"):
        if not plugin.get(key):
            fail("plugin.json: missing %s" % key)
    entries = market.get("plugins") or []
    if not market.get("name") or not market.get("owner") or not entries:
        fail("marketplace.json: needs name, owner and plugins")
    names = [e.get("name") for e in entries]
    if plugin.get("name") not in names:
        fail("marketplace.json: the plugin in plugin.json is not listed")
    for e in entries:
        if e.get("name") == plugin.get("name") and e.get("version") != plugin.get("version"):
            fail("marketplace.json: version differs from plugin.json")
        if not str(e.get("source", "")).startswith("./"):
            fail("marketplace.json: source must start with ./")
    return plugin


def check_skills():
    names = []
    for folder in sorted((ROOT / "skills").iterdir()):
        if not folder.is_dir():
            continue
        skill = folder / "SKILL.md"
        if not skill.exists():
            fail("skills/%s: no SKILL.md" % folder.name)
            continue
        meta, body = frontmatter(skill)
        if meta.get("name") != folder.name:
            fail("skills/%s: name %r does not match the folder" % (folder.name, meta.get("name")))
        if not NAME_RE.match(folder.name) or len(folder.name) > 64:
            fail("skills/%s: bad skill name" % folder.name)
        desc = meta.get("description", "")
        if not 80 <= len(desc) <= 1024:
            fail("skills/%s: description must be 80 to 1024 characters, it is %d" % (folder.name, len(desc)))
        if "Use when" not in desc:
            fail("skills/%s: description does not say when to use the skill" % folder.name)
        if re.search(r"[:;\u2014\u2013]| - ", desc):
            fail("skills/%s: description has a colon, semicolon or dash" % folder.name)
        for ref in set(re.findall(r"`((?:references|scripts)/[^`\s]+)`", body)) | set(re.findall(r"python3? (scripts/[\w./-]+)", body)):
            if not (folder / ref).exists():
                fail("skills/%s: missing file %s" % (folder.name, ref))
        for name, key_a, key_b in (("evals.json", "evals", None), ("triggers.json", "should_trigger", "should_not_trigger")):
            path = folder / "evals" / name
            if not path.exists():
                fail("skills/%s: no evals/%s" % (folder.name, name))
                continue
            data = json.loads(read(path))
            if data.get("skill_name") != folder.name:
                fail("skills/%s: evals/%s names another skill" % (folder.name, name))
            if name == "evals.json" and not data.get("evals"):
                fail("skills/%s: evals.json holds no case" % folder.name)
            if name == "triggers.json" and (len(data.get(key_a, [])) < 5 or len(data.get(key_b, [])) < 3):
                fail("skills/%s: triggers.json needs 5 phrases that should load it and 3 that should not" % folder.name)
        names.append(folder.name)
    return names


def check_agents():
    names = []
    for path in sorted((ROOT / "agents").glob("*.md")):
        meta, _ = frontmatter(path)
        if meta.get("name") != path.stem:
            fail("agents/%s: name does not match the file name" % path.name)
        if len(meta.get("description", "")) < 80:
            fail("agents/%s: description is missing or too short" % path.name)
        if not meta.get("tools"):
            fail("agents/%s: no tools line" % path.name)
        names.append(path.stem)
    return names


def markdown_files():
    out = [ROOT / "README.md"]
    for sub in ("skills", "agents", "docs"):
        if (ROOT / sub).exists():
            out += sorted((ROOT / sub).rglob("*.md"))
    return out


def check_links_and_names(skills, agents):
    known = set(skills) | set(agents)
    for path in markdown_files():
        text = read(path)
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if re.match(r"^(https?:|mailto:|#)", target) or target.startswith("<"):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                fail("%s: broken link %s" % (rel(path), target))
        if "examples" in path.parts:
            continue
        for section in re.findall(r"## (?:Related skills|Skills you use|Hand-off)\n(.*?)(?=\n## |\Z)", text, flags=re.S):
            for name in re.findall(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`", section):
                if name not in known:
                    fail("%s: names %s, which is not in this repo" % (rel(path), name))


def prose_lines(text):
    """Plain prose only: no frontmatter, code, tables, inline code or link targets."""
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        text = text[end + 4:] if end != -1 else text
    in_code = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or line.lstrip().startswith("|") or line.lstrip().startswith("<"):
            continue
        line = re.sub(r"`[^`]*`", "", line)
        line = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"https?://\S+", "", line)
        yield line


def check_copy():
    """Public copy uses no colons, semicolons or dashes as punctuation."""
    for path in markdown_files():
        if "examples" in path.parts:
            continue  # example output is shown as produced
        for line in prose_lines(read(path)):
            if re.search(r"[:;\u2014\u2013]| - ", line):
                fail("%s: punctuation to reword in: %s" % (rel(path), line.strip()[:70]))


def check_private():
    patterns = [
        (r"[A-Za-z]:[\\/]Users[\\/]", "local path"),
        (r"\b(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})\b", "key"),
    ]
    try:
        tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    except Exception:
        tracked = []
    for name in filter(None, tracked):
        if name == "STATUS.md" or name.startswith(("OWNER-", "tmp/")) or (name.startswith(".env") and name != ".env.example"):
            fail("%s: owner only or private file is tracked" % name)
        path = ROOT / name
        if path.suffix in (".png", ".jpg", ".gif") or not path.exists():
            continue
        text = read(path)
        for pattern, label in patterns:
            m = re.search(pattern, text)
            if m and name != "scripts/validate.py":
                fail("%s: %s found (%s)" % (name, label, m.group(0)[:30]))
        for m in re.finditer(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text):
            address = m.group(0).rstrip(".")
            if not SAFE_MAIL.search(address) and "git@github.com" not in address and name not in ("scripts/validate.py", "skills/email-list-hygiene/scripts/list_check.py"):
                fail("%s: email address outside the reserved example domains (%s)" % (name, address))


def check_readme(skills, agents):
    readme = read(ROOT / "README.md")
    for name in skills + agents:
        if "`%s`" % name not in readme:
            fail("README.md: %s is not in the README" % name)
    for count, label in ((len(skills), "skills"), (len(agents), "agents")):
        if not re.search(r"\b%d\b[^.\n]{0,40}%s" % (count, label), readme):
            fail("README.md: does not state %d %s" % (count, label))


def run(script, *args):
    result = subprocess.run([sys.executable, str(ROOT / script), *[str(a) for a in args]], capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def expect(label, got, code, needle):
    rc, out = got
    if rc != code or needle not in out:
        fail("%s: expected exit %d and %r, got exit %d" % (label, code, needle, rc))


def check_scripts(run_them):
    scripts = sorted((ROOT / "skills").glob("*/scripts/*.py")) + sorted((ROOT / "scripts").glob("*.py"))
    for path in scripts:
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            fail("%s: does not compile (%s)" % (rel(path), exc.msg.strip().splitlines()[-1]))
    if not run_them:
        return len(scripts)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        auth = "skills/spf-dkim-dmarc/scripts/check_email_auth.py"
        expect("check_email_auth good", run(auth, "example.com", "--offline", "--spf-record", "v=spf1 ip4:192.0.2.0/24 -all",
               "--dmarc-record", "v=DMARC1; p=reject; rua=mailto:dmarc@example.com"), 0, "policy is reject")
        expect("check_email_auth bad", run(auth, "example.com", "--offline", "--spf-record", "v=spf1 +all",
               "--dmarc-record", "v=DMARC1; p=nothing"), 1, "lets anyone send")
        dmarc = "skills/dmarc-report-analysis/scripts/dmarc_summary.py"
        expect("dmarc_summary sample", run(dmarc, ROOT / "skills/dmarc-report-analysis/scripts/sample-report.xml"), 0, "9,272 (86.8%)")
        expect("dmarc_summary missing", run(dmarc, tmp / "none.xml"), 2, "No DMARC aggregate records")
        people = tmp / "list.csv"
        with open(people, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Email", "Last Open"])
            w.writerows([["a@example.com", "2026-01-10"], ["A@example.com", ""], ["b@gmial.com", ""], ["bad@@example.com", ""],
                         ["info@example.org", "2025-01-01"], ["c@example.net", ""]])
        expect("list_check", run("skills/email-list-hygiene/scripts/list_check.py", people, "--last-engaged-column", "Last Open",
               "--today", "2026-01-15", "--keep-test-domains"), 0, "Safe to keep              3 (50.0%)")
        expect("list_check test domains", run("skills/email-list-hygiene/scripts/list_check.py", people), 0, "test domain             4")
        warm = "skills/email-warmup/scripts/warmup_schedule.py"
        expect("warmup_schedule", run(warm, "--target", "40000"), 0, "Length                15 days")
        expect("warmup_schedule bad growth", run(warm, "--target", "40000", "--growth", "3"), 2, "between 1.1 and 2.0")
        orders = tmp / "orders.csv"
        with open(orders, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Email", "Created at", "Total"])
            w.writerows([["a@example.com", "2026-01-01", "20"], ["a@example.com", "2025-12-01", "30"], ["a@example.com", "2025-11-01", "25"],
                         ["a@example.com", "2025-10-01", "25"], ["b@example.com", "2024-06-01", "40"], ["c@example.com", "2026-01-05", "15"]])
        expect("rfm_segments", run("skills/email-segmentation/scripts/rfm_segments.py", orders, "--today", "2026-01-15"), 0, "Customers 3, orders 6, revenue 155")
        good = tmp / "good.html"
        good.write_text('<html lang="en"><head><title>Hello</title><meta name="color-scheme" content="light dark"></head><body>'
                        '<p>Spring seed boxes are back and ship this week.</p><a href="https://shop.example.shop/boxes">See the boxes</a> '
                        '<a href="https://shop.example.shop/unsubscribe">Unsubscribe</a></body></html>', encoding="utf-8")
        bad = tmp / "bad.html"
        bad.write_text('<html><body><p>Lorem ipsum</p><a href="#">Shop</a></body></html>', encoding="utf-8")
        lint = "skills/email-qa/scripts/email_lint.py"
        expect("email_lint good", run(lint, good, "--subject", "Spring seed boxes are back", "--preview", "Eight varieties for small gardens, shipped this week"), 0, "0 to fix before sending")
        expect("email_lint bad", run(lint, bad), 1, "no unsubscribe link")
    return len(scripts)


def main():
    run_them = "--run" in sys.argv[1:]
    check_manifests()
    skills = check_skills()
    agents = check_agents()
    check_links_and_names(skills, agents)
    check_copy()
    check_private()
    check_readme(skills, agents)
    n_scripts = check_scripts(run_them)
    print("skills %d, agents %d, scripts %d%s" % (len(skills), len(agents), n_scripts, ", tool scripts run" if run_them else ""))
    if errors:
        print("FAILED with %d problem(s)" % len(errors))
        for e in errors:
            print(" - " + e)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
