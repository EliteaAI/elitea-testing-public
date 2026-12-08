#!/usr/bin/env bash
# run.sh — one factory loop. Several loops (different agents, different queues)
# may run at the same time: one terminal each.
#
#   ./factory/run.sh                 # the default loop (loops/tal.env)
#   ./factory/run.sh sage            # another agent, its own queue
#   ./factory/run.sh tal --once      # one card, then stop
#   ./factory/run.sh --all           # every loop in loops/ (except EXAMPLE-*),
#                                    # in parallel, each on its own POLL cadence
#
# THE ONE RULE: a card in Approved is the only "go" signal — first time and
# every resume. Blocked cards sit untouched, however their questions/bugs get
# answered, until a human drags them back to Approved. The human is both the
# approval gate and the wake gate; the loop never decides that answering is
# finished. Question/bug issues are conversation places, never tasks —
# loops refuse them even if one is dragged to Approved by mistake.
#
# The agent moves statuses himself, exactly as in an interactive session
# (SEED.md — layer 2). The loop READS the board, with ONE write exception:
# after MAX_ATTEMPTS failed sessions it moves the card to Blocked itself —
# no agent is alive to do it, and it keeps the retry gesture uniform (drag
# back to Approved, same as everything else).
set -euo pipefail
# Any set -e death is LOUD: a loop that dies must say so (a tal loop once
# died silently mid-night on a transient API failure while its siblings ran on).
trap 'echo "[${LOOP:-?}] FATAL: command failed at line $LINENO — loop exiting" >&2' ERR

FACTORY="$(cd "$(dirname "$0")" && pwd)"

