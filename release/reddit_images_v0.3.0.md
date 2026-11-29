# Reddit images for 0.3.0

Four unedited 352×240 game captures in the ignored folder
`build/reddit_0.3.0/`. All four use the release Track 1 with SHA-256
`f26edccbe3b14e628f2155061c13e22810cc1757611d8a9600b7ce30dd92688e`.

1. `01_us_deluxe_training_menu.png` — Night Warriors Deluxe title screen
   with Training highlighted.
2. `02_training_fighter_select.png` — Victor and Rikuo on the Training
   fighter select screen, controlled from port 1.
3. `03_training_untimed_match.png` — Victor approaches the idle Rikuo.
   The HUD shows the unlimited timer.
4. `04_jp_deluxe_title.png` — Vampire Hunter Deluxe title screen after
   switching to JP Original in OPTION MODE.

The first three are from the
[EXP-0068 one-pad cold boot](../research/experiments/EXP-0068/README.md),
with US Enhanced, CUT and no cart. The Japanese title was captured in
Mednafen 1.32.1 on the rebuilt release with volume 0 and no cart. From the
default US Enhanced title, open OPTION MODE, move EDITION two places right
to JP Original, then return to the title.

| File | Source | SHA-256 |
| --- | --- | --- |
| `01_us_deluxe_training_menu.png` | `local/exp0068/training/training-row.png` | `ed87c8de6ef567124ec21aca922aa9f469047001c6000b89fa7e735d3bb7b844` |
| `02_training_fighter_select.png` | `local/exp0068/training/p2-rikuo.png` | `b848de40c1565f6092715fe19cdf5fb655ce15b4a55f9294bb9f9241ab3a2d63` |
| `03_training_untimed_match.png` | `local/exp0068/training/p1-moved.png` | `f590a4b9af0f7e94f8a23cc1e63d0d1cfff66a8b8c72bd8b8bf4cba6c6d4c423` |
| `04_jp_deluxe_title.png` | `local/rel/v0.3.0/jp-title/jp-title.png` | `6339f425244125ee9c67d8223192ccb87f25d6170784cee561af07d76de5d99c` |
