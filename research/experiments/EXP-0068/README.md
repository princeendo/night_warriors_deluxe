# EXP-0068: Training controller-disconnect pause

- **Task:** TRN-004
- **Date:** 2026-11-29
- **Status:** DONE
- **Confidence:** CONFIRMED for the tested Mednafen paths

## Observation

Colin reported that a Training match on the Satiator starts paused and pauses
again after he resumes. Track 1 on the mounted card matched EXP-0067.
Training uses the stock VS player flags and the EXP-0062 pad hook supplies a
logical P2. The US pause routine checks whether both human slots have a pad
(D-016). The earlier EXP-0067 one-pad replay sampled `03` in the presence
mask during the fight.

## Hypothesis and prediction

If a fight poll sees a pad missing despite Training using one controller,
the stock check can pause the match. If the mask reads as complete long
enough for Start to resume, the next missing-pad poll can pause it again.
Reporting zero from the missing-pad branch during Training should keep the
fight active under the same input, with Start still able to toggle pause.
Ordinary VS should still pause if it sees a missing controller.

## Controlled change

| Site | EXP-0067 | EXP-0068 | Purpose |
| --- | --- | --- | --- |
| `MAIN.BIN` `0xB4BE`, RAM `0x0601D4BE` | `E401` (`mov #1,r4`) | `E400` (`mov #0,r4`) in Training RAM | Report zero to the two missing-pad tests. Keep the P1 and P2 Start checks and region flag. |
| `TITLE.O` `0x3234`, RAM `0x06004234` | `D301432B000900090600EA7C` | `D301432B000900090600EA82` | Point to the relocated wrapper entry. |
| `TITLE.O` `0xDA00`, RAM `0x0600EA00` | 410-byte wrapper, SHA-256 `492de7c9765bc4b78f3e42aafa70e8109ba1579f4cda4ff89cd0f287ba7f0d1a` | 430-byte wrapper, SHA-256 `d3458ee81468e7d7f889db47aabca66ee2498f853977252a82455b04019669ec` | Write the extra word on Training entry and restore it on title initialization. |

The emitted `solo_manifest.json` gives the wrapper addresses and title
detours. `TITLE.O` is the only game file changed from EXP-0067. `MAIN.BIN`
contains `E401` on both images. The wrapper stores the patch target and
the stock and Training words at `0x0600EB60`, `0x0600EB86`, and `0x0600EBAA`.

## Inputs and environment

- US T-1208H V1.001, 1996-02-28. The retail Track 1 SHA-256 is
  `d0960087520ff305a919dba3b4921edecb5c02d593c73143e0cb9f872c9970da`.
  [Source manifest](../../../references/saturn_us/README.md).
- EXP-0067 control Track 1 SHA-256
  `e3bdb53df4ef08a5ea4fe6c9e2e3de72f7c1c8ec74cba29a3b46b67481834ee3`.
  `local/exp0067/solo/fight.mc0` is its Victor/Rikuo fight checkpoint,
  2,726,118 bytes, SHA-256
  `fbd39d23a464028f0b1856d81e9cd023bc4cb0af839d697509fbf474cf3180ba`.
- Agent Mednafen 1.32.1, SHA-256
  `7040f6fece428a8a3a8d1e2f1f48e992ec15f2f9dd6267354e30fab377dc4cdd`.
  US Enhanced, `CUT`, no cart, `ss.dbg_cem full`, volume 0.

## Procedure

`check_pause.py` writes `01` (P2 missing) or `02` (P1 missing) to
`0x06076ABE` on entry to the pause routine at `0x0601D474` for eight
frames. This models the mask reaching the check and keeps the pad input
words available. It verifies execution of the missing-pad branch at
`0x0601D4BE`, counts toggles at `0x0601D500`, and samples the pause flag
at `0x0609025F`. In the control, the script stops forcing the mask before
tapping Start to resume, then forces the same missing P2 mask again.

