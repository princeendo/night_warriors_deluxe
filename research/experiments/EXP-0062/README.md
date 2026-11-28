# EXP-0062: Enter Training and choose both fighters with one controller

Task: TRN-003

Status: DONE

Confidence: CONFIRMED for cart-free Mednafen and the tested matchup.

## Observation

EXP-0061 selected the combat hooks through a debugger request and then
used the stock two-pad VS interface. The stock title only permits the VS
cursor with both gamepads present. The fourth row can use the existing
listen-for-Start path and request the tested combat mode.

## Stock selection trace

Load `local/exp0061/check/title.mc0` on `build/exp0061_training`. In the
first exploratory run an early P2 Start confirmed the default fighter.
In the sequential trace, P1 finished before any P2 input. P2 could move
from Donovan to Rikuo with Left and confirm with A. No P2 Start was needed
in that replay. The P1 selector has speed, fighter and mode phases. P2
starts in its fighter phase and then confirms mode. Both advance to the
VS stage screen through the existing engine.

| Checkpoint | P1 phase at `060809BA` | P2 phase at `060809BC` | P1 / P2 fighter ID |
| --- | ---: | ---: | --- |
| Initial VS screen | `01` | `03` | `0D / 0E` |
| P1 speed confirmed | `03` | `03` | `0D / 0E` |
| P1 Victor selected | `05` | `03` | `03 / 0E` |
| P1 mode confirmed | `08` | `03` | `03 / 0E` |
| P2 moves to Rikuo | `08` | `03` | `03 / 09` |
| P2 confirms Rikuo | `08` | `05` | `03 / 09` |
| P2 mode confirmed | `08` | `08` | `03 / 09` |

The EXP-0061 live fight checkpoint also has `08 / 08` in the two
selection phase bytes. The EXP-0006-validated WRAM-H extractor read the
words in bus order. EXP-0062's stock trace used live agent reads.

## Hypothesis and prediction

After accepting the new Training row, supply a logical P2 presence bit.
When P1's selector has reached `08` and P2's selector has yet to reach
`08`, copy the P1 held and newly pressed words into the P2 pad slot.
One working controller should pick Victor and Rikuo and advance to a
cart-free fight. Walking Victor after the fight starts should leave
Rikuo's position unchanged. Ordinary VS should retain independent pads.

## Controlled change

`build_solo.py` adds `TRAINING` as row 3 below `OPTION`. Pressing P1 Start
on it routes to the same accepted VS path and arms the EXP-0061 request.
The title installs the new mode-only pad hook with the existing combat
words. The hook runs at `MAIN.BIN`'s post-input tail call and occupies the
last 52 bytes of the executable padding used in EXP-0052. Its initial
branch bypasses input changes. The Training variant uses a NOP there.
The title task restores that branch along with the other stock words.

## Inputs and binary changes

The builder starts with the untouched US T-1208H components listed in
[the source inventory](../../../references/saturn_us/README.md) and
reuses the Deluxe title and Training builders from EXP-0053 and EXP-0061.
`build/exp0062_solo` Track 1, 493,741,248 bytes, has SHA-256
`c44842266453801d0296605b30a8f52cb346eef5154df304527008be9a6ee463`.
The sector check covered 209,924 sectors with zero sync, mode, or address
errors. `TITLE.O` is 56,598 bytes (SHA-256 `596f8699da8bb2b9850ad139d186cf111947017767357bca5893fd5cd8ca4f63`).
`MAIN.BIN` remains 374,544 bytes (SHA-256 `979c4e30ef40d4715a900a92bf90ddb95538c0792e5f5c5cda123bbb31dce15d`).
`solo_manifest.json` records the complete emitted addresses and bytes.

