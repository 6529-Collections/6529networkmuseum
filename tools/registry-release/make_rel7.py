"""One-off: writes release 7's scripts in S/museum-b3r7 and S/museum-b3r7-chain from release 6's (S/museum-b3r6 and
S/museum-b3r6-chain stay as sent). Copies the scripts, the bare clone (with its refs/keep refs) and the IPFS cache, then
renames and edits. The baseline becomes the registry's catalog after releases 1 to 6; every builder change stays.
Generic replacements never touch a path to an earlier release's folder."""
import pathlib
import shutil

S = pathlib.Path(__file__).resolve().parent
OLD, NEW = S / "museum-b3r6", S / "museum-b3r7"
OLDC, NEWC = S / "museum-b3r6-chain", S / "museum-b3r7-chain"
R6_COMMIT = "2cdd78adbf16668ece4699b126800b55332ec503"

BUILD_FILES = ["aat_terms.json", "blocktimes.json", "chainfacts.json", "build_b3.py", "build_r4.py", "build_rel6.py",
               "build_v12.py", "check055.py", "current.py", "dryrun_rel6.sh", "exports_rel6.mjs", "fieldmap.py",
               "fileindex.mjs", "ipfs_fetch.py", "needed_commits.py", "rel6_checks.py", "review_checks.py", "sha_check.py",
               "unixfs.py"]
CHAIN_FILES = ["batches_r6.py", "beta3_state.mjs", "chain_state.mjs", "fork_sim_r6.py", "full_sim_r6.py", "gateway.mjs",
               "pin_r6.py", "plan_r6.py", "registrations_r6.mjs", "run_r6.ps1", "sim_r6.py", "supervise_r6.ps1",
               "verify_release.py"]
assert not NEW.exists() and not NEWC.exists()
NEW.mkdir()
NEWC.mkdir()
for f in BUILD_FILES:
    shutil.copy2(OLD / f, NEW / f)
for f in CHAIN_FILES:
    shutil.copy2(OLDC / f, NEWC / f)
shutil.copytree(OLD / "src", NEW / "src", symlinks=True)
shutil.copytree(OLD / "ipfs-cache", NEW / "ipfs-cache")
print("copied")


def convert(folder, src, dst, rep, optional=()):
    s = (folder / src).read_text(encoding="utf8")
    for a, b in rep:
        assert s.count(a) >= 1, (src, a[:100])
        s = s.replace(a, b)
    for a, b in optional:
        s = s.replace(a, b)
    (folder / dst).write_text(s, encoding="utf8", newline="\n")
    if src != dst:
        (folder / src).unlink()
    print("wrote", dst)


GEN = [("release 6", "release 7"), ("Release 6", "Release 7"), ("release-6", "release-7"),
       ("releases 1 to 5", "releases 1 to 6")]
NAMES = [("build_rel6.py", "build_rel7.py"), ("rel6_checks.py", "rel7_checks.py"), ("exports_rel6.mjs", "exports_rel7.mjs"),
         ("rel6-gates.json", "rel7-gates.json"), ("rel6-checks.json", "rel7-checks.json"), ("rel6-build.log", "rel7-build.log"),
         ("plan_r6.py", "plan_r7.py"), ("batches_r6.py", "batches_r7.py"), ("full_sim_r6.py", "full_sim_r7.py"),
         ("fork_sim_r6.py", "fork_sim_r7.py"), ("sim_r6.py", "sim_r7.py"), ("pin_r6.py", "pin_r7.py"),
         ("run_r6.ps1", "run_r7.ps1"), ("registrations_r6.mjs", "registrations_r7.mjs"), ("dryrun_rel6.sh", "dryrun_rel7.sh")]

