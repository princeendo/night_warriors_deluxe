# Night Warriors Deluxe (Saturn) 0.3.0

This release adds Training mode and regional Deluxe title screens to the
four-edition patch for the US Saturn release of *Night Warriors: Darkstalkers'
Revenge*.

## What's Changed

- **Training mode** is available from the title menu. Use one controller to
  choose both fighters and practice against an idle opponent with no time limit.
  Training suppresses the stock controller-disconnect pause. Start still
  pauses and resumes the match.
- **Training controls.** Hold R and tap L to reset the same matchup. The
  reset goes through the game's loading screen and round intro. Hold A+B+C
  and tap Start to exit through the stock opening.
- **Regional title screens.** The US editions show *Night Warriors* and the JP
  editions show *Vampire Hunter*, with the silver DELUXE mark in all four
  editions. The mark dims behind the text in OPTION MODE.

The four editions, ending and voice restorations, translated victory quotes,
fighter-name setting, and 4 MiB full animation support from the previous
releases carry forward.

## Download

| File | Size (bytes) | SHA-256 |
| --- | ---: | --- |
| `night_warriors_deluxe_0.3.0_xdelta.zip` | 70,894 | `673a0310eccbf0eafce88d9fbf6704fdca7c0b20d5356592a036777c4cfd749c` |

Apply the xdelta patch to the untouched US Redump disc 5836 Track 1
(T-1208H V1.001). Keep Track 2 and the CUE as they are. The zip includes a
README with the source and patched hashes.

- Source Track 1 SHA-256 `d0960087520ff305a919dba3b4921edecb5c02d593c73143e0cb9f872c9970da`
- Patched Track 1 SHA-256 `f26edccbe3b14e628f2155061c13e22810cc1757611d8a9600b7ce30dd92688e`

[Patch instructions](https://github.com/princeendo/night_warriors_deluxe/blob/v0.3.0/release/README.md#apply-the-patch)

## Verification and Known Limits

Training was tested in Mednafen with one controller, CUT animation and no
expansion cart. The test covered entering a match, manual pause and resume,
resetting the match, and returning to the title. Ordinary VS retained stock
pause behavior. The reported Training pause loop was resolved on a real Saturn
using a Satiator and a byte-identical image.

Both Japanese editions still use the US base disc and its boot intro. The
previous release's 4 MiB FULL animation checks were done in Mednafen.
[Regional coverage and remaining differences](https://github.com/princeendo/night_warriors_deluxe/blob/v0.3.0/docs/coverage_exceptions.md)

The disc header RetroAchievements hash remains
`8c7156c2e38f75a9ec54016427967e9e`.
