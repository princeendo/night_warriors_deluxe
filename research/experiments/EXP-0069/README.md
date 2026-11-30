# EXP-0069: Substitute a stereo PCM cue in one stage

Task: BGM-001
Status: DONE
Confidence: CONFIRMED for the tested US-based Deluxe attract fight in Mednafen.

## Observation and hypothesis

The US disc's sole audio track is silent (D-054). Large `S*.BIN` data-track
files resemble big-endian sampled audio. If the stage music is a native
file-backed PCM stream, replacing the active cue's loop payload at its
original extent should change only the music samples reaching the mixer.

## Inputs and preparation

- Retail source: US T-1208H V1.001, Track 1
  `d0960087520ff305a919dba3b4921edecb5c02d593c73143e0cb9f872c9970da`.
  See the [source inventory](../../../references/saturn_us/README.md).
- Control: EXP-0061, Track 1 (493,741,248 bytes)
  `922de53955e659fce19a6dff92e94e9d5932095f1e63dc66becfac48f7ba09fb`.
  It uses the stock PCM bytes at the same extents. The source CUE and
  Track 2 are unchanged on both images.
- Checkpoint: EXP-0061 `local/exp0061/check/title.mc0`, 1,714,627 bytes,
  SHA-256 `18b84573f7533df74bee2f1baaeaf4cabcde7c125480298460e87ccbdd76cf07`.
  After 1,600 frames, resume and save the pre-music checkpoint
  `local/exp0069/live/before.mc0`, 1,996,180 bytes,
  SHA-256 `4fdb5621f8caa7fd5a57a3638e467585b1e7bd3174f3fd3f55ddf425149a562b`.
- Agent Mednafen 1.32.1,
  SHA-256 `7040f6fece428a8a3a8d1e2f1f48e992ec15f2f9dd6267354e30fab377dc4cdd`.
  US Enhanced, `CUT`, no cartridge, volume 0, 48 kHz stereo WAV capture.

Tracing after the title replay showed that the Pyron/Bishamon attract fight
loads `ST12BG.BIN`. Capture from the pre-music checkpoint showed stage index
`0x000B` at `0x06080928` and `r4=0x54` at the cue loader `0x06039798` in
frame 263. The selector at `0x0603AA04` took its second table at
`0x0605D56E` (Classic branch). The loader generated both filenames at
`0x06039524` and took the two-file branch at `0x060398E0`. The CD command
words `1083 0e7c 0080 0bc0` select FAD 200316 and 3,008 sectors, the exact
combined extent of `S540.BIN` (320 sectors) and `S541.BIN` (2,688 sectors).
The CD trace reads CR1 from r3 at `0x0604ACAA` and CR2–CR4 from r0 at
`0x0604ACB2`, `0x0604ACB6` and `0x0604ACBC`.

## Controlled change and prediction

Replace the entire `S541.BIN;1` extent at Track 1 LSN 200486–203173 (file
offset `0x000000–0x53FFFF`, 5,505,024 bytes). The replacement repeats a
4 KiB block of 500 Hz samples and a 4 KiB block of 750 Hz samples, sized at
nominal 32 kHz, as signed big-endian 16-bit samples. Expect both frequencies
in the fight's capture, matching fight state and driver commands, and stock
audio before the replacement begins and after it stops.

| S541.BIN bytes | First 16 bytes | SHA-256 |
| --- | --- | --- |
| Original | `0000f950064bfc88f5c2f6b0feb2f618` | `3315b912cfe422dd03e22b8d331945059c6df189a1bd68f87fdcb6efdcdd94b5` |
| Diagnostic | `00000191031f04a5061f078b08e40a26` | `a8898699880cb9e78de49fb8a296f199b1e4179ddc3d051baa3c92e694c27956` |

The ISO directory, cue code, and the preceding `S540.BIN` extent are kept.
The [patch tool](../../../tools/disc/patch_image.py) regenerates Mode 1
EDC/ECC. The manifest shows exactly 2,688 changed sectors. The candidate
Track 1 hash is
`409ae85e07dc1442a2178a3db411d873d54c4a55292879fb22f123d211f0fb87`.
All 209,924 sector headers passed the Mode 1 check.

## Actual result

