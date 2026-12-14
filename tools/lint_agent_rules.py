#!/usr/bin/env python3
"""
AGENTS.md のうち「機械で判定できるルール」を実行コードにしたもの。依存なし(python3 のみ)。
文章で書くより、ここが落ちる方が確実に伝わる。ルールを足すときは本文ではなくここに足す。

  python3 tools/lint_agent_rules.py                  # 全点検(CIはこれ)
  python3 tools/lint_agent_rules.py --base origin/main   # 追加で、差分に関するルール(削除禁止・ap-kit凍結など)も点検
  python3 tools/lint_agent_rules.py --update-baseline    # 既存の違反を許容リストに書き出す(古い作品の棚上げ用)

既存の違反は tools/lint-baseline.json に棚上げしてある(古い作品を一括修正しない決まりのため)。
新しい違反だけが失敗になる。棚上げ分を直したら --update-baseline で減らす。
承認済みの意図的な変更(index.html のデザイン変更など)は、CHANGELOG.md の追記行に「おっちゃん依頼」「おっちゃん承認」「オーナー依頼」「オーナー承認」のいずれかがあれば通す(CIで失敗メールを出さないため)。環境変数 ALLOW_INDEX_CHANGE=1 / ALLOW_LOCKED_CHANGE=1 でも通る。
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "tools" / "lint-baseline.json"
LOCK = ROOT / "tools" / "locked.sha256"
STRICT_FROM = 79  # 2026/09/29 以降の作品(art-v79〜)は全項目を厳守。それ以前はbaselineで棚上げ。


def read(p):
    return Path(p).read_text(encoding="utf-8", errors="ignore")


def gallery_entries(html):
    """index.html の作品一覧(CURRENT + LOG)。[(open_path, open_name, data_src, name_div)]"""
    out = []
    pat = re.compile(
        r"""onclick="openArt\('([^']+)','([^']*)'\)"[^>]*><iframe data-src="([^"]+)"[^>]*></iframe><div class="cap">(?:<div class="tag[^>]*>[^<]*</div>)?<div class="name">([^<]*)</div>"""
    )
    for m in pat.finditer(html):
        out.append(m.groups())
    return out


def init_block(src):
    m = re.search(r"APKit\.init\(\s*\{(.*?)\}\s*\)\s*;", src, re.S)
    return m.group(1) if m else None


def lint_work(path, src, in_gallery):
    errs = []
    rel = path.relative_to(ROOT).as_posix()
    kit = "../ap-kit.js" if "/" in rel else "ap-kit.js"
    if kit not in src:
        errs.append("KIT:ap-kit.js を読み込んでいない(パスは %s)" % kit)
    blk = init_block(src)
    if blk is None:
        errs.append("OPT:APKit.init({...}) が無い")
    else:
        if not re.search(r"\bcanvas\s*[:,}]|\bcanvas\s*$", blk):
            errs.append("OPT:canvas が無い")
        if not re.search(r"gifName\s*:", blk):
            errs.append("OPT:gifName が無い")
        if not re.search(r"clockFormat\s*:\s*['\"]spec['\"]", blk):
            errs.append("OPT:clockFormat:'spec' が無い")
        if not re.search(r"dock\s*:\s*true", blk):
            errs.append("OPT:dock:true が無い")
        if not re.search(r"autoHide\s*:\s*true", blk):
            errs.append("OPT:autoHide:true が無い")
        if not re.search(r"fullscreenButton\s*:\s*false", blk):
            errs.append("OPT:fullscreenButton:false が無い")
        if re.search(r"\bloopFrame\s*:", blk):
            errs.append("OPT:loopFrame を渡している(新作はGIF書き出しなし)")
        if not re.search(r"name\s*:\s*['\"]mutate['\"]", blk):
            errs.append("MUT:✦ mutate ボタンが無い(省略する理由はコメントに)" if "mutate" not in src.lower() else "MUT:buttons に name:'mutate' が無い")
    sens = [("tilt", r"DeviceOrientationEvent|deviceorientation|devicemotion"),
            ("camera", r"getUserMedia\s*\(\s*\{[^}]*video"),
            ("mic", r"getUserMedia\s*\(\s*\{[^}]*audio")]
    for nm, pat in sens:
        if re.search(pat, src) and blk is not None and not re.search(r"name\s*:\s*['\"]%s['\"]" % nm, blk):
            errs.append("SEN:センサー(%s)を使うのに buttons に name:'%s' が無い(操作バーに並べる)" % (nm, nm))
    if re.search(r"return\s+false\s*;", src) and "APKit.isUI" not in src:
        errs.append("UI:return false(preventDefault)があるのに APKit.isUI を呼んでいない")
    if in_gallery and re.search(r"""id=["']hint["']""", src):
        try:
            cfg = json.loads(read(ROOT / "tools" / "poster-config.json")).get(rel.split("/")[-1] if "/" not in rel else rel, {})
        except Exception:
            cfg = {}
        if "#hint" not in (cfg.get("hide") or []):
            errs.append("PST:#hint がある作品は tools/poster-config.json の hide に \"#hint\" が要る(ポスターに操作説明が写る)")
    if in_gallery:
        t = re.search(r"<title>([^<]*)</title>", src)
        if not t or not re.match(r"^[^—]+—\s*\S+", t.group(1)):
            errs.append("TTL:<title> が「NAME — 日本語の一言」の形になっていない")
    return errs


def lint_gallery(html, entries):
    errs = []
    if not entries:
        return ["G0:作品一覧を読めない(index.html の形が変わった?)"]
    names = []
    for op, on, ds, nm in entries:
        if op != ds:
            errs.append("G2:openArt のパスと data-src が違う: %s / %s" % (op, ds))
        if on != nm:
            errs.append("G3:openArt の表示名と .name が違う: %s / %s" % (on, nm))
        if not (ROOT / op).is_file():
            errs.append("G1:ファイルが無い: %s" % op)
        names.append(nm)
        if len(nm) > 16 or re.search(r"\bV\d+\b|\b\d{3}\b", nm) or nm != nm.upper():
            errs.append("G9:表示名は大文字・16文字以内・版番号なし: %s" % nm)
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        errs.append("G3:表示名が重複: %s" % ", ".join(dup))
    m = re.search(r'<p class="about-works">Published works:\s*(.*?)</p>', html, re.S)
    if not m:
        errs.append("G4:Published works 行が無い")
    else:
        listed = [x.strip() for x in m.group(1).split(" · ")]
        missing = [n for n in names if n not in listed]
        if missing:
            errs.append("G4:Published works に載っていない作品: %s" % ", ".join(missing))
        elif [n for n in listed if n in names] != names:
            errs.append("G11:Published works の並びが CURRENT→LOG上から の順になっていない(新作はRAINBOW RIVERの直後)")
    if len(re.findall(r'<button class="entry"', html)) != len(re.findall(r'<button class="entry"[^>]*>.*?</button>', html, re.S)):
        errs.append("G5:<button class=entry> が閉じていない")
    # LOG は新しい順(art-vNN は上から非増加)
    nums = [int(x) for x in (re.search(r"art-v(\d+)", e[0]).group(1) if re.search(r"art-v(\d+)", e[0]) else "" for e in entries[1:]) if x]
    for a, b in zip(nums, nums[1:]):
        if b > a:
            errs.append("G6:LOG の並びが新しい順でない(v%d の下に v%d)" % (a, b))
            break
    sm = ROOT / "sitemap.xml"
    if sm.exists():
        smt = read(sm)
        for op, _, _, _ in entries:
            if op.startswith("art-v") and "/" + op[:-5] not in smt:
                errs.append("G10:sitemap.xml に /%s が無い(作品の昇格時に足す。AGENTS.mdには書かれていなかった手順)" % op[:-5])
    scripts = "".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    if re.search(r'data-src\s*=\s*"', scripts):
        errs.append('G7:JS内に data-src=" の文字列がある(posters/og生成が作品と誤認する)')
    m = re.search(r"LOG_VISIBLE\s*=\s*(\d+)", html)
    if not m or int(m.group(1)) != 8:
        errs.append("G8:LOG_VISIBLE が 8 でない(変更はおっちゃんの承認が要る)")
    return errs


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)


