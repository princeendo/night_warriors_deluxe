# EXP-0070: Play the arcade Pyron cue through the Saturn streamer

Task: BGM-002
Status: DONE
Confidence: CONFIRMED for the paired US-based Deluxe attract replay and the
untimed Training loop in Mednafen. SUPPORTED for the measured CPS-II repeat
period.

## Observation and hypothesis

EXP-0069 showed that the Saturn sound driver plays an alternate stereo PCM
payload on stage index 11. The Hunter table at `0x0605D552` has cue `0x13`
at index 11. This experiment tests whether the corresponding isolated
CPS-II Pyron stage cue can play in that stock stream, including its repeat.

## Inputs and preparation

- Arcade: official US CPS-II revision `nwarru` 950406 with `nwarr` and
  `qsound`, audited in
  [REF-001](../../../references/arcade_cps2/README.md#source-identities).
  Homebrew MAME 0.289, `-video none -sound none -nothrottle`, with
  48 kHz stereo PCM WAV output in the service test.
- Saturn: US T-1208H V1.001. The EXP-0061 and EXP-0067 control images, exact
  hashes, and reproduction steps are in their
  [combat selection](../EXP-0061/README.md) and
  [Training reset](../EXP-0067/README.md) records. Stock game files S130
  and S131 on both controls match retail. Both trial images use
  Mednafen 1.32.1 with the validated agent interface, no cart, muted
  output, and a 48 kHz stereo recording.
- Attract replay: the [EXP-0069 pre-music checkpoint](../EXP-0069/README.md).
  Both trials write `00` to the BGM byte `0x06080A26` when execution
  reaches `0x0603AA04` so the test takes the Hunter branch.
- Long playback: EXP-0067 `local/exp0067/solo/fight.mc0`, 2,726,118 bytes,
  SHA-256 `fbd39d23a464028f0b1856d81e9cd023bc4cb0af839d697509fbf474cf3180ba`.
  For this playback test only, the stage's Hunter table entry is changed to
  `0013` in RAM. The existing Training reset chord makes the match load the
  selected cue. The arena and the untimed clock are kept.

## Identify and pack the arcade cue

In a Pyron mirror with the Hellstorm stage visible, the arcade main CPU
writes `0x13` to the low byte of QSound shared RAM at `0x618002` in
frame 1925, before the round announcement. Capcom's Sound & Voice Test
at code `0013` writes the same value when played in isolation. The
[MAME CPS-II driver](https://github.com/mamedev/mame/blob/mame0289/src/mame/capcom/cps2.cpp#L1190-L1196)
defines the shared RAM address range.

The service-menu recording starts before the button press and contains
multiple repeats. On its left channel, compare the RMS amplitude of short
windows throughout the song. A 10 ms envelope gives a repeat near 53.58 s
across the 8–18, 18–28, 30–45, and 48–67 s windows. Refining to 1 ms
windows after 7 s gives a repeat near 53.584 s. This measures the audible
repeat period from the capture. The precise game-driver loop entry remains
untraced.

The selected trim starts at recording frame 0. Its loop starts at frame
368640 (7.680 s, in the repeating part) and ends at frame 2940672
(61.264 s). `pack_cue.py` linearly resamples the intro and loop to the
exact stereo frame counts in the stock files. The packed loop plays in
about 53.763 s at the observed Saturn pitch (`0x79CE`). Keeping the original
extents stretches the prototype loop by about 0.33%.

## Controlled change

Only the payloads of `S130.BIN;1` and `S131.BIN;1` differ from the respective
control images. The patch keeps the ISO directory and extent order intact,
and regenerates Mode 1 EDC/ECC. Expect the replacement sample blocks in
the stock stream buffer, matching sound commands during the attract replay,
and a stream offset returning to the start of S131 during sustained play.

| File, offset and size | Original first 16 bytes | Replacement first 16 bytes |
| --- | --- | --- |
| S130, offset 0, 983040 bytes, LSN 64614–65093 | `ffff0000ffff00000000000000000000` | `00000000000000000000000000000000` |
| S131, offset 0, 6881280 bytes, LSN 65094–68453 | `fed0fede012d029a031d033d02440186` | `fd4ffd99fa97fbf2fe26fb9dfb7cfbe2` |

| Payload | Original SHA-256 | Replacement SHA-256 |
| --- | --- | --- |
| S130 | `aac8ac648fd8c7604d1c473a64c7b25067b86b76f9acf3e563f51ab654934c6e` | `0baef56ac785ee49a0350e775aba8459f5c6f4752434c86275346b831744bd17` |
| S131 | `904a89fb6860e1debaabbf882c21fa2dc12e81e1e733f1ae8c95e73d5ea23512` | `f7e277059d3420051deb60f4ce8db9cae712c6e5c1be8a5f13ccf22ebaf32a96` |

## Actual result

The attract replay requests Hunter cue `0x13` in frame 263 and loads the
replacement intro. All eight 4 KiB SCSP buffer blocks at frame 606 match
the packed arcade intro. Every other SCSP byte agrees with the control at
that checkpoint. The in-fight screenshots show the same game state
with a difference in the background animation. The 449 decoded sound
commands match exactly, as does the post-fight screenshot. Both runs
issue the same stop and exit fade commands.

In untimed Training, the cue starts at frame 422 after the reset.
The eight SCSP buffer blocks matched the expected loop payload at all
three checks. The file offsets advance and then wrap, the fight stays
in active phase `0005`, and the stage ID is constant.

| Check | Frame | Matched S131 block offsets |
| --- | ---: | --- |
| Mid-loop | 2113 | 2588672–2617344 |
| Before wrap | 3513 | 5578752–5607424 |
| After wrap | 4613 | 1048576–1077248 |

| Evidence under `local/exp0070/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `mirror-2280.png` | 34030 | `452afc0d50055c702aa127f6ba83351717960a8e92238bb4cbe34ceb76fc6c48` |
| `render-995.png` | 2849 | `b701a24faaa593ba03d3c553c02fd42eb6514e095b7b86bedf61b80d9e276d9f` |
| `pyron-service.wav` | 25754924 | `906814e7844bfdbd791e746980026173c298cca5b336902be364b81dc76e1738` |
| `paired-hunter/sound.wav` | 9008448 | `677a69b44f03042cf837acf5cbb157b7595da308e636b3bd571aa5f7a3872d26` |
| `paired-arcade/sound.wav` | 9008448 | `ba41163e89ba989757d985eb88b8335f820c2d52e9b59db8ae44954c2a48ee42` |
| `wrap/after-wrap.png` | 27301 | `00481cbea5048893f388800d17e6b8fb4d4387f77215a8d7332b208652ba4522` |
| `wrap/after-wrap-stream.bin` | 32768 | `85e75378e28e147f3483b69b91f6f0bc00db70ca8075f8f31315e33d55d7531b` |

Both output images pass the Mode 1 sector and asset hash checks. Each has
exactly 3,840 changed Track 1 sectors. Track 2 and the CUE match the US retail.

| Output Track 1 | SHA-256 |
| --- | --- |
| `build/exp0070_arcade_pyron` (EXP-0061 base) | `49e948c1b3eb31b0b3cdae04d73d1295d5fe41a2474211612975a2bbe5018f73` |
| `build/exp0070_arcade_pyron_wrap` (EXP-0067 base) | `f436ced98e123de9d661655ae97657cb72b2c40fd3d99cc944dc77c968088230` |

## Conclusion and uncertainty

The mapped CPS-II cue plays and repeats through the native Saturn PCM
driver. The replay preserves the sound command stream for the rest of
the game. This is a single-cue replacement prototype. The intro/loop trim
and 0.33% duration adjustment are provisional. Seam quality on hardware,
coexistence of two payloads, the saved option, and other stages remain open.

## Reproduction

```zsh
exp="$PWD/research/experiments/EXP-0070"
roms="$PWD/local/ref001/roms"
export NWD_BGM_OUT="$PWD/local/exp0070/repro"
mkdir -p "$NWD_BGM_OUT"
(
  cd "$NWD_BGM_OUT"
  NWD_BGM_TRIAL=mirror mame nwarru -rompath "$roms" -noreadconfig \
    -video none -sound none -nothrottle -seconds_to_run 39 -autoboot_delay 0 \
    -autoboot_script "$exp/arcade_cue.lua" -cfg_directory cfg \
    -nvram_directory nvram -snapshot_directory . > mirror.log
  NWD_BGM_TRIAL=service mame nwarru -rompath "$roms" -noreadconfig \
    -video none -sound none -nothrottle -samplerate 48000 -seconds_to_run 155 \
    -autoboot_delay 0 -autoboot_script "$exp/arcade_cue.lua" -cfg_directory cfg \
    -nvram_directory nvram -snapshot_directory . > service.log
)
./invenv.sh python "$exp/pack_cue.py" "$NWD_BGM_OUT/pyron-service.wav" \
  "$NWD_BGM_OUT/hunter-cue" --loop-start 368640 --loop-end 2940672
```

The tracked MAME script reproduced the match cue and the exact original WAV
hash. For each Saturn build, stage the three BIN/CUE components of the
verified base as in [EXP-0069](../EXP-0069/README.md#reproduction). Include
the corresponding base hashes in the manifest as whitespace-delimited
tokens. Apply the two generated assets together.

```zsh
disc="Night Warriors - Darkstalkers' Revenge (USA)"
cap=research/experiments/EXP-0069/capture.py
state=local/exp0069/live/before.mc0
out=build/exp0070_arcade_pyron
wrap=build/exp0070_arcade_pyron_wrap
assets="$NWD_BGM_OUT/hunter-cue"
for candidate in "$out" "$wrap"; do
  if [[ "$candidate" == "$out" ]]; then
    src=local/exp0069/probe-source
    manifest=local/exp0069/probe-source-hashes.md
  else
    src=local/exp0070/wrap-source
    manifest=research/experiments/EXP-0067/README.md
  fi
  ./invenv.sh python -m tools.disc.patch_image --source-dir "$src" \
    --manifest "$manifest" --track "$disc (Track 1).bin" \
    --file 'S130.BIN;1' --data "$assets/S130.BIN" \
    --file 'S131.BIN;1' --data "$assets/S131.BIN" --out-dir "$candidate"
  ./invenv.sh python -m tools.disc.iso9660 --check "$candidate/$disc (Track 1).bin"
done
./invenv.sh python "$cap" "$out/$disc.cue" "$state" \
  "$NWD_BGM_OUT/paired-arcade" 600 2200 --hunter
./invenv.sh python "$cap" "build/exp0061_training/$disc.cue" "$state" \
  "$NWD_BGM_OUT/paired-hunter" 600 2200 --hunter
./invenv.sh python "$exp/check_wrap.py" "$wrap/$disc.cue" \
  local/exp0067/solo/fight.mc0 "$assets/S131.BIN" "$NWD_BGM_OUT/wrap"
```

Decode the `agent/events.log` files for both paired captures with
`research/experiments/EXP-0044/cmds.py` and compare with `cmp`.
