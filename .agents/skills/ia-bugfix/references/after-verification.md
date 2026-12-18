# verifier と reviewer が返った後

`ia-verifier` とコードレビューの reviewer が報告を返したら読む。FAIL や界面の反証の扱い、judge の段、Gate 2 の承認後の公開手順を書く。

## FAIL のとき

- 前回と同じ条件が同じ理由で落ちた → 進捗が止まっている。やり直さずにユーザーへ上げる
- 変更したファイルが §4 の外に出て B-4 が落ちたが、変更は §3 に沿っている → 不足しているのはコードではなく界面で、§4 の範囲は Gate 1 で批准されている。`ia-explore` に観測を差し戻し、§4 を改訂し、Gate 1 を通し直してから `ia-generator` に戻す
- 修正のたびに違う場所で新しい FAIL が出るのが 3 回続いた → 個々の仮説ではなく §4 の構造そのものが反証されている。界面の反証と同じく §3/§4 を本来の依頼から書き直して Gate 1 に戻す。構造判断が §4 に収まらなければ `/ia-design` に渡す
- それ以外 → FAIL を絞った界面として `ia-generator` に戻し、verifier を走らせ直す（全部で 5 回まで。超えたら止まって、状態をユーザーに渡す）

## 界面の反証のとき

verifier が界面の反証（誤り）を返すのは、実行の証拠が §3 か §4 の主張と直接矛盾するときである。修正が主張を満たさないだけの場合とは違う。§3/§4 は仮説で、証拠がそれを反証した。同じループでコードも §4 も直さない。どの主張が誤っていたかを名指し、本来の依頼から §3/§4 を書き直し、改訂した §4 で Gate 1 を通し直す。

## Gate 2 の前の judge

B-1–B-4 が通ったら、本来の依頼（issue と bugfix.md の §1）に照らして judge の段を行う。欲求と裁定者は、architect の「完了」の節にある。ここからの戻りも、上の 5 回の上限に数える。reviewer の指摘ごとに処分と理由を記録する。採用した指摘と捨てる追加は `ia-generator` に戻し、verifier と、その指摘を出した視点の reviewer を走らせ直す。捨てたものと採用しなかったものは Gate 2 に持っていき、ユーザーの批准を受ける。

## Gate 2 — 公開

`drafts/issue-comment.md`、`drafts/pr-body.md`、git の計画（`push`、`pr create`、`issue comment`）を提示する。ユーザーが承認を出すまで、何もローカルの外に出さない。この時点で修正はまだ commit されていない。commit は git の計画に入れ、ユーザーが求めたときにする。求められていない commit はしない（AGENTS.md の Git Commits）。push は commit ができてからにする。承認が出たら:

1. branch がまだ push されていなければ `git push -u origin <branch>`
2. `gh pr create --body-file .kiro/bugfix/<task>/drafts/pr-body.md ...`
3. issue が入口なら `gh issue comment <n> --body-file .kiro/bugfix/<task>/drafts/issue-comment.md`

`pr-body.md` に載せるのは、Summary（§3 の根本原因と §4 の方針を一行で）、Root Cause（§3 と file:line の引用）、Fix（§4 とファイルの一覧）、Regression Test（§5 とテストのパス。テストにしない種類なら、引いた規約と確認の証拠）、issue が入口なら `Closes #<n>` である。`issue-comment.md` は §1–§3 から作る。どちらもコードを読む人が読むので、§2 の引用を入れる。
