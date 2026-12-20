#!/usr/bin/env python3
"""Validate palette and generate only the VS Code theme. Requires PyYAML and Omarchy 4.6."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib

import yaml

ROOT = Path(__file__).resolve().parent.parent
ROLES = dict(zip(
    ("background", "lighter_background", "selection", "muted", "dark_foreground",
     "foreground", "light_foreground", "bright_foreground", "red", "orange",
     "yellow", "green", "cyan", "blue", "magenta", "brown", "dark_background",
     "darker_background", "bright_red", "bright_yellow", "bright_green",
     "bright_cyan", "bright_blue", "bright_magenta"),
    (f"base{i:02X}" for i in range(24)),
))
ANSI = ("background", "red", "green", "yellow", "blue", "magenta", "cyan",
        "foreground", "muted", "bright_red", "bright_green", "bright_yellow",
        "bright_blue", "bright_magenta", "bright_cyan", "bright_foreground")


def luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
              for v in channels]
    return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(first, second):
    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


def load_palette():
    source = (ROOT / "the-last-inch-base24.yaml").read_text()
    scheme = yaml.safe_load(source)
    palette = scheme["palette"]
    colors = tomllib.loads((ROOT / "colors.toml").read_text())
    if list(palette) != [f"base{i:02X}" for i in range(24)]:
        raise ValueError("Expected exactly 24 ordered Base24 slots")
    if any(not re.fullmatch(r"#[0-9A-F]{6}", value) for value in palette.values()):
        raise ValueError("Base24 colors must be uppercase six-digit hex")
    for role, slot in ROLES.items():
        if colors[role] != palette[slot]:
            raise ValueError(f"Palette drift: {role} / {slot}")
    for i, role in enumerate(ANSI):
        if colors[f"color{i}"] != colors[role]:
            raise ValueError(f"ANSI drift: color{i} / {role}")
    for role in ("background", "dark_background", "darker_background", "lighter_background",
                 "foreground", "dark_foreground", "light_foreground", "bright_foreground"):
        alias = role.replace("background", "bg").replace("foreground", "fg")
        if colors[role] != colors[alias]:
            raise ValueError(f"Alias drift: {alias}")
    for i in range(8):
        if luminance(colors[ANSI[i+8]]) <= luminance(colors[ANSI[i]]):
            raise ValueError(f"Bright slot is not brighter: color{i+8}")
    for role in ("foreground", "muted", "red", "green", "yellow", "cyan", "blue", "magenta"):
        for surface in ("background", "lighter_background"):
            if contrast(colors[role], colors[surface]) < 4.5:
                raise ValueError(f"Low text contrast: {role} on {surface}")
    if contrast(colors["selection_foreground"], colors["selection_background"]) < 4.5:
        raise ValueError("Low terminal selection contrast")
    names = dict(re.findall(r'^\s*(base[0-9A-F]{2}):\s*"#[0-9A-F]{6}"\s*#\s*(.*?)\s+-',
                            source, re.MULTILINE))
    return colors, palette, names


def isolated_env(home, omarchy_path):
    for name in ("run", "tmp", ".local/state/omarchy/current"):
        (home / name).mkdir(mode=0o700, parents=True, exist_ok=True)
    return dict(HOME=str(home), XDG_RUNTIME_DIR=str(home / "run"), TMPDIR=str(home / "tmp"),
                XDG_CONFIG_HOME=str(home / ".config"), XDG_DATA_HOME=str(home / ".local/share"),
                XDG_STATE_HOME=str(home / ".local/state"), XDG_CACHE_HOME=str(home / ".cache"),
                OMARCHY_PATH=str(omarchy_path), OMARCHY_THEME_HEADLESS="1", OMARCHY_THEME_WAIT="1",
                QT_QPA_PLATFORM="offscreen", PATH=f"{omarchy_path / 'bin'}:/usr/bin:/bin")


def render_stock(omarchy_path):
    """Run only the native renderer in a disposable HOME inside this repo."""
    omarchy_path = omarchy_path.resolve()
    with tempfile.TemporaryDirectory(prefix=".release-audit-", dir=ROOT) as temporary:
        scratch = Path(temporary)
        home = scratch / "home"
        stage = home / ".local/state/omarchy/current/next-theme"
        stage.mkdir(parents=True)
        for name in ("colors.toml", "btop.theme"):
            (stage / name).write_bytes((ROOT / name).read_bytes())
        env = isolated_env(home, omarchy_path)
        subprocess.run(["bash", str(omarchy_path / "bin/omarchy-theme-set-templates")],
                       env=env, check=True, capture_output=True, text=True)
        result = {path.name: path.read_text() for path in stage.iterdir() if path.is_file()}
        for name, text in result.items():
            if "{{" in text:
                raise ValueError(f"Unresolved template token: {name}")
            if name.endswith(".toml"):
                tomllib.loads(text)
            if name.endswith(".json"):
                json.loads(text)
        if result["btop.theme"] != (ROOT / "btop.theme").read_text():
            raise ValueError("Stock renderer overwrote authored btop theme")
        return result


def vscode_fixes(colors):
    """Preserve light secondary text on hover by correcting the resting fill."""
    return {
        "editor.selectionBackground": colors["selection_background"],
        "editor.inactiveSelectionBackground": colors["blue"],
        "terminal.selectionBackground": colors["selection_background"],
        "terminal.inactiveSelectionBackground": colors["blue"],
        "button.secondaryBackground": colors["selection"],
    }


def vscode_asset(stock, colors):
    theme = json.loads(stock["vscode-theme.json"])
    theme["colors"].update(vscode_fixes(colors))
    return (json.dumps(theme, indent=4, ensure_ascii=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    colors, _, _ = load_palette()
    stock = render_stock(Path(os.environ.get("OMARCHY_PATH", "/usr/share/omarchy")))
    output = ROOT / "vscode-theme.json"
    data = vscode_asset(stock, colors)
    if args.check:
        if output.read_bytes() != data:
            raise SystemExit("VS Code theme differs from the current renderer")
    else:
        if output.is_symlink():
            raise SystemExit("Refusing to follow an output symlink")
        with tempfile.TemporaryDirectory(dir=ROOT, prefix=".release-audit-") as work:
            tmp = Path(work) / output.name
            tmp.write_bytes(data)
            tmp.replace(output)
    print("Verified 24 palette slots, aliases, ANSI and VS Code theme")


if __name__ == "__main__":
    main()