| Location | Original | Trial |
| --- | --- | --- |
| `TITLE.O` `0x06004830` | `2FE6 2FD6 2FC6 2FB6 4F22 BDF2` | `D301 432B 0009 0009 0600 EC34`, four-row renderer |
| `TITLE.O` `0x06005126` | `6053 8800 8905 8801 8903` | `D301 432B 0009 0600 EC00`, confirm dispatch |
| `TITLE.O` `0x06005262` | `E002` | `E003`, last row |
| `TITLE.O` extension at `0x0600EC00` | Padding after the combat wrapper | 278 bytes, SHA-256 `aebeeb79ab4192f449b324f5c0d407c8ea2d8d972855b7cdac601003b3b343c1` |
| `TITLE.O` `0x0600EA00` | EXP-0061 wrapper of 258 bytes | 278 bytes with the pad toggle, SHA-256 `9124d5db1096c11aadb2a13a8ced0e2ca17e18d2169c38937a58fd1e031a1e62` |
| `TITLE.O` `0x06004234` | EXP-0061 target `0600EA4C` | `0600EA52`, due to the extra word in the restore table and instructions |
| `MAIN.BIN` `0x06013D10` | `06016FF4` | `06045684`, post-pad tail detour |
| `MAIN.BIN` `0x06045684` | 52 zero bytes | `d109a00d8418cb028018d208602088088b068422880889036011811285118113d303432b0009000906076ab6060809ba06016ff4` |
| Pad toggle `0x06045686` in RAM | `A00D` | `0009` during Training |

## Actual result

The Training test cold-booted in Mednafen 1.32.1 with two agent patches,
volume 0, no cart, and `ss.input.port2 none`. No character ID or mode
request was written by the test driver. It sent P1 button presses through
the same pad writer used in the prior experiments. The physical presence
mask was `01` at the title. P1 Down skipped the inaccessible ordinary VS
entry, then reached Training. Start installed the combat hooks and the
logical P2 mask became `03`.

P1 chose Victor (`03`), finished his mode screen, and then moved the
other cursor from Donovan to Rikuo (`09`). P1 confirmed Rikuo and Rikuo's
mode, then the game advanced to the stock stage screen. Both fighters
loaded with their reduced animation slots (`10 16`), and the selection
bytes remained `08 / 08`. P1 Right then changed Victor's position while
Rikuo's four-byte X position at `0x06077034` stayed identical. The boards
show a live fight and a ticking stock clock.

The ordinary VS control cold-booted the same image with two gamepads.
The pad gate was `A00D` and the combat words were stock. Moving P1 after
his mode confirmation left Donovan highlighted on P2. P2's own Left then
selected Rikuo. Both reached the fight with the same `10 16` asset slots.

The paused solo fight fixture `local/exp0062/solo/fight.mc0` has 2,726,148
bytes and SHA-256
`df3665b571d560d5920a1367842816b84c8deda167d84bc502a534d8eb17defd`.

| Capture under `local/exp0062/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `solo/training-row.png` | 14,878 | `ed87c8de6ef567124ec21aca922aa9f469047001c6000b89fa7e735d3bb7b844` |
| `solo/p1-victor.png` | 23,783 | `4b8601bf4e18c5d68cbe2ddc892043d9b023b12a36f5f914000e266b216508c3` |
| `solo/p2-rikuo.png` | 22,915 | `b848de40c1565f6092715fe19cdf5fb655ce15b4a55f9294bb9f9241ab3a2d63` |
| `solo/fight.png` | 26,662 | `4c886138f9435dab2a40b6f8362ea569473b142c7e94cb4b60e9f092a0d13f1d` |
| `solo/p1-moved.png` | 27,895 | `c5aebacc242262df984a2a3d2876c94b78e22994bf60b4ab5553122e22ba2e0f` |
| `ordinary/fight.png` | 33,543 | `12753cd20aaa01f29ce17ed36eca1378839a7edc1317f4f7fa86843657bdf670` |

## Conclusion and open checks

Training opens from the title and supports consecutive fighter picks
on one physical port in the emulator. The same build still supports
independent controllers in ordinary VS. Untimed practice, position
reset, and the new build's return-to-title check are follow-ups. The
training fixture ran with port 2 disconnected. With a controller there,
this patch passes its input through outside the solo selection handoff.

## Reproduction

Run from the repository root. Use new output directories for replays.

```bash
experiment=research/experiments/EXP-0062
base="build/exp0061_training/Night Warriors - Darkstalkers' Revenge (USA).cue"
./invenv.sh python "$experiment/trace_select.py" "$base" \
  local/exp0061/check/title.mc0 local/exp0062/sequential
./invenv.sh python "$experiment/build_solo.py" build/exp0062_solo
cue="build/exp0062_solo/Night Warriors - Darkstalkers' Revenge (USA).cue"
./invenv.sh python "$experiment/check_solo.py" "$cue" local/exp0062/solo
./invenv.sh python "$experiment/check_solo.py" "$cue" local/exp0062/ordinary --ordinary-vs
./invenv.sh python -m tools.disc.iso9660 --check \
  "build/exp0062_solo/Night Warriors - Darkstalkers' Revenge (USA) (Track 1).bin"
```