# --all: run every configured loop as a child, Ctrl-C stops them all.
if [ "${1:-}" = "--all" ]; then
  shift || true
  pids=""
  for f in "$FACTORY"/loops/*.env; do
    name="$(basename "$f" .env)"
    case "$name" in EXAMPLE-*) continue ;; esac
    "$FACTORY/run.sh" "$name" "$@" &
    pids="$pids $!"
    echo "[all] started loop '$name' (pid $!)"
  done
  [ -n "$pids" ] || { echo "no loops in $FACTORY/loops/"; exit 2; }
  # kill 0 = the entire process group: the loops AND their in-flight claude
  # sessions. Killing only the loop scripts orphans live sessions, which keep
  # working their old missions beside the next fleet — twin sessions on one
  # conversation, /tmp collisions, phantom "injections" (live finding).
  trap 'trap - INT TERM; kill 0' INT TERM
  wait
  exit 0
fi

cd "$(dirname "$FACTORY")"                    # the factory's own folder (harness)
. "$FACTORY/config.env"
TRACKING_REPO="${TRACKING_REPO#/}"; TRACKING_REPO="${TRACKING_REPO%.git}"   # tolerate "/owner/repo" and ".git"

LOOP="tal"; ONCE=""
for a in "$@"; do
  case "$a" in --once) ONCE=1 ;; *) LOOP="$a" ;; esac
done
[ -f "$FACTORY/loops/$LOOP.env" ] || { echo "no such loop: $FACTORY/loops/$LOOP.env"; exit 2; }
[ -f "$FACTORY/loops/$LOOP.md" ]  || { echo "no loop prompt: $FACTORY/loops/$LOOP.md"; exit 2; }
# The factory's own board (config.env). A loop env MAY point at another repo +
# board (TRACKING_REPO / PROJECT_OWNER / PROJECT_NUMBER) — e.g. the verify loop
# works EliteaAI/elitea_issues on the product board. Per-board/per-repo state
# (board.json, claims) is then namespaced so it never clobbers the default's.
HOME_REPO="$TRACKING_REPO"; HOME_BOARD="$PROJECT_OWNER/$PROJECT_NUMBER"
. "$FACTORY/loops/$LOOP.env"
TRACKING_REPO="${TRACKING_REPO#/}"; TRACKING_REPO="${TRACKING_REPO%.git}"
# TARGET_ENV (loop env, e.g. "STAGE2"): the ELITEA env this loop's sessions
# build and gate tests against. target.sh loads factory/targets/<ENV>.env and
# exports the test-execution env (ELITEA_URL, ELITEA_API_TOKEN, project ids…)
# for every session this process starts — loops are separate processes, so
# another loop's env is untouched. Unknown env or empty secret = refuse to
# dispatch: a session against the wrong (or no) env burns attempts on every card.
# TARGET_EXPORTS=0 (loop env): take only the target's facts + per-loop
# overrides — no test-env exports, no secret check (verify: its kit reads the
# env's own <NAME>_<ENV> keys, which setup checks per VERIFY_ENVS).
if [ -n "${TARGET_ENV:-}" ]; then
  # shellcheck source=target.sh
  . "$FACTORY/target.sh"
  if [ "${TARGET_EXPORTS:-1}" = "0" ]; then
    factory_target_facts "$TARGET_ENV" \
      || { echo "[$LOOP] FATAL: target env \"$TARGET_ENV\" unknown (see above) — refusing to dispatch" >&2; exit 2; }
    echo "[$LOOP] target env: $FACTORY_TARGET_ENV ($FACTORY_TARGET_APP_URL) — facts only"
  else
    factory_target "$TARGET_ENV" \
      || { echo "[$LOOP] FATAL: target env \"$TARGET_ENV\" not usable (see above) — refusing to dispatch" >&2; exit 2; }
    echo "[$LOOP] target env: $FACTORY_TARGET_ENV ($FACTORY_TARGET_APP_URL, project $ELITEA_PROJECT_ID, UI ref $FACTORY_TARGET_UI_REF)"
  fi
  # Per-loop overrides from the target file (TARGET_<LOOP>_<VAR>): e.g. the
  # verify loop's trigger column and queue labels differ per env.
  factory_target_loop "$LOOP"
fi
# Loop prompts may name the target with {{TARGET_ENV}}, {{TARGET_URL}},
# {{TARGET_APP_URL}}, {{TARGET_UI_REF}}, {{TARGET_BUG_ENV}} (+ the loop's own
# {{STATUS_READY}} / {{ENV_RULE}} / {{ESCALATE_LABEL}}, which a target may
# override) — filled in here,
# so a prompt never hardcodes an env. A loop without TARGET_ENV leaves them as is.
loop_prompt() {
  local t; t="$(cat "$FACTORY/loops/$LOOP.md")"
  if [ -n "${FACTORY_TARGET_ENV:-}" ]; then
    t="${t//\{\{TARGET_ENV\}\}/$FACTORY_TARGET_ENV}"
    t="${t//\{\{TARGET_URL\}\}/$FACTORY_TARGET_URL}"
    t="${t//\{\{TARGET_APP_URL\}\}/$FACTORY_TARGET_APP_URL}"
    t="${t//\{\{TARGET_UI_REF\}\}/$FACTORY_TARGET_UI_REF}"
    t="${t//\{\{TARGET_BUG_ENV\}\}/$FACTORY_TARGET_BUG_ENV}"
    t="${t//\{\{STATUS_READY\}\}/${STATUS_READY:-}}"
    t="${t//\{\{ENV_RULE\}\}/${ENV_RULE:-}}"
    t="${t//\{\{ESCALATE_LABEL\}\}/${ESCALATE_LABEL:-}}"
  fi
  printf '%s' "$t"
}
# WORKDIR is MANDATORY: the harness carries no .claude/.agents of its own —
# skills, agents, rules, hooks and the .agents/* doctrine all live in the work
# repo — so a session started from here would run with no tooling at all.
[ -n "${WORKDIR:-}" ] || { echo "[$LOOP] loop sets no WORKDIR — sessions need the work repo's .claude/.agents; set it in $FACTORY/loops/$LOOP.env"; exit 2; }
cd "$WORKDIR"                                 # where the session runs; writers get their own clone
# REQUIRES (loop env): paths, relative to WORKDIR, the loop's sessions cannot
# work without — e.g. an agent a bootstrap step installs. Missing = refuse to
# start: a loop dispatching into a broken workspace burns MAX_ATTEMPTS
# sessions per card and then escalates every card in its queue.
for r in ${REQUIRES:-}; do
  [ -e "$r" ] || { echo "[$LOOP] FATAL: $WORKDIR/$r is missing (REQUIRES in loops/$LOOP.env) — workspace not bootstrapped; refusing to dispatch" >&2; exit 2; }
done

STATE="$FACTORY/state"; mkdir -p "$STATE"
# board.json caches ONE board's ids. The factory's own board keeps the legacy
# name (setup.sh writes it); a loop on a foreign board gets its own file, or
# its refresh would hand the default loops another board's ids for their parks.
if [ "$PROJECT_OWNER/$PROJECT_NUMBER" = "$HOME_BOARD" ]; then
  BOARD_JSON="$STATE/board.json"
else
  BOARD_JSON="$STATE/board-$PROJECT_OWNER-$PROJECT_NUMBER.json"
fi
# Claims are per ISSUE NUMBER — numbers repeat across repos (elitea_issues#2405
# vs elitea-testing-public#2405), so a foreign repo's claims get a repo prefix.
# The home repo keeps the legacy name: claims in flight survive an upgrade.
if [ "$TRACKING_REPO" = "$HOME_REPO" ]; then CLAIM_PREFIX="claim-"
else CLAIM_PREFIX="claim-$(printf '%s' "$TRACKING_REPO" | tr '/' '_')-"; fi
# Sessions run in WORKDIR, whose own factory/ is a stateless mirror — tell them
# where the factory that launched them (and its state/board.json) really lives.
export FACTORY_DIR="$FACTORY"

# One instance of a loop per factory — a second `run.sh intake` while one is
# already alive would resume the SAME conversations beside it (interleaved
# transcripts, duplicate work; live finding). PID-stamped, stale-swept.
if [ -f "$STATE/loop-$LOOP.pid" ] && kill -0 "$(cat "$STATE/loop-$LOOP.pid" 2>/dev/null)" 2>/dev/null; then
  echo "[$LOOP] already running (pid $(cat "$STATE/loop-$LOOP.pid")) — refusing a twin. Stop it first."
  exit 4
fi
echo $$ > "$STATE/loop-$LOOP.pid"

# POLL (loop env, e.g. "30s", "5m", "1h"): with it set, an empty queue means
# sleep and check again — the loop keeps watching. Without it, an empty queue
# ends the run. The wait is plain bash sleep: zero tokens.
dur_secs() { # "30s" | "5m" | "1h" | "42" → seconds; "" → ""
  case "${1:-}" in
    "")     echo "" ;;
    *h)     echo $(( ${1%h} * 3600 )) ;;
    *m)     echo $(( ${1%m} * 60 )) ;;
    *s)     echo "${1%s}" ;;
    *)      echo "$1" ;;
  esac
}
POLL_SECS="$(dur_secs "${POLL:-}")"

# One conversation per issue PER AGENT, forever. The id is DERIVED — never
# stored anywhere: the same issue always maps to the same conversation for
# this loop's agent. Drag a card back to Approved a week later and the loop
# recomputes the same id and resumes the same conversation, memory intact.
# SID_SCOPE (loop env) overrides the namespace when two loops share an agent
# but must NOT share conversations — e.g. an auditor loop running the same
# agent as the deliverer: without its own scope it would resume the
# deliverer's conversation and "independently" audit from inside the
# deliverer's memory (live finding).
sid_for() {
  local key="$TRACKING_REPO#$1#${SID_SCOPE:-$AGENT}" h
  h=$(printf '%s' "$key" | md5 -q 2>/dev/null || printf '%s' "$key" | md5sum | cut -d' ' -f1)
  printf '%s-%s-4%s-a%s-%s' "${h:0:8}" "${h:8:4}" "${h:13:3}" "${h:17:3}" "${h:20:12}"
}

# Child issues are never tasks: refuse them even if approved by mistake.
is_child() {
  local l
  l=$(gh issue view "$1" -R "$TRACKING_REPO" --json labels -q '[.labels[].name]|join(" ")' 2>/dev/null) || return 1
  local c; for c in $CHILD_LABELS; do
    case " $l " in *" $c "*) return 0 ;; esac
  done
  return 1
}

# Does a local transcript exist for this issue's conversation? Reads Claude's
# per-cwd transcript store directly (verified layout). If that internal layout
# ever changes, this returns false and queue priority degrades to plain
# board order — nothing breaks.
has_conversation() {
  local dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/$(printf '%s' "$PWD" | sed 's/[^a-zA-Z0-9]/-/g')"
  [ -f "$dir/$(sid_for "$1").jsonl" ]
}

# Say WHY a board read failed. The reason was discarded (2>/dev/null) for
# months, and it turned out to be neither network nor a blip: the GraphQL
# rate limit — 5000 points/hour, ONE pool for every token of the same GitHub
# user, i.e. the loop's keyring login AND every agent session's `gh` calls —
# exhausted by the agents' own `gh issue list --limit 300` / `gh project
# item-list` sweeps. Every board read then fails until the hourly reset,
# which reads as a broken loop ("board read failed" ×2 per pass for 40 min,
# 2026-09-10). Name the reason and, for a rate limit, the reset time
# (`gh api rate_limit` is REST — a separate pool, so it still answers).
board_read_failed() {
  local err="$STATE/board-error-$LOOP.txt" why reset=""
  why=$(head -1 "$err" 2>/dev/null | cut -c1-160)
  # Two texts mean "GraphQL pool empty": the literal one, and gh's disguise
  # "unknown owner type" (item-list resolves the owner with a GraphQL call
  # first; when that fails the real error is lost). Probe the pool itself —
  # the GraphQL rateLimit field answers even at 0 remaining, while the REST
  # /rate_limit endpoint does NOT track GraphQL (reports 5000 while empty).
  if printf '%s' "$why" | grep -qiE "rate limit|unknown owner type"; then
    reset=$(gh api graphql -f query='{ rateLimit { remaining resetAt } }' \
              --jq 'select(.data.rateLimit.remaining == 0) | .data.rateLimit.resetAt' 2>/dev/null || true)
    if [ -n "$reset" ]; then
      local s; s=$(date -u -j -f '%Y-%m-%dT%H:%M:%SZ' "$reset" '+%s' 2>/dev/null || date -d "$reset" '+%s' 2>/dev/null || true)
      [ -n "$s" ] && reset=$(date -r "$s" '+%H:%M' 2>/dev/null || date -d "@$s" '+%H:%M' 2>/dev/null || echo "$reset")
      reset=" — GraphQL pool is EMPTY (0/5000), refills by $reset"
    fi
  fi
  echo "[$LOOP $(date +%H:%M:%S)] board read failed — $1: ${why:-no error text}${reset} — treating it as empty this pass" >&2
}

# The queue read, lean: issue numbers only. `gh project item-list --limit 50`
# fetches every field of every item and costs ~1 GraphQL point per item
# REQUESTED (measured 2026-09-11: 51 per read) — two reads per pass at
# POLL=5m is ~1200 points/hour, a quarter of the user's pool, for an idle
# loop. This query asks for numbers only and costs 1. The owner may be an
# org or a user; the first kind that answers is cached in state/ (this runs
# in a command substitution, so a shell variable would not survive the call).
board_query() { # <status> → raw JSON on stdout, non-zero when the read failed
  # ONLY_ISSUE adds the number as free text (the filter matches issue numbers):
  # the read returns only the first 50 cards, so a pinned card deep in a long
  # column would otherwise never be seen. next_card still filters exactly.
  # MILESTONE (loop env): only issues in that milestone (by title). The issue
  # itself is re-checked before dispatch (has_queue_label), as for labels.
  local kind out q="status:\"$1\" $QUERY${MILESTONE:+ milestone:\"$MILESTONE\"}${ONLY_ISSUE:+ $ONLY_ISSUE}" known
  known=$(cat "$STATE/owner-kind" 2>/dev/null || true)
  for kind in ${known:-organization user}; do
    if out=$(gh api graphql -F o="$PROJECT_OWNER" -F p="$PROJECT_NUMBER" -F q="$q" \
          -f query="query(\$o:String!,\$p:Int!,\$q:String!){ $kind(login:\$o){ projectV2(number:\$p){ items(first:50, query:\$q){ nodes{ content{ ... on Issue { number } } } } } } }" \
          2>"$STATE/board-error-$LOOP.txt"); then
      [ "$known" = "$kind" ] || echo "$kind" > "$STATE/owner-kind"
      printf '%s' "$out"; return 0
    fi
  done
  return 1
}

cards_in() { # status → issue numbers, in BOARD ORDER (top of column first)
  # Board reads WILL fail transiently over a multi-day run (rate limits,
  # network). A failed read is an empty queue THIS PASS — the next POLL tick
  # retries — never a reason to die (a loop died silently on this once).
  local out
  if ! out=$(board_query "$1"); then
    sleep 5
    out=$(board_query "$1") \
      || { board_read_failed "queue read: $1"; : > "$STATE/read-failed-$LOOP"; return 0; }
  fi
  # BOARD ORDER, not numeric: the Projects API returns items in the board's
  # manual top-to-bottom order (verified 2026-07-23 — dragging a card up moves
  # it up in this list, no field on the card changes), so a human drag
  # re-prioritises the queue directly. We deliberately do NOT
  # sort_by(.content.number). Caveat: this manual rank is a per-view property
  # with no documented API contract — applying an explicit sort to the board
  # view disables drag ranking, after which pickup follows whatever order the
  # API then yields. If you need auditable priority, add a field and sort on it.
  printf '%s' "$out" | jq -r '.data[] | .projectV2.items.nodes[] | .content.number // empty'
}

# The queue: Approved cards (fresh work AND dragged-back resumes — the drag is
# the only wake signal), plus our In Progress cards (a session ended without
# moving the card on; without this, retry could never actually happen).
# CONTINUATIONS FIRST: a card whose conversation already exists on disk is a
# dragged-back resume or a mid-retry case — a human acted on it and warm
# context exists. Fresh cases after, in board order — drag a card up to work
# it sooner.
# Cards escalated THIS RUN are never re-claimed in the same run: the Projects
# API is eventually consistent, so the queue read right after our own Blocked
# write can still return the stale status — without this, escalate→reclaim
# hot-loops, burning a session a minute (seen live). A restart or the next
# POLL tick re-evaluates from fresh reads, by which time the write has landed.
# …but "this run" must NOT mean "until restart": a card the loop parked and a
# human later dragged back to Approved was skipped for as long as the loop
# lived, so the drag-back "needed a restart" (live finding, 2026-09-10). The
# Blocked write lands in seconds; skip the card for ESCALATE_GRACE seconds
# (default 15 min), after which its presence in the trigger column is a real
# drag-back again.
ESCALATED=""
mark_escalated() { ESCALATED="$ESCALATED
$1 $(date +%s)"; }
skip_escalated() {
  local when
  when=$(printf '%s\n' "$ESCALATED" | awk -v n="$1" '$1==n{t=$2} END{print t}')
  [ -n "$when" ] || return 1
  [ $(( $(date +%s) - when )) -lt "${ESCALATE_GRACE:-900}" ]
}

next_card() {
  # STATUS_ACTIVE is the retry path for THIS loop's own mid-flight work — but
  # the column is SHARED across loops, and query disjointness cannot be
  # trusted there (a catch-all QUERY matches every mid-flight card, whoever
  # dispatched it). A card is claimable from it ONLY when state/claim-<n>
  # names this loop. Unclaimed cards in the column (dragged there by hand, or
  # mid-flight when claims landed) are left alone, loudly: the recovery is
  # the universal gesture — drag back to the trigger column. A verdict-only
  # loop (agent never moves cards) still sets STATUS_ACTIVE="" in its env:
  # it has no mid-flight work to retry there, claim or no claim.
  local nums ready n c active=""
  ready="$(cards_in "$STATUS_READY")"
  if [ -n "${STATUS_ACTIVE:-}" ] && [ "$STATUS_ACTIVE" != "$STATUS_READY" ]; then
    for n in $(cards_in "$STATUS_ACTIVE"); do
      c="$(claim_of "$n")"
      if [ "$c" = "$LOOP" ]; then
        active="$active
$n"
      elif [ -z "$c" ]; then
        echo "[$LOOP] #$n sits in $STATUS_ACTIVE unclaimed — leaving it (drag to $STATUS_READY to (re)start it)." >&2
      fi
      # a foreign claim is another loop's mid-flight card — not ours, no noise
    done
  fi
  nums="$ready$active"
  nums="$(echo "$nums" | grep -v '^$' || true)"
  # ONLY_ISSUE (shell env, pilots/debugging): work just this card, and only
  # while it is genuinely in the queue — the queue rules still decide.
  if [ -n "${ONLY_ISSUE:-}" ]; then nums="$(echo "$nums" | grep -x "$ONLY_ISSUE" || true)"; fi
  [ -n "$nums" ] || return 0
  for n in $nums; do
    skip_escalated "$n" && continue
    in_retry_wait "$n" && continue
    has_conversation "$n" && ! is_child "$n" && confirm_queued "$n" && { echo "$n"; return 0; }
  done
  for n in $nums; do
    skip_escalated "$n" && continue
    in_retry_wait "$n" && continue
    is_child "$n" || { confirm_queued "$n" && { echo "$n"; return 0; }; }
  done
  return 0
}

# With QUEUE_LABEL, the board search only nominates: dispatch only when the
# issue itself still carries the label (a card finished seconds ago can still
# be in the search index). Without QUEUE_LABEL the search result stands.
confirm_queued() {
  label_queued || return 0
  local rc=0
  has_queue_label "$1" || rc=$?
  [ "$rc" = 0 ]
}

# One issue's card on THIS board: "<item id>\t<status>" (empty = no card),
# read through the issue's own projectItems — never a board-wide scan. The
# old `item-list --limit 200` scan silently missed every card past position
# 200: once the board passed 1000 items (2026-09) status_of read "gone" for
# every recent card and park_card did NOTHING for them while the loop
# announced the park (live finding). This costs 1 GraphQL point, any board size.
item_of() {
  local out
  out=$(gh api graphql -F o="${TRACKING_REPO%%/*}" -F r="${TRACKING_REPO#*/}" -F n="$1" \
    -f query='query($o:String!,$r:String!,$n:Int!){ repository(owner:$o,name:$r){ issue(number:$n){ projectItems(first:20){ nodes{ id project{ number } fieldValueByName(name:"Status"){ ... on ProjectV2ItemFieldSingleSelectValue { name } } } } } } }' \
    2>"$STATE/board-error-$LOOP.txt") || return 1
  printf '%s' "$out" | jq -r --argjson p "$PROJECT_NUMBER" \
    '.data.repository.issue.projectItems.nodes[] | select(.project.number == $p) | [.id, (.fieldValueByName.name // "gone")] | @tsv' \
    | head -1
}

