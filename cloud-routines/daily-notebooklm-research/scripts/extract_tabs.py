#!/usr/bin/env python3
"""
Googleドキュメントのタブ抽出CLI（daily-notebooklm-research専用）

認証は持たない。ドキュメント本体の取得は Claude が Google Drive コネクタの
read_file_content で行い、その結果ファイル（コネクタが保存したもの、または直接返った本文を保存したもの）をこのスクリプトで整形する。

使用方法:
    python3 extract_tabs.py <取得結果ファイル>                          - 当月タブ（YYYYMM）を出力。なければ最新の月タブ→最初のタブ、タブがなければ全文
    python3 extract_tabs.py <取得結果ファイル> --tab 202610 --tab 202611 - 指定タブを出力（複数可）
    python3 extract_tabs.py <取得結果ファイル> --list-tabs               - タブ一覧を出力
    python3 extract_tabs.py <取得結果ファイル> --all                     - タブに関係なく全文を出力

タブの判定:
    コネクタの出力では、各タブがタブ名のH1行（`# <タブ名>` + 末尾の半角スペース2つ）で始まる。
    本文中の見出し（末尾スペースなし）はタブとして扱わない。
"""

import argparse
import datetime
import json
import os
import re
import sys

JST = datetime.timezone(datetime.timedelta(hours=9))  # クラウドはUTCで動くため、当月は日本時間で判定する
TAB_HEADING = re.compile(r"^# (.+?)  $")


def output(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def fail(msg):
    output({"success": False, "error": msg})
    sys.exit(1)


def load_markdown(path):
    """取得結果ファイルから本文を取り出す（JSON包装・コンテンツブロック配列・生テキストに対応）"""
    try:
        raw = open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        fail(f"取得結果ファイルを読めません: {e}")
    for _ in range(3):
        try:
            obj = json.loads(raw)
        except ValueError:
            return raw
        if isinstance(obj, dict) and "fileContent" in obj:
            if not isinstance(obj["fileContent"], str):
                fail("取得結果に本文（fileContent）がありません。")
            return obj["fileContent"]
        if isinstance(obj, list):
            raw = "".join(b.get("text", "") for b in obj if isinstance(b, dict))
            continue
        if isinstance(obj, dict) and "text" in obj:
            raw = obj["text"]
            continue
        return raw
    return raw


def split_tabs(md):
    tabs, title, buf = [], None, []
    for line in md.splitlines():
        m = TAB_HEADING.match(line)
        if m:
            if title is not None:
                tabs.append({"title": title, "text": "\n".join(buf).strip()})
            title, buf = m.group(1).replace("*", "").strip(), []
        elif title is not None:
            buf.append(line)
    if title is not None:
        tabs.append({"title": title, "text": "\n".join(buf).strip()})
    return tabs


def main():
    parser = argparse.ArgumentParser(description="read_file_content の結果からタブを抽出する")
    parser.add_argument("path", help="read_file_content の結果が保存されたファイル")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--tab", action="append", help="抽出するタブ名（複数指定可）。省略時は当月タブ")
    mode.add_argument("--list-tabs", action="store_true", help="タブ一覧のみ出力する")
    mode.add_argument("--all", action="store_true", help="タブに関係なく全文を出力する")
    args = parser.parse_args()

    if not os.path.isfile(args.path):
        fail(f"取得結果ファイルが見つかりません: {args.path}")
    md = load_markdown(args.path)
    tabs = split_tabs(md)
    available = [t["title"] for t in tabs]

    if args.list_tabs:
        output({"success": True, "tabs": available})
        return

    # 全文指定、またはタブのない文書は全文を返す
    if args.all or not tabs:
        output({"success": True, "mode": "full", "text": md.strip()})
        return

    by_title = {t["title"]: t for t in tabs}
    if args.tab:
        missing = [name for name in args.tab if name not in by_title]
        if missing:
            fail(f"タブが見つかりません: {missing}。取得結果が途中で切れている可能性があります。利用可能: {available}")
        output({"success": True, "mode": "tabs", "tabs": [by_title[name] for name in args.tab]})
        return

    month = datetime.datetime.now(JST).strftime("%Y%m")
    if month in by_title:
        output({"success": True, "mode": "current-month", "tabs": [by_title[month]]})
        return
    # 月初でまだ当月タブがない日などは、最新の月タブで代替する
    month_tabs = sorted(t for t in by_title if re.fullmatch(r"\d{6}", t))
    if month_tabs:
        latest = month_tabs[-1]
        output({"success": True, "mode": "latest-month", "warning": f"当月タブ {month} がないため最新の月タブ {latest} を返します。", "tabs": [by_title[latest]]})
    else:
        output({"success": True, "mode": "first-tab", "warning": f"当月タブ {month} も月タブもないため最初のタブを返します。利用可能: {available}", "tabs": [tabs[0]]})


if __name__ == "__main__":
    main()
