"""Build a fourth title row and hand off one pad between the native VS selectors."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0061"))
from build_training import (
    COMBAT,
    MENU_CURSOR,
    OVERLAY_END,
    TITLE_BASE,
    TRAINING_REQUEST,
    CombatPatch,
    build_edition,
    build_tag,
    jump,
    patch_title,
)

from tools.sh2.asm import Assembler

MENU_ROUTINES = 0x0600EC00
MENU_DRAW = 0x06004830
MENU_CONFIRM = 0x06005126
MENU_LAST = 0x06005262
PAD_READ = 0x06013D10
PAD_HOOK = 0x06045684  # the last 52 bytes of the EXP-0052 executable padding
PAD_LIMIT = 0x060456B8
PAD_DEFAULT = 0x06016FF4
PADS = 0x06076AB6
P1_SELECT = 0x060809BA  # P2 state is two bytes later
READY = 8
TRAINING_ROW = 3


def pad_hook() -> tuple[bytes, int, bytes]:
    a = Assembler(PAD_HOOK)
    a.mov_l_label("pads", 1)
    a.label("enable")
    a.branch("bra", "stock")  # disabled on disc, replaced with nop at Training entry
    a.op(0x8418)  # mov.b @(8,r1),r0, physical pad mask
    a.op(0xCB02)  # or #2,r0, supply a logical P2
    a.op(0x8018)  # mov.b r0,@(8,r1)
    a.mov_l_label("selection", 2)
    a.mov_b_load(2, 0)
    a.op(0x8800 | READY)
    a.branch("bf", "stock")
    a.op(0x8422)  # mov.b @(2,r2),r0, P2 select phase
    a.op(0x8800 | READY)
    a.branch("bt", "stock")
    a.mov_w_load(1, 0)
    a.op(0x8112)  # mov.w r0,@(4,r1), P2 held input
    a.mov_w_r0_disp(2, 1)
    a.op(0x8113)  # mov.w r0,@(6,r1), P2 newly pressed input
    a.label("stock")
    jump(a, "pad_default")
    build_tag.literal_table(
        a, {"pads": PADS, "selection": P1_SELECT, "pad_default": PAD_DEFAULT}
    )
    body = a.assemble()
    enable = a.labels["enable"]
    offset = enable - PAD_HOOK
    if PAD_HOOK + len(body) > PAD_LIMIT:
        raise ValueError("solo pad routing exceeds the known MAIN.BIN padding")
    return body, enable, body[offset : offset + 2]


def draw_menu(a: Assembler) -> None:
    a.label("draw")
    for reg in (14, 13, 12, 11):
        a.op(0x2F06 | reg << 4)  # mov.l Rm,@-r15
    a.push_pr()
    a.mov_l_label("clear", 3)
    a.jsr(3)
    a.nop()
    a.mov_imm(16, 11)
    a.mov_w_label("style", 12)
    a.mov_l_label("cursor", 13)
    a.mov_l_label("render", 14)
    for row in range(4):
        a.op(0x2FB6)  # tile stride
        a.op(0x2FC6)  # tile flags
        a.mov_l_label(f"text_{row}", 7)
        a.mov_w_load(13, 0)
        a.op(0x8800 | row)
        a.mov_imm(0, 6)
        a.branch("bt", f"draw_{row}")
        a.mov_imm(2, 6)
        a.label(f"draw_{row}")
        a.mov_w_label(f"x_{row}", 4)
        a.mov_w_label(f"y_{row}", 5)
        a.jsr(14)
        a.nop()
        a.add_imm(8, 15)
    a.mov_l_label("finish", 2)
    a.pop_pr()
    for reg in (11, 12, 13):
        a.op(0x60F6 | reg << 8)  # mov.l @r15+,Rn
    a.op(0x422B)  # jmp @r2, stock text submission
    a.op(0x6EF6)  # mov.l @r15+,r14


def menu_code() -> tuple[bytes, dict[str, int]]:
    a = Assembler(MENU_ROUTINES)
    a.label("confirm")
    a.mov(5, 0)
    a.op(0x8800)
    a.branch("bt", "arcade_or_vs")
    a.op(0x8801)
    a.branch("bt", "arcade_or_vs")
    a.op(0x8800 | TRAINING_ROW)
    a.branch("bf", "options")
    a.mov_l_label("p1_pressed", 1)
    a.mov_w_load(1, 0)
    a.mov_w_label("start_bit", 2)
    a.tst(2, 0)
    a.branch("bt", "ignore")
    a.mov_imm(1, 0)
    a.mov_l_label("cursor", 1)
    a.mov_w_store(0, 1)
    a.mov_l_label("request", 1)
    a.mov_b_store(0, 1)
    a.label("arcade_or_vs")
    jump(a, "stock_start")
    a.label("options")
    jump(a, "stock_options")
    a.label("ignore")
    jump(a, "stock_ignore")
    draw_menu(a)
    build_tag.literal_table(
        a,
        {
            "p1_pressed": PADS + 2,
            "cursor": MENU_CURSOR,
            "request": TRAINING_REQUEST,
            "stock_start": 0x06005138,
            "stock_options": 0x06005130,
            "stock_ignore": 0x06005134,
            "clear": 0x06004422,
            "render": 0x06018A1A,
            "finish": 0x06018B4A,
            "text_0": 0x06001B08,
            "text_1": 0x06001B10,
            "text_2": 0x06001B14,
            "text_3": "training_text",
        },
    )
    a.label("start_bit")
    a.word(0x0800)
    a.label("style")
    a.word(0x0BE1)
    for row, x in enumerate((0x90, 0xB0, 0x90, 0x80)):
        a.label(f"x_{row}")
        a.word(x)
        a.label(f"y_{row}")
        a.word(0xA0 + row * 16)
    a.label("training_text")
    a.data(b"TRAINING\0\xff")
    return a.assemble(), a.labels


def detour(address: int, handler: int) -> bytes:
    a = Assembler(address)
    jump(a, "target")
    build_tag.literal_table(a, {"target": handler})
    return a.assemble()


def replace(
    data: bytearray, base: int, address: int, before: bytes, after: bytes
) -> dict[str, object]:
    offset = address - base
    if len(before) != len(after) or data[offset : offset + len(before)] != before:
        raise ValueError(f"unexpected source bytes at {address:08X}")
    data[offset : offset + len(after)] = after
    return {"address": address, "before": before.hex(), "after": after.hex()}


def build(out: Path, extra_rules: tuple[CombatPatch, ...] = ()) -> int:
    files = build_edition.files()
    resident, enable, disabled = pad_hook()
    combat = (*COMBAT, (enable, disabled, b"\x00\x09"), *extra_rules)
    stock_main = (build_edition.EXTRACTED / "MAIN.BIN").read_bytes()
    main = bytearray(build_tag.patch_main(stock_main))
    main_changes = [
        replace(main, build_tag.MAIN_BASE, PAD_HOOK, bytes(len(resident)), resident),
        replace(
            main,
            build_tag.MAIN_BASE,
            PAD_READ,
            PAD_DEFAULT.to_bytes(4, "big"),
            PAD_HOOK.to_bytes(4, "big"),
        ),
    ]
    for address, stock, training in extra_rules:
        offset = address - build_tag.MAIN_BASE
        if len(stock) != len(training) or main[offset : offset + len(stock)] != stock:
            raise ValueError(f"unexpected source bytes at {address:08X}")
    files["MAIN.BIN"] = bytes(main)
    title_body, report = patch_title(build_tag.patch_title(files["TITLE.O"]), combat)
    menu, labels = menu_code()
    offset = MENU_ROUTINES - TITLE_BASE
    if len(title_body) > offset or MENU_ROUTINES + len(menu) > OVERLAY_END:
        raise ValueError("solo Training menu exceeds the title-overlay space")
    title = bytearray(title_body.ljust(offset, b"\0") + menu)
    title_changes = [
        replace(
            title,
            TITLE_BASE,
            MENU_DRAW,
            bytes.fromhex("2FE62FD62FC62FB64F22BDF2"),
            detour(MENU_DRAW, labels["draw"]),
        ),
        replace(
            title,
            TITLE_BASE,
            MENU_CONFIRM,
            bytes.fromhex("60538800890588018903"),
            detour(MENU_CONFIRM, labels["confirm"]),
        ),
        replace(
            title, TITLE_BASE, MENU_LAST, bytes.fromhex("E002"), bytes.fromhex("E003")
        ),
    ]
    files["TITLE.O"] = bytes(title)
    result = int(build_edition.build(str(out), files))
    if result == 0:
        manifest = {
            "combat_title": report,
            "main_patches": main_changes,
            "menu_patches": title_changes,
            "menu_labels": labels,
            "menu_size": len(menu),
            "menu_sha256": hashlib.sha256(menu).hexdigest(),
            "enable_in_ram": {
                "address": enable,
                "before": disabled.hex(),
                "after": "0009",
            },
        }
        (out / "solo_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    return build(parser.parse_args().out)


if __name__ == "__main__":
    raise SystemExit(main())