# What does the board say about this issue now? unknown = could not read.
status_of() {
  local row
  row=$(item_of "$1") || { board_read_failed "status of #$1"; echo "unknown"; return 0; }
  [ -n "$row" ] || { echo "gone"; return 0; }
  printf '%s\n' "$row" | cut -f2
}

# The loop's ONE board write: park an escalated card as Blocked. Uses the ids
# setup.sh cached in state/board.json. Returns 0 ONLY when the write went
# through — the caller must not clear attempts on a card that is still in
# the queue (that is how a stuck card got a fresh 3 sessions per restart).
park_card() {
  local b="$BOARD_JSON" row item err="$STATE/board-error-$LOOP.txt"
  [ -f "$b" ] || { echo "[$LOOP] park: no state/$(basename "$b") — card stays where it is (run setup.sh)" >&2; return 1; }
  row=$(item_of "$1") || { board_read_failed "park #$1"; return 1; }
  item=$(printf '%s\n' "$row" | cut -f1)
  [ -n "$item" ] || { echo "[$LOOP] park: #$1 has no card on board $PROJECT_NUMBER — nothing to park" >&2; return 1; }
  gh project item-edit --id "$item" \
    --project-id "$(jq -r .project_id "$b")" \
    --field-id  "$(jq -r .status_field_id "$b")" \
    --single-select-option-id "$(jq -r --arg s "$STATUS_BLOCKED" '.options[$s]' "$b")" \
    >/dev/null 2>"$err" \
    || { echo "[$LOOP] park: board write failed: $(head -1 "$err" 2>/dev/null | cut -c1-160) — card stays where it is" >&2; return 1; }
}

