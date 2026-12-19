#!/usr/bin/env python3
"""アーティファクト「NotebookLM調査アーカイブ」のデータに追記し、publish用のファイル一式を作る

データの原本はアーティファクトの data/ にある（スキル内には持たない）。
  data/months.json            アーカイブがある月の一覧 ["2026-06", ...]
  data/entries-YYYY-MM.json   その月のセット。{"date", "slot", "title", "summary", "body"} の配列（1件1行）。summary はタイトル下の一言要約（2026-12-19より）
  data/history.md             調査済みテーマの履歴（Markdownの表）
毎回読み書きするのは months.json・history.md・実行月の entries だけ。ほかの月のファイルは触らない。

枠（slot）: claude（Claude Code新機能枠）/ influencer（発信者枠。2026-12-19廃止、過去データ用）/ theme（通常テーマ）/ retro（振り返り解説）/ memo（その日の実行メモ）

Usage:
    # アーティファクトから取得したファイルを検証し、作業用の一式を <WORK>/artifact に作る
    python3 archive.py init --date 2026-12-15 --months <months.json> --history <history.md> \
        [--entries <entries-2026-12.json>] --out-dir <WORK>/artifact
    # 版の競合でやり直すとき: 取得し直した最新版に、前回の一式で追記した分を引き継ぐ
    python3 archive.py init ... --out-dir <WORK>/artifact2 --carry <WORK>/artifact

    # 指定テーマ（1行1件のファイル）のうち、まだ消化していないものを返す
    python3 archive.py pending --history <WORK>/artifact/data/history.md --theme-file <WORK>/themes.txt

    # 1セット追記する（--history-theme を渡すと履歴にも1行追記する）
    python3 archive.py add --dir <WORK>/artifact --date 2026-12-15 --slot theme --title "<見出し>" \
        --summary "<一言要約>" --body-file <WORK>/set3.md --history-theme "<履歴のテーマ列>" --reviews "1（未解決事項なし）"

出力: {"success": true, ...} のJSON。init は publish に渡す file_path・root・files（publish_files には publish_files）を返す
"""

import argparse
import datetime
import json
import re
import shutil
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "archive-template.html"
SLOTS = ("claude", "influencer", "theme", "retro", "memo")
FIELDS = ("date", "slot", "title", "summary", "body")
MONTH = re.compile(r"\d{4}-(0[1-9]|1[0-2])")
HISTORY_ROW = re.compile(r"^\| \d{4}-\d{2}-\d{2} \|")


def out(obj):
    print(json.dumps(obj, ensure_ascii=False))


def fail(message):
    out({"success": False, "error": message})
    sys.exit(1)


def valid_date(value):
    try:
        return datetime.date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def read_text(path):
    p = Path(path).expanduser()
    try:
        return p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        fail(f"ファイルを読めません（{p}）: {e}")


def read_json(path):
    try:
        return json.loads(read_text(path))
    except json.JSONDecodeError as e:
        fail(f"JSONが壊れています（{path}）: {e}")


def read_months(path):
    data = read_json(path)
    if not isinstance(data, list) or not data or not all(isinstance(m, str) and MONTH.fullmatch(m) for m in data):
        fail(f"月の一覧が正しくありません（{path}）。空のまま進めると過去分が表示されなくなるため中止します")
    return sorted(set(data))


def read_entries(path, month):
    data = read_json(path)
    if not isinstance(data, list):
        fail(f"entries はJSON配列にしてください（{path}）")
    for i, e in enumerate(data):
        if not isinstance(e, dict) or not valid_date(str(e.get("date", ""))) or e.get("slot") not in SLOTS:
            fail(f"{path} の{i}件目に正しい date（YYYY-MM-DD）と slot がありません")
        if not e["date"].startswith(month):
            fail(f"{path} に {month} 以外の日付（{e['date']}）が混ざっています")
    return data


def read_history(path):
    text = read_text(path)
    if not any(HISTORY_ROW.match(line) for line in text.splitlines()):
        fail(f"履歴に調査済みテーマの行がありません（{path}）。空のまま進めると重複調査になるため中止します")
    return text.rstrip("\n") + "\n"


def check_complete(months, month, history):
    """取得したデータの欠け（途中で切れた履歴・月の一覧の漏れ）を検出する"""
    rows = [x for x in history.splitlines() if HISTORY_ROW.match(x)]
    if not history.rstrip().endswith("|"):
        fail("履歴の末尾が途中で切れています。取得し直してください")
    # 履歴は末尾に追記されるため、切れていれば最新月の行がなくなる
    if not any(x.startswith(f"| {months[-1]}-") for x in rows):
        fail(f"履歴に最新月（{months[-1]}）の行がありません。途中で切れている可能性があるため取得し直してください")
    if month not in months and any(x.startswith(f"| {month}-") for x in rows):
        fail(f"履歴に {month} の行があるのに月の一覧にありません。data/months.json を取得し直してください")


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def write_entries(path, data):
    order = {s: i for i, s in enumerate(SLOTS)}
    # 日付順・枠順に並べる（同じ日付・枠は元の順序を保つ）
    data.sort(key=lambda e: (e["date"], order[e["slot"]]))
    # summary は空なら書かない（要約導入前の過去データを肥大させない）
    lines = [json.dumps({k: e.get(k, "") for k in FIELDS if k != "summary" or e.get(k)}, ensure_ascii=False)
             for e in data]
    write_text(path, "[\n" + ",\n".join(lines) + "\n]\n" if lines else "[]\n")


def entries_path(root, month):
    return root / "data" / f"entries-{month}.json"


def key(e):
    return e["date"], e["slot"], e["title"]


