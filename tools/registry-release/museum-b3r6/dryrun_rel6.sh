#!/usr/bin/env bash
# Release 6 of the 6529 Network Museum catalog on the beta.3 Sepolia registry
# 0xD21b24aE64D82685B0752db11Fe6af473999A55C, dry run, end to end, from one Museum commit: the registry checked to
# hold releases 1 to 5 exactly (every version against their payloads, and releases 5, 4, 3, 2 and 1 verified with
# toolkit v0.5.5), the catalog built at the commit with every release 4 fix and gate and release 2's three builder
# changes (build_r4.py, build_v12.py, build_b3.py), compared subject by subject with each subject's current version
# (build_rel6.py), gated, indexed, planned, simulated on Sepolia (eth_simulateV1) and on an Anvil fork (every Safe
# batch, seal), then verified on the fork with toolkit v0.5.5's verify-release. Pins nothing, uploads nothing,
# signs nothing, sends nothing. Stops at the first failed gate (exit non-zero).
#   ./dryrun_rel6.sh SHA [REASONS_JSON]
#     SHA           the Museum commit: origin/main, the records PR's head, or its merge commit
#     REASONS_JSON  optional: {local_id: {"reason": "update" | "correction", "summary": "..."}} for subjects whose
#                   reason or summary the person preparing the release sets (build_rel6.py --reasons)
# The Safe's nonce is read from the chain (beta3-state.json, and batches_r6.py hashes at the time of the run).
# With nothing to publish at the commit (the catalog equals the registry's), it stops after the build's gates, exit 0.
set -euo pipefail
# MUSEUM_TMP sets the folder for temporary files (README); default: the shell's own TMP and TEMP
export TMP="${MUSEUM_TMP:-${TMP:-/tmp}}" TEMP="${MUSEUM_TMP:-${TEMP:-${TMP:-/tmp}}}"
mkdir -p "$TMP"
SHA=$1
REASONS=${2:-}
HERE="$(cd "$(dirname "$0")" && pwd -W)"   # a Windows path (C:/...), which Python and Node read too
CHAIN="$HERE/../museum-b3r6-chain"
TK="$HERE/../toolkit-0.5.5-r2"
RPC=${MUSEUM_RPC:-https://ethereum-sepolia-rpc.publicnode.com}
# eth_simulateV1 goes to SIM_RPC: Tenderly's public gateway answers it with HTTP 429, publicnode does not
SIM_RPC=${SIM_RPC:-https://ethereum-sepolia-rpc.publicnode.com}
export PYTHONIOENCODING=utf-8
GH='github(usercontent)?\.com/(repos/)?6529-Collections/6529networkmuseum'
gate() {
  if grep -rlE "$GH" "$@" >/dev/null 2>&1; then echo "GATE: GitHub addresses in $*"; exit 1; fi
  echo "gate: no GitHub address in $*"
}
show() { local f=$1 n=$2; tail -n "$n" "$f"; }
cd "$HERE"
echo "== toolkit v0.5.5: $(git -C "$TK" rev-parse HEAD) ($(git -C "$TK" describe --tags))"
test "$(git -C "$TK" rev-parse HEAD)" = 1a749345783246e27b9795269459558f5f6ab036
echo "== Museum commit"
git -C src fetch -q origin +refs/heads/main:refs/remotes/origin/main
git -C src cat-file -e "$SHA^{commit}" 2>/dev/null || git -C src fetch -q origin "$SHA"
SHA=$(git -C src rev-parse --verify "$SHA^{commit}")
echo "$SHA ($(git -C src show -s --format='%cI %s' "$SHA"))"
echo "origin/main is $(git -C src rev-parse origin/main)"
python -X utf8 needed_commits.py src > needed-commits.log || { cat needed-commits.log; exit 1; }
echo "== the beta.3 registry holds releases 1 to 5 exactly (toolkit v0.5.5, finalized block)"
(cd "$CHAIN" && node beta3_state.mjs "$RPC" | tee beta3-state.log)
BLOCK=$(python -X utf8 -c "import json; print(json.load(open(r'$CHAIN/beta3-state.json', encoding='utf8'))['block'])")
echo "== releases 5 (--files), 4, 3, 2 and 1 verified at block $BLOCK with toolkit v0.5.5's verify-release (bytes served locally)"
(cd "$CHAIN" && python -X utf8 verify_release.py --rpc "$RPC" --release 5 --block "$BLOCK" --files \
  "$HERE/../museum-b3r5/build" "$HERE/../museum-b3r5-chain" > verify-r5-sepolia.log 2>&1) || { cat "$CHAIN/verify-r5-sepolia.log"; exit 1; }
show "$CHAIN/verify-r5-sepolia.log" 7
(cd "$CHAIN" && python -X utf8 verify_release.py --rpc "$RPC" --release 4 --block "$BLOCK" \
  "$HERE/../museum-b3r4/build" "$HERE/../museum-b3r4-chain" > verify-r4-sepolia.log 2>&1) || { cat "$CHAIN/verify-r4-sepolia.log"; exit 1; }
show "$CHAIN/verify-r4-sepolia.log" 5
(cd "$CHAIN" && python -X utf8 verify_release.py --rpc "$RPC" --release 3 --block "$BLOCK" \
  "$HERE/../museum-b3r3/build" "$HERE/../museum-b3r3-chain" > verify-r3-sepolia.log 2>&1) || { cat "$CHAIN/verify-r3-sepolia.log"; exit 1; }
show "$CHAIN/verify-r3-sepolia.log" 5
(cd "$CHAIN" && python -X utf8 verify_release.py --rpc "$RPC" --release 2 --block "$BLOCK" \
  "$HERE/../museum-b3r2/build" "$HERE/../museum-b3r2-chain" > verify-r2-sepolia.log 2>&1) || { cat "$CHAIN/verify-r2-sepolia.log"; exit 1; }
show "$CHAIN/verify-r2-sepolia.log" 5
(cd "$CHAIN" && python -X utf8 verify_release.py --rpc "$RPC" --release 1 --block "$BLOCK" \
  "$HERE/../museum-b3/build" "$HERE/../museum-b3-chain" > verify-r1-sepolia.log 2>&1) || { cat "$CHAIN/verify-r1-sepolia.log"; exit 1; }
show "$CHAIN/verify-r1-sepolia.log" 5
echo "== the predecessor (beta.1) registry, against releases 1 to 3 at a finalized block"
(cd "$CHAIN" && node chain_state.mjs 2>chain-state.err | tail -1)
python -X utf8 current.py
echo "== release 6's build at the commit (every fix and gate), the state each subject carries"
python -X utf8 build_r4.py --repo src --rev "$SHA" --out r4 > r4-build.log 2>&1 || { grep -v "SHA (reported)" r4-build.log | tail -40; exit 1; }
grep -v "SHA (reported)" r4-build.log | tail -22
gate r4/payloads
python -X utf8 -I ipfs_fetch.py r4/sha-check.json > ipfs-fetch.log 2>&1 || true
head -1 ipfs-fetch.log
python -X utf8 sha_check.py r4 > sha-r4.log || { cat sha-r4.log; exit 1; }
head -1 sha-r4.log
python -X utf8 review_checks.py r4 > review-r4.log || { cat review-r4.log; exit 1; }
head -6 review-r4.log
echo "== the whole catalog at the commit as version 1 on beta.3, with release 1's declaration day"
DECL_DAY=$(python -X utf8 -c "import json; print(json.load(open(r'$HERE/../museum-b3/build/records.json', encoding='utf8'))['declarationAt'][:10])")
python -X utf8 build_b3.py --r4 r4 --out b3 --deploy-day "$DECL_DAY" --deployed > b3-build.log 2>&1 || { tail -40 b3-build.log; exit 1; }
tail -4 b3-build.log
gate b3/payloads
python -X utf8 sha_check.py b3 > sha-b3.log || { cat sha-b3.log; exit 1; }
head -1 sha-b3.log
echo "== release 6: each subject against its current version"
python -X utf8 build_rel6.py --b3 b3 --out build ${REASONS:+--reasons "$REASONS"} > rel6-build.log 2>&1 || { cat rel6-build.log; exit 1; }
cat rel6-build.log
gate build/payloads
python -X utf8 sha_check.py build > sha-build.log || { cat sha-build.log; exit 1; }
head -1 sha-build.log
node fileindex.mjs "$HERE/build" | tail -2 | tee fileindex.log
grep -q "verifyFileIndex: verified" fileindex.log
gate build/file-index.local.json
echo "== plan"
(cd "$CHAIN" && rm -f manifest.json registrations.json sim.json batches.json safetxs.json safetx-hashes.json batch-sim.json full-sim.json fork-sim.json \
  && python -X utf8 plan_r6.py --draft | tee plan.log)
if python -X utf8 -c "import json,sys; sys.exit(0 if json.load(open(r'$CHAIN/plan.json'))['records'] else 1)"; then :; else
  python -X utf8 rel6_checks.py
  echo "== nothing to publish at $SHA: the catalog equals what the registry holds; dry run done, nothing pinned, signed or sent"
  exit 0
fi
NONCE=$(python -X utf8 -c "import json; print(json.load(open(r'$CHAIN/beta3-state.json', encoding='utf8'))['safeNonce'])")
(cd "$CHAIN" && node registrations_r6.mjs "$NONCE" "$RPC" | tee registrations.log)
gate "$CHAIN/manifest.json" "$CHAIN/plan.json" "$CHAIN/registrations.json"
python -X utf8 rel6_checks.py
echo "== exports and official schemas (toolkit v0.5.5)"
node exports_rel6.mjs "$HERE/build" > exports-rel6.log
grep -E '"(records|manifests|collections|manifestsWithRights|documents)"' exports-rel6.log
grep -A4 '"rightsByUri"' exports-rel6.log | head -4
E="$HERE/build/exports/release-6"
(cd "$TK" && node scripts/standards-schemas.mjs --iiif "$E/iiif" --linked-art "$E/linked-art" --lido "$E/lido.xml" --premis "$E/premis.xml") | tee schemas-rel6.log
echo "== simulate on Sepolia and on a fork"
cd "$CHAIN"
MUSEUM_RPC="$SIM_RPC" python -X utf8 sim_r6.py | tail -3 | tee sim.log
python -X utf8 batches_r6.py pack | tee pack.log
python -X utf8 batches_r6.py safetxs
gate batches.json safetxs.json plan.json
python -X utf8 batches_r6.py hashes | tee safetx-hashes.log
MUSEUM_RPC="$SIM_RPC" python -X utf8 batches_r6.py simulate | tail -1 | tee bsim.log
MUSEUM_RPC="$SIM_RPC" python -X utf8 full_sim_r6.py | tail -1 | tee full-sim.log
python -X utf8 fork_sim_r6.py --port 8572 --gateway-port 8592 2>&1 | tee fork-sim.log | tail -30
echo "== pin dry run (uploads nothing)"
python -X utf8 pin_r6.py dryrun | tee pin-dryrun.log
echo "== dry run done at $SHA; nothing pinned, signed or sent"
