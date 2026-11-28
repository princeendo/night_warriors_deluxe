# EXP-0066 | Training position-reset shortcut

- **Task:** TRN-003
- **Date:** 2026-11-28
- **Status:** REJECTED as a playable candidate
- **Confidence:** CONFIRMED for the shortcut and the repeated-reset defect
- **Input:** The US T-1208H source and Deluxe builder from EXP-0063.
  Validation uses US Enhanced, `CUT`, cart `none`, and Mednafen 1.32.1 with
  the two validated agent patches and volume 0.

## Hypothesis and controlled change

EXP-0065 found that round phase `0003` restores the fighters and returns
the same active Training match to play. The live round tick already reads
P1's held and newly pressed buttons. In Training, hold R and tap L to set
phase `0003` and let the native round task reach setup on the next frame.
The usual round intro plays. Each shoulder on its own should leave the
fight live, and ordinary VS should retain the stock code and ignore the
chord.

| Address | `MAIN.BIN` offset | Stock | Training | Purpose |
|---|---:|---|---|---|
| `0x0601FB20` | `0xDB20` | `8918` | `0009` | Make the active Training tick test held R. |
| `0x0601FB32` | `0xDB32` | `C810` | `C808` | Check newly pressed L (`0008`) with R held (`0080`). |
| `0x0601FB36` | `0xDB36` | `D31A901223D0` | `E003A2642C01` | Set the phase word through r12 and branch to the stock round-task epilogue. |

The words are applied in RAM only on Training entry. The on-disc `MAIN.BIN`
clock and round tick retain their stock bytes. Compared with EXP-0063, the
`TITLE.O` wrapper at `0x0600EA00` grows from 318 to 410 bytes (SHA-256
`17211b3a058989d81bc52bfea7e59fc47dbe3aef4d3bf8263e21d1a54e251b24`). Its entry
pointer at `TITLE.O` file offset `0x323C` changes from `0600EA5E` to
`0600EA7C`. See `solo_manifest.json` in the build for the generated ranges.

## Reproduction

The Training run starts cold with port 2 physically absent in the emulator
configuration. It selects Victor and Rikuo on P1, moves Victor, and checks
the single shoulders, the chord, and the subsequent return to phase 5.
It repeats the reset before testing the clock and the title exit. The VS
control uses both pads, tries the same chord, and checks the stock timer.
For the time-over trial, the driver advances the visible timer counter to
one in RAM and checks the following native timeout and next-round writers.

```zsh
exp=research/experiments/EXP-0066
out=build/exp0066_reset
./invenv.sh python "$exp/build_reset.py" "$out"
cue="$out/Night Warriors - Darkstalkers' Revenge (USA).cue"
./invenv.sh python "$exp/check_reset.py" "$cue" local/exp0066/solo
./invenv.sh python "$exp/check_reset.py" "$cue" local/exp0066/ordinary --ordinary-vs
./invenv.sh python -m tools.disc.iso9660 --check "$out/Night Warriors - Darkstalkers' Revenge (USA) (Track 1).bin"
```

The sector check read 209,924 Mode 1 sectors with zero sync, mode, or
address errors.

| Output | SHA-256 |
|---|---|
| Track 1 | `a6d21b9cfe29f3eb0cd2162861a89a578422bf3a060e62a9a2878a22a979a285` |
| Track 2 | `271844bfb734ab4fd322bc753bfad63b8a6e31d7d24272d52b5d10989065cdbb` |
| CUE | `203a53dff34c4adea6a709c822fa485d4325a4bd63aa6b0ea03f1ed7a141fbb2` |

## Observations from the solo trial

The single shoulders did not retrigger round setup. Both chords executed
each position writer once, with no KO and the same fighters. The clock held
`0063` from frames 6,453 to 6,873. The title exit restored the three reset
patches along with the clock, pad, and combat words.

The first reset's arena rendered correctly. The second reset restored the
fighters and HUD but left a persistent bright green region in the waterfall
background. `second-reset/after-chord.png` shows Victor kicking Rikuo as the
request is processed, while the waterfall still looks normal. The green
region appears in `second-reset/after-round-intro.png` and persists through
`clock-end.png`. That defect prevents use as a candidate.

| Capture under `local/exp0066/solo` | SHA-256 |
|---|---|
| `first-reset/before-chord.png` | `3e6bb15aed269d0042515dac18b83ff08717253ab5809c1e185968334d12e640` |
| `first-reset/after-round-intro.png` | `e63837299e42e05901e6fc00529687ee4ca946d0d90fe577ce031b8b7b1b4202` |
| `second-reset/after-round-intro.png` | `5912862ef5f349d70dcb590b923266069a632947993603139b9a6130ce7db46e` |
| `clock-end.png` | `1a01382bfdeb8cec2b5185911e50ce9a7eed9f00eceb79fef959f6f45b84629a` |
| `after-exit.png` | `06c7920bcd0db64c237b62b797c8c5f542957992c217c6517450032c7c9426c5` |

## Ordinary VS control

The stock code words stayed installed, both controllers worked separately,
and the chord did not run the position writers. The timer went from 87 to
77 in 420 frames. In the near-expiry control there was one native timeout
event at `0x0601A2FC`, then one invocation of each position writer and a
return to active play. `TIME OVER` is visible in the control capture.

| Capture under `local/exp0066/ordinary` | SHA-256 |
|---|---|
| `time-over.png` | `ddd342a24c48f12b6a0f305501db68a15439d5a35fa3e818e2ee292f44c07f05` |
| `next-round.png` | `d4d6337d695df3f1657b645ccc73ca737e7d4af122206c58744d0aa60dd58217` |

The active-phase shortcut is workable. Reentry directly into phase 3 was
insufficient to preserve the tested stage over repeated resets. The next
experiment compares the equivalent request for stock phase 2.
