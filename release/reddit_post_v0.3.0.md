**Suggested title**

Night Warriors Deluxe (Saturn) — US/JP restoration & edition-switch patch, v0.3.0

**Post**

I've released version 0.3.0 of Night Warriors Deluxe, my patch for the US Sega
Saturn release of *Night Warriors: Darkstalkers' Revenge*. The last update
added JP Enhanced, more victory quotes in US Enhanced, and full animation
for matches between different fighters with a 4 MiB RAM cart.
This update adds **Training mode** and new **Deluxe title screens** for
the US and Japanese editions.

**What changed**

* **Training** is a new choice on the title screen. You can pick both
  fighters with one controller and practice against an idle opponent with
  no time limit. You can play Training without a RAM cart.
* **Training controls.** Hold **R** and tap **L** to reset the match, or
  hold **A+B+C** and tap **Start** to return through the opening. Tap
  **Start** on its own to pause or resume.
* **Regional title screens.** The US editions show the *Night Warriors*
  logo, and the Japanese editions show the *Vampire Hunter* logo. All
  four editions have the new silver **DELUXE** mark.

**Caveats**

* Training's reset goes through the loading screen and round intro. The
  controls were checked in Mednafen, and I confirmed that matches start
  without the pause loop on my Saturn with a Satiator.
* The Japanese editions still use the US base disc and its boot intro.
  [Remaining regional differences](https://github.com/princeendo/night_warriors_deluxe/blob/main/docs/coverage_exceptions.md)

**Downloads**

You need your own untouched US BIN/CUE of *Night Warriors: Darkstalkers'
Revenge* (Redump disc 5836, T-1208H). The zip contains the xdelta patch and a
README with the expected hashes.

* [xdelta Patch](https://github.com/princeendo/night_warriors_deluxe/releases/download/v0.3.0/night_warriors_deluxe_0.3.0_xdelta.zip)

**Further Development**

* [GitHub Repo](https://github.com/princeendo/night_warriors_deluxe)
* [Release Page](https://github.com/princeendo/night_warriors_deluxe/releases/tag/v0.3.0)

You can use the tools and build scripts in the repo to make your own version.

**How to patch**

* Apply the xdelta patch to the original Track 1 BIN using
  [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) or
  [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/).
* Give the patched Track 1 BIN its original filename and keep Track 2 and the
  CUE as they are. The full steps and expected hash are in the
  [release README](https://github.com/princeendo/night_warriors_deluxe/blob/main/release/README.md#apply-the-patch).

**Images to attach (remove this note before posting):** use the four files in
`build/reddit_0.3.0/`, in the order and with the descriptions in
[`reddit_images_v0.3.0.md`](reddit_images_v0.3.0.md).
