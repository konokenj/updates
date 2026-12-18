---
name: ia-act
description: 'Implement the requirements and satisfy every acceptance criterion in the spec, one at a time, then have them judged. Trigger: /ia-act, implement this, satisfy the criteria.'
---

# Act

要求を実現し、受入条件をすべて満たす。

## 前提

`.kiro/specs/<task>/` に requirements.md か design.md、またはその両方がある。場所は会話の文脈から特定し、ファイルは直接パスで読む（`.kiro/specs/` を ls や glob で探しに行かない）。場所が不明ならユーザーに確認する。

act は単体で呼ばない。req / design の後に呼ぶのが正規の経路である。どちらの .md も無いなら、直し方が一文で言えて裏取りが要らなければ skill を介さずその一文を界面としてそのまま直すことを、誤動作が観測されているなら `ia-bugfix` を、それ以外は `/ia-req` を提案して止まる。

作業は専用の branch（worktree を使うなら worktree）で行う。

## 1. 受入条件と方針

存在する requirements.md の受入条件と、design.md の構造の制約と評価基準を読む。読んだ .md に受入条件（design.md なら評価基準）が無ければ、実装に入らず、`/ia-req` か `/ia-design` でその .md に書き足してから進む。受入条件に準備（先に要る環境やアーキテクチャの変更）が書かれていれば、先に済ませる。design.md は実装者が自由に決められないことだけを書いているので、書かれていない事柄は自分の裁量で決めてよい。

コードベースの現状を調べる。既存テストを実行し、今の状態が健全か確かめる。複数ファイルにまたがる観測、履歴の調査、PR の全文の読解は `ia-explore` に委ねる（file:line つきの観測が返る）。自分で直接読むのは単一ファイルの確認に限る。どのモジュールをどう変えるかを決め、重大な懸念があればユーザーに確認する。

## 2. 実装

受入条件を一つずつ実装する。一度に複数を同時に進めない。確かめ方は条件の性質で選ぶ（ロジックの正しさは TDD、UI の振る舞いは playwright-cli で実際に操作、インフラは cdk synth とテスト）。自分で確かめて通ってから次に進む。

## 3. verifier と reviewer による検証

全条件を実装したら、`ia-verifier` と、`ia-code-review` skill の §1〜§4 に従うコードレビュー（`ia-reviewer` を運用者・攻撃者・設計者の三つの視点で並列に呼ぶ）を**並行して dispatch** する。verifier は界面に書かれた条件への適合を、reviewer は界面に書かれていない品質を見るので、領域が交わらず並行できる。diff の重さで呼ぶ判定役を減らすような分岐は置かない。対象の固定、`git add -N`、意図の出所、reviewer に渡すものと渡さないもの、統合と反証は `ia-code-review` が持つ。

verifier に渡すもの:
- 存在する requirements.md / design.md のパス
- diff の取得方法（`git diff main` 等）
- `git diff --name-status <base>` の目録

reviewer の意図の出所にも、同じ .md のパスを含める。

verifier は独立に diff を取ってテストを実行し、受入条件ごとの PASS/FAIL と証拠を返す。reviewer の指摘は `ia-code-review` の §4 で統合する。

## 4. FAIL への対応

verifier が FAIL を返したら、観測を読んで直し、再び verifier を呼ぶ。

- 前回と同じ条件が同じ本質の理由で FAIL → **進捗なし** → ユーザーに提示し判断を委ねる
- 前回と違う FAIL、または一部が PASS に変わった → **進捗あり** → 続ける（上限 5 回）

verifier が**界面の不足**（条件が判定できない）か**界面の反証**（実行の証拠が界面の記述と直接矛盾する）を返したら、修正のループに入れない。requirements.md / design.md の改訂として、ユーザー（またはその層の起草者）に差し戻す。

## 5. judge の判定と完了

verifier が全条件 PASS を返したら、judge の段に進む（architect の「完了」の節）。採った指摘と捨てる追加は §2 に戻し、verifier と、その指摘を出した視点の reviewer を再び呼ぶ。この戻りも §4 の進捗の判定と上限に数える。

全条件 PASS だけでは完了にしない。最終報告（PR を作るなら本文）に、条件ごとの PASS/FAIL と、指摘ごとの処分（採ったか、捨てたかと、その理由）を書く。批准者がユーザーなら、それを添えて提示し、その批准で完了する。
