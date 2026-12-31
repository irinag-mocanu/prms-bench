import copy, json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build as B

OK = dict(name="TestNet", mod="Visual", ev="art", url="https://example.org/r", ver="v1", input="keypoints", par=1.5, gf=None, P=3, D=1, T=1, C=0,
          dep=dict(dev="", rt="", lat=None, mem=None, pow=None, log="", data="Home trial", prot="F1 80"), why=["a", "b", "", ""])


def body(d): return B.MARK + "\r\nText\r\n\r\n```json\r\n" + json.dumps(d, indent=1).replace("\n", "\r\n") + "\r\n```"
def issue(n=1, d=OK, labels=(), by="boss", at="2026-01-02", edited=None, state="OPEN", author="ana"):
    return dict(number=n, url=f"https://github.com/o/r/issues/{n}", body=body(d), state=state, createdAt="2026-01-01", lastEditedAt=edited, author={"login": author},
                labels={"nodes": [{"name": x} for x in labels]}, timelineItems={"nodes": [{"createdAt": at, "actor": {"login": by}, "label": {"name": x}} for x in labels]})


class Parse(unittest.TestCase):
    def test_ok(self): self.assertEqual(B.parse(body(OK))["name"], "TestNet")
    def test_other_issue(self): self.assertIsNone(B.parse("A bug report"))
    def test_rejects(self):
        for ch in [dict(P=4), dict(P=True), dict(D="1"), dict(url="javascript:alert(1)"), dict(url=""), dict(ver="main"), dict(ev="x"), dict(name=""), dict(name="x" * 81), dict(name=["x"]),
                   dict(par=-1), dict(par="1"), dict(par=float("nan")), dict(why=["a"]), dict(why=["a", "", "", ""]), dict(dep=None), dict(D=2), dict(dep=dict(OK["dep"], dev="Jetson", lat=5)), dict(dep=dict(OK["dep"], data="")), dict(dep=dict(OK["dep"], log="http://x.y"))]:
            with self.subTest(ch), self.assertRaises(B.Invalid): B.parse(body(copy.deepcopy(OK) | ch))
        with self.assertRaises(B.Invalid): B.parse(B.MARK + "\n```json\n{oops\n```")


class Status(unittest.TestCase):
    def run1(self, i, saved=None, taken=(), **k): return B.reconcile([i], saved or {}, taken, **k)
    def test_pending(self): self.assertEqual(self.run1(issue())[0][0]["status"], "pending")
    def test_returned_closed(self): self.assertEqual(self.run1(issue(labels=["returned"], state="CLOSED"))[0][0]["status"], "returned")
    def test_withdrawn_and_spam(self): self.assertEqual(self.run1(issue(state="CLOSED"))[0] + self.run1(issue(labels=["spam"]))[0], [])
    def test_accepted_is_frozen(self):
        rows, keep, _ = self.run1(issue(labels=["accepted"]))
        self.assertEqual((rows[0]["status"], rows[0]["by"]), ("accepted", "boss"))
        later = issue(labels=["accepted"], d=OK | {"D": 0, "dep": None, "name": "Changed"}, edited="2026-01-09")
        self.assertEqual(self.run1(later, keep)[0][0]["data"]["name"], "TestNet")
        self.assertEqual(self.run1(issue(), keep)[1], {})
    def test_blocked(self):
        for i, k in [(issue(labels=["accepted"], by="ana"), {}), (issue(labels=["accepted"], edited="2026-01-03"), {}), (issue(labels=["accepted"]), {"taken": ["testnet"]})]:
            rows, keep, _ = self.run1(i, **k); self.assertIn("blocked", rows[0]); self.assertEqual(keep, {})
        self.assertEqual(self.run1(issue(labels=["accepted"], by="ana"), allow_self=True)[0][0]["status"], "accepted")
    def test_curated_names(self):
        names = B.curated()
        self.assertEqual(len(names), (B.ROOT / "site/data/models.js").read_text(encoding="utf-8").count(" why: ["))   # every entry is found
        self.assertEqual(len(names), len({B.key(n) for n in names}))


if __name__ == "__main__":
    unittest.main()
