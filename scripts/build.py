"""Builds the published site from the repository and its issues. Standard library only.

An issue is a proposal when its body holds the block written by the submission form.
Labels, which only maintainers can set, decide its status: accepted, returned or spam.
Accepting stores a copy under accepted/, so later edits of the issue change nothing.
"""
import json, os, re, shutil, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUERY = """query($o:String!,$n:String!,$c:String){repository(owner:$o,name:$n){issues(first:50,after:$c,orderBy:{field:CREATED_AT,direction:DESC}){
 pageInfo{hasNextPage endCursor} nodes{number url body state createdAt lastEditedAt author{login} labels(first:20){nodes{name}}
 timelineItems(last:30,itemTypes:[LABELED_EVENT]){nodes{... on LabeledEvent{createdAt actor{login} label{name}}}}}}}}"""
MARK, BLOCK = "<!-- prms-bench -->", re.compile(r"```json\s*\n(.*?)\n```", re.S)
LINK = re.compile(r"https://[^\s/]+\.[^\s]+")
BRANCH = {"main", "master", "latest", "head", "dev"}
TEXT = {"name": 80, "mod": 60, "ev": 4, "url": 300, "ver": 80, "input": 160}
DEP_TEXT = {"dev": 160, "rt": 160, "log": 300, "data": 160, "prot": 160}


class Invalid(ValueError):
    pass


def need(ok, msg):
    if not ok:
        raise Invalid(msg)


def text(v, limit, field):
    need(isinstance(v, str) and len(v) <= limit and not re.search(r"[\x00-\x08\x0b-\x1f\x7f]", v), f"Check the field: {field}.")
    return v.strip()


def number(v, field):
    need(v is None or (type(v) in (int, float) and 0 < v < 1e9), f"Check the number: {field}.")
    return v


def parse(body):
    """Returns the checked proposal, None when the issue is not one, or raises Invalid."""
    body = (body or "").replace("\r\n", "\n")
    if MARK not in body:
        return None
    m = BLOCK.search(body)
    need(m and len(m[1]) <= 20_000, "The data block is missing or too long.")
    try:
        d = json.loads(m[1])
    except (ValueError, RecursionError):
        raise Invalid("The data block is not valid JSON.")
    need(isinstance(d, dict), "The data block is not valid.")
    p = {k: text(d.get(k, ""), n, k) for k, n in TEXT.items()}
    need(p["name"] and p["mod"] and p["input"], "Name, modality and input are required.")
    need(p["ev"] in ("pub", "pre", "art", "self"), "Unknown evidence source.")
    need(LINK.fullmatch(p["url"]) or (p["ev"] == "self" and not p["url"]), "The link must start with https://.")
    need(p["ev"] != "art" or (p["ver"] and p["ver"].lower() not in BRANCH), "Name a commit hash or a release tag, not a branch.")
    for k, levels in {"P": (1, 2, 3), "D": (0, 1, 2), "T": (0, 1, 2), "C": (0, 1, 2)}.items():
        need(type(d.get(k)) is int and d[k] in levels, f"Unknown score for {k}.")
        p[k] = d[k]
    p |= {k: number(d.get(k), k) for k in ("par", "gf")}
    why = d.get("why")
    need(isinstance(why, list) and len(why) == 4, "Evidence is needed for the four dimensions.")
    p["why"] = [text(w, 500, "evidence") for w in why]
    need(p["why"][0] and p["why"][1], "Add evidence for privacy and deployment.")
    p["dep"] = None
    if p["D"]:
        q = d.get("dep")
        need(isinstance(q, dict), "Deployment details are missing.")
        q = {k: text(q.get(k, ""), n, k) for k, n in DEP_TEXT.items()} | {k: number(q.get(k), k) for k in ("lat", "mem", "pow")}
        need(not q["log"] or LINK.fullmatch(q["log"]), "The script or log link must start with https://.")
        measured, tested = bool(q["dev"] and (q["lat"] or q["mem"] or q["pow"])), bool(q["data"] and q["prot"])
        need(measured != tested if p["D"] == 1 else measured and tested, "Deployment details do not support this score.")
        p["dep"] = q
    return p