# -- build side ---------------------------------------------------------------------------------------------------
convert(NEW, "build_r4.py", "build_r4.py", [
    ('PUBLISHED_DOC_IDS = json.loads((SCRATCH / "museum-b3r5" / "r4" / "doc-ids.json").read_text(encoding="utf8"))',
     'PUBLISHED_DOC_IDS = json.loads((SCRATCH / "museum-b3r6" / "r4" / "doc-ids.json").read_text(encoding="utf8"))'),
], optional=[("the path -> ID table release 5 was built and sent with", "the path -> ID table release 6 was built and sent with")])
convert(NEW, "build_rel6.py", "build_rel7.py", [
    ('            5: (S / "museum-b3r5" / "build", "100bed74c3adcfca4893ee8a7cab07a2c6166970")}',
     '            5: (S / "museum-b3r5" / "build", "100bed74c3adcfca4893ee8a7cab07a2c6166970"),\n'
     f'            6: (S / "museum-b3r6" / "build", "{R6_COMMIT}")}}'),
    ('STATE = S / "museum-b3r6-chain" / "beta3-state.json"', 'STATE = S / "museum-b3r7-chain" / "beta3-state.json"'),
    ("RELEASE = 6", "RELEASE = 7"),
    ('(out / "rel6-gates.json")', '(out / "rel7-gates.json")'),
    ('adds["added_release_6"] = added', 'adds["added_release_7"] = added'),
], optional=GEN + NAMES + [
    ("release 4: d5123a49, release 5: 100bed74)", "release 4: d5123a49, release 5: 100bed74, release 6: 2cdd78ad)"),
    ("S/museum-b3r4/build, S/museum-b3r5/build)", "S/museum-b3r4/build, S/museum-b3r5/build, S/museum-b3r6/build)"),
    ("../museum-b3r6-chain/beta3_state.mjs", "../museum-b3r7-chain/beta3_state.mjs"),
])
convert(NEW, "rel6_checks.py", "rel7_checks.py", [
    ('CHAIN = S / "museum-b3r6-chain"', 'CHAIN = S / "museum-b3r7-chain"'),
    ('R1 = S / "museum-b3r5" / "build"      # the newest release before this one: release 5',
     'R1 = S / "museum-b3r6" / "build"      # the newest release before this one: release 6'),
    ('           S / "museum-b3r5" / "build" / "files.json",\n',
     '           S / "museum-b3r5" / "build" / "files.json",\n           S / "museum-b3r6" / "build" / "files.json",\n'),
    ('(BUILD / "rel6-checks.json")', '(BUILD / "rel7-checks.json")'),
], optional=GEN + NAMES + [("(build/, ../museum-b3r6-chain)", "(build/, ../museum-b3r7-chain)"),
                           ("S/museum-b3r5/build/file-index.json", "S/museum-b3r6/build/file-index.json"),
                           ("against release 5's", "against release 6's"), ("in release 5's index", "in release 6's index")])
convert(NEW, "exports_rel6.mjs", "exports_rel7.mjs", [
    ('meta.release !== 6) throw new Error("build/records.json is not release 6 of the beta.3 registry");',
     'meta.release !== 7) throw new Error("build/records.json is not release 7 of the beta.3 registry");'),
    ("release: { id: 6 } });", "release: { id: 7 } });"),
    ('const dir = join(BUILD, "exports", "release-6");', 'const dir = join(BUILD, "exports", "release-7");'),
], optional=GEN + NAMES)
convert(NEW, "dryrun_rel6.sh", "dryrun_rel7.sh", [
    ('CHAIN="$HERE/../museum-b3r6-chain"', 'CHAIN="$HERE/../museum-b3r7-chain"'),
    ('''echo "== releases 5 (--files), 4, 3, 2 and 1 verified at block $BLOCK with toolkit v0.5.5's verify-release (bytes served locally)"
(cd "$CHAIN" && python -X utf8 verify_release.py --rpc "$RPC" --release 5 --block "$BLOCK" --files \\
  "$HERE/../museum-b3r5/build" "$HERE/../museum-b3r5-chain" > verify-r5-sepolia.log 2>&1) || { cat "$CHAIN/verify-r5-sepolia.log"; exit 1; }
show "$CHAIN/verify-r5-sepolia.log" 7''',
     '''echo "== releases 6 (--files), 5, 4, 3, 2 and 1 verified at block $BLOCK with toolkit v0.5.5's verify-release (bytes served locally)"
(cd "$CHAIN" && python -X utf8 verify_release.py --rpc "$RPC" --release 6 --block "$BLOCK" --files \\
  "$HERE/../museum-b3r6/build" "$HERE/../museum-b3r6-chain" > verify-r6-sepolia.log 2>&1) || { cat "$CHAIN/verify-r6-sepolia.log"; exit 1; }
show "$CHAIN/verify-r6-sepolia.log" 7
(cd "$CHAIN" && python -X utf8 verify_release.py --rpc "$RPC" --release 5 --block "$BLOCK" \\
  "$HERE/../museum-b3r5/build" "$HERE/../museum-b3r5-chain" > verify-r5-sepolia.log 2>&1) || { cat "$CHAIN/verify-r5-sepolia.log"; exit 1; }
show "$CHAIN/verify-r5-sepolia.log" 5'''),
    ('''echo "== release 6: each subject against its current version"
python -X utf8 build_rel6.py --b3 b3 --out build ${REASONS:+--reasons "$REASONS"} > rel6-build.log 2>&1 || { cat rel6-build.log; exit 1; }
cat rel6-build.log''',
     '''echo "== release 7: each subject against its current version"
python -X utf8 build_rel7.py --b3 b3 --out build ${REASONS:+--reasons "$REASONS"} > rel7-build.log 2>&1 || { cat rel7-build.log; exit 1; }
cat rel7-build.log'''),
    ("python -X utf8 plan_r6.py --draft", "python -X utf8 plan_r7.py --draft"),
    ("python -X utf8 rel6_checks.py", "python -X utf8 rel7_checks.py"),
    ("node registrations_r6.mjs", "node registrations_r7.mjs"),
    ('node exports_rel6.mjs "$HERE/build" > exports-rel6.log', 'node exports_rel7.mjs "$HERE/build" > exports-rel7.log'),
    ('E="$HERE/build/exports/release-6"', 'E="$HERE/build/exports/release-7"'),
    ("sim_r6.py", "sim_r7.py"),
    ("batches_r6.py", "batches_r7.py"),
    ("python -X utf8 pin_r6.py dryrun", "python -X utf8 pin_r7.py dryrun"),
], optional=[("exports-rel6.log", "exports-rel7.log"), ("schemas-rel6.log", "schemas-rel7.log"),
             ("# Release 6 of the 6529", "# Release 7 of the 6529"), ("#   ./dryrun_rel6.sh", "#   ./dryrun_rel7.sh"),
             ("(build_rel6.py --reasons)", "(build_rel7.py --reasons)"), ("(build_rel6.py), gated", "(build_rel7.py), gated"),
             ("full_sim_r6.py", "full_sim_r7.py"),
             ("hold releases 1 to 5 exactly (every version against their payloads, and releases 5, 4, 3, 2 and 1 verified with",
              "hold releases 1 to 6 exactly (every version against their payloads, and releases 6, 5, 4, 3, 2 and 1 verified with"),
             ('echo "== the beta.3 registry holds releases 1 to 5 exactly', 'echo "== the beta.3 registry holds releases 1 to 6 exactly'),
             ('echo "== release 6\'s build at the commit', 'echo "== release 7\'s build at the commit')])
