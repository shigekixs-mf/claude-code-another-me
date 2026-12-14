# 変更の記録

いつ何を変えたかを、新しい順に書きます。

## 2026-12-14

- `article-verification-kit`（記事検証キット）を追加。出版記念イベントの来場者特典
  - `.claude/skills/fact-check/`、`.claude/agents/`（fact-checker・editorial-reviewer）
  - `templates/`（検証レポート・主張の台帳・版と人の判断記録・編集方針）、`scripts/`（引用の実在照合・版の識別）
- `downloads/article-verification-kit.zip` を追加

## v0.1（2026-10-29）

刊行前の準備版。

- `template`（ひな形）を追加
  - `CLAUDE.md`、`milestones/`（第3章・第5章・第6章時点の CLAUDE.md の例）
  - `.claude/skills/朝メール/SKILL.md`
  - `.claude/rules/`（禁止事項・git操作の安全ルール・タスク管理の同期ガード）
  - `memory/メール宛先を取り違えた.md`
  - `docs/projects/案件A/CLAUDE.md`、`docs/references/`（契約書レビューの手順・メール送信前のチェックリスト）
  - `judgment-templates/`（判断基準テンプレ10ケース・境界事案の記述例）
  - `tasks/current.md`
- `example`（お手本）を追加
  - `CLAUDE.md`、`.claude/rules/`（事故の原因を推測で書かない・仕事ごとに読むファイル）
  - `.claude/skills/週次レポート/SKILL.md`
  - `memory/事故の原因を推測で書かない.md`
  - `docs/references/`（メール分類ルール・週次レポートの雛形・経理の提案リストの形・記事づくりの手引き）
  - `docs/schedule.md`、`tasks/current.md`、`infra/会議の案件辞書.md`
  - 各フォルダの役割を書いた README