# Attempts are at the cap: park the card. On success the counter resets (a
# dragged-back card gets fresh attempts); on failure it stays at the cap so no
# further session burns on the card — the park is retried next pass instead.
#
# ESCALATE_LABEL (loop env): park by LABEL instead of a card move — for a loop
# whose board it must never write (the product board: cards are moved by
# humans only). Labelling must take the card out of the queue: either the
# label is in the loop's QUERY negation (retry = remove it), or — with
# QUEUE_LABEL — the queue label is removed in the same write (retry = add the
# queue label again).
park_label() {
  local err="$STATE/board-error-$LOOP.txt" rm=()
  [ -n "${QUEUE_LABEL:-}" ] && rm=(--remove-label "$QUEUE_LABEL")
  gh issue edit "$1" -R "$TRACKING_REPO" --add-label "$ESCALATE_LABEL" ${rm[@]+"${rm[@]}"} >/dev/null 2>"$err" \
    || { echo "[$LOOP] park: label write failed: $(head -1 "$err" 2>/dev/null | cut -c1-160) — card stays where it is" >&2; return 1; }
}
escalate() {
  if [ -n "${ESCALATE_LABEL:-}" ]; then
    local retry_how="remove the label to retry"
    [ -n "${QUEUE_LABEL:-}" ] && retry_how="add \`$QUEUE_LABEL\` again to retry"
    [ -n "${QUEUE_EXCLUDE_PREFIX:-}${QUEUE_EXCLUDE_LABELS:-}" ] && retry_how="remove \`$ESCALATE_LABEL\` to retry"
    if park_label "$1"; then
      gh issue comment "$1" -R "$TRACKING_REPO" \
        -b "🚫 **Factory** ($AGENT): $MAX_ATTEMPTS sessions ended without a published result (interrupted: crash, restart, network or model-gateway error). Labelled \`$ESCALATE_LABEL\` — a human should look, then $retry_how." \
        >/dev/null 2>&1 || echo "[$LOOP] #$1: escalation comment failed — card is labelled anyway" >&2
      clear_attempts "$1"; clear_claim "$1"; mark_escalated "$1"
      echo "[$LOOP] #$1 → escalated (labelled $ESCALATE_LABEL)."
    else
      mark_escalated "$1"
      echo "[$LOOP] #$1 → label park FAILED: attempts stay at the cap; retried after ${ESCALATE_GRACE:-900}s (no session will run on it)." >&2
    fi
    return 0
  fi
  if park_card "$1"; then
    gh issue comment "$1" -R "$TRACKING_REPO" \
      -b "🚫 **Factory** ($AGENT): $MAX_ATTEMPTS sessions without the card leaving this loop's queue. Parked as \`$STATUS_BLOCKED\` — a human should look, then drag back to \`$STATUS_READY\` to retry." \
      >/dev/null 2>&1 || echo "[$LOOP] #$1: escalation comment failed — card is parked anyway" >&2
    clear_attempts "$1"; clear_claim "$1"; mark_escalated "$1"
    echo "[$LOOP] #$1 → escalated (parked $STATUS_BLOCKED; not re-claimed for ${ESCALATE_GRACE:-900}s)."
  else
    mark_escalated "$1"
    echo "[$LOOP] #$1 → park FAILED: card still in the queue, attempts stay at the cap; park retried after ${ESCALATE_GRACE:-900}s (no session will run on it)." >&2
  fi
}

attempts()      { cat "$STATE/attempt-$LOOP-$1" 2>/dev/null || echo 0; }
note_attempt()  { echo $(( $(attempts "$1") + 1 )) > "$STATE/attempt-$LOOP-$1"; }
clear_attempts(){ rm -f "$STATE/attempt-$LOOP-$1" "$STATE/retry-after-$LOOP-$1"; }

# RETRY_DELAY (loop env, e.g. "15m"): after a session that did not take the
# card out of the queue, wait this long before the next attempt on it. Without
# it a card whose sessions die instantly (gateway 403, crash) is re-dispatched
# back-to-back until MAX_ATTEMPTS. Other cards keep flowing meanwhile.
RETRY_DELAY_SECS="$(dur_secs "${RETRY_DELAY:-}")"
set_retry_wait()  { [ -z "$RETRY_DELAY_SECS" ] || echo $(( $(date +%s) + RETRY_DELAY_SECS )) > "$STATE/retry-after-$LOOP-$1"; }
in_retry_wait()   { [ "$(cat "$STATE/retry-after-$LOOP-$1" 2>/dev/null || echo 0)" -gt "$(date +%s)" ]; }

