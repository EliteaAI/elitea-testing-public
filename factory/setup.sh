#!/usr/bin/env bash
# setup.sh — preflight. Checks everything the factory needs and says exactly
# what is missing. Changes nothing except (optionally) gh token scopes.
set -euo pipefail

FACTORY="$(cd "$(dirname "$0")" && pwd)"
HARNESS="$(dirname "$FACTORY")"               # the factory's own folder
cd "$HARNESS"
. "$FACTORY/config.env"
TRACKING_REPO="${TRACKING_REPO#/}"; TRACKING_REPO="${TRACKING_REPO%.git}"   # tolerate "/owner/repo" and ".git"
ok=1; fail() { echo "✗ $*"; ok=0; }; pass() { echo "✓ $*"; }; warn() { echo "△ $*"; }

command -v gh >/dev/null     && pass "gh installed"     || fail "gh missing"
command -v jq >/dev/null     && pass "jq installed"     || fail "jq missing"
command -v claude >/dev/null && pass "claude installed" || fail "claude missing"

# Every active loop MUST set WORKDIR. The harness carries no .claude/.agents of
# its own — skills, agents, rules, hooks and the .agents/* doctrine all arrive
# with the work repo — so a loop that leaves cwd at the harness runs its sessions
# with no tooling and no project doctrine at all.
SESSION_DIR=""
for f in "$FACTORY"/loops/*.env; do
  name="$(basename "$f" .env)"
  case "$name" in EXAMPLE-*) continue ;; esac
  d="$(. "$f"; echo "${WORKDIR:-}")"
  if [ -z "$d" ]; then
    fail "loop \"$name\" sets no WORKDIR — its sessions would run in $PWD, which has no .claude/.agents (they live in the work repo)"
  else
    pass "loop \"$name\" runs in $d"
    [ -n "$SESSION_DIR" ] || SESSION_DIR="$d"
  fi
done

# Execution toolchain — only for loops that run tests (NEEDS_EXEC=1 in
# loops/<name>.env); read-only triage loops stay green without it.
# setup.sh's own cwd is the image harness; the checks must run where the
# session runs — the WORKDIR of the loop that sets NEEDS_EXEC=1.
EXEC_LOOP="$(grep -ls '^NEEDS_EXEC=1' "$FACTORY"/loops/*.env | head -1 || true)"
if [ -n "$EXEC_LOOP" ]; then
  EXEC_DIR="$(. "$EXEC_LOOP"; echo "${WORKDIR:-}")"
  if [ -d "$EXEC_DIR" ] && cd "$EXEC_DIR"; then
    command -v npm >/dev/null && pass "npm installed" || fail "npm missing — MCP servers cannot start"
    command -v npx >/dev/null && pass "npx installed" || fail "npx missing"
    [ -x .venv/bin/pytest ] && pass ".venv/bin/pytest present" || fail ".venv missing in $EXEC_DIR — pip install -e '.[reporting]'"
    [ -d "${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}" ] && pass "Playwright browsers present" || fail "Playwright browsers missing"
    # The target env (TARGET_ENV in the exec loop's env → factory/targets/<ENV>.env):
    # exports the same test env run.sh gives every session, so the checks below
    # test what the sessions will actually get.
    EXEC_TARGET="$(. "$EXEC_LOOP"; echo "${TARGET_ENV:-}")"
    want_ui_ref=main
    if [ -n "$EXEC_TARGET" ]; then
      . "$FACTORY/target.sh"
      if factory_target "$EXEC_TARGET"; then
        pass "target env $FACTORY_TARGET_ENV ($FACTORY_TARGET_APP_URL, project $ELITEA_PROJECT_ID)"
      else
        fail "target env \"$EXEC_TARGET\" not usable — run.sh will refuse to dispatch"
      fi
      want_ui_ref="${FACTORY_TARGET_UI_REF:-main}"
      if [ -n "${ELITEA_API_TOKEN:-}" ] && command -v curl >/dev/null; then
        who=$(curl -s -m 20 -H "Authorization: Bearer $ELITEA_API_TOKEN" "${ELITEA_API_BASE%/}/auth/user/" 2>/dev/null | jq -r '.email // empty' 2>/dev/null || true)
        [ -n "$who" ] && pass "target API token valid on $FACTORY_TARGET_ENV (user $who)" \
          || fail "target API token rejected by ${ELITEA_API_BASE%/}/auth/user/ — wrong env's token, or expired"
      fi
    else
      warn "$(basename "$EXEC_LOOP") sets no TARGET_ENV — sessions use whatever ELITEA_URL the pod/.env.test carries"
    fi
    # UI_SRC is the READ-ONLY frontend-source reference clone: grepped at the
    # target env's TARGET_UI_REF to answer "how is this control wired as the
    # target env ships it" (the interaction-discovery ladder). Never edited,
    # never built, never served.
    UI_SRC=../EliteaUI
    for s in "$UI_SRC" ../onetest-ai-tm-Elitea; do
      [ -d "$s/.git" ] && pass "sibling $s present" || fail "sibling $s missing — sibling topology incomplete"
    done
    ui_branch="$(git -C "$UI_SRC" rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
    [ "$ui_branch" = "$want_ui_ref" ] && pass "frontend-source reference on $want_ui_ref" \
      || warn "frontend-source reference on \"$ui_branch\", not $want_ui_ref — it is read as the target env ships it, so $want_ui_ref is the ref to read"
    # The work repo mirrors this factory/ as a backup — the two must match.
    if [ -d factory ] && [ "$(cd factory && pwd)" != "$FACTORY" ]; then
      diff -rq -x state "$FACTORY" factory >/dev/null 2>&1 \
        && pass "work-repo factory/ mirror matches the harness copy" \
        || warn "work-repo factory/ mirror drifted from the harness copy — sync them (diff -r -x state)"
    else
      [ -d factory ] || warn "work repo has no factory/ mirror of the harness copy"
    fi
    # Tokenomics comments need BOTH halves: the SessionEnd capture hook in the
    # work branch's .claude/settings.json, and .agents/telemetry as a live
    # submodule (else the ledger never syncs). Either missing = silent skip.
    grep -q 'telemetry-capture.mjs' .claude/settings.json 2>/dev/null \
      && pass "tokenomics SessionEnd capture wired" \
      || warn "no tokenomics capture hook in .claude/settings.json — no tokenomics comments will be posted"
    [ -e .agents/telemetry/.git ] && pass "telemetry submodule checked out ($(git -C .agents/telemetry rev-parse --abbrev-ref HEAD 2>/dev/null))" \
      || warn "telemetry is not a submodule checkout — git submodule update --init -- .agents/telemetry"
    (cd automation && ../.venv/bin/python -c 'from config import settings; assert settings.elitea_api_token and settings.test_user_email and settings.test_user_password and settings.elitea_url and settings.elitea_project_id') 2>/dev/null \
      && pass "credentials resolve through config.py" || fail "config.py resolves empty credentials"
    cd "$HARNESS"
  else
    fail "WORKDIR \"$EXEC_DIR\" of $(basename "$EXEC_LOOP") missing"
  fi
fi

gh auth status >/dev/null 2>&1 && pass "gh authenticated" || fail "gh not authenticated"
if gh project list --owner "$PROJECT_OWNER" --limit 1 >/dev/null 2>&1; then
  pass "project scope OK"
else
  fail "token lacks project scope — run: gh auth refresh -s project"
fi

gh repo view "$TRACKING_REPO" >/dev/null 2>&1 \
  && pass "tracking repo $TRACKING_REPO reachable" \
  || fail "tracking repo $TRACKING_REPO not reachable"

# Board exists, its Status column speaks our vocabulary — and cache the ids
# run.sh needs for its one board write (parking an escalated card).
if fields=$(gh project field-list "$PROJECT_NUMBER" --owner "$PROJECT_OWNER" --format json 2>/dev/null); then
  statuses=$(printf '%s' "$fields" | jq -r '.fields[] | select(.name == "Status") | .options[].name')
  pass "board #$PROJECT_NUMBER reachable (statuses: $(echo "$statuses" | paste -sd, -))"
  for s in "$STATUS_READY" "$STATUS_ACTIVE" "$STATUS_BLOCKED" "$STATUS_DONE"; do
    echo "$statuses" | grep -qxF "$s" || fail "board has no status \"$s\" — add the column or fix config.env"
  done
  mkdir -p "$FACTORY/state"
  jq -n --arg pid "$(gh project view "$PROJECT_NUMBER" --owner "$PROJECT_OWNER" --format json -q .id 2>/dev/null)" \
        --argjson f "$(printf '%s' "$fields" | jq '[.fields[] | select(.name == "Status")][0]')" \
        '{project_id: $pid, status_field_id: $f.id,
          options: ($f.options | map({(.name): .id}) | add)}' > "$FACTORY/state/board.json" \
    && pass "board ids cached (state/board.json)" \
    || fail "could not cache board ids"
else
  fail "cannot read board #$PROJECT_NUMBER (owner $PROJECT_OWNER)"
fi

# Child-type labels must exist so questions/bugs are recognizably not tasks.
labels="$(gh label list -R "$TRACKING_REPO" --json name -q '.[].name' 2>/dev/null || true)"
for l in $CHILD_LABELS; do
  echo "$labels" | grep -qxF "$l" \
    && pass "label \"$l\" exists in $TRACKING_REPO" \
    || fail "label missing — run: gh label create $l -R $TRACKING_REPO"
done

# Per-loop facts the global checks above cannot see: a loop env may point at
# ANOTHER repo/board (TRACKING_REPO / PROJECT_* — e.g. verify on the product
# board), park by label (ESCALATE_LABEL), and need a bootstrapped workspace
# (REQUIRES). Read-only; nothing is cached for foreign boards (run.sh keeps
# their ids in their own state file, and a label-parking loop needs none).
for f in "$FACTORY"/loops/*.env; do
  name="$(basename "$f" .env)"
  case "$name" in EXAMPLE-*) continue ;; esac
  # one line of facts per loop, resolved the way run.sh resolves them
  # (\037 delimiter: a whitespace IFS would collapse EMPTY fields and shift them)
  # TARGET_ENV: apply the target's TARGET_<LOOP>_* overrides the way run.sh does
  # (trigger column, queue labels per env) — facts only, no secrets needed.
  facts="$( . "$f"
            if [ -n "${TARGET_ENV:-}" ] && [ -f "$FACTORY/targets/$(printf '%s' "$TARGET_ENV" | tr '[:lower:]' '[:upper:]').env" ]; then
              . "$FACTORY/targets/$(printf '%s' "$TARGET_ENV" | tr '[:lower:]' '[:upper:]').env"
              . "$FACTORY/target.sh"; FACTORY_TARGET_ENV="$TARGET_ENV" factory_target_loop "$name" >/dev/null
            fi
            printf '%s\037%s\037%s\037%s\037%s\037%s\037%s\037%s\037%s\037%s\037%s\037%s\037%s' \
            "${TRACKING_REPO:-}" "${PROJECT_OWNER:-}" "${PROJECT_NUMBER:-}" \
            "${STATUS_READY:-}" "${ESCALATE_LABEL:-}" "${WORKDIR:-}|${REQUIRES:-}" "${QUEUE_LABEL:-}" \
            "${QUEUE_EXCLUDE_PREFIX:-}" "${QUEUE_MARKER_LABELS:-}" "${LOOP_MARKER_LABEL:-}" "${QUERY:-}" "${MILESTONE:-}" \
            "${QUEUE_EXCLUDE_LABELS:-}" )"
  IFS=$'\037' read -r l_repo l_owner l_num l_ready l_esc l_req l_queue l_prefix l_markers l_mark l_query l_ms l_xlabels <<<"$facts"
  l_repo="${l_repo#/}"; l_repo="${l_repo%.git}"
  if [ "$l_owner/$l_num" != "$PROJECT_OWNER/$PROJECT_NUMBER" ]; then
    if st=$(gh project field-list "$l_num" --owner "$l_owner" --format json 2>/dev/null \
              | jq -r '.fields[] | select(.name == "Status") | .options[].name'); then
      echo "$st" | grep -qxF "$l_ready" \
        && pass "loop \"$name\": board $l_owner #$l_num reachable, trigger column \"$l_ready\" exists" \
        || fail "loop \"$name\": board $l_owner #$l_num has no status \"$l_ready\""
    else
      fail "loop \"$name\": cannot read board $l_owner #$l_num"
    fi
  fi
  if [ "$l_repo" != "$TRACKING_REPO" ]; then
    gh repo view "$l_repo" >/dev/null 2>&1 \
      && pass "loop \"$name\": tracking repo $l_repo reachable" \
      || fail "loop \"$name\": tracking repo $l_repo not reachable"
  fi
  for l_lbl in $l_queue $l_mark; do
    gh api "repos/$l_repo/labels/$(printf '%s' "$l_lbl" | jq -sRr @uri)" --jq .name 2>/dev/null | grep -qxF "$l_lbl" \
      && pass "loop \"$name\": label \"$l_lbl\" exists in $l_repo" \
      || fail "loop \"$name\": label missing — run: gh label create '$l_lbl' -R $l_repo"
  done
  # Exclude-prefix queues: the board search (QUERY) cannot match a label
  # prefix, so it must negate EVERY dequeuing label by name. A prefix label
  # that exists in the repo and is neither a marker nor negated in QUERY would
  # keep finished cards nominated (the issue-level check still drops them, but
  # each pass then wastes reads on them) — or, if it is a new outcome label,
  # signals the list is stale.
  if [ -n "$l_prefix" ]; then
    if [ -n "$l_mark" ]; then
      case " $l_markers " in
        *" $l_mark "*) pass "loop \"$name\": marker $l_mark never dequeues (in QUEUE_MARKER_LABELS)" ;;
        *) fail "loop \"$name\": LOOP_MARKER_LABEL $l_mark is not in QUEUE_MARKER_LABELS — every dispatch would dequeue its own card" ;;
      esac
    fi
    repo_lbls=$(gh label list -R "$l_repo" --limit 500 --json name -q '.[].name' 2>/dev/null | grep -E "^${l_prefix}" || true)
    missing=""
    for rl in $repo_lbls; do
      case " $l_markers " in *" $rl "*) continue ;; esac
      case " $l_query " in *" -label:$rl "*) ;; *) missing="$missing $rl" ;; esac
    done
    [ -z "$missing" ] \
      && pass "loop \"$name\": QUERY negates every ${l_prefix}* outcome label in $l_repo" \
      || fail "loop \"$name\": QUERY does not negate:$missing — add -label:<name> to QUERY in loops/$name.env"
  fi
  # Exact-label queues (QUEUE_EXCLUDE_LABELS): the search must not nominate
  # cards that already carry one, and each label must be negated in QUERY.
  if [ -n "$l_xlabels" ]; then
    missing=""
    for xl in $l_xlabels; do
      case " $l_query " in *" -label:$xl "*) ;; *) missing="$missing $xl" ;; esac
    done
    [ -z "$missing" ] \
      && pass "loop \"$name\": QUERY negates every QUEUE_EXCLUDE_LABELS label" \
      || fail "loop \"$name\": QUERY does not negate:$missing — add -label:<name> (target file or loops/$name.env)"
  fi
  # MILESTONE: a typo (R-2.0.10 for R-2.1.0) would silently empty the queue —
  # it must name an OPEN milestone of the tracking repo.
  if [ -n "$l_ms" ]; then
    gh api "repos/$l_repo/milestones?state=open&per_page=100" --jq '.[].title' 2>/dev/null | grep -qxF "$l_ms" \
      && pass "loop \"$name\": milestone \"$l_ms\" is open in $l_repo" \
      || fail "loop \"$name\": milestone \"$l_ms\" is not an open milestone of $l_repo — fix MILESTONE in loops/$name.env"
  fi
  if [ -n "$l_esc" ]; then
    # exact REST lookup — the label SEARCH is index-backed and intermittently
    # misses an existing label (seen live, 2026-11-23)
    gh api "repos/$l_repo/labels/$(printf '%s' "$l_esc" | jq -sRr @uri)" --jq .name 2>/dev/null | grep -qxF "$l_esc" \
      && pass "loop \"$name\": escalation label \"$l_esc\" exists in $l_repo" \
      || fail "loop \"$name\": escalation label missing — run: env -u GITHUB_TOKEN gh label create '$l_esc' -R $l_repo"
  fi
  l_dir="${l_req%%|*}"; l_paths="${l_req#*|}"
  for r in $l_paths; do
    [ -e "$l_dir/$r" ] \
      && pass "loop \"$name\": requires $r — present" \
      || fail "loop \"$name\": requires $l_dir/$r — missing (workspace not bootstrapped; the loop will refuse to start)"
  done
done

# Session-side config lives in the WORK REPO, not here: the harness ships no
# .claude/.agents at all, so these three checks must run in a loop's WORKDIR.
if [ -n "$SESSION_DIR" ] && [ -d "$SESSION_DIR" ] && cd "$SESSION_DIR"; then
  grep -qs '"cleanupPeriodDays"' .claude/settings.json .claude/settings.local.json 2>/dev/null \
    && pass "cleanupPeriodDays pinned" \
    || fail "conversations must outlive cases — add { \"cleanupPeriodDays\": 90 } to $SESSION_DIR/.claude/settings.json"

  # Project MCP servers (.mcp.json) need approval to load — and headless has
  # nobody to approve. Without this key, factory sessions silently run without
  # the repo's own tooling (proven on the first live run).
  if [ -f .mcp.json ]; then
    grep -qs '"enableAllProjectMcpServers"[[:space:]]*:[[:space:]]*true' .claude/settings.json 2>/dev/null \
      && pass "project MCP servers auto-enabled for headless sessions" \
      || fail "repo has .mcp.json but factory sessions cannot approve servers — add { \"enableAllProjectMcpServers\": true } to $SESSION_DIR/.claude/settings.json"
  fi

  # The seed is OPTIONAL: loop prompts are self-sufficient on board duties, so
  # an unseeded project runs fine in factory mode (interactive sessions just
  # won't follow the tracking discipline until seeded). But IF the seed exists,
  # its facts must match config.env — the same facts live twice by design
  # (config.env for scripts, profile.md for agents), filled in by hand,
  # separately: a mismatch means agents move cards on one board while the loop
  # reads another. Check it.
  if grep -qs "Work tracking" .agents/profile.md 2>/dev/null; then
    pass "profile.md seeded with § Work tracking"
    grep -qs "$TRACKING_REPO" .agents/profile.md \
      && pass "seed names the same tracking repo as config.env" \
      || fail "SPLIT-BRAIN: profile.md § Work tracking does not mention $TRACKING_REPO — seed and config.env disagree"
    grep -qsE "#${PROJECT_NUMBER}\b" .agents/profile.md \
      && pass "seed names board #$PROJECT_NUMBER" \
      || fail "SPLIT-BRAIN: profile.md does not mention board #$PROJECT_NUMBER — seed and config.env disagree"
    grep -qs "$PROJECT_OWNER" .agents/profile.md \
      && pass "seed names owner $PROJECT_OWNER" \
      || fail "SPLIT-BRAIN: profile.md does not mention owner $PROJECT_OWNER — seed and config.env disagree"
  else
    pass "no seed in profile.md — fine: headed mode stays board-unaware; loop prompts carry the factory's board duties (SEED.md is an optional extra)"
  fi
  cd "$HARNESS"
fi

[ $ok = 1 ] && echo "── ready. ./factory/run.sh" \
            || { echo "── fix the ✗ items first"; exit 1; }
