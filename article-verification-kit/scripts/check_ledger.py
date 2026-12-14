#!/usr/bin/env python3
"""check_ledger.py — 主張の台帳（fact_ledger.json）を機械照合する。

やること:
  1. 台帳の形式チェック（記事ID・claim_id・field・value・source_url・source_quote・used_in）
  2. source_url を実際に取得し、source_quote がそのページに存在するかを照合
     （「架空の根拠を採用しない」ための機械ゲート）
  3. 時変情報（営業時間・定休日・最寄駅/徒歩）の出典が集約サイト・地図なら警告

使い方:
  python3 scripts/check_ledger.py templates/fact_ledger.json
  python3 scripts/check_ledger.py fact_ledger.json --no-fetch     # 形式チェックだけ
  python3 scripts/check_ledger.py fact_ledger.json --strict-sources  # 集約サイト出典を fail にする

注意（この機械ゲートが検出できないこと）:
  - 引用の一致率は「正規化した文字列の 6-gram の重なり」で、意味や真偽の評価ではない。
    80%以上でも、発表内容が正しいとは限らない（発表の事実と内容の実証は別）。
  - ページが取得できない・画像・PDFの文字化けのときは警告を出して照合を省略する。
    全体の結果が pass でも、すべての引用を読めたことにはならない。警告の行を必ず読むこと。
"""

import argparse
import io
import json
import re
import sys
import unicodedata
import urllib.request
from html import unescape
from urllib.parse import urlparse

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 " \
     "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"

REQUIRED = ("claim_id", "field", "value", "source_url", "source_quote", "used_in")

# 引用一致率の判定しきい値。完全一致を要求すると、ルビの挿入・表の順序組み替え・
# 「…」での中略といった正当な引用がすべて fail になる。一方で捏造（存在しない書名・
# 言い換え）は N-gram がほとんど重ならない。実運用の実測から決めた値。
QUOTE_NGRAM = 6
QUOTE_PASS_RATIO = 0.80   # これ以上は素直な引用
QUOTE_FAIL_RATIO = 0.30   # これ未満は原文に対応がない＝捏造の疑い

IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg")

# 時変フィールド（営業時間・定休日・最寄駅/徒歩）は、店・施設自身の発信を第一優先にする。
TIME_VARIANT_FIELD_RE = re.compile(
    r"営業時間|営業日|営業中|定休|休業|closed|hours|最寄|徒歩|walk|アクセス|access|駅から",
    re.IGNORECASE)
# 集約サイト・地図・経路検索。列挙できるものだけ（第三者の転載は人の目で見る）。
AGGREGATOR_SOURCES = (
    "tabelog.com", "gnavi.co.jp", "hotpepper.jp", "retty.me", "hitosara.com", "ikyu.com",
    "tripadvisor.", "yelp.", "jalan.net", "rurubu.jp", "walkerplus.com", "ekiten.jp",
    "google.com/maps", "google.co.jp/maps", "maps.app.goo.gl", "goo.gl/maps",
    "navitime.co.jp", "mapion.co.jp", "loco.yahoo.co.jp", "map.yahoo.co.jp",
    "jorudan.co.jp", "ekitan.com",
)


def _normalize_for_match(value: str) -> str:
    """引用照合用の正規化。全半角・空白・波ダッシュ・ハイフンの揺れだけを吸収する。"""
    text = unicodedata.normalize("NFKC", value or "")
    text = re.sub(r"\s+", "", text)
    # NFKC は全角チルダ ～ を半角 ~ に変換するので、NFKC の後の姿も含めて1文字へ寄せる。
    for src, dst in (("~", "〜"), ("～", "〜"), ("∼", "〜"),
                     ("－", "-"), ("−", "-"), ("―", "-"), ("–", "-")):
        text = text.replace(src, dst)
    return text


