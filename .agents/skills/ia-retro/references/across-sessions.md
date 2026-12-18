# 複数のセッションを振り返る

期間やテーマで複数のセッションを横断するときに読む。

## 候補を出し、利用者に選ばせる

1. 記録の場所（下表）を列挙し、期間で絞る。まずハーネスごとの件数だけを出す。0 件と「その期間に走っていない」と「記録を読めなかった」は別のこととして書く
2. 絞り込みの条件（ハーネス、期間、題名の語）を利用者に聞く。候補を自分で選ばない。全行の表も出さない（数日で数十件を超え、判断の材料として読めない）
3. 絞った結果を表で出し、多ければ分けて出す
4. 選ばれたものだけを深く読む。選ばれなかった件数を報告に書く。複数のセッションで同じ外れ方が出たら、セッションをまたいで束ねて数える

## 記録の在処

| ハーネス | 記録 | 注意（2026-10 時点の観測。版が変わったら確かめる） |
| --- | --- | --- |
| Kiro Crew | `~/.kiro/crew/sessions/*.jsonl`（1 行 1 メッセージ）、委譲は `~/.kiro/crew/subagents/<id>/tombstone.json` | 委譲の状態は tombstone が正典で、`state.json` の status は古いまま残る |
| Kiro CLI v3 / IDE | `~/.kiro/sessions/<ws>/<sessionId>/messages.jsonl` | 委譲先の作業者の記録はここにある |
| Claude Code | `~/.claude/projects/<cwd の / を - にしたもの>/<uuid>.jsonl` | 委譲先は `<session>/subagents/agent-*.jsonl` と `.meta.json` |
| Codex | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` | 委譲先は別の rollout で、`session_meta.parent_thread_id` で親に紐づく |
| Cursor | `…/Cursor/User/globalStorage/state.vscdb`（sqlite） | tool の結果が保存されないので、agent が何を観測して推定したかは遡れない。人間の発話から乖離の点だけは列挙できる |

## 委譲先まで辿る

親の記録にある委譲の呼び出しから、委譲先の記録（Kiro Crew なら tombstone の `session_id` が指す `messages.jsonl` と `result_path`）まで辿る。tombstone の `task` と終わった理由だけで判定しない。途中で辿れなければ、その所見は未確認に置く。

## 大きな記録を読む

記録は数 MB、1 行が数十 KB になる。全文を一度に読む前提の手順は途中で切れ、切れたことに気づかないまま「全部読んだ」と誤認する。

1. 先に大きさ（byte 数と行数）を測る
2. 行の範囲を切って順に読む。1 行が巨大なら、その行の中を byte で切って進める
3. 読んだ範囲と、乖離の点ごとの根拠を作業用のメモに書き残す（会話が圧縮されてもメモは残る）。メモは振り返りの対象のリポジトリには書かない
4. 読んでいない範囲は報告の「未確認」に書く
