# 記事検証キット — コンテンツの信頼性を、工程でつくる

> まとめてダウンロード：[article-verification-kit.zip](../downloads/article-verification-kit.zip)（展開すると、このフォルダと同じ中身になります）

書籍『Claude Codeでもう一人の自分をつくる』（松浦シゲキ・染谷昌利 共著／インプレス）の著者・松浦シゲキが、
記事制作で実際に使っている「主張の分解 → 根拠確認 → 根拠に沿って書く → 別のAIで検証 →
HOLD / CONDITIONAL / PASS → 人が判断・公開」の手順を、Claude Code で動くファイル一式にしたものです。
実運用のスキル・エージェント定義から、取引先や個人に関わる部分と内部の環境固有の記述を外しています。

全体の流れは `flow.png` を見てください。

## 入っているもの

| ファイル | 役割 | 図の工程 |
|---|---|---|
| `CLAUDE.md.snippet.md` | CLAUDE.md に貼る節。工程・判定・記録のルール | 全体 |
| `.claude/skills/fact-check/SKILL.md` | `/fact-check` で起動する検証スキル（FIJ/JFC準拠の6段階レーティング＋PASS/CONDITIONAL/HOLD判定） | 02〜07 |
| `.claude/agents/fact-checker.md` | 検証専任のサブエージェント（書いたセッションとは別の担当） | 03・05 |
| `.claude/agents/editorial-reviewer.md` | 内容・伝わり方を編集方針と照合するサブエージェント | 05 |
| `templates/editorial-policy.md` | 人が書く編集方針（誰に・なぜ・何を） | 01 |
| `templates/fact_ledger.json` | 主張の台帳のひな形 | 02〜04 |
| `templates/fact-check-report.md` | 検証レポートのひな形 | 05〜07 |
| `templates/publish-decision.md` | 原稿の版と人の判断記録 | 08 |
| `scripts/check_ledger.py` | 台帳の形式チェックと、出典ページに引用が実在するかの機械照合 | 03 |
| `scripts/fingerprint.py` | 原稿の版を識別する値と確認日時を出す | 08 |

## 導入（5分）

1. このフォルダの `.claude/` を、あなたのリポジトリの `.claude/` にコピーする
2. `templates/` と `scripts/` をリポジトリ直下にコピーする
3. `CLAUDE.md.snippet.md` の中身を、あなたの `CLAUDE.md` に貼る
4. `templates/editorial-policy.md` に、あなたの発信の「誰に・なぜ・何を」を書く
5. Claude Code で「この原稿をファクトチェックして」または `/fact-check 原稿.md` と頼む

`check_ledger.py` は Python 3 の標準ライブラリだけで動きます（PDF の出典を照合するときだけ `pip install pypdf`）。

```bash
python3 scripts/check_ledger.py templates/fact_ledger.json --no-fetch   # 形式チェックだけ
python3 scripts/check_ledger.py fact_ledger.json                        # 出典を取得して引用を照合
python3 scripts/fingerprint.py 原稿.md                                   # 版の値と確認日時
```

**Windows の場合**：コマンドの `python3` を `py`（または `python`）に読み替えてください（例：`py scripts\check_ledger.py templates\fact_ledger.json --no-fetch`）。Python は python.org の公式インストーラーで入れるのが確実です。Claude Code を Windows で使う場合は Git for Windows を入れておくのがおすすめです（スキル内の `grep` などのコマンドが Git Bash で動きます。入っていないと Claude Code は PowerShell で代わりのコマンドを使います）。`.claude` フォルダは名前の先頭が「.」ですが、エクスプローラーでそのままコピーできます。

## 使うときの注意

- **AIの PASS は公開承認ではありません。** 公開するかどうかは人が決めます
- 別のAIによる検証は、異なるモデルや独立した情報源での検証を保証しません
- `check_ledger.py` の一致率は文字列の重なりで、意味や真偽の評価ではありません。取得できなかった出典は照合を省略するので、`SKIP` の行は人が確認してください
- 判定基準（何を重要情報とするか、どの出典を使わないか）は、あなたの媒体に合わせて書き換えてください
- パス（`docs/profile.md` など）は例です。自分のリポジトリの構成に合わせてください

## 出典・ライセンス

- 作成：松浦シゲキ（書籍『Claude Codeでもう一人の自分をつくる』〈松浦シゲキ・染谷昌利 著、インプレス、2026年12月〉著者）。自身の記事制作で使っている手順をもとにしています
- レーティング体系：FIJ（ファクトチェック・イニシアティブ）ガイドライン第2版、JFC（日本ファクトチェックセンター）ガイドライン（2022年9月）
- ライセンス：同梱の LICENSE（MIT License）に従います