def _fetch_text(url: str, timeout: int = 20) -> str:
    """source_url の本文テキストを取得する。PDF と非 UTF-8（Shift_JIS 等）に対応。"""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read()
        content_type = (response.headers.get("Content-Type") or "").lower()

    if "pdf" in content_type or url.lower().split("?")[0].endswith(".pdf"):
        from pypdf import PdfReader  # PDF 出典のときだけ必要（pip install pypdf）
        reader = PdfReader(io.BytesIO(raw))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        # pypdf はフォントによって本文の一部が化ける。pdftotext があればその結果も足す。
        try:
            import subprocess
            res = subprocess.run(["pdftotext", "-q", "-", "-"], input=raw,
                                 capture_output=True, timeout=30)
            if res.returncode == 0 and res.stdout:
                text += "\n" + res.stdout.decode("utf-8", "ignore")
        except (OSError, subprocess.SubprocessError):
            pass
        return text

    encoding = None
    match = re.search(r"charset=([\w\-]+)", content_type)
    if match:
        encoding = match.group(1)
    if not encoding:
        match = re.search(rb"charset=[\"']?([\w\-]+)", raw[:4096], re.IGNORECASE)
        if match:
            encoding = match.group(1).decode("ascii", "ignore")
    text = None
    for candidate in (encoding, "utf-8", "cp932", "euc-jp"):
        if not candidate:
            continue
        try:
            text = raw.decode(candidate)
            break
        except (UnicodeDecodeError, LookupError):
            continue
    if text is None:
        text = raw.decode("utf-8", errors="ignore")

    # HTML コメント・script・style は画面に出ない。そこにある旧表記で照合を通さない。
    text = re.sub(r"<!--.*?-->|<script.*?</script>|<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return unescape(text)


def _is_image_url(url: str) -> bool:
    return urlparse(url or "").path.lower().endswith(IMAGE_SUFFIXES)


def _looks_garbled(text: str) -> bool:
    """PDF のテキスト抽出が化けていないか。空白を除いてから、読める文字の割合で判定する。

    化けた PDF は私用領域の文字や記号の羅列を返す。日本語（かな・漢字）と英数字を
    「読める文字」として数え、2割未満なら照合を省略する（英語だけのページも照合できる）。
    """
    stripped = re.sub(r"\s+", "", text or "")[:2000]
    if len(stripped) < 20:
        return True
    readable = sum(1 for ch in stripped
                   if "぀" <= ch <= "ヿ" or "一" <= ch <= "鿿" or (ch.isascii() and ch.isalnum()))
    return readable / len(stripped) < 0.20


def _quote_match_ratio(quote: str, haystack_norm: str) -> float:
    """引用の N-gram のうち、出典本文に実在する割合を返す。"""
    q = _normalize_for_match(quote)
    if not q:
        return 0.0
    if len(q) <= QUOTE_NGRAM:
        return 1.0 if q in haystack_norm else 0.0
    grams = [q[i:i + QUOTE_NGRAM] for i in range(len(q) - QUOTE_NGRAM + 1)]
    hit = sum(1 for g in grams if g in haystack_norm)
    return hit / len(grams)


def aggregator_of(url: str):
    target = (url or "").lower()
    for marker in AGGREGATOR_SOURCES:
        if marker in target:
            return marker
    return None


def validate(ledger: dict, fetch: bool = True, strict_sources: bool = False) -> dict:
    errors, warnings, skipped = [], [], []
    checked = 0
    cache = {}

    def fetched(url):
        if url not in cache:
            try:
                cache[url] = ("ok", _fetch_text(url))
            except Exception as exc:  # noqa: BLE001
                cache[url] = ("error", str(exc))
        return cache[url]

    articles = ledger.get("articles")
    if not isinstance(articles, list) or not articles:
        errors.append("articles が空、または配列ではありません")
        return {"errors": errors, "warnings": warnings, "skipped": skipped, "checked": 0}

    for art in articles:
        aid = art.get("id") or "(記事IDなし)"
        if not art.get("id"):
            errors.append("記事IDがありません")
        claims = art.get("claims") or []
        if not claims:
            errors.append(f"[{aid}] claims が空です")
        seen = set()
        for c in claims:
            cid = c.get("claim_id") or "(claim_idなし)"
            tag = f"[{aid}/{cid}]"
            for key in REQUIRED:
                if not c.get(key):
                    errors.append(f"{tag} {key} が空です")
            if cid in seen:
                errors.append(f"{tag} claim_id が重複しています")
            seen.add(cid)
            if c.get("used_in") and not isinstance(c["used_in"], list):
                errors.append(f"{tag} used_in は配列にしてください（例: [\"title\", \"body\"]）")

            url = c.get("source_url") or ""
            if url and not re.match(r"^https?://", url):
                errors.append(f"{tag} source_url が URL ではありません: {url}")
                continue

            agg = aggregator_of(url)
            if agg and TIME_VARIANT_FIELD_RE.search(str(c.get("field") or "")):
                msg = f"{tag} 時変情報「{c.get('field')}」の出典が集約サイト・地図（{agg}）です。当事者の発信を優先してください"
                (errors if strict_sources else warnings).append(msg)

            if not fetch or not url or not c.get("source_quote"):
                continue
            if _is_image_url(url):
                skipped.append(f"{tag} 出典が画像のため照合を省略（人が目で確認する）")
                continue
            status, payload = fetched(url)
            if status != "ok":
                warnings.append(f"{tag} 出典を取得できませんでした（未確認として扱う）: {payload[:80]}")
                skipped.append(f"{tag} 取得不能")
                continue
            if _looks_garbled(payload):
                skipped.append(f"{tag} 出典本文の抽出が化けているため照合を省略（人が目で確認する）")
                continue
            checked += 1
            ratio = _quote_match_ratio(c["source_quote"], _normalize_for_match(payload))
            if ratio < QUOTE_FAIL_RATIO:
                errors.append(f"{tag} 引用が出典ページに見つかりません（一致率 {ratio:.0%}）: {c['source_quote'].strip()[:60]}")
            elif ratio < QUOTE_PASS_RATIO:
                warnings.append(f"{tag} 引用の一致が部分的です（一致率 {ratio:.0%}・ルビ/表組み/中略なら許容、言い換えなら要修正）")

    return {"errors": errors, "warnings": warnings, "skipped": skipped, "checked": checked}


def main() -> int:
    # Windows のコンソール（cp932）で表示できない文字があっても止まらないようにする
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ledger")
    ap.add_argument("--no-fetch", action="store_true", help="出典の取得・引用照合をしない")
    ap.add_argument("--strict-sources", action="store_true", help="時変情報の集約サイト出典を fail にする")
    args = ap.parse_args()

    # Windows のメモ帳で保存した UTF-8（BOM 付き）も読めるようにする
    with open(args.ledger, encoding="utf-8-sig") as f:
        ledger = json.load(f)
    total = sum(len(a.get("claims") or []) for a in ledger.get("articles") or [])
    res = validate(ledger, fetch=not args.no_fetch, strict_sources=args.strict_sources)

    for e in res["errors"]:
        print("FAIL ", e)
    for w in res["warnings"]:
        print("WARN ", w)
    for s in res["skipped"]:
        print("SKIP ", s)
    print(f"\n主張 {total}件 / 引用照合 {res['checked']}件 / 省略 {len(res['skipped'])}件 / "
          f"FAIL {len(res['errors'])}件 / WARN {len(res['warnings'])}件")
    if res["skipped"]:
        print("※ 省略した主張は機械では確認していません。人が出典を開いて確認してください。")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
