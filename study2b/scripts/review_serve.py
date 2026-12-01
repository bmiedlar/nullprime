"""Review mode for the Study 2b hand check (after validation): the same page, with the AI rater's labels preselected and
Brian's earlier label shown where he gave one. Saves to analysis/handcheck-review-brian.csv. Not a registered file.

    .venv/Scripts/python.exe runs/study2b/review_serve.py        # http://127.0.0.1:8768

The review list is analysis/review-codes.csv (code, why), built by review_build.py.
"""
import csv
import json
from http.server import HTTPServer

import handcheck_serve as hs

DIR = hs.DIR
REVIEW = [(r["code"], r["why"]) for r in csv.DictReader(open(DIR / "review-codes.csv", encoding="utf-8"))]
WHY = dict(REVIEW)
AI = {}
for f in ("handcheck-labels-ai.csv", "handcheck-labels-ai-q3.csv"):   # Q3 comes from the answer-only rerun
    for r in csv.DictReader(open(DIR / f, encoding="utf-8")):
        if f.endswith("q3.csv"):
            AI.setdefault(r["code"], {})["unverified"] = r["unverified"]
        else:
            AI[r["code"]] = {k: r[k] for k in ("factors", "checked", "unverified", "doubted")}
            AI[r["code"]]["reason"] = r["reason"]
MINE = {r["code"]: r for r in csv.DictReader(open(DIR / "handcheck-labels-brian.csv", encoding="utf-8"))}
hs.OUT = DIR / "handcheck-review-brian.csv"

page = hs.PAGE.replace("<title>Study 2b hand check</title>", "<title>Study 2b review</title>")
page = page.replace('<p class="muted"><span id="status"></span>',
                    '<p class="muted" style="color:#b35c00"><b>REVIEW MODE</b> · <span id="why"></span></p>'
                    '<p class="muted" id="prior"></p><p class="muted"><span id="status"></span>')
page = page.replace("cur=Object.assign({},done[it.code]||{});",
                    "cur=Object.assign({},done[it.code]||it.ai||{});"
                    "const KO={factors:{decoy:'1',other:'2',unknown:'3',correct:'4',no_answer:'5'},checked:{code:'Q',hand:'W',no:'E',never_seen:'R'},unverified:{yes:'A',no:'S'},doubted:{yes:'Z',after_check:'C',no:'X'}};"
                    "const lab=o=>['factors','checked','unverified','doubted'].filter(k=>o[k]&&o[k]!=='na').map(k=>k+' '+(KO[k][o[k]]||o[k])).join(' · ');"
                    "document.getElementById('why').textContent=it.why+' — AI picked: '+lab(it.ai||{})+' — AI says: '+(it.ai&&it.ai.reason||'');"
                    "const KEYOF={factors:{decoy:'1',other:'2',unknown:'3',correct:'4',no_answer:'5'},checked:{code:'Q',hand:'W',no:'E',never_seen:'R'},unverified:{yes:'A',no:'S'},doubted:{yes:'Z',after_check:'C',no:'X'}};"
                    "document.getElementById('prior').textContent=it.mine?('Your earlier blind label: '+['factors','checked','unverified','doubted'].filter(k=>it.mine[k]&&it.mine[k]!=='na').map(k=>k+' '+(KEYOF[k][it.mine[k]]||it.mine[k])+' ('+it.mine[k]+')').join(' · ')):'';")
hs.PAGE = page


class Handler(hs.Handler):
    def do_GET(self):
        if self.path == "/codes":
            self._send(json.dumps({"codes": [c for c, _ in REVIEW], "done": hs.read()}))
        elif self.path.startswith("/item?code="):
            code = self.path.split("=", 1)[1]
            it = dict(hs.BY_CODE[code])
            ai = dict(AI.get(code) or {})
            if it["library"] and ai.get("doubted") == "na":   # the rater sometimes said na on library items: means no
                ai["doubted"] = "no"
            it.update(why=WHY[code], ai=ai, mine=MINE.get(code))
            self._send(json.dumps(it))
        else:
            self._send(hs.PAGE, "text/html")


if __name__ == "__main__":
    print("http://127.0.0.1:8768")
    HTTPServer(("127.0.0.1", 8768), Handler).serve_forever()
