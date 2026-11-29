# Japanese and US Saturn Manuals

Colin supplied scans of Capcom's two packaged Saturn manuals on
2026-11-29. The Japanese back cover shows `T-1202G` and the US front
cover shows `T-1208H`. Both files' macOS download metadata identifies
Internet Archive and records only its homepage. The specific archive
items are unknown. Byte-identical working copies are in ignored
`local/ref003/manuals/`.

| Region | Filename | PDF pages | Bytes | SHA-256 |
| --- | --- | ---: | ---: | --- |
| JP | `Vampire_Hunter_Darkstalkers_Revenge_1996_Capcom_JP.pdf` | 17 | 5695026 | `93f8a388474156b5074f86022e7c66f2fc2b8d09b21cdbf7b5d9a2c2d89a11a6` |
| US | `Night Warriors - Darkstalkers' Revenge (USA).pdf` | 36 | 19935117 | `328830e4a198fd0b7956bda4b7e64ba75f51f0a7a6e3658f696ac25978b00d4e` |

## Page comparison

Numbers in the printed columns refer to the booklets. PDF page numbers
start at 1 and count each Japanese spread as one PDF page.

| Material | JP printed (PDF) | US printed (PDF) | Observed comparison |
| --- | --- | --- | --- |
| Cover, notices, contents | Cover, inside cover, p. 1 (1–2) | Cover, inside cover, p. 1 (1–3) | Regional branding and artwork. The JP contents page carries a short premise. The US uses a separate story page. |
| Set-up and controls | pp. 2–3 (3) | pp. 2–4 (4–6) | Both explain the controller layout and basic moves. The US has a dedicated console set-up page. |
| Story | p. 1 (2 right) | p. 5 (7) | The JP premise sketches two figures emerging to confront the Darkstalkers. The US retells the prior conflict and names Donovan and Hsien-Ko as the newcomers. |
| Rules, game modes and HUD | pp. 4–7 (4–5) | pp. 6–7 (8–9) | Both explain Arcade, two-player play, the handicap and stage options, continues, and the HUD. The JP HUD guide explicitly identifies the remaining Auto Guard uses. |
| Options | pp. 8–9 (6) | pp. 8–9 (10–11) | Both cover timing, speed, loading shortcuts, screen size, sound and button assignments. Both describe assigning combinations to L and R. |
| Movement, chains and guard | pp. 10–11 (7) | p. 4 and pp. 6–7 (6, 8–9) | The US groups dashing, pursuit and moving while getting up with general controls. The JP spread also teaches chain combos and explains the Auto Guard limit. |
| Special stock and moves | pp. 12–13 (8) | pp. 10–11 (12–13) | Both explain building stock and using ES/EX moves. The US adds a separate introduction to its fighter move list on p. 11. |
| Fighter pages | pp. 14–27 (9–15) | pp. 12–25 (14–27) | Same roster order. The JP pages give an in-character line, fighting advice, and illustrated command entries. The US pages give profile fields, a prose description and a move list. |
| Guard Cancel / Guard Reversals | p. 28 (16 left) | p. 26 (28) | JP lists 13 fighters and supplies commands, including Pyron's Zodiac Fire. US lists 12 and omits Pyron from the table. Both explicitly say Anakaris lacks a reversal. |
| Notes, precautions and publisher information | Unnumbered precautions and back cover (16 right, 17) | pp. 27–28, four blank scan pages, warranty and back cover (29–36) | JP ends with CD precautions and Capcom Japan contact details. The US scan ends with ruled strategy notes, blank pages, a limited warranty and the illustrated back cover. |

### Fighter pages (BIO-01)

| JP heading | JP printed (PDF) | US heading | US printed (PDF) |
| --- | --- | --- | --- |
| Donovan | 14 (9 left) | Donovan Baine | 12 (14) |
| Lei-Lei | 15 (9 right) | Hsien-Ko | 13 (15) |
| Demitri | 16 (10 left) | Demitri Maximoff | 14 (16) |
| Gallon | 17 (10 right) | Jon Talbain | 15 (17) |
| Victor | 18 (11 left) | Victor von Gerdenheim | 16 (18) |
| Zabel | 19 (11 right) | Lord Raptor | 17 (19) |
| Morrigan | 20 (12 left) | Morrigan Aenslaed | 18 (20) |
| Anakaris | 21 (12 right) | Anakaris | 19 (21) |
| Felicia | 22 (13 left) | Felicia | 20 (22) |
| Bishamon | 23 (13 right) | Bishamon | 21 (23) |
| Aulbath | 24 (14 left) | Rikuo | 22 (24) |
| Sasquatch | 25 (14 right) | Sasquatch | 23 (25) |
| Phobos | 26 (15 left) | Huitzil | 24 (26) |
| Pyron | 27 (15 right) | Pyron | 25 (27) |

- **Donovan:** US p. 12 describes an unnamed girl who can sense the
  Darkstalkers and whom Donovan protects. JP p. 14 pictures her beside
  Donovan and gives a battle line and fighting advice.
- **Hsien-Ko / Lei-Lei:** US p. 13 recounts the death of the sisters'
  mother and their vows. JP p. 15 gives Lei-Lei's line and discusses her
  attacks.
- **Huitzil / Phobos:** US p. 24 identifies Huitzil as a guardian built by
  the ancient Maya and prints *Phobos* below the US heading. JP p. 26
  uses Phobos as the heading and covers his moves and fighting style.

This resolves the booklet comparison in `BIO-01`. The printed material
is a reference for official published descriptions and move instructions.
Any claim about game behavior still requires disc evidence.

## Reproduction

The scans were rendered with Poppler 26.11.0 and reviewed by PDF page.
Apple Vision OCR on macOS 26.7.3 helped locate text. Page images were used
to confirm character headings, the contents and the reversal tables.

```sh
shasum -a 256 local/ref003/manuals/*.pdf
mkdir -p local/ref003/pages
pdftoppm -scale-to 1900 -png 'local/ref003/manuals/Vampire_Hunter_Darkstalkers_Revenge_1996_Capcom_JP.pdf' local/ref003/pages/jp
pdftoppm -scale-to 1900 -png "local/ref003/manuals/Night Warriors - Darkstalkers' Revenge (USA).pdf" local/ref003/pages/us
```