convert(NEW, "current.py", "current.py", [
    ('S / "museum-b3r6-chain" / "chain-state.json"', 'S / "museum-b3r7-chain" / "chain-state.json"')])
convert(NEW, "needed_commits.py", "needed_commits.py", [
    ('"museum-b3r5/build/files.json", "museum-b3r5/build/folders.json"]',
     '"museum-b3r5/build/files.json", "museum-b3r5/build/folders.json",\n'
     '          "museum-b3r6/build/files.json", "museum-b3r6/build/folders.json"]')],
    optional=[("releases 3 (beta.1) and 1 to 5 (beta.3)", "releases 3 (beta.1) and 1 to 6 (beta.3)")])

# -- chain side ---------------------------------------------------------------------------------------------------
convert(NEWC, "plan_r6.py", "plan_r7.py", [
    ('BUILD = S / "museum-b3r6" / "build"', 'BUILD = S / "museum-b3r7" / "build"'),
    ('sys.path.insert(0, str(S / "museum-b3r6"))', 'sys.path.insert(0, str(S / "museum-b3r7"))'),
    ("RELEASE = 6", "RELEASE = 7"),
    ("FIRST_SEQUENCE = 4479     # releases 1 to 5 hold sequences 1 to 4,478",
     "FIRST_SEQUENCE = 4544     # releases 1 to 6 hold sequences 1 to 4,543"),
], optional=GEN + NAMES + [("Reads museum-b3r6/build", "Reads museum-b3r7/build")])
convert(NEWC, "batches_r6.py", "batches_r7.py", [
    ("RELEASE = 6", "RELEASE = 7"),
    ("BASE_SEQUENCE = 4478       # the records of releases 1 to 5", "BASE_SEQUENCE = 4543       # the records of releases 1 to 6"),
], optional=GEN + NAMES + [("releases 1 to 5's 4,478", "releases 1 to 6's 4,543"), ("releases 1 to 6's 4,478", "releases 1 to 6's 4,543")])
convert(NEWC, "sim_r6.py", "sim_r7.py", [], optional=GEN + NAMES + [("openRelease 6,", "openRelease 7,")])
convert(NEWC, "full_sim_r6.py", "full_sim_r7.py", [], optional=GEN + NAMES)
convert(NEWC, "fork_sim_r6.py", "fork_sim_r7.py", [
    ('''    b6 = [os.path.join(S, "museum-b3r6", "build"), HERE]
    for name, rel_, files, dirs in (("release 6 --files", RELEASE, True, b6), ("release 5", 5, False, b5),''',
     '''    b6 = [os.path.join(S, "museum-b3r6", "build"), os.path.join(S, "museum-b3r6-chain")]
    b7 = [os.path.join(S, "museum-b3r7", "build"), HERE]
    for name, rel_, files, dirs in (("release 7 --files", RELEASE, True, b7), ("release 6", 6, False, b6),
                                    ("release 5", 5, False, b5),'''),
], optional=NAMES + [("releases 1 to 5 sealed with\n   4,478 records, release 6 not open", "releases 1 to 6 sealed with\n   4,543 records, release 7 not open"),
                     ("release 6 sealed with every record from sequence 4,479", "release 7 sealed with every record from sequence 4,544"),
                     ("--files for release 6, and without --files for releases 5, 4, 3, 2 and 1",
                      "--files for release 7, and without --files for releases 6, 5, 4, 3, 2 and 1")])
