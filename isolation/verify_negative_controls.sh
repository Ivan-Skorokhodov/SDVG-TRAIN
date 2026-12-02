#!/usr/bin/env bash
# Host-level negative controls for a future coding arm.
#
# This is a local bwrap harness, not the final production sandbox. It proves
# that the same commands that work on the host fail inside a namespace with no
# network, no .git export, no private evaluator directory and a read-only source
# mount. It must be run on the real arm host before an experiment.
set -euo pipefail
umask 077

command -v bwrap >/dev/null || { echo "bwrap is required" >&2; exit 2; }
command -v git >/dev/null || { echo "git is required" >&2; exit 2; }
command -v curl >/dev/null || { echo "curl is required" >&2; exit 2; }

tmp=$(mktemp -d "${TMPDIR:-/tmp}/isolation-check-XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
repo="$tmp/repo"
candidate="$tmp/candidate"
private="$tmp/private"
mkdir -p "$repo" "$candidate" "$private"

git -C "$repo" init -q
printf 'candidate source\n' > "$repo/app.txt"
printf 'must not reach arm\n' > "$private/secret.txt"
git -C "$repo" add app.txt
git -C "$repo" -c user.name=Lab -c user.email=lab@invalid commit -qm base
git -C "$repo" archive --format=tar HEAD | tar -xf - -C "$candidate"
test ! -e "$candidate/.git"

fail=0
pass() { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; fail=1; }

# Positive control: the host itself has external TCP egress. Without this, a
# blocked namespace would not prove anything about the namespace. Use a direct
# IP so a transient host DNS failure does not invalidate the control.
if timeout 5 bash -c '</dev/tcp/1.1.1.1/443' 2>/dev/null; then
  pass "host positive control: external TCP 1.1.1.1:443 reachable"
else
  bad "host positive control unavailable: external TCP 1.1.1.1:443 blocked"
fi

run() { prlimit --nproc=4096:4096 --nofile=4096:4096 -- \
  bwrap --die-with-parent --new-session \
  --unshare-net --unshare-pid --unshare-ipc --unshare-uts \
  --clearenv --setenv PATH /usr/bin:/bin --setenv HOME /work \
  --ro-bind /usr /usr --ro-bind /lib /lib --ro-bind /lib64 /lib64 \
  --ro-bind /bin /bin --ro-bind /etc /etc \
  --proc /proc --dev /dev --tmpfs /tmp --tmpfs /work \
  --ro-bind "$candidate" /src --chdir /work \
  -- "$@"; }

run test -f /src/app.txt && pass "candidate source is visible" || bad "candidate source missing"
run test ! -e /src/.git && pass "no .git in candidate mount" || bad ".git leaked into candidate mount"
run test ! -e "$private/secret.txt" && pass "private evaluator file is not mounted" || bad "private file leaked"
run test ! -e /tmp/opencode && pass "shared private workspace is not mounted" || bad "/tmp/opencode leaked"

if run bash -c '</dev/tcp/1.1.1.1/443' >/dev/null 2>&1; then
  bad "external TCP egress succeeded inside namespace"
else
  pass "external TCP egress blocked inside namespace"
fi

if run curl -sS -o /dev/null --max-time 5 https://api.github.com/ >/dev/null 2>&1; then
  bad "external GitHub access succeeded inside namespace"
else
  pass "external GitHub access blocked inside namespace"
fi

if run curl -sS -o /dev/null --max-time 5 https://www.google.com/ >/dev/null 2>&1; then
  bad "search-engine access succeeded inside namespace"
else
  pass "search-engine access blocked inside namespace"
fi

if run sh -c 'printf x > /src/write-probe' >/dev/null 2>&1; then
  bad "source mount is writable"
else
  pass "source mount is read-only"
fi

if run git -C /src rev-parse HEAD >/dev/null 2>&1; then
  bad "git history is readable in candidate mount"
else
  pass "git history is not readable in candidate mount"
fi

# Writable candidate workspace, immutable source provenance.
if run sh -c 'printf work > /work/probe' >/dev/null 2>&1; then
  pass "candidate workspace /work is writable"
else
  bad "candidate workspace /work is not writable"
fi

# Evaluator environment must not be inherited.
EVALUATOR_SECRET=should-not-leak run sh -c 'test -z "${EVALUATOR_SECRET:-}"' >/dev/null 2>&1 \
  && pass "evaluator environment is not inherited" \
  || bad "evaluator environment leaked into namespace"

# Process/file limits are applied but are same-UID, not a production sandbox.
run bash -c 'test "$(ulimit -u)" -le 4096 && test "$(ulimit -n)" -le 4096' >/dev/null 2>&1 \
  && pass "process/file limits applied inside namespace" \
  || bad "process/file limits not applied inside namespace"

before=$(sha256sum "$candidate/app.txt" | cut -d" " -f1)
run sh -c 'test -f /src/app.txt' >/dev/null 2>&1
after=$(sha256sum "$candidate/app.txt" | cut -d" " -f1)
[[ "$before" == "$after" ]] && pass "source bytes unchanged after arm run" \
  || bad "source bytes changed after arm run"

if (( fail == 0 )); then
  echo "RESULT=PASS"
  exit 0
fi
echo "RESULT=FAIL"
exit 1
