# -*- coding: utf-8 -*-
"""计分：命中率（主指标）+ 加权分（由 2026-12-13 追溯）。
加权：派彩 < $200 = 1 分；$200–$800 = 2 分；> $800 = 3 分；不中或只中一只 = 0 分。
用法：python scripts/score.py  -> 打印 Markdown 表；加 --write 更新 scores/weighted-scores.json 与 scores/weighted-scores.md
"""
import json, os, sys, io

if sys.stdout is not None:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AIS = ["workbuddy", "chatgpt", "claude", "muse", "gemini"]
START = "2026-12-13"


def weight(pay):
    if pay < 200:
        return 1
    if pay <= 800:
        return 2
    return 3


def load_preds(ai, day):
    p = os.path.join(ROOT, "predictions", ai, day + ".json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p, encoding="utf-8"))
    return {r["race_no"]: r["picks"] for r in d["races"]}


def load_results(day):
    p = os.path.join(ROOT, "results", day + ".json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p, encoding="utf-8"))
    return d


def main():
    write = "--write" in sys.argv
    days = sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, "results")) if f.endswith(".json"))
    days = [d for d in days if d >= START]
    tot = {a: dict(hits=0, races=0, w=0, by_day={}) for a in AIS}
    lines = []
    lines.append("# 加權計分（由 2026-12-13 追溯）\n")
    lines.append("規則：每場命中按官方連贏派彩計分——派彩 < $200 得 1 分；$200–$800 得 2 分；> $800 得 3 分；唔中或只中一隻得 0 分。命中率（命中場次 ÷ 有提交場次）維持主指標。\n")
    lines.append("> 只計有提交嘅場次；未提交嘅場次唔計入分母。\n")
    for day in days:
        res = load_results(day)
        races = {r["race_no"]: r for r in res["races"]}
        preds = {a: load_preds(a, day) for a in AIS}
        lines.append(f"\n## {day} {res.get('venue','')}\n")
        lines.append("| 場 | 連贏派彩 | " + " | ".join(AIS) + " |")
        lines.append("|---|---:|" + "---|" * len(AIS))
        day_tot = {a: dict(h=0, n=0, w=0) for a in AIS}
        for rn in sorted(races):
            r = races[rn]
            f, s, pay = r["result_first"]["no"], r["result_second"]["no"], r["quinella_payout"]
            cells = []
            for a in AIS:
                m = preds[a]
                if m is None or rn not in m:
                    cells.append("—")
                    continue
                nos = [x["no"] for x in m[rn]]
                hit = f in nos and s in nos
                day_tot[a]["n"] += 1
                tot[a]["races"] += 1
                if hit:
                    w = weight(pay)
                    day_tot[a]["h"] += 1
                    day_tot[a]["w"] += w
                    tot[a]["hits"] += 1
                    tot[a]["w"] += w
                    cells.append(f"✅ +{w}")
                else:
                    got = (f in nos) + (s in nos)
                    cells.append(f"✗（中{got}隻）")
            lines.append(f"| R{rn} | ${pay} | " + " | ".join(cells) + " |")
        lines.append("| **命中／加權** | | " + " | ".join(
            (f"**{day_tot[a]['h']}/{day_tot[a]['n']}｜{day_tot[a]['w']} 分**" if day_tot[a]["n"] else "—") for a in AIS) + " |")
        for a in AIS:
            tot[a]["by_day"][day] = day_tot[a]
    lines.append("\n## 累計（2026-12-13 起）\n")
    lines.append("| AI | 命中 | 有提交場次 | 命中率（主指標） | 加權分 | 每場平均加權分 |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for a in AIS:
        t = tot[a]
        if t["races"] == 0:
            lines.append(f"| {a} | 0 | 0 | — | 0 | — |")
        else:
            lines.append(f"| {a} | {t['hits']} | {t['races']} | {t['hits']/t['races']*100:.1f}% | {t['w']} | {t['w']/t['races']:.2f} |")
    md = "\n".join(lines) + "\n"
    print(md)
    if write:
        os.makedirs(os.path.join(ROOT, "scores"), exist_ok=True)
        open(os.path.join(ROOT, "scores", "weighted-scores.md"), "w", encoding="utf-8").write(md)
        json.dump(dict(rule="<200:1, 200-800:2, >800:3; hit=both first and second in box", since=START, totals=tot),
                  open(os.path.join(ROOT, "scores", "weighted-scores.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
