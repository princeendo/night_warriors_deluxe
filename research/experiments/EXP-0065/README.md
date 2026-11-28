# EXP-0065 | Reentering round setup during Training

- **Task:** TRN-003
- **Date:** 2026-11-28
- **Status:** DONE
- **Confidence:** CONFIRMED for Victor versus Rikuo in the tested checkpoint
- **Input:** EXP-0063 untimed Training image, US Enhanced, `CUT`, no cart,
  port 2 disconnected. Checkpoint `local/exp0063/solo/fight.mc0` SHA-256
  `b879877c155d82029b55add6459479322d13421b0bcc7b7a98bbf88e444bb829`.

## Hypothesis and method

EXP-0064 traced the stock round-start position writers back to the phase-3
branch at `0x0601F954`. From the same active Training checkpoint, move Victor
right for 56 frames, release, and set Rikuo's vitality word to 1. Compare
leaving `0x06080868` at `0005` with substituting `0003`. If that phase is
enough to reenter the stock setup, the two position writers should run
once, the fighters should move apart and the fight should resume without
a KO. This test changes one phase word and adds no permanent patch.

```zsh
exp=research/experiments/EXP-0065
cue="build/exp0063_untimed/Night Warriors - Darkstalkers' Revenge (USA).cue"
./invenv.sh python "$exp/probe_round_restart.py" "$cue" local/exp0063/solo/fight.mc0 local/exp0065/phase-three
```

## Result

Both trials began the comparison at `0005 / 0000 / 0000` across the three
round-work words starting at `0x06080868`. P1 and P2 had X coordinates
`02AF8000` and `02DC8000`. Rikuo had one vitality and the fight HUD showed
infinity. With no phase change, Rikuo still had one vitality after 332
frames and neither round-start position writer ran.

Changing `0x06080868` from `0005` to `0003` reached both writers that frame.
Two frames later, the phase was `0004`, both faces and the arena matched the
checkpoint, the X coordinates were `02288000` and `02D88000`, and Rikuo's
vitality was `0090`. After 332 frames, the phase was back to `0005`, the
KO bytes remained clear, and the untimed clock was `0063` again. The
restart showed the stock round intro and used the existing arena assets.

| Capture under `local/exp0065/phase-three` | SHA-256 |
|---|---|
| `control/after-332.png` | `c61bc8717e16c97f9ae0a26addae57339bc1b021252426503bc092a91a3b3e89` |
| `restart/after-332.png` | `25da43f9d93134fcccaaadf82c23fb12706a121d0ee6f36583c9796e5d7fd291` |

The result supports a Training-only input path that requests native setup.
An input chord, consecutive resets, and reset during an active move were
outside this single-word experiment.