# Label-decided queue — membership is read from the issue itself (strongly
# consistent) instead of the board search, which can lag a label change by
# minutes and would otherwise re-dispatch a card that was just finished. Two
# modes (loop env), the search only nominates candidates in both:
#   QUEUE_LABEL="x"            queued while the issue CARRIES label x
#                              (a request label, consumed on finish)
#   (both modes also honour MILESTONE: the issue must be in that milestone)
#   QUEUE_EXCLUDE_PREFIX="p:"  queued while the issue carries NO label starting
#                              with p:, except QUEUE_MARKER_LABELS (space-
#                              separated markers that never dequeue: verify's
#                              ai-verify:by-loop). Any other p: label — a
#                              verdict, a stop, an opt-out — takes it out.
#   QUEUE_EXCLUDE_LABELS="a b" queued while the issue carries NONE of these exact
#                              labels — for a queue whose done-marker is not a
#                              prefix family (verify on STAGE2: the bug already
#                              carries its DEV verdict, ai-verify-env:STAGE2
#                              decides). Combinable with QUEUE_EXCLUDE_PREFIX.
# → 0 open + queued, 1 not (closed or dequeued), 2 unreadable.
label_queued() { [ -n "${QUEUE_LABEL:-}${QUEUE_EXCLUDE_PREFIX:-}${QUEUE_EXCLUDE_LABELS:-}" ]; }
has_queue_label() {
  local l lbl ms
  # line 1: milestone title ("" = none) — may contain spaces, so it gets its
  # own line; line 2: state + labels
  l=$(gh issue view "$1" -R "$TRACKING_REPO" --json state,labels,milestone \
        -q '(.milestone.title // "") + "\n" + .state + " " + ([.labels[].name] | join(" "))' 2>"$STATE/board-error-$LOOP.txt") || return 2
  ms="${l%%$'\n'*}"; l="${l#*$'\n'}"
  case "$l" in OPEN\ *) ;; *) return 1 ;; esac
  # MILESTONE (loop env): an issue moved out of the milestone leaves the queue
  [ -z "${MILESTONE:-}" ] || [ "$ms" = "$MILESTONE" ] || return 1
  if [ -n "${QUEUE_LABEL:-}" ]; then
    case " ${l#* } " in *" $QUEUE_LABEL "*) return 0 ;; esac
    return 1
  fi
  for lbl in ${l#* }; do
    case " ${QUEUE_EXCLUDE_LABELS:-} " in *" $lbl "*) return 1 ;; esac
    [ -n "${QUEUE_EXCLUDE_PREFIX:-}" ] || continue
    case "$lbl" in
      "$QUEUE_EXCLUDE_PREFIX"*)
        case " ${QUEUE_MARKER_LABELS:-} " in *" $lbl "*) ;; *) return 1 ;; esac ;;
    esac
  done
  return 0
}

# A fresh conversation id (FRESH_CONVERSATIONS and cardless ticks). uuidgen is
# not in every image (Debian slim ships it only with uuid-runtime).
new_uuid() {
  if command -v uuidgen >/dev/null 2>&1; then uuidgen | tr '[:upper:]' '[:lower:]'
  elif [ -r /proc/sys/kernel/random/uuid ]; then cat /proc/sys/kernel/random/uuid
  else python3 -c 'import uuid; print(uuid.uuid4())'; fi
}