convert(NEWC, "pin_r6.py", "pin_r7.py", [
    ('BUILD = S / "museum-b3r6" / "build"', 'BUILD = S / "museum-b3r7" / "build"'),
    ('R5_PINNED = S / "museum-b3r5-chain" / "pinned.json"           # release 5 of beta.3, as pinned (read only)',
     'R5_PINNED = S / "museum-b3r5-chain" / "pinned.json"           # release 5 of beta.3, as pinned (read only)\n'
     'R6_PINNED = S / "museum-b3r6-chain" / "pinned.json"           # release 6 of beta.3, as pinned (read only)'),
    ('R1_INDEX = S / "museum-b3r5" / "build" / "file-index.json"    # release 5\'s pinned index, the newest (read only)',
     'R1_INDEX = S / "museum-b3r6" / "build" / "file-index.json"    # release 6\'s pinned index, the newest (read only)'),
    ('sys.path.insert(0, str(S / "museum-b3r6"))', 'sys.path.insert(0, str(S / "museum-b3r7"))'),
    ("**json.loads(R5_PINNED.read_text())}", "**json.loads(R5_PINNED.read_text()), **json.loads(R6_PINNED.read_text())}"),
], optional=GEN + NAMES + [("writes ../museum-b3r6/build/file-index.json", "writes ../museum-b3r7/build/file-index.json"),
                           ("A copy of release 5's pin_r5.py for museum-b3r6/build", "A copy of release 6's pin_r6.py for museum-b3r7/build"),
                           ("../museum-b3r4-chain, ../museum-b3r5-chain) do not cover yet",
                            "../museum-b3r4-chain, ../museum-b3r5-chain, ../museum-b3r6-chain) do not cover yet"),
                           ("whose CID release 5's index does not hold", "whose CID release 6's index does not hold")])
convert(NEWC, "registrations_r6.mjs", "registrations_r7.mjs", [], optional=GEN + NAMES)
convert(NEWC, "run_r6.ps1", "run_r7.ps1", [
    ("if ($plan.release -ne 6 -or", "if ($plan.release -ne 7 -or"),
], optional=GEN + NAMES)
convert(NEWC, "supervise_r6.ps1", "supervise_r7.ps1", [
    ("'run_r6.ps1'", "'run_r7.ps1'"),
], optional=GEN + NAMES)

p = NEWC / "beta3_state.mjs"
s = p.read_text(encoding="utf8")
a = '''    commit: "100bed74c3adcfca4893ee8a7cab07a2c6166970", records: 64 },
];'''
assert a in s
s = s.replace(a, '''    commit: "100bed74c3adcfca4893ee8a7cab07a2c6166970", records: 64 },
  { id: 6, build: join(S, "museum-b3r6", "build"), manifest: join(S, "museum-b3r6-chain", "manifest.json"),
    manifestCid: "bafkreicvxbnvgmviaf36hg7to72eaysplvdpbil6nx2wwf3fvwrwdsvraa",
    rootCid: "bafybeictw6x4e4nmm3p3ufu6d324mgugt4auxus4yrxg4gckn2koxq3l24",
    commit: "2cdd78adbf16668ece4699b126800b55332ec503", records: 65 },
];''')
for a, b in [("release 6 is built on releases 1 to 5", "release 7 is built on releases 1 to 6"),
             ("checks that it holds exactly releases 1 to 5 as built and sent", "checks that it holds exactly releases 1 to 6 as built and sent"),
             ("S/museum-b3r4/build and S/museum-b3r5/build for releases 1 to 5)",
              "S/museum-b3r4/build, S/museum-b3r5/build and S/museum-b3r6/build for releases 1 to 6)"),
             ("the state build_rel6.py builds release 6 on", "the state build_rel7.py builds release 7 on")]:
    s = s.replace(a, b)
p.write_text(s, encoding="utf8")
print("done")