def cmd_init(args):
    if not valid_date(args.date):
        fail("--date は実在する日付を YYYY-MM-DD で指定してください")
    if not TEMPLATE.is_file():
        fail(f"テンプレートが見つかりません: {TEMPLATE}")
    month = args.date[:7]
    months = read_months(args.months)
    history = read_history(args.history)
    check_complete(months, month, history)
    if month in months:
        if not args.entries:
            fail(f"{month} は既にアーカイブがあります。data/entries-{month}.json を取得して --entries で渡してください")
        entries = read_entries(args.entries, month)
        if not entries:
            fail(f"data/entries-{month}.json が空です。取得し直してください")
    else:
        if args.entries:
            fail(f"{month} は月の一覧にありません。--entries を外すか、--date を確認してください")
        entries = []
        months = sorted(months + [month])

    root = Path(args.out_dir).expanduser().resolve()
    carried = 0
    if args.carry:
        old = Path(args.carry).expanduser().resolve()
        if old == root:
            fail("--carry と --out-dir は別のディレクトリにしてください")
        have = {key(e) for e in entries}
        # 前回の一式のうち、最新版にまだないセットと履歴の行だけを足す
        extra = [e for e in read_entries(entries_path(old, month), month) if key(e) not in have]
        entries += extra
        carried = len(extra)
        lines = set(history.splitlines())
        for line in read_history(old / "data" / "history.md").splitlines():
            if HISTORY_ROW.match(line) and line not in lines:
                history += line + "\n"

    write_text(root / "data" / "months.json", json.dumps(months) + "\n")
    write_text(root / "data" / "history.md", history)
    write_entries(entries_path(root, month), entries)
    shutil.copyfile(TEMPLATE, root / "index.html")
    names = ["data/months.json", "data/history.md", f"data/entries-{month}.json"]
    result = {"success": True, "month": month, "entries": len(entries),
              "history_rows": sum(bool(HISTORY_ROW.match(x)) for x in history.splitlines()),
              "history": str(root / "data" / "history.md"),
              "file_path": str(root / "index.html"), "root": str(root), "files": {n: n for n in names},
              "publish_files": [{"as": n, "path": str(root / n)} for n in ["index.html"] + names]}
    if args.carry:
        result["carried"] = carried
    out(result)


def cell(value):
    """表の1セルに収まるよう、改行を空白に、区切り文字を全角にする"""
    return re.sub(r"\s*\n\s*", " ", value.strip()).replace("|", "｜")


def cmd_pending(args):
    history = read_history(args.history)
    themes = [re.sub(r"^[-*・]\s*", "", x.strip()) for x in read_text(args.theme_file).splitlines()]
    themes = [x for x in themes if x and x != "なし"]
    # 追記時と同じ cell() を通して照合する
    done = [x for x in themes if f"【指定】「{cell(x)}」" in history]
    out({"success": True, "pending": [x for x in themes if x not in done], "done": done})


def cmd_add(args):
    if not valid_date(args.date):
        fail("--date は実在する日付を YYYY-MM-DD で指定してください")
    if not args.title.strip():
        fail("--title を指定してください")
    if args.slot != "memo" and not args.history_theme.strip():
        fail("memo 以外の枠では --history-theme を指定してください")
    if args.slot != "memo" and not args.summary.strip():
        fail("memo 以外の枠では --summary（一言要約）を指定してください")
    body = read_text(args.body_file).strip()
    if not body:
        fail("本文ファイルが空です")
    root = Path(args.dir).expanduser().resolve()
    month = args.date[:7]
    path = entries_path(root, month)
    if not path.is_file():
        fail(f"{path} がありません。先に init を同じ月の --date で実行してください")
    data = read_entries(path, month)
    entry = {"date": args.date, "slot": args.slot, "title": args.title.strip(),
             "summary": cell(args.summary), "body": body}
    # やり直し時に同じセットを二重に追記しない
    same = [i for i, e in enumerate(data) if key(e) == key(entry)]
    if same:
        data[same[0]] = entry
    else:
        data.append(entry)

    if args.history_theme.strip():
        history_path = root / "data" / "history.md"
        head = f"| {args.date} | {cell(args.history_theme)} |"
        lines = [x for x in read_history(history_path).splitlines() if not x.startswith(head)]
        lines.append(f"{head} アーカイブ | {cell(args.reviews) or '-'} |")
        write_text(history_path, "\n".join(lines) + "\n")
    write_entries(path, data)
    out({"success": True, "added": not same, "entries": len(data),
         "same_day": sum(e["date"] == args.date and e["slot"] != "memo" for e in data)})


def main():
    parser = argparse.ArgumentParser(description="NotebookLM調査アーカイブへの追記とpublish用ファイル生成")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="取得したファイルを検証し、作業用の一式を作る")
    p.add_argument("--date", required=True, help="実行日（JST）")
    p.add_argument("--months", required=True)
    p.add_argument("--history", required=True)
    p.add_argument("--entries", default="", help="実行月の entries。月の一覧に実行月がなければ省略する")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--carry", default="", help="追記分を引き継ぐ、前回の --out-dir")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("pending", help="指定テーマのうち未消化のものを返す")
    p.add_argument("--history", required=True)
    p.add_argument("--theme-file", required=True)
    p.set_defaults(func=cmd_pending)

    p = sub.add_parser("add", help="1セット追記する")
    p.add_argument("--dir", required=True, help="init の --out-dir")
    p.add_argument("--date", required=True)
    p.add_argument("--slot", required=True, choices=SLOTS)
    p.add_argument("--title", required=True)
    p.add_argument("--summary", default="", help="タイトル下に表示する一言要約（memo 以外は必須）")
    p.add_argument("--body-file", required=True)
    p.add_argument("--history-theme", default="")
    p.add_argument("--reviews", default="", help="セルフレビュー試行回数と未解決事項")
    p.set_defaults(func=cmd_add)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
