# Claude Codeでもう一人の自分をつくる — サンプルファイル

書籍『Claude Codeでもう一人の自分をつくる』（インプレス）の読者特典です。
本書で紹介している判断基準や手順書の、ひな形とお手本を配布しています。

- 版：v0.1（2026-10-29・刊行前の準備版）
- 更新の記録：[CHANGELOG.md](CHANGELOG.md)

## 中身

| フォルダ | 中身 | 使い方 |
|---|---|---|
| [`template`](template/) | ひな形。自分用に書き換えて使う出発点 | 中身を自分の作業フォルダへコピーして、各章を読みながら書き換える |
| [`example`](example/) | お手本。著者が実際に使っている判断基準や手順書から、名前や取引先を抜いて書き直したもの | 読んで、使いたいところを自分のファイルに書き写す |

`example` フォルダの中は、著者が普段使っている作業フォルダと同じ構成にしています。

### 記事検証キット（2026-12-14 出版記念イベントの来場者特典）

| フォルダ | 中身 | 使い方 |
|---|---|---|
| [`article-verification-kit`](article-verification-kit/) | 著者が記事制作で使っている「主張の分解 → 根拠確認 → 別のAIで検証 → HOLD / CONDITIONAL / PASS → 人が判断」の手順を、Claude Code のスキル・サブエージェント・台帳テンプレートにしたもの | [まとめてダウンロード（zip）](downloads/article-verification-kit.zip)して、フォルダの README の手順で自分の作業フォルダへコピーする |

## GitHub で見ている方へ

フォルダやファイルをクリックすると、中身を読めます。GitHub のアカウントがなくても読めます。
各フォルダの README に、中身と対応する章の一覧があります。

- [template の一覧](template/README.md)
- [example の一覧](example/README.md)

## ZIP をダウンロードして展開した方へ

展開すると `claude-code-another-me-main` というフォルダができます。

1. `template` フォルダの中身を、本書第2章で作った「外に出してもいい範囲」フォルダ（作業フォルダ）へコピーします
   - `template` フォルダごとではなく、中身をコピーします。作業フォルダの一番上に `CLAUDE.md` が来るようにしてください
2. Claude Code で、その作業フォルダを選びます
3. 各章を読みながら、ファイルを自分の仕事に合わせて書き換えていきます

展開したフォルダ（`claude-code-another-me-main`）を、そのまま作業フォルダにはしないでください。

### Mac で `.claude` フォルダが見えないとき

名前が「.」で始まるフォルダは、Mac の Finder では標準で隠れています。
Finder でフォルダを開き、`command` + `shift` + `.`（ピリオド）を押すと表示されます。もう一度押すと隠れます。

Claude Code に「このフォルダの中身を、隠れているものも含めて一覧にして」と頼んでも確かめられます。

## 本書の各章との対応

| 章 | やること | 使うファイル |
|---|---|---|
| 第2章 | 判断の指示書を置く | `template/CLAUDE.md` |
| 第3章 | 使いながら基準を書き足す | `template/milestones/ch3-CLAUDE.md` |
| 第4章 | 手順をスキルにする | `template/.claude/skills/朝メール/SKILL.md` |
| 第5章 | 判断基準を分けて置く・失敗を記録する | `template/.claude/rules/`・`template/memory/`・`template/milestones/ch5-CLAUDE.md` |
| 第6章 | 判断基準を仕事に組み込む | `template/judgment-templates/`・`template/milestones/ch6-CLAUDE.md` |
| 第7章 | 仕事を任せる | `example/` 全体 |
| 第8章 | 変更を記録し、ルールに育てる | `example/memory/`・`example/.claude/rules/` |

## 更新について

このリポジトリは、今後も更新します。いつ何を変えたかは [CHANGELOG.md](CHANGELOG.md) に書きます。

ダウンロード済みのファイルや、自分用に書き換えたファイルは、ここが更新されても自動では変わりません。
変更の記録を見て、取り入れたいところだけ自分のファイルに反映してください。
Claude Code に「配布元の最新版と自分のファイルを比べて、違いを教えて」と頼むこともできます。

## ライセンス

このリポジトリのファイルは [MIT ライセンス](LICENSE) で配布しています。自分の仕事に合わせて、自由に書き換えて使ってください。
書籍の本文は、このライセンスの対象ではありません。