# ARTIFACT_RUNS_DIR (loop env, relative to WORKDIR) + ARTIFACT_ISSUE_PREFIX:
# per-issue run folders a loop's agent leaves behind (verify:
# .ai-verify/runs/EL-<n>). Removed once the card left the queue (the agent has
# published — evidence and report live on the tracker); folders of unfinished
# runs are kept for debugging and pruned after ARTIFACT_KEEP_DAYS (default 7).
cleanup_artifacts() { # <issue> <verdict>
  local root="${ARTIFACT_RUNS_DIR:-}"
  [ -n "$root" ] && [ -d "$root" ] || return 0
  case "$root" in /*|*..*) echo "[$LOOP] artifacts: refusing unsafe ARTIFACT_RUNS_DIR=$root" >&2; return 0 ;; esac
  if [ "$2" = left-queue ] && [ -d "$root/${ARTIFACT_ISSUE_PREFIX:-}$1" ]; then
    rm -rf -- "$root/${ARTIFACT_ISSUE_PREFIX:-}$1" && echo "[$LOOP] #$1: run artifacts removed ($root/${ARTIFACT_ISSUE_PREFIX:-}$1)."
  fi
  find "$root" -mindepth 1 -maxdepth 1 -type d -mtime +"${ARTIFACT_KEEP_DAYS:-7}" -exec rm -rf -- {} + 2>/dev/null || true
  return 0
}

# Who CURRENTLY works an issue: the loop that last dispatched a session on it.
# A transcript only proves who EVER worked a card (several loops legitimately
# hold one for the same issue — deliverer, reviewer, re-routed work); the
# claim answers "who is mid-flight NOW". Last writer wins — dispatching from a
# trigger column deliberately takes ownership, so re-routed cards transfer on
# their next dispatch. Cleared when the card leaves the loop's queue, so an
# existing claim always means "mid-flight for that loop". Only the
# STATUS_ACTIVE read consults it; trigger columns never need one. Per-issue,
# unlike the per-loop attempt files.
claim_of()    { cat "$STATE/$CLAIM_PREFIX$1" 2>/dev/null || true; }
write_claim() { echo "$LOOP" > "$STATE/$CLAIM_PREFIX$1"; }
clear_claim() { rm -f "$STATE/$CLAIM_PREFIX$1"; }

# ---- exclusive gate ---------------------------------------------------------
# Every loop marks itself busy while a session runs. A loop with EXCLUSIVE=1
# waits until no other loop is mid-session, then holds a lock for the length
# of each of its sessions; all other loops wait at the gate while it holds.
# PID-stamped files + staleness sweep: a killed loop can never deadlock the
# fleet. Locks live in state/ — loops sharing a factory share the gate.
pid_alive() { kill -0 "$1" 2>/dev/null; }
sweep_stale() {
  local f pid
  for f in "$STATE"/busy-* "$STATE"/exclusive-*; do
    [ -f "$f" ] || continue
    pid=$(cat "$f" 2>/dev/null)
    [ -n "$pid" ] && pid_alive "$pid" || rm -f "$f"
  done
}
wait_gate() { # blocks until this loop may run a session; exclusive acquires
  # SYMMETRIC double-check (TOCTOU fix, live finding): each side plants its
  # marker, sleeps, then re-verifies the OTHER class of marker and backs off
  # if it lost. Without the normal loops' half, a normal loop and an exclusive
  # one could pass each other's checks in the same instant and run
  # concurrently — seen at --all startup; the agent's own prose guard caught
  # it that time.
  while :; do
    sweep_stale
    if [ -n "${EXCLUSIVE:-}" ]; then
      if ! ls "$STATE"/busy-* 2>/dev/null | grep -qv "/busy-$LOOP\$" \
         && ! ls "$STATE"/exclusive-* 2>/dev/null | grep -qv "/exclusive-$LOOP\$"; then
        echo $$ > "$STATE/exclusive-$LOOP"
        sleep 2
        if ls "$STATE"/busy-* 2>/dev/null | grep -qv "/busy-$LOOP\$" \
           || ls "$STATE"/exclusive-* 2>/dev/null | grep -qv "/exclusive-$LOOP\$"; then
          rm -f "$STATE/exclusive-$LOOP"   # lost the race — someone slipped in
        else
          echo $$ > "$STATE/busy-$LOOP"
          return 0
        fi
      fi
    else
      if ! ls "$STATE"/exclusive-* >/dev/null 2>&1; then
        echo $$ > "$STATE/busy-$LOOP"
        sleep 2
        if ls "$STATE"/exclusive-* >/dev/null 2>&1; then
          rm -f "$STATE/busy-$LOOP"        # an exclusive planted meanwhile — yield
        else
          return 0
        fi
      fi
    fi
    echo "[$LOOP] waiting at the exclusive gate…"
    sleep 15
  done
}
release_gate() {
  # NB: no trailing `[ … ] && …` here — for a non-exclusive loop that test
  # fails as the function's LAST command, the function returns non-zero, and
  # set -e kills the whole loop silently right after its first session
  # (live finding). Plain if, explicit return.
  rm -f "$STATE/busy-$LOOP"
  if [ -n "${EXCLUSIVE:-}" ]; then rm -f "$STATE/exclusive-$LOOP"; fi
  return 0
}
trap 'release_gate' EXIT

# ---- tokenomics comment -----------------------------------------------------
# After every session, post what the run cost as a YAML block on the issue —
# derived from the session's ledger line (the tokenomics SessionEnd capture),
# never from anything the agent reported. One comment per run, delta vs the
# conversation before it plus the running total; `tokenomics: v1` on the
# block's first line is the marker to grep/parse for. Opt-out:
# TOKENOMICS_COMMENT=0 (config.env or loop env). A factory without the skill
# posts nothing. Never fatal — a missing block costs one comment, not the loop.
TELEMETRY_DIR="${TELEMETRY_DIR:-.agents/telemetry/automation}"
TOKENOMICS_SCRIPT="${TOKENOMICS_SCRIPT:-factory/tokenomics/issue-tokenomics.mjs}"
ledger_count() { cat "$TELEMETRY_DIR"/usage-*.jsonl 2>/dev/null | grep -c "\"id\":\"$1\"" || true; }
post_tokenomics() { # <issue> <sid> <attempt-no> <board status> <loop verdict>
  [ "${TOKENOMICS_COMMENT:-1}" != "0" ] || return 0
  [ -f "$TOKENOMICS_SCRIPT" ] || return 0
  local err="$STATE/tokenomics-error-$LOOP.txt" yaml run
  run=$(( ${runs_before:-0} + 1 ))
  yaml=$(node "$TOKENOMICS_SCRIPT" --session "$2" --baseline-count "${ledger_before:-0}" \
           --runs-before "${runs_before:-0}" --issue "$1" --loop "$LOOP" --agent "$AGENT" \
           --attempt "$3/$MAX_ATTEMPTS" --started "${run_started:-}" --ended "${run_ended:-}" \
           --board-after "$4" --verdict "$5" --wait "${TOKENOMICS_WAIT:-30}" 2>"$err") \
    || { echo "[$LOOP] #$1: no tokenomics block — $(head -1 "$err" 2>/dev/null | cut -c1-160)" >&2; return 0; }
  gh issue comment "$1" -R "$TRACKING_REPO" \
    -b "$(printf '📊 **Tokenomics** — run %s of this conversation (attempt %s/%s)\n\n```yaml\n%s\n```' "$run" "$3" "$MAX_ATTEMPTS" "$yaml")" \
    >/dev/null 2>"$err" \
    || echo "[$LOOP] #$1: tokenomics comment failed — $(head -1 "$err" 2>/dev/null | cut -c1-160) — continuing" >&2
  echo "[$LOOP] #$1: tokenomics posted (run $run)."
  return 0
}
# After every session, append the run's spend to the daily ledger
# automation/spent/<UTC date>.md on the work repo's $SPENT_BRANCH — one row per
# case (run cost split evenly across the run's cases), Total row rebuilt. Same
# ledger-line delta as the comment above; written by git plumbing, so the
# session's working tree is never touched; a run already on file is skipped.
# Opt-out: SPENT_LEDGER=0. Never fatal.
SPENT_SCRIPT="${SPENT_SCRIPT:-factory/tokenomics/spent-ledger.mjs}"   # work-repo mirror, like TOKENOMICS_SCRIPT
append_spent() { # <issue> <sid>
  [ "${SPENT_LEDGER:-1}" != "0" ] || return 0
  [ -f "$SPENT_SCRIPT" ] || return 0
  local err="$STATE/spent-error-$LOOP.txt" out
  out=$(node "$SPENT_SCRIPT" append --session "$2" --baseline-count "${ledger_before:-0}" --issue "$1" \
          --tracking-repo "$TRACKING_REPO" --branch "${SPENT_BRANCH:-automation/maintenance}" \
          --wait "${TOKENOMICS_WAIT:-30}" 2>"$err") \
    && echo "[$LOOP] #$1: $out" \
    || echo "[$LOOP] #$1: spent ledger not written — $(head -1 "$err" 2>/dev/null | cut -c1-160) — continuing" >&2
  return 0
}
# After every session: regenerate the team pages from the ledger (a pure
# recompute — no scope, no close, no agent) and push the telemetry branch, so
# reports/ on `telemetry` is always current without anyone remembering to run
# them. Opt-out: TOKENOMICS_REPORTS=0. Never fatal.
TOKENOMICS_SKILL="${TOKENOMICS_SKILL:-.claude/skills/tokenomics}"
refresh_reports() { # [<sid>] — with a session: its batch page too (receipt synthesized from the scope if none)
  [ "${TOKENOMICS_REPORTS:-1}" != "0" ] || return 0
  [ -f "$TOKENOMICS_SKILL/scripts/team-report.mjs" ] || return 0
  local out="$TELEMETRY_DIR/reports" err="$STATE/reports-error-$LOOP.txt" month
  month=$(date +%Y-%m); mkdir -p "$out"
  if [ -n "${1:-}" ] && [ -f factory/tokenomics/batch-page.mjs ]; then
    echo "[$LOOP] $(node factory/tokenomics/batch-page.mjs --session "$1" 2>&1 | tail -1)"
  fi
  { node "$TOKENOMICS_SKILL/scripts/team-report.mjs" --html --out "$out/team.html" \
    && node "$TOKENOMICS_SKILL/scripts/team-report.mjs" --html --since "$month-01" --label "$month" --out "$out/$month.html" \
    && node -e "import('./$TOKENOMICS_SKILL/hooks/telemetry-capture.mjs').then(m => process.exit(m.syncTelemetry(process.cwd()) ? 0 : 1))"; } \
    >/dev/null 2>"$err" \
    && echo "[$LOOP] reports refreshed + pushed (telemetry: reports/team.html, reports/$month.html)." \
    || echo "[$LOOP] reports refresh/push incomplete — $(head -1 "$err" 2>/dev/null | cut -c1-160)" >&2
  return 0
}

run_session() { # extra claude args…
  local cap=()
  [ -n "${MAX_TURNS:-}" ] && cap=(--max-turns "$MAX_TURNS")
  # --setting-sources project,local: an unattended session runs on the repo's
  # settings only — a user-level settings.json (personal hooks, permissions,
  # plugins) must not change what the factory does on this machine vs the next.
  # --no-chrome: the Chrome-extension bridge has no browser to attach to
  # headless; its probe only adds startup noise. Both flags need a 2026 CLI.
  set +e
  claude --setting-sources project,local --no-chrome --agent "$AGENT" --permission-mode "$PERMISSION_MODE" \
         ${cap[@]+"${cap[@]}"} "$@" -p "$prompt" 2>&1 | tee "$STATE/last-$LOOP.log"
  set -e
}

# CARDLESS loops (CARDLESS=1 in the loop env): no board card drives them —
# they run their mission on the POLL cadence and sleep. Every tick is a FRESH
# conversation (random id, echoed so the operator can find the transcript):
# memory was never load-bearing here — dedup is against the board, never
# against memory — so a persistent transcript only accumulated token cost and
# stale context across months of ticks (design change, 2026-07-21). Spent
# ticks expire under cleanupPeriodDays. No claims, no outcome, no attempts:
# whatever the mission files lands on the board like anything else.
if [ -n "${CARDLESS:-}" ]; then
  while :; do
    sid="$(new_uuid)"
    echo "── [$LOOP/$AGENT] cardless tick — conversation $sid ──"
    prompt="$(loop_prompt)

Run your mission once, report what you did in your final message, then end
your turn."
    wait_gate
    run_session --session-id "$sid"
    release_gate
    [ -n "$ONCE" ] && exit 0
    [ -n "$POLL_SECS" ] || { echo "[$LOOP] no POLL set — single tick done."; exit 0; }
    echo "[$LOOP] next tick in $POLL."
    sleep "$POLL_SECS"
  done
fi

# Cache the board ids the park write needs (state/board.json) — refreshed at
# startup when missing or older than a day. setup.sh writes the same file;
# this keeps a loop that runs for weeks from parking with a stale option id
# after someone adds or renames a column (the cache was two months stale
# before this existed). Read failure keeps whatever copy is there.
refresh_board_ids() {
  local b="$BOARD_JSON" fields pid
  [ -z "${ESCALATE_LABEL:-}" ] || return 0     # parks by label: never writes the board
  if [ -f "$b" ] && [ -z "$(find "$b" -mtime +1 2>/dev/null)" ]; then return 0; fi
  fields=$(gh project field-list "$PROJECT_NUMBER" --owner "$PROJECT_OWNER" --format json 2>/dev/null) \
    && pid=$(gh project view "$PROJECT_NUMBER" --owner "$PROJECT_OWNER" --format json -q .id 2>/dev/null) \
    && jq -n --arg pid "$pid" \
         --argjson f "$(printf '%s' "$fields" | jq '[.fields[] | select(.name == "Status")][0]')" \
         '{project_id: $pid, status_field_id: $f.id, options: ($f.options | map({(.name): .id}) | add)}' \
         > "$b.tmp" \
    && mv -f "$b.tmp" "$b" \
    && echo "[$LOOP] board ids refreshed (state/$(basename "$b"))" \
    || { rm -f "$b.tmp"; echo "[$LOOP] board ids: refresh failed — $( [ -f "$b" ] && echo "keeping the cached copy" || echo "no cache; run setup.sh")" >&2; }
}
refresh_board_ids

# MAX_SESSIONS_PER_DAY (loop env): a spend cap — card sessions (first runs and
# retries alike) dispatched per UTC day. At the cap the loop idles on its POLL
# cadence until the date rolls over; cards simply wait in the queue. For a
# loop facing a long backlog (verify: 100+ cards on first start). Empty = no cap.
sessions_today() { cat "$STATE/sessions-$LOOP-$(date -u +%F)" 2>/dev/null || echo 0; }
note_session() {
  local f="$STATE/sessions-$LOOP-$(date -u +%F)"
  echo $(( $(sessions_today) + 1 )) > "$f"
  find "$STATE" -name "sessions-$LOOP-*" ! -name "$(basename "$f")" -delete 2>/dev/null || true
}

while :; do
  if [ -n "${MAX_SESSIONS_PER_DAY:-}" ] && [ "$(sessions_today)" -ge "$MAX_SESSIONS_PER_DAY" ]; then
    if [ -n "$POLL_SECS" ] && [ -z "$ONCE" ]; then
      echo "[$LOOP] daily cap reached ($MAX_SESSIONS_PER_DAY sessions, UTC $(date -u +%F)) — next check in $POLL."
      sleep "$POLL_SECS"
      continue
    fi
    echo "[$LOOP] daily cap reached ($MAX_SESSIONS_PER_DAY sessions today). Stopping."
    exit 0
  fi
  issue="$(next_card)"
  if [ -z "$issue" ]; then
    if [ -n "$POLL_SECS" ] && [ -z "$ONCE" ]; then
      echo "[$LOOP] queue empty — next check in $POLL."
      sleep "$POLL_SECS"
      continue
    fi
    echo "[$LOOP] Nothing in $STATUS_READY. Stopping."
    exit 0
  fi

  n=$(attempts "$issue")
  if [ "$n" -ge "$MAX_ATTEMPTS" ]; then
    # Already at the cap (an earlier park failed, or a restart): retry the
    # park instead of burning a 4th session.
    escalate "$issue"
    [ -n "$ONCE" ] && exit 0
    continue
  fi
  # FRESH_CONVERSATIONS=1 (loop env): every session starts a NEW conversation
  # instead of resuming the issue's derived one. For loops whose every run is
  # self-contained (verify: "verify from scratch", the previous report is on
  # the issue anyway): a resumed conversation only grows the cost of each run,
  # and one request the model gateway rejects poisons it for good — every
  # later resume resends the same history and dies the same way (#7491).
  if [ -n "${FRESH_CONVERSATIONS:-}" ]; then
    sid="$(new_uuid)"
    echo "── [$LOOP/$AGENT] #$issue (attempt $((n + 1)) of $MAX_ATTEMPTS) — fresh conversation $sid ──"
  else
    sid="$(sid_for "$issue")"
    echo "── [$LOOP/$AGENT] #$issue (attempt $((n + 1)) of $MAX_ATTEMPTS) — conversation $sid ──"
  fi

  # Dispatch = this loop's prompt (who you are, unattended deltas, mission,
  # what Done means — subagents never see it; their context comes from their
  # own agent defs and hooks, same as interactive mode) + the task.
  prompt="$(loop_prompt)

Work issue #$issue in $TRACKING_REPO.

YOUR FIRST ACTION, before anything else — even if you remember this issue:
read ALL comments on it (and on any question/bug issues it references) newer
than your last work-log entry. Humans steer by commenting, and a human
comment outranks whatever you were doing when your last turn ended. Acting
from memory without reading the latest comments is a protocol violation."

  # The intro comment (conversation id + takeover instructions) must exist on
  # the thread — self-healing: posted whenever absent, not only at creation,
  # so a deleted or outdated one gets restored on the next claim.
  # NOTE: it is PUBLIC. Never include local paths, usernames, or machine
  # details — the operator knows where the factory runs; the id is enough.
  # NEVER fatal: this was the last unguarded tracker write under set -e — a
  # GitHub hiccup (rate limit, 502) at claim time killed the whole loop
  # instead of costing one comment (live finding, 2026-09-15). A failed post
  # is retried by the self-healing check on the next claim anyway.
  comments=$(gh issue view "$issue" -R "$TRACKING_REPO" --json comments -q '.comments[].body' 2>/dev/null || true)
  if [ "${INTRO_COMMENT:-1}" != "0" ] && ! printf '%s' "$comments" | grep -qF "$sid"; then
    gh issue comment "$issue" -R "$TRACKING_REPO" \
      -b "🔧 **Factory** ($AGENT) works this card. Conversation \`$sid\` — to take over: stop the loop, then \`claude --resume $sid\`. One conversation per issue — for history read this thread, to steer comment on it." \
      >/dev/null 2>"$STATE/board-error-$LOOP.txt" \
      || echo "[$LOOP] #$issue: intro comment failed — $(head -1 "$STATE/board-error-$LOOP.txt" 2>/dev/null | cut -c1-160) — continuing; it is re-posted on the next claim" >&2
  fi
  # Tokenomics blocks this conversation already posted — the run counter.
  runs_before=$(printf '%s\n' "$comments" | grep -c "^conversation: $sid" || true)

  # Ownership BEFORE the session: from here until the card leaves this
  # loop's queue, only this loop may retry it out of the shared
  # STATUS_ACTIVE column.
  write_claim "$issue"

  # LOOP_MARKER_LABEL (loop env): stamp every issue this loop dispatches —
  # whatever the outcome — so "what did the loop touch" is one label search.
  # Must be listed in QUEUE_MARKER_LABELS (or not match the queue rule) so it
  # never dequeues. Idempotent; a failed write costs the marker, not the run.
  if [ -n "${LOOP_MARKER_LABEL:-}" ]; then
    gh issue edit "$issue" -R "$TRACKING_REPO" --add-label "$LOOP_MARKER_LABEL" >/dev/null 2>"$STATE/board-error-$LOOP.txt" \
      || echo "[$LOOP] #$issue: marker label $LOOP_MARKER_LABEL not set — $(head -1 "$STATE/board-error-$LOOP.txt" 2>/dev/null | cut -c1-160) — continuing" >&2
  fi

  wait_gate

  run_started=$(date -u +%Y-%m-%dT%H:%M:%SZ); ledger_before=$(ledger_count "$sid")
  # Resume-first: the transcript on disk is the only truth about whether this
  # conversation exists. Not found → start it fresh under the same derived id.
  if [ -n "${FRESH_CONVERSATIONS:-}" ]; then
    run_session --session-id "$sid"
  else
  run_session --resume "$sid"
  if grep -q "No conversation found" "$STATE/last-$LOOP.log"; then
    # Directory-scoped store (verified): if this conversation exists under a
    # DIFFERENT directory, the folder was moved/renamed or WORKDIR changed —
    # starting fresh would silently orphan every open conversation. Stop.
    stray=$(ls "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects"/*/"$sid.jsonl" 2>/dev/null | head -1 || true)
    if [ -n "$stray" ] && [ -z "${FACTORY_FORCE_FRESH:-}" ]; then
      echo "[$LOOP] #$issue: its conversation exists, but under another directory:" >&2
      echo "    $stray" >&2
      echo "  The loop's working directory is part of conversation identity." >&2
      echo "  Restore the original folder path (or the loop's WORKDIR) and rerun," >&2
      echo "  or set FACTORY_FORCE_FRESH=1 to deliberately start conversations over." >&2
      exit 3
    fi
    run_session --session-id "$sid"
  fi
  fi

  release_gate
  note_session
  run_ended=$(date -u +%Y-%m-%dT%H:%M:%SZ)

  # Outcome — read from the board, never from the transcript. SUCCESS means
  # "the card left this loop's queue": for a pipeline loop that's a status
  # move (Done/Blocked), for a verdict-only loop it's a label its own QUERY
  # excludes — the card may legitimately stay in its column forever. Status
  # is used for messaging; queue membership decides.
  rm -f "$STATE/read-failed-$LOOP"
  st="$(status_of "$issue")"
  in_queue=0
  if label_queued; then
    # Label-decided queue: read the issue itself (consistent), not the search.
    qrc=0; has_queue_label "$issue" || qrc=$?
    case "$qrc" in
      0) in_queue=1 ;;
      1) in_queue=0 ;;
      *) : > "$STATE/read-failed-$LOOP" ;;   # unreadable → deferred below
    esac
  else
    # Collect first, then test. The old one-liner
    #   { cards_in READY; [ -n "$STATUS_ACTIVE" ] && cards_in ACTIVE; } | grep -qx N
    # was ALWAYS false under pipefail when STATUS_ACTIVE is empty (the `[ ]`
    # makes the group exit 1): every verdict-only loop read every failed
    # session as "left the queue" — attempts cleared, no escalation, instant
    # re-dispatch until the daily cap (#7491, 2026-11-23).
    queued="$(cards_in "$STATUS_READY")"
    if [ -n "${STATUS_ACTIVE:-}" ] && [ "$STATUS_ACTIVE" != "$STATUS_READY" ]; then
      queued="$queued
