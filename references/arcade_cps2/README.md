# Night Warriors and Vampire Hunter (CPS-II Arcade)

Colin supplied the eight game archives on 2026-11-29. Byte-identical
working copies are in ignored `local/ref001/roms/` beside the shared
QSound device archive already available locally. These sets are
comparison sources for arcade content and official wording. They
provide no evidence about Saturn behavior without a Saturn comparison.

## Source identities

MAME 0.289 identifies `nwarr` as the parent. The supplied clone ZIPs use
its shared ROMs. Use `nwarru` (USA 950406) and `vhuntj` (Japan 950316)
as the initial official regional pair. The Phoenix Edition bootleg was
verified for identification and is excluded as a source of official content.

| Archive | MAME set description | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `nwarr.zip` | Night Warriors, Europe 950316 (parent) | 20124052 | `b9e9a6e7cb8a8abed11d140f65cc88112902bba0b0f22c129a3ce5abfec26556` |
| `nwarra.zip` | Night Warriors, Asia 950302 | 1471565 | `4c5f81084c2a47abaa63ee4734c4ecc937110706ead72938829aca2f245c26e1` |
| `nwarrb.zip` | Night Warriors, Brazil 950403 | 1474406 | `32f6778c93d9c8aa6b39d37df03cb4aa617e84c49e0ba573f52c08f58bea3bcf` |
| `nwarrh.zip` | Night Warriors, Hispanic 950403 | 1474444 | `42349545a9f53e22ed87fa9447c2eb9990d00066d1b4b5efbd59b1d0e1fe4841` |
| `nwarru.zip` | Night Warriors, USA 950406 | 1474220 | `77e5f065e16f9b42d222842d920754178f1030127cd77857625f08843f98b3db` |
| `nwarrud.zip` | Night Warriors, USA 950406 Phoenix Edition (bootleg) | 1210753 | `09b19c28bbe6b9017bc5fbc7532985a8260a8e6e9f487339d4391e4149844005` |
| `vhuntj.zip` | Vampire Hunter, Japan 950316 | 1474441 | `5460fdbf7612f9ec3e24c3776f2d6fbc9e93dedd3c6a5c683420bfa8c6b3fb3d` |
| `vhuntjr1.zip` | Vampire Hunter, Japan 950307 | 1474433 | `e4ed4a6b11af6939d4769b0fcf11dc2ac40b87ee619b93d73f3ff6d5b7a7c815` |
| `qsound.zip` | Shared QSound device data from the local Downloads folder | 2676 | `55feb9b70dacb7364f0310ed16cc9281b5b0a31318b9e2e0587ae06d15f95356` |

The pinned MAME catalog also lists official Japanese sets `vhuntjr1s` and
`vhuntjr2`. The supplied Japanese archives cover the other two revisions.

## Verification (REF-001)

Run from the repository root with the intact copies.

```sh
mame -version
shasum -a 256 local/ref001/roms/*.zip
mame -listfull 'nwarr*' 'vhuntj*'
mame -rompath local/ref001/roms -verifyroms 'nwarr*' 'vhuntj*'
```

The Homebrew MAME executable reported `0.289 (unknown)`. The audit
reported `8 romsets found, 8 were OK.` With only the supplied game ZIPs,
the audit reported missing `dl-1425.bin` for `qsound_hle` on all eight
sets. Adding the existing `qsound.zip` supplied the shared device data.
This was a static ROM audit. See the [pinned driver
provenance](../../docs/references.md#cps-ii-arcade-sets-in-mame-0289).
