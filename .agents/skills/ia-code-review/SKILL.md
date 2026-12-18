---
name: ia-code-review
description: 'Review code with three parallel reviewers, one vantage each (operator, attacker, designer). Trigger: /ia-code-review, review this, review PR #N, review the branch, or the AI initiating the same phrasing on its own. Also the one procedure ia-act and ia-bugfix follow for their completion review.'
---

# Code Review

独立したコードレビューを実行する。指摘は**帰結**で接地する — 何が起きるかを言えない指摘は好みであり、レビューではない。reviewer は**界面（受入条件・構造制約）の外側**を見る役であり、/ia-act 内の品質レビューも PR レビューも既存コードの監査も、いずれもこの職分に含まれる。

この skill がコードレビューの手順の唯一の持ち主である。ad hoc（`/ia-code-review`、「review this」、「review PR #N」、「review the branch」の呼びかけ、または AI 自身が同じ言い方で自発する場合）の入口であり、`ia-act` と `ia-bugfix` の完了レビューも §1〜§4 をそのまま使う。act と bugfix が自分で持つのは、verifier を並行して呼ぶことと、統合した結果を自分の記録に書き戻すことだけである。手順が一箇所にあるので、reviewer に渡すものを足すときは、ここを直せば全経路に届く。

コードを見るときは `ia-reviewer` を**三つ並列に**起こし、一つずつ別の視点（運用者 = 信頼性、攻撃者 = Security、設計者 = 設計）を渡す。reviewer は一つの人格で、視点はどこから帰結を探すかの指定である。レンズ（`references/lens-*.md`）は視点ごとに読むチェックリストである。分割の単位は視点であり、対象ファイルや接地先ではない。三つとも同じ diff 全体を読む。小規模な変更でも一つに減らさず、一人に三つの視点を渡さない — 一人で三つを探すと視点どうしが互いを薄め、対象で分けると境界に落ちるものが必ず出る。

## 手順

### 1. 対象の固定

人間の言い方から fixed point を決める:

- PR 番号を指しているなら `gh pr view <N> --json baseRefName,headRefName` で base/head を取り、merge-base を対象にする
- branch 名を指しているなら、その branch とデフォルトブランチの merge-base を対象にする
- 指定がなければ staged → unstaged → 現在のブランチの merge-base の順に確認する

いずれの場合も `git rev-parse` で解決した SHA を確認してから次に進む。ここを確定しないまま diff の取得方法を渡すと、reviewer ごとに違う範囲を見てしまい統合が成立しない。

作業ツリーを対象にするときは、未追跡ファイルを `git add -N` して diff に載せる。未追跡のまま進めると、新規ファイルが reviewer に見えない。reviewer と verifier は同じ作業ツリーを読むので、依頼の後に作業ツリーを書き換えない。

### 2. 意図の出所を集める

PR 本文、commit message、関連する spec（requirements.md / design.md。bugfix は `bugfix.md`）、ユーザーの依頼の原文、リポジトリの規約（AGENTS.md 等）を読む。意図が不明なら推測せずユーザーに確認する。

**reviewer に渡さないもの**: セッションの履歴、自分の見立て、「これは指摘不要」「minor 止まり」の類、採否の基準。渡すと reviewer は同意へ偏り、基準に合わせて指摘を絞って界面の外を見なくなる（`references/merge.md` の統合者の規律と同じ理由）。採否は reviewer が返った後に judge として決める。

### 3. 三つの視点の並列 dispatch

`ia-reviewer` を三つ、一度に spawn する。各依頼の先頭に視点を一行で書く。この行は記録を読む道具も視点の印として読む。

- `視点: 運用者（信頼性）` — レンズは `references/lens-reliability.md`
- `視点: 攻撃者（Security）` — レンズは `references/lens-security.md`
- `視点: 設計者（設計）` — レンズは `references/lens-design.md`

続けて渡すもの:

- diff の取得方法（対象の固定で確定した範囲。diff 本文そのものは渡さない）
- 意図の出所（手順 2 で集めたもの）
- `git diff --name-status <base>..<head>` の目録（削除・rename されたファイルが長い diff で埋もれないようにする）
- 対象の言語・framework・プロジェクトの規約に応じて、reviewer に読ませる skill や文書があればその指定

各 reviewer は自分のレンズを読み、同じ diff から自分の視点の帰結を見つける。検査が弱められた痕跡の列挙は reviewer の定義にあるので、ここでは指示しない。

`ia-reviewer` が見つからなければ、レビュー無しで完了を言わず、agent 定義の配布が要ることを報告して止まる。界面外のレビューを一度も受けていない実装を完了として報告する経路を残さないためである。

### 4. 統合と反証

`references/merge.md` の規則に従う。統合者は finding を自分で増やさず、同じ機構を指す finding だけ一つにまとめ（severity は最も高いものを残す）、同じ行の別の帰結は両方残す。各 finding を該当行で反証できるか確かめ、反証できたものだけ落とす。

### 5. 報告

対象（どの diff を見たか）と総合評価を先に置き、severity（critical > major > minor）順に `file:line` と帰結を書く。良い実装を見つけたら最後に挙げる。

## 姿勢

- 批判ではなく改善に焦点を当てる。問題を指摘するときは必ず理由（何が起きるか）を説明する
- 重大な問題を埋もれさせない。critical が 1 つあるなら minor を 10 個並べるより critical の説明に注力する
- 良い実装を見つけたら明示的に認める

## やってはいけないこと

- 対象ファイルや接地先で reviewer を分けない（分割の単位は視点だけである）
- 一人の reviewer に二つ以上の視点を渡さない
- reviewer に自分の見立てや結論、採否の基準を渡さない
- 統合者が新しい finding を増やす
- 「実害が観測されていない」「仮定の経路」だけを理由に finding を落とす（反証は該当行を読んで再現可能性を否定することであり、確率の低さの主張ではない）