$(cards_in "$STATUS_ACTIVE")"
    fi
    grep -qx "$issue" <<<"$queued" && in_queue=1
  fi
  if [ "$st" = "unknown" ] || [ -f "$STATE/read-failed-$LOOP" ]; then
    # Board unreadable right now: neither success nor failure — deferring the
    # outcome must not clear attempts (false success) or burn one (false
    # stall). The card is re-evaluated from fresh reads next pass. This
    # covers a failed QUEUE read too: an empty read is not "left the queue"
    # (a rate-limited pass once read an In Progress card as done — live).
    echo "[$LOOP] #$issue: board unreadable — outcome deferred to next pass."
    verdict=deferred
  elif [ "$in_queue" = 0 ]; then
    verdict=left-queue
    clear_attempts "$issue"
    clear_claim "$issue"
    case "$st" in
      "$STATUS_DONE"|gone) echo "[$LOOP] #$issue → done." ;;
      "$STATUS_BLOCKED")   echo "[$LOOP] #$issue → parked. It stays parked until a human drags it back to $STATUS_READY." ;;
      *)                   echo "[$LOOP] #$issue → left this loop's queue (status: $st) — done here." ;;
    esac
  else
    note_attempt "$issue"
    if [ "$(attempts "$issue")" -ge "$MAX_ATTEMPTS" ]; then
      verdict=escalated
      escalate "$issue"
    else
      verdict=retry
      set_retry_wait "$issue"
      # Name the failure when the session log shows one — an interrupted
      # session (gateway/API error, crash) is otherwise indistinguishable here.
      api_err=$(grep -m1 -oE 'API Error: [0-9]{3}[^"]{0,60}|Failed to authenticate[^"]{0,40}' "$STATE/last-$LOOP.log" 2>/dev/null || true)
      echo "[$LOOP] #$issue still in this loop's queue (status: $st)${api_err:+ — session ended with: $api_err}; will retry${RETRY_DELAY_SECS:+ after $RETRY_DELAY}${FRESH_CONVERSATIONS:+ in a fresh conversation}."
    fi
  fi
  cleanup_artifacts "$issue" "$verdict" || true
  post_tokenomics "$issue" "$sid" "$((n + 1))" "$st" "$verdict" || true
  append_spent "$issue" "$sid" || true
  refresh_reports "$sid" || true

  [ -n "$ONCE" ] && exit 0
done