## Actual result

The original Training build toggled pause once in each missing-pad window.
With P2 missing, the flag read `01`. After polling restored the mask, a
Start press brought it to `00`. Losing P2 again returned it to `01`.
Losing P1 after a second resume also toggled pause. The screenshots show
the in-game `PAUSE` overlay and the resumed fight.

The patched image cold-booted with P2 set to `none`. One controller
selected Victor and Rikuo, then moved Victor while Rikuo stayed idle. The
missing-pad branch ran during all three injected windows, but recorded
zero automatic pause toggles. P1 Start toggled the flag `00 → 01 → 00` on
successive presses between those windows. The reset chord ran each
position writer once and returned to live phase `0005` with the same
fighters and stage. The title restored the stock pause word and the other
Training rules on exit. The cold boot selected a different stage from the
original checkpoint.

Two-pad ordinary VS on the candidate used `E401` in RAM. It paused once
in each missing-pad window and responded to manual resume after the mask
was restored.

| Capture under `local/exp0068` | Bytes | SHA-256 |
| --- | ---: | --- |
| `control/missing-p2-again.png` (automatic PAUSE) | 22662 | `df781c0297c0d3c0be39807eccbe84f8100fbfb436522e4338fcee5784ea46c1` |
| `control/after-start.png` (resumed) | 26801 | `7a83b3abe866e3b4bf87caa79c1f97b9c2a9ad96e0257f281e3042b1ce0b3ea3` |
| `training/missing-p2-again.png` (active fight) | 26757 | `a43d3ad38a178c434eed330d2357cdff27d555348dd62a044d9d402ed7235a0c` |
| `training/after-start.png` (manual PAUSE) | 23471 | `7c3e460361efb783ea986ee59426bd5a935d0c71307b1ca2829b1b3df4376cea` |

The sector check passed all 209,924 Mode 1 sectors with zero sync, mode,
or address errors. Source hashes still match the retail manifest.

| Candidate output | Bytes | SHA-256 |
| --- | ---: | --- |
| Track 1 | 493741248 | `f26edccbe3b14e628f2155061c13e22810cc1757611d8a9600b7ce30dd92688e` |
| Track 2 | 1766352 | `271844bfb734ab4fd322bc753bfad63b8a6e31d7d24272d52b5d10989065cdbb` |
| CUE | 281 | `203a53dff34c4adea6a709c822fa485d4325a4bd63aa6b0ea03f1ed7a141fbb2` |

The Satiator card holds the three candidate files under `NWD-TRAIN-FIX`.
All three hashes matched the build manifest after the copy. The original
menu entry still has the EXP-0067 Track 1 hash. Colin reported that the
pause loop was fixed on the Saturn with the Satiator on 2026-11-29.

## Conclusion

In the tested US Enhanced build, Training can keep its manual Start pause
with controller-disconnect auto-pause disabled. The tested VS control
retains the stock behavior.

## Uncertainty

The injected mask reproduces the reported sequence. The console check
verified the symptom was resolved. Controller-presence bits were not
measured on the physical Saturn.

## Reproduction

```zsh
exp=research/experiments/EXP-0068
old="build/exp0067_clean_reset/Night Warriors - Darkstalkers' Revenge (USA).cue"
out=build/exp0068_training_pause
cue="$out/Night Warriors - Darkstalkers' Revenge (USA).cue"
./invenv.sh python "$exp/build_pause_fix.py" "$out"
./invenv.sh python "$exp/check_pause.py" "$old" local/exp0068/control \
  --original-state local/exp0067/solo/fight.mc0
./invenv.sh python "$exp/check_pause.py" "$cue" local/exp0068/training
./invenv.sh python "$exp/check_pause.py" "$cue" local/exp0068/ordinary --ordinary-vs
./invenv.sh python -m tools.disc.iso9660 --check "$out/Night Warriors - Darkstalkers' Revenge (USA) (Track 1).bin"
```
