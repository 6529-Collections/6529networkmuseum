#!/usr/bin/env bash
# Release 17 of the 6529 Network Museum catalog on the beta.3 Sepolia registry
# 0xD21b24aE64D82685B0752db11Fe6af473999A55C: the build folder only, from one Museum commit. The registry is checked to
# hold releases 1 to 16 exactly (every version against its payload, beta3_state.mjs), the catalog is built at the
# commit with every fix and gate (build_r4.py, build_b3.py), compared subject by subject with each subject's current
# version (build_rel17.py), indexed (fileindex.mjs), planned as a draft (plan_r17.py --draft), its registrations read
# (registrations_r17.mjs) and gated (rel17_checks.py). Reads the chain; pins nothing, uploads nothing, signs nothing,
# sends nothing, simulates nothing. Stops at the first failed gate (exit non-zero). A copy of dryrun_rel16.sh's
# steps up to the plan, for release 17.
#   ./build_r17.sh SHA [FETCH_FROM]
#     SHA         the Museum commit
#     FETCH_FROM  optional: a local repository to fetch SHA's branch from, for a commit not yet on GitHub
set -euo pipefail
# MUSEUM_TMP sets the folder for temporary files (README); default: the shell's own TMP and TEMP
export TMP="${MUSEUM_TMP:-${TMP:-/tmp}}" TEMP="${MUSEUM_TMP:-${TEMP:-${TMP:-/tmp}}}"
mkdir -p "$TMP"
SHA=$1
FROM=${2:-}
HERE="$(cd "$(dirname "$0")" && pwd -W)"
CHAIN="$HERE/../museum-b3r17-chain"
TK="$HERE/../toolkit-0.7.2"
RPC=${MUSEUM_RPC:-https://ethereum-sepolia-rpc.publicnode.com}
export PYTHONIOENCODING=utf-8
GH='github(usercontent)?\.com/(repos/)?6529-Collections/6529networkmuseum'
# grep exits 0 on a match, 1 on none and 2 when it cannot read a file: only 1 is a clean scan (review fix)
gate() {
  local rc=0
  grep -rlE "$GH" "$@" >/dev/null || rc=$?
  case $rc in
    0) echo "GATE: GitHub addresses in $*"; exit 1 ;;
    1) echo "gate: no GitHub address in $*" ;;
    *) echo "GATE: grep could not scan $* (exit $rc)"; exit 1 ;;
  esac
}
cd "$HERE"
echo "== toolkit v0.7.2: $(git -C "$TK" rev-parse HEAD) ($(git -C "$TK" describe --tags))"
test "$(git -C "$TK" rev-parse HEAD)" = bec0b1dade9bee78d71edd5910e82e3b37371150
echo "== Museum commit"
git -C src fetch -q origin +refs/heads/main:refs/remotes/origin/main
if [ -n "$FROM" ]; then git -C src fetch -q "$FROM" "+refs/heads/*:refs/local/*"; fi
git -C src cat-file -e "$SHA^{commit}" 2>/dev/null || git -C src fetch -q origin "$SHA"
SHA=$(git -C src rev-parse --verify "$SHA^{commit}")
echo "$SHA ($(git -C src show -s --format='%cI %s' "$SHA"))"
echo "origin/main is $(git -C src rev-parse origin/main)"
python -X utf8 needed_commits.py src > needed-commits.log || { cat needed-commits.log; exit 1; }
echo "== the beta.3 registry holds releases 1 to 16 exactly (toolkit v0.7.2, finalized block)"
(cd "$CHAIN" && node beta3_state.mjs "$RPC" | tee beta3-state.log)
echo "== the predecessor (beta.1) registry, against releases 1 to 3 at a finalized block"
(cd "$CHAIN" && node chain_state.mjs 2>chain-state.err | tail -1)
python -X utf8 current.py
echo "== release 17's build at the commit (every fix and gate), the state each subject carries"
python -X utf8 build_r4.py --repo src --rev "$SHA" --out r4 > r4-build.log 2>&1 || { grep -v "SHA (reported)" r4-build.log | tail -40; exit 1; }
grep -v "SHA (reported)" r4-build.log | tail -22
gate r4/payloads
python -X utf8 -I ipfs_fetch.py r4/sha-check.json > ipfs-fetch.log 2>&1 || { cat ipfs-fetch.log; exit 1; }
head -1 ipfs-fetch.log
python -X utf8 sha_check.py r4 > sha-r4.log || { cat sha-r4.log; exit 1; }
head -1 sha-r4.log
python -X utf8 review_checks.py r4 > review-r4.log || { cat review-r4.log; exit 1; }
head -6 review-r4.log
echo "== the whole catalog at the commit as version 1 on beta.3, with release 1's declaration day"
DECL_DAY=$(python -X utf8 -c "import json, sys; print(json.load(open(sys.argv[1], encoding='utf8'))['declarationAt'][:10])" "$HERE/../museum-b3/build/records.json")
python -X utf8 build_b3.py --r4 r4 --out b3 --deploy-day "$DECL_DAY" --deployed > b3-build.log 2>&1 || { tail -40 b3-build.log; exit 1; }
tail -4 b3-build.log
gate b3/payloads
python -X utf8 sha_check.py b3 > sha-b3.log || { cat sha-b3.log; exit 1; }
head -1 sha-b3.log
echo "== release 17: each subject against its current version"
python -X utf8 build_rel17.py --b3 b3 --out build > rel17-build.log 2>&1 || { cat rel17-build.log; exit 1; }
cat rel17-build.log
gate build/payloads
python -X utf8 sha_check.py build > sha-build.log || { cat sha-build.log; exit 1; }
head -1 sha-build.log
node fileindex.mjs "$HERE/build" | tail -2 | tee fileindex.log
grep -q "verifyFileIndex: verified" fileindex.log
gate build/file-index.local.json
echo "== plan (draft)"
(cd "$CHAIN" && rm -f manifest.json registrations.json plan.json && python -X utf8 plan_r17.py --draft | tee plan.log)
if python -X utf8 -c "import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))['records'] else 1)" "$CHAIN/plan.json"; then :; else
  python -X utf8 rel17_checks.py
  echo "== nothing to publish at $SHA: the catalog equals what the registry holds; nothing pinned, signed or sent"
  exit 0
fi
NONCE=$(python -X utf8 -c "import json, sys; print(json.load(open(sys.argv[1], encoding='utf8'))['safeNonce'])" "$CHAIN/beta3-state.json")
(cd "$CHAIN" && node registrations_r17.mjs "$NONCE" "$RPC" | tee registrations.log)
gate "$CHAIN/manifest.json" "$CHAIN/plan.json" "$CHAIN/registrations.json"
python -X utf8 rel17_checks.py
echo "== release 17's build done at $SHA; nothing pinned, signed or sent"