The two runs produced identical screenshots at emulator frames 606 and
2806. Frame 606 is during the attract fight. Frame 2806 is after the fight
exits. The 448 decoded sound-driver commands matched byte for byte,
including a stop at frame 2476 and the volume changes around the exit. At
frame 606 every differing SCSP RAM byte was in the PCM buffer
`0x78000–0x7FFFF`. The sound effect and voice bank bytes below it matched.

The driver issued PCM start command `85 00` with parameters
`80E0 7800 2000 79CE`. The Sega sound driver manual defines a stereo
16-bit stream flag, buffer base `0x78000`, `0x2000` samples per channel,
and pitch OCT −1 / FNS 462 (about 31,998 Hz). The unmodified loop bytes
matched 4 KiB reads of the two channel regions of that sound RAM buffer.
The diagnostic WAV establishes the disc order: **4 KiB right, then 4 KiB
left**, alternating. Each channel block holds 2,048 samples.

| WAV position | Stock L 500/750 Hz | Stock R 500/750 Hz | Probe L 500/750 Hz | Probe R 500/750 Hz |
| --- | --- | --- | --- | --- |
| 6 s | 45 / 149 | 29 / 185 | 45 / 149 | 29 / 185 |
| 15 s | 297 / 119 | 510 / 231 | 295 / 1689 | 1921 / 98 |
| 30 s | 289 / 43 | 256 / 22 | 38 / 1713 | 1729 / 1 |
| 43 s | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

| Evidence under `local/exp0069/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `paired-stock/sound.wav` | 9,008,448 | `31b7aa1c8ae75f934db8deb98dc55082de5d234086c3b982225efd23c44c21a6` |
| `paired-tone/sound.wav` | 9,008,448 | `4289b2781331f6b628518c2f0992d24d3b531c6170c3f94959e7a5181a63138f` |
| `paired-stock/f606.png`, `paired-tone/f606.png` | 29,152 | `da29bcdc1fdfa62b1256d649f3ef1b5afad324cbffdd0719384d0878ff5fd381` |

## Conclusion and uncertainty

The Saturn build can play a replacement stereo music payload over the
existing driver, from the regular data track, while issuing the same sound
effect and voice commands. The demonstration replaces the loop asset.
The attract fight ends before its first complete wrap. Loop seam,
Hunter-branch cue coverage, playback of actual QSound music, coexistence
of separate stock and arcade payloads, and physical hardware remain open.

## Reproduction

Rebuild the [EXP-0061 control](../EXP-0061/README.md#reproduction). Make a
source directory containing just symlinks to its three BIN/CUE components.
The patch tool's manifest must contain all three hashes as whitespace-delimited
tokens. The experiment's initial static reference is the
[Sega sound driver manual, §§4.2, 6.4](https://antime.kapsi.fi/sega/files/ST-241-042795.pdf).

```zsh
exp=research/experiments/EXP-0069
local_dir=local/exp0069
disc="Night Warriors - Darkstalkers' Revenge (USA)"
base="build/exp0061_training/$disc.cue"
probe="build/exp0069_pcm_probe/$disc.cue"
./invenv.sh python "$exp/capture.py" "$base" local/exp0061/check/title.mc0 \
  "$local_dir/prepare" 1 --prepare-frames 1600
state="$local_dir/prepare/before.mc0"
./invenv.sh python "$exp/make_probe.py" "$local_dir/S541-tone.bin"
./invenv.sh python -m tools.disc.patch_image \
  --source-dir "$local_dir/probe-source" --manifest "$local_dir/probe-source-hashes.md" \
  --track "$disc (Track 1).bin" --file 'S541.BIN;1' --data "$local_dir/S541-tone.bin" \
  --out-dir build/exp0069_pcm_probe
./invenv.sh python "$exp/capture.py" "$base" "$state" "$local_dir/paired-stock" 600 2200
./invenv.sh python "$exp/capture.py" "$probe" "$state" "$local_dir/paired-tone" 600 2200
./invenv.sh python "$exp/verify_audio.py" \
  "$local_dir/paired-stock/sound.wav" "$local_dir/paired-tone/sound.wav"
./invenv.sh python -m tools.disc.iso9660 --check \
  "build/exp0069_pcm_probe/$disc (Track 1).bin" > "$local_dir/iso-check.json"
```

Decode the paired `agent/events.log` files with
`research/experiments/EXP-0044/cmds.py` and compare the command lists with
`cmp`. Use `shasum -a 256` for image, control and capture hashes.
