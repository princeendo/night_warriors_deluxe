# EXP-0063 | Untimed Training rounds

- **Task:** TRN-003
- **Date:** 2026-11-28
- **Status:** DONE
- **Confidence:** CONFIRMED for the tested cart-free Mednafen path
- **Inputs:** Same US T-1208H source, edition patches, and emulator as
[EXP-0062](../EXP-0062/README.md). The EXP-0062 fight under `CUT`, with no cart
and port 2 disconnected, is the timed baseline. WRAM-H extraction was
validated in [D-006](../../../docs/discoveries.md).

## Observation and hypothesis

EXP-0062 showed a normal countdown in the Training fight. Its checkpoint had
`0161` at `0x06080976` and `01` at `0x06080A21`. The stock round initializer and
the countdown tick each read the Time Limit option at `0x06080A21`.

If Training follows both stock branches for Time Limit Off, the fight will
remain live with the native untimed clock. The applied Time Limit option will
remain On, and an ordinary VS bout on the same image should count down.

## Controlled change

Add two instruction words to the table of Training-only writes. The on-disc
`MAIN.BIN` has the stock clock words. The existing title wrapper applies the
two changes on Training entry and restores the stock words when the title
task initializes again. File offsets below are within `MAIN.BIN`, based at
`0x06012000`. `solo_manifest.json` records the emitted `TITLE.O` changes,
including the wrapper and start-call detour.

| Address | File offset | Stock | Training | Purpose |
|---|---:|---|---|---|
| `0x0601A1F8` | `0x81F8` | `6030` | `E000` | Read as Off for clock initialization and HUD setup. |
| `0x0601A27A` | `0x827A` | `6020` | `E000` | Read as Off for the countdown tick. |

Compared with EXP-0062, only `TITLE.O` changes on disc. The wrapper grows
from 278 to 318 bytes at `0x0600EA00` (SHA-256
`c23dd0bb79b53ec37be64eb2ac13d9b40a5774371c1023c8627dcd39ca214bc1`). The
start detour's destination at `TITLE.O` offset `0x323C` changes from
`0600EA52` to `0600EA5E`. The title task entry at offset `0x1C` remains
`0000DA04`.

## Reproduction

Run these from the repository root with fresh output directories. The replay
uses Mednafen 1.32.1 with the two validated agent patches, volume 0, and a
separate private home for each run. The agent injects controller buttons.
It records both clocks 420 emulated frames apart with the applied Time Limit
option set to `01`. The solo trial also uses the stock A+B+C+Start soft-reset
chord and checks that the title restores the ordinary code words and the real
pad mask. That chord runs through the stock opening before the title.

```zsh
exp=research/experiments/EXP-0063
out=build/exp0063_untimed
./invenv.sh python "$exp/build_untimed.py" "$out"
cue="$out/Night Warriors - Darkstalkers' Revenge (USA).cue"
./invenv.sh python "$exp/check_untimed.py" "$cue" local/exp0063/solo
./invenv.sh python "$exp/check_untimed.py" "$cue" local/exp0063/ordinary --ordinary-vs
./invenv.sh python -m tools.disc.iso9660 --check "$out/Night Warriors - Darkstalkers' Revenge (USA) (Track 1).bin"
```

The image contains 209,924 Mode 1 sectors with zero sync, mode, or address
errors. The two tracks and CUE are local generated files.

| Output | SHA-256 |
|---|---|
| Track 1 | `712722adf04d429b1431132277207e5afd35e945cd7fd21e9597487e1f52b2d2` |
| Track 2 | `271844bfb734ab4fd322bc753bfad63b8a6e31d7d24272d52b5d10989065cdbb` |
| CUE | `203a53dff34c4adea6a709c822fa485d4325a4bd63aa6b0ea03f1ed7a141fbb2` |

## Actual result

The cold-boot solo run reached Victor versus Rikuo under `CUT`, with no cart
and port 2 disconnected. Both screenshots show the stock infinity symbol.
At frames 5,681 and 6,101 the clock bytes were `0063` (step disabled, initial
counter 99 in decimal), and the applied option stayed `01`. The test made no
writes to the clock counter or settings.

Holding A+B+C and pressing Start launched the stock soft reset. The title
task initialized again with both clock instructions, the port-2 toggle,
and the three Training combat patches restored to their stock values. The
pad mask returned to `01`, and the applied Time Limit option remained `01`.
`after-exit.png` shows the returned title.

The two-pad control cold-booted the same image and entered ordinary VS with
Victor versus Rikuo. The time-limit instructions held the stock words. Over
420 frames the clock went from `0160` to `0156` (96 to 86 on screen), while
the applied setting stayed `01`. The stock stage picker chose a different
stage in the two-pad trial.

Local visual evidence is under `local/exp0063`.

| File | SHA-256 |
|---|---|
| `solo/clock-start.png` | `48ac58b7436ede3537426bec9180c68e812551afb9e0912b179042358e88540a` |
| `solo/clock-end.png` | `b9914c1e567004bf78e925231a75815c1b5a8705450c3f206faa9d99d2fa0467` |
| `solo/after-exit.png` | `9a3f87134c6f3164bd80b8dd172b503beaf6e177996fb9cef721af4817b0b747` |
| `ordinary/clock-start.png` | `fc06b036179de84215626a64064a7644132be0443b04a662670330a076a578e2` |
| `ordinary/clock-end.png` | `29c567f4855b8f105e1c13bd57679fe2090fe0a052607011103d75656c9a179a` |

## Conclusion and remaining uncertainty

The two mode-scoped instruction changes give Training the stock untimed
clock and infinity symbol. Ordinary VS continued counting down with the
same applied option. The stock soft reset restored all Training patches on
the return to title. A position reset within the bout, broader move and
matchup coverage, and physical Saturn verification remain open.