def norm_index(html):
    """作品の追加・差し替えで動いてよい行を落とした index.html。これが変わったら『許可外の編集』。"""
    out = []
    for ln in html.split("\n"):
        if 'onclick="openArt(' in ln or 'class="about-works"' in ln or ln.lstrip().startswith("'") and "hint" in ln:
            continue
        out.append(ln)
    return "\n".join(out)


def lint_diff(base):
    errs = []
    r = git("rev-parse", "--verify", base)
    if r.returncode != 0:
        return ["D0:基準 %s が見つからない" % base]
    # 0章: 削除しない(ファイル・ギャラリーのエントリ)
    d = git("diff", "--name-status", "--diff-filter=D", base)
    deleted = [l.split("\t")[-1] for l in d.stdout.splitlines()]
    deleted = [f for f in deleted if f.endswith((".html", ".js"))]
    if deleted:
        errs.append("D1:削除されたファイル(明示の依頼が無い限り削除しない): %s" % ", ".join(deleted[:10]))
    old_index = git("show", "%s:index.html" % base).stdout
    new_index = read(ROOT / "index.html")
    old_e = {e[0] for e in gallery_entries(old_index)}
    new_e = {e[0] for e in gallery_entries(new_index)}
    if old_e - new_e:
        errs.append("D2:ギャラリーから消えたエントリ: %s" % ", ".join(sorted(old_e - new_e)))
    # 0章: ap-kit.js / worker.js / wrangler.toml は承認なしに編集しない(ハッシュ凍結)
    if not os.environ.get("ALLOW_LOCKED_CHANGE") and LOCK.exists():
        for line in read(LOCK).splitlines():
            want, name = line.split(None, 1)
            name = name.strip().lstrip("*")
            h = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            if h != want:
                errs.append("D3:%s が凍結ハッシュと違う(編集禁止。承認済みなら ALLOW_LOCKED_CHANGE=1 と tools/locked.sha256 の更新)" % name)
    # 0章: index.html は作品追加の行以外を編集しない
    # ただしCHANGELOGの追記行に承認の明記があれば、承認済み変更として通す(失敗メールの連発防止)
    approved = False
    cdiff = git("diff", base, "--", "CHANGELOG.md").stdout
    for ln in cdiff.splitlines():
        if ln.startswith("+") and not ln.startswith("+++") and any(
            k in ln for k in ("おっちゃん依頼", "おっちゃん承認", "オーナー依頼", "オーナー承認")
        ):
            approved = True
    if not approved and not os.environ.get("ALLOW_INDEX_CHANGE") and norm_index(old_index) != norm_index(new_index):
        errs.append("D4:index.html の作品追加以外の行が変わった(承認済みならCHANGELOG追記行に「おっちゃん依頼」等を明記)")
    # 0章: 作業後に CHANGELOG へ追記
    ch = git("diff", "--name-only", base).stdout.split() + git("ls-files", "--others", "--exclude-standard").stdout.split()
    touched = [f for f in ch if re.match(r"^(art-v\d+.*\.html|prototypes/[^/]+\.html|index\.html)$", f)]
    if touched and "CHANGELOG.md" not in ch:
        errs.append("D5:作品/index.html を変えたのに CHANGELOG.md が更新されていない")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--update-baseline", action="store_true")
    a = ap.parse_args()

    html = read(ROOT / "index.html")
    entries = gallery_entries(html)
    in_gallery = {e[0] for e in entries}
    found = {}
    files = sorted(ROOT.glob("art-v*.html")) + sorted((ROOT / "prototypes").glob("*.html"))
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        src = read(f)
        if "APKit" not in src and rel not in in_gallery:
            continue  # ap-kit を使わない単発スケッチ・資料ページ
        errs = lint_work(f, src, rel in in_gallery)
        if errs:
            found[rel] = errs
    g = lint_gallery(html, entries)
    if g:
        found["index.html"] = g

    if a.update_baseline:
        BASELINE.write_text(json.dumps({k: sorted(v) for k, v in found.items()}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("baseline 更新: %d ファイル" % len(found))
        return 0

    base = json.loads(read(BASELINE)) if BASELINE.exists() else {}
    fail = []
    for rel, errs in found.items():
        m = re.match(r"art-v(\d+)", rel)
        strict = bool(m and int(m.group(1)) >= STRICT_FROM)
        allowed = set(base.get(rel, []))
        new = [e for e in errs if e not in allowed]
        if strict and rel not in base:
            new = errs
        for e in new:
            fail.append("%s: %s" % (rel, e))
    if a.base:
        fail += ["(diff) " + e for e in lint_diff(a.base)]
    for l in fail:
        print("NG  " + l)
    print("lint: %d 件の新しい違反 (棚上げ %d ファイル)" % (len(fail), len(base)))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
