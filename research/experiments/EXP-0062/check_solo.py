"""Cold-boot the Training row with only a pad in port 1."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from build_solo import P1_SELECT, PADS, pad_hook
from build_training import COMBAT, MENU_CURSOR

EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXPERIMENTS / name) for name in ("EXP-0042", "EXP-0044")]
from drive import launch, run_steps, start, stop, wait_running  # noqa: E402
from vsmove import hold  # noqa: E402

from tools.mednafen.agent import Agent  # noqa: E402

WRITER = 0x06013C74
P1_ID, P2_ID = 0x06076FD7, 0x060773DB
P1_X, P2_X = 0x06076C30, 0x06077034


def setup_home(out: Path, solo: bool) -> Path:
    template = Path("local/mednafen_quiet").resolve()
    home = out / "home"
    home.mkdir()
    config = (template / "mednafen.cfg").read_text()
    if solo:
        line = "ss.input.port2 gamepad\n"
        if config.count(line) != 1:
            raise ValueError("expected one port 2 gamepad line in the quiet template")
        config = config.replace(line, "ss.input.port2 none\n")
    (home / "mednafen.cfg").write_text(config)
    (home / "firmware").symlink_to(template / "firmware", target_is_directory=True)
    return home


def steps(agent: Agent, out: Path, *actions: str) -> None:
    run_steps(agent, actions, out, PADS, WRITER)


def sample(agent: Agent, out: Path, name: str) -> None:
    steps(
        agent,
        out,
        f"read:{name}-picks:{P1_SELECT:08X}:3",
        f"read:{name}-p1-id:{P1_ID:08X}:1",
        f"read:{name}-p2-id:{P2_ID:08X}:1",
        f"read:{name}-pad-mask:{PADS + 8:08X}:1",
        f"shot:{name}",
    )


def expect(agent: Agent, address: int, expected: bytes) -> None:
    got = agent.bus_read(address, len(expected))
    if got != expected:
        raise ValueError(
            f"at {address:08X}: got {got.hex()}, expected {expected.hex()}"
        )


def reach_title(agent: Agent, out: Path) -> None:
    steps(agent, out, "3600", "press:0800", "120", "press:0800", "30", "shot:title")
    expect(agent, MENU_CURSOR, b"\0\0")


def check_solo(agent: Agent, out: Path) -> None:
    expect(agent, PADS + 8, b"\x01")
    steps(agent, out, "press:2000", "12")
    expect(agent, MENU_CURSOR, b"\0\x02")
    steps(agent, out, "press:2000", "12", "shot:training-row")
    expect(agent, MENU_CURSOR, b"\0\x03")
    steps(agent, out, "press:0800", "300")
    sample(agent, out, "speed")
    expect(agent, pad_hook()[1], b"\x00\x09")
    for address, _, training in COMBAT:
        expect(agent, address, training)
    expect(agent, PADS + 8, b"\x03")
    actions = (
        ("p1-fighter", "0400"),
        ("p1-victor", "4000"),
        ("p1-mode", "0400"),
        ("p1-ready", "0400"),
        ("p2-rikuo", "4000"),
        ("p2-mode", "0400"),
        ("p2-ready", "0400"),
    )
    for name, button in actions:
        steps(agent, out, f"press:{button}", "45")
        sample(agent, out, name)
    expect(agent, P1_ID, b"\x03")
    expect(agent, P2_ID, b"\x09")
    expect(agent, P1_SELECT, b"\x08\0\x08")
    steps(agent, out, "press:0400", "45", "press:0400", "1200")
    sample(agent, out, "fight")
    expect(agent, 0x0609022C, b"\x10\x16")
    agent.run()
    wait_running(agent)
    agent.savestate(out / "fight.mc0")
    agent.pause()
    agent.wait_halted()
    left, right = [agent.bus_read(address, 4) for address in (P1_X, P2_X)]
    hold(agent, PADS, WRITER, "8000x24,0000x2", [], [])
    sample(agent, out, "p1-moved")
    if agent.bus_read(P1_X, 4) == left:
        raise ValueError("expected Victor to move from P1 input")
    expect(agent, P2_X, right)


def check_ordinary_vs(agent: Agent, out: Path) -> None:
    expect(agent, PADS + 8, b"\x03")
    steps(agent, out, "press:2000", "12")
    expect(agent, MENU_CURSOR, b"\0\x01")
    steps(agent, out, "press:0800", "300")
    sample(agent, out, "speed")
    _, enable, disabled = pad_hook()
    expect(agent, enable, disabled)
    for address, stock, _ in COMBAT:
        expect(agent, address, stock)
    steps(agent, out, "press:0400", "45", "press:4000", "45")
    steps(agent, out, "press:0400", "45", "press:0400", "45")
    expect(agent, P1_ID, b"\x03")
    expect(agent, P1_SELECT, b"\x08\0\x03")
    steps(agent, out, "press:4000", "45")
    expect(agent, P2_ID, b"\x0e")
    steps(agent, out, "press2:4000", "45")
    sample(agent, out, "p2-rikuo")
    expect(agent, P2_ID, b"\x09")
    steps(agent, out, "press2:0400", "45", "press2:0400", "45")
    steps(agent, out, "press:0400", "45", "press:0400", "1200")
    sample(agent, out, "fight")
    expect(agent, 0x0609022C, b"\x10\x16")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--ordinary-vs", action="store_true", help="two-pad VS control")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    home = setup_home(out, solo=not args.ordinary_vs)
    process, agent = launch(args.cue, out, home, "none")
    try:
        start(agent, None)
        reach_title(agent, out)
        if args.ordinary_vs:
            check_ordinary_vs(agent, out)
        else:
            check_solo(agent, out)
    finally:
        stop(process)


if __name__ == "__main__":
    main()
