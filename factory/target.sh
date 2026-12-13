# target.sh — sourced, never executed. Resolves the ELITEA env a loop builds
# and gates tests against (its TARGET_ENV) and exports the test-execution env
# the work repo's automation/config.py reads (ELITEA_URL, ELITEA_API_TOKEN, …).
#
#   . factory/target.sh <ENV>      # e.g. DEV, STAGE2 — loads factory/targets/<ENV>.env
#
# THE SWITCH: TARGET_ENV in factory/loops/tal.env (one commit, that line only;
# the rollout restarts the pod with it). Every env-specific fact lives in
# factory/targets/<ENV>.env — URLs, project ids, the EliteaUI ref it is
# deployed from, the bug-env label, and the NAMES of the pod env vars holding
# its secrets (never the values). Nothing else in the factory hardcodes an env.
#
# Exports (process env wins over the work repo's automation/.env.test — the
# factory never writes that file; config.py falls back to env when absent):
#   ELITEA_URL ELITEA_API_BASE APP_PREFIX ELITEA_PROJECT_ID
#   ELITEA_TEAM_PROJECT_ID USERS_TEAM_PROJECT_ID PUBLIC_PROJECT_ID
#   ELITEA_API_TOKEN TEST_USER_EMAIL TEST_USER_PASSWORD
#   FACTORY_TARGET_ENV FACTORY_TARGET_URL FACTORY_TARGET_APP_URL
#   FACTORY_TARGET_UI_REF FACTORY_TARGET_BUG_ENV   (read by the agents' doctrine)
# Returns non-zero (and says why) on an unknown env or a missing secret.

# factory_target_facts <ENV> — load the target file only (no exports, no secret
# check): for loops that take only the env's facts + per-loop overrides, e.g.
# verify (its kit reads <NAME>_<ENV> keys itself). Sets FACTORY_TARGET_ENV etc.
factory_target_facts() { # <ENV>
  local env f dir
  env="$(printf '%s' "${1:-}" | tr '[:lower:]' '[:upper:]')"
  [ -n "$env" ] || { echo "target.sh: no TARGET_ENV given" >&2; return 2; }
  dir="${FACTORY:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
  f="$dir/targets/$env.env"
  [ -f "$f" ] || { echo "target.sh: unknown target env \"$env\" — no $f (have: $(ls "$dir/targets" 2>/dev/null | sed 's/\.env$//' | tr '\n' ' '))" >&2; return 2; }
  # shellcheck disable=SC1090
  . "$f"
  export FACTORY_TARGET_ENV="$env"
  export FACTORY_TARGET_URL="$TARGET_URL"
  export FACTORY_TARGET_APP_URL="${TARGET_URL%/}${TARGET_APP_PREFIX}"
  export FACTORY_TARGET_UI_REF="$TARGET_UI_REF"
  export FACTORY_TARGET_BUG_ENV="$TARGET_BUG_ENV"
  return 0
}

factory_target() { # <ENV>
  local env f dir tok mail pw
  env="$(printf '%s' "${1:-}" | tr '[:lower:]' '[:upper:]')"
  [ -n "$env" ] || { echo "target.sh: no TARGET_ENV given" >&2; return 2; }
  dir="${FACTORY:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
  f="$dir/targets/$env.env"
  [ -f "$f" ] || { echo "target.sh: unknown target env \"$env\" — no $f (have: $(ls "$dir/targets" 2>/dev/null | sed 's/\.env$//' | tr '\n' ' '))" >&2; return 2; }
  # shellcheck disable=SC1090
  . "$f"
  tok="${!TARGET_TOKEN_VAR:-}"; mail="${!TARGET_EMAIL_VAR:-}"; pw="${!TARGET_PASSWORD_VAR:-}"

  export FACTORY_TARGET_ENV="$env"
  export FACTORY_TARGET_URL="$TARGET_URL"
  export FACTORY_TARGET_APP_URL="${TARGET_URL%/}${TARGET_APP_PREFIX}"
  export FACTORY_TARGET_UI_REF="$TARGET_UI_REF"
  export FACTORY_TARGET_BUG_ENV="$TARGET_BUG_ENV"
  export ELITEA_URL="$TARGET_URL"
  export ELITEA_API_BASE="$TARGET_API_BASE"
  export APP_PREFIX="$TARGET_APP_PREFIX"
  export ELITEA_PROJECT_ID="$TARGET_PROJECT_ID"
  export ELITEA_TEAM_PROJECT_ID="$TARGET_TEAM_PROJECT_ID"
  export USERS_TEAM_PROJECT_ID="$TARGET_USERS_TEAM_PROJECT_ID"
  export PUBLIC_PROJECT_ID="$TARGET_PUBLIC_PROJECT_ID"
  export ELITEA_API_TOKEN="$tok"
  export TEST_USER_EMAIL="$mail"
  export TEST_USER_PASSWORD="$pw"

  local missing=""
  [ -n "$tok" ]  || missing="$missing $TARGET_TOKEN_VAR"
  [ -n "$mail" ] || missing="$missing $TARGET_EMAIL_VAR"
  [ -n "$pw" ]   || missing="$missing $TARGET_PASSWORD_VAR"
  if [ -n "$missing" ]; then
    echo "target.sh: target $env — empty secret(s):$missing (chart external_secrets_extra / GCP secret)" >&2
    return 3
  fi
  return 0
}

# factory_target_loop <LOOP> — apply the target's per-loop overrides. A target
# file may carry TARGET_<LOOP>_<VAR>=… lines (LOOP uppercased, e.g.
# TARGET_VERIFY_STATUS_READY); each one is set as <VAR> for this loop process,
# overriding loops/<loop>.env. Lets ONE switch (TARGET_ENV) also move a loop's
# trigger column / queue labels per env. Call after factory_target (it needs the
# target file loaded). Prints what it overrode.
factory_target_loop() { # <LOOP>
  local _ftl_p _ftl_v _ftl_n
  _ftl_p="TARGET_$(printf '%s' "${1:-}" | tr '[:lower:]-' '[:upper:]_')_"
  for _ftl_v in $(compgen -A variable "$_ftl_p"); do
    _ftl_n="${_ftl_v#"$_ftl_p"}"
    printf -v "$_ftl_n" '%s' "${!_ftl_v}"
    echo "[${1}] target $FACTORY_TARGET_ENV: $_ftl_n=${!_ftl_v}"
  done
}
