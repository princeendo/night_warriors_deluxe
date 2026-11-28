# EXP-0067 | Native cleanup before Training reset

- **Task:** TRN-003
- **Date:** 2026-11-28
- **Status:** DONE
- **Confidence:** CONFIRMED for the tested Mednafen paths
- **Input:** The same US T-1208H source and build path as EXP-0066, with
  validation in Mednafen 1.32.1, US Enhanced, `CUT`, no cart, volume 0.

## Hypothesis and one-word change

EXP-0066 placed the fighters twice, but the second reset left a green patch
in the waterfall background. A stock round normally reaches phase `0002`
before the setup in phase `0003`. That branch starts with `0x0603337A` and
runs the stock round-transition calls, including `0x0603060A` and
`0x0601C7DC`, before advancing. If the skipped transition caused the
defect, requesting phase `0002` should preserve the arena over two resets.

The chord is still hold R, tap L. Compared with EXP-0066, only the first
word of the reset payload changes, at `0x0601FB36` in RAM and `0xDB36` in
`MAIN.BIN`. Discs keep the original `D31A`. At Training
entry the new overlay installs `E002` in place of the previous `E003`.
The branch and the store `A264 2C01` are the same. The generated overlay
manifest captures the full payload and restore words. The wrapper at
`0x0600EA00` remains 410 bytes (SHA-256
`492de7c9765bc4b78f3e42aafa70e8109ba1579f4cda4ff89cd0f287ba7f0d1a`).

## Reproduction

```zsh
exp=research/experiments/EXP-0067
out=build/exp0067_clean_reset
./invenv.sh python "$exp/build_clean_reset.py" "$out"
cue="$out/Night Warriors - Darkstalkers' Revenge (USA).cue"
./invenv.sh python "$exp/check_clean_reset.py" "$cue" local/exp0067/solo
./invenv.sh python "$exp/check_clean_reset.py" "$cue" local/exp0067/ordinary --ordinary-vs
./invenv.sh python "$exp/check_clean_reset.py" "$cue" local/exp0067/victor-hold --hold-state local/exp0067/solo/fight.mc0
./invenv.sh python -m tools.disc.iso9660 --check "$out/Night Warriors - Darkstalkers' Revenge (USA) (Track 1).bin"
```

## One-pad result

The cold run selected Victor and Rikuo from the title with P1, moved Victor
while Rikuo stayed idle, and displayed infinity. The first trial's 330-frame
watch stopped at `NOW LOADING`, so it was repeated with a longer watch from
the same image's own fight checkpoint (`solo/fight.mc0`, SHA-256
`fbd39d23a464028f0b1856d81e9cd023bc4cb0af839d697509fbf474cf3180ba`).

On the repeat, neither shoulder alone repositioned the fighters. Both chords
advanced to phase 2, invoked both position writers once, and resumed with
the same IDs, stage word and untimed clock. The samples first observed
active phase 633 frames after each chord, about 11 seconds at 60 Hz, including
the stock load and round intro. The waterfall retained its
texture and continued changing color through the clock samples. The two
clock samples were `0063`, 420 frames apart, with Time Limit On.

```zsh
./invenv.sh python "$exp/check_clean_reset.py" "$cue" local/exp0067/solo-resume --reset-state local/exp0067/solo/fight.mc0
```

| Capture under `local/exp0067/solo-resume` | SHA-256 |
|---|---|
| `first-reset/after-round-intro.png` | `54c17342f9ca5a7b85d8153daea47f1ab2402025ddc50eb3d13fddfcd0647dbf` |
| `second-reset/after-round-intro.png` | `fea9df36f0076a9043348506d41f11ca7fa7446c1fe00ef484d59ce9bc7e34e2` |
| `clock-end.png` | `429c8c00dc9dc2da3fb07e49784a9d5b31eb739e36be3c98fbbe491dec181f7c` |
| `after-exit.png` | `06c7920bcd0db64c237b62b797c8c5f542957992c217c6517450032c7c9426c5` |

After both resets, holding A+B+C and tapping Start returned through the
opening. The title restored all tested clock, combat, pad, and reset
instructions. The physical pad mask and the applied Time Limit option were
both `01`.

## Ordinary VS control

A separate cold boot on the same image used both pads and ordinary VS. The
reset chord left the live phase in place, and the position writers stayed
quiet. The clock went from 87 to 77 over 420 frames with the stock words
and Time Limit On. In the near-expiry trial, the game showed `TIME OVER`,
ran each native position writer once, and returned to a live next round.

| Capture under `local/exp0067/ordinary` | SHA-256 |
|---|---|
| `time-over.png` | `ddd342a24c48f12b6a0f305501db68a15439d5a35fa3e818e2ee292f44c07f05` |
| `next-round.png` | `d4d6337d695df3f1657b645ccc73ca737e7d4af122206c58744d0aa60dd58217` |

## Additional hold coverage

A separate replay from the one-pad checkpoint gave Rikuo one vitality and
executed Victor's forward heavy-punch hold twice. The existing hold store at
`0x0602B8DC` ran 11 times and the Training recovery at `0x0602B8E6` ran seven
times. The KO bytes stayed `0000`, the clock stayed `63`, and Rikuo had one
vitality at the final sample. This extends the earlier Demitri/Victor result
to Victor attacking Rikuo. No additional KO branch was observed.

`local/exp0067/victor-hold/hit2-after-90.png` SHA-256 is
`ae4f8848398e23c0500f202d6de4917952c9e897f63626afe0bfe10d19e76996`.

## Conclusion and remaining uncertainty

The one-word change resolved the repeated-reset rendering defect in the
tested arena. The reset goes through stock loading and the round intro.
Physical Saturn timing and broader fighter and arena coverage remain open.

The sector check read 209,924 Mode 1 sectors with zero sync, mode, or
address errors.

| Output | SHA-256 |
|---|---|
| Track 1 | `e3bdb53df4ef08a5ea4fe6c9e2e3de72f7c1c8ec74cba29a3b46b67481834ee3` |
| Track 2 | `271844bfb734ab4fd322bc753bfad63b8a6e31d7d24272d52b5d10989065cdbb` |
| CUE | `203a53dff34c4adea6a709c822fa485d4325a4bd63aa6b0ea03f1ed7a141fbb2` |
