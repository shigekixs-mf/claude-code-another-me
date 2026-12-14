#!/usr/bin/env python3
"""fingerprint.py — 原稿の版を識別する値（fingerprint）と確認日時を出す。

人が「この版を公開してよい」と判断した記録（templates/publish-decision.md）を、
原稿のどの版に対する判断かを後から辿れるようにするための小さな道具。
原稿を1文字でも直すと値が変わるので、判断のあとに原稿が変わっていないかを確かめられる。

使い方:
  python3 scripts/fingerprint.py draft.md
  python3 scripts/fingerprint.py draft.md --hours 24   # 有効期限を24時間後に設定
"""

import argparse
import datetime as dt
import hashlib
import sys

JST = dt.timezone(dt.timedelta(hours=9))


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft")
    ap.add_argument("--hours", type=int, default=24, help="確認の有効期限（時間）。時変情報を含むなら短く")
    args = ap.parse_args()

    with open(args.draft, "rb") as f:
        body = f.read()
    # 改行コードの違いだけで版が変わらないよう、LF にそろえてから計算する
    normalized = body.replace(b"\r\n", b"\n")
    digest = hashlib.sha256(normalized).hexdigest()
    now = dt.datetime.now(JST)
    print(f"body_version: sha256:{digest[:16]}")
    print(f"fingerprint:  sha256:{digest}")
    print(f"checked_at:   {now.isoformat(timespec='seconds')}")
    print(f"expires_at:   {(now + dt.timedelta(hours=args.hours)).isoformat(timespec='seconds')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