def key(name):
    return " ".join(name.casefold().split())


def reconcile(issues, saved, taken, allow_self=False):
    """Decides the status of every proposal. Returns (list for the site, accepted copies to keep, messages)."""
    out, keep, log = [], {}, []
    taken = {key(n) for n in taken}
    for i in sorted(issues, key=lambda i: i["number"]):
        n, labels = i["number"], {x["name"].lower() for x in i["labels"]["nodes"]}
        author = (i["author"] or {}).get("login", "ghost")
        if "spam" in labels:
            continue
        row = {"id": f"i{n}", "url": i["url"], "author": author, "at": i["createdAt"], "status": "pending"}
        if "accepted" in labels:
            ev = [e for e in i["timelineItems"]["nodes"] if e and e.get("label") and e["label"]["name"].lower() == "accepted"]
            at, by = (ev[-1]["createdAt"], (ev[-1]["actor"] or {}).get("login", "ghost")) if ev else ("", "")
            copy = saved.get(n)
            if copy and at and at > copy["accepted_at"]:
                copy = None                                      # the label was set again: take the current text
            if not copy:
                try:
                    data = parse(i["body"])
                except Invalid as e:
                    log.append(f"#{n}: {e}"); continue
                if data is None:
                    continue
                row["data"] = data
                if by == author and not allow_self:
                    row["blocked"] = "its author accepted it, so another maintainer has to."
                elif not at or (i["lastEditedAt"] or "") > at:
                    row["blocked"] = "the text changed after it was accepted. Check it, then remove the label and set it again."
                elif key(data["name"]) in taken:
                    row["blocked"] = "a model with this name is already in the leaderboard."
                if "blocked" in row:
                    log.append(f"#{n} not accepted: {row['blocked']}"); out.append(row); continue
                copy = {"issue": n, "author": author, "accepted_by": by, "accepted_at": at, "data": data}
            keep[n] = copy
            taken.add(key(copy["data"]["name"]))
            out.append(row | {"status": "accepted", "data": copy["data"], "by": copy["accepted_by"]})
            continue
        if "returned" in labels:
            row["status"] = "returned"
        elif i["state"] != "OPEN":
            continue                                             # closed without a decision: withdrawn
        try:
            data = parse(i["body"])
        except Invalid as e:
            log.append(f"#{n}: {e}"); continue
        if data:
            out.append(row | {"data": data})
    return out[::-1], keep, log


def fetch(repo, token):
    owner, name = repo.split("/")
    issues, cursor = [], None
    while True:
        req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"o": owner, "n": name, "c": cursor}}).encode(),
                                     {"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "prms-bench"})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        if d.get("errors"):
            sys.exit(f"GitHub: {d['errors'][0].get('message')}")
        page = d["data"]["repository"]["issues"]
        issues += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return issues
        cursor = page["pageInfo"]["endCursor"]


def curated():
    return re.findall(r'\{ name: "([^"]+)"', (ROOT / "site/data/models.js").read_text(encoding="utf-8"))


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    folder = ROOT / "accepted"
    folder.mkdir(exist_ok=True)
    saved = {int(f.stem): json.loads(f.read_text(encoding="utf-8")) for f in folder.glob("*.json")}
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    rows, keep, log = reconcile(fetch(repo, os.environ["GITHUB_TOKEN"]), saved, curated(), cfg.get("allow_self_accept") is True)
    for n in saved.keys() - keep.keys():
        (folder / f"{n}.json").unlink()
    for n, c in keep.items():
        (folder / f"{n}.json").write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    dist = ROOT / "_site"
    shutil.rmtree(dist, ignore_errors=True)
    shutil.copytree(ROOT / "site", dist)
    (dist / "data/proposals.json").write_text(json.dumps({"repo": repo, "proposals": rows}, ensure_ascii=False), encoding="utf-8")
    msg = f"{len(rows)} proposals, {len(keep)} accepted.\n" + "".join(f"- {x}\n" for x in log)
    print(msg)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(msg)


if __name__ == "__main__":
    main()
