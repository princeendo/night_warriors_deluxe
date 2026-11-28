# EXP-0064 | Stock round-start position writers

- **Task:** TRN-003
- **Date:** 2026-11-28
- **Status:** DONE
- **Confidence:** CONFIRMED for the observed stock transition
- **Input:** EXP-0061 Training experiment image, ordinary VS branch, US
  Enhanced, `CUT`, no cart, Demitri versus Victor. The saved checkpoint is
  `local/exp0061/check/off/vs.mc0` (SHA-256
  `bbab98b06d3c0345d73c20da5571c4d9736b1ea948d48aa3c111ad354b94f14d`).

## Observation and hypothesis

The stock KO control in EXP-0061 returned both fighters to their own sides
for round two. If one native routine positions both players, paired writes
to their X coordinates should appear at the transition, distinct from the
repeated movement and collision writes during the preceding fight.

## Procedure

Reuse the ordinary VS checkpoint on the same image. Give Victor one vitality
as in the previous controlled KO, walk Demitri right and replay the chain.
Log writes to `0x06076C30..33` and `0x06077034..37` from the approach through
round two. No executable writes are made. Use the quiet Mednafen 1.32.1
agent home and inspect the executed instructions in the live RAM dump.

```zsh
exp=research/experiments/EXP-0064
cue="build/exp0061_training/Night Warriors - Darkstalkers' Revenge (USA).cue"
out=local/exp0064/confirmed
./invenv.sh python "$exp/trace_round_positions.py" "$cue" local/exp0061/check/off/vs.mc0 "$out"
./invenv.sh python -m tools.sh2.disasm "$out/live-main.bin" --base 0x06010000 --start 0x06021448 --end 0x06021482
```

The preliminary run sampled after 180 frames and was still at the win pose.
An additional 240 frames reached round two. The first sample's P1 X was
`022A0000`, and round two actually used `02280000`. Both place Demitri on the
left. The exact round-start positions follow the current camera origin.

## Results

In the long replay, the KO was set at frame 174. At frame 480 the two X
fields were cleared byte by byte by `0x06047AFC`. At frame 482, the instruction
at `0x0602145C` wrote `0x0228` into the upper word of P1 X. The following
instruction at `0x06021462` wrote `0x02D8` into the upper word of P2 X. Both
writes had return address `0x0601F98A`, matching the call to `0x06021448`
at `0x0601F986`.

The confirmation run reproduced the same pair, one frame earlier. It
reached `FIGHT` with KO bytes clear at frame 593. `round-two.png` SHA-256
is `2818898e2ce8357fe0f31dbaba113442fd120a5f1322536ce4422d83dfcbc956`.

The routine at `0x06021448` loads the current camera X word at `0x06083240`
and places P1 at X+104 and P2 at X+280. It sets both Y word positions from
`0x06083244` plus 40. It also changes per-fighter status fields. The caller
at `0x0601F954` performs other round initialization before the positioning
step. Read-only analysis puts that branch under the round dispatcher with
`0x06080864=0002` and `0x06080868=0003`.

The paired writers are confirmed for the observed stock round transition.
Whether an active Training fight can safely reenter the initialization
branch is a separate question.
