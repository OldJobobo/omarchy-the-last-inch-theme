"""Release regression checks; no live theme or user config is touched."""

import importlib.util
import json
import os
import sys
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib
import configparser
import unittest

from fractions import Fraction
from urllib.parse import unquote, urlparse
from PIL import Image, ImageChops
import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("build_assets", ROOT / "tools/build-assets.py")
if SPEC is None or SPEC.loader is None:
    raise ImportError("Cannot load the theme asset builder")
assets = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(assets)


class ThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.colors, cls.palette, cls.names = assets.load_palette()
        cls.stock = assets.render_stock(Path(os.environ.get("OMARCHY_PATH", "/usr/share/omarchy")))

    def test_palette_mirrors_and_text_contrast(self):
        # load_palette checks slot order, aliases, ANSI, bright ordering, and text.
        self.assertEqual(len(self.palette), 24)
        self.assertEqual(len(self.names), 24)
        for role in ("muted", "red"):
            self.assertGreaterEqual(assets.contrast(self.colors[role], self.colors["lighter_background"]), 4.6)

    def test_vscode_has_only_five_stock_overrides(self):
        stock = json.loads(self.stock["vscode-theme.json"])
        actual = json.loads((ROOT / "vscode-theme.json").read_text())
        expected = assets.vscode_fixes(self.colors)
        differences = {key: value for key, value in actual["colors"].items()
                       if stock["colors"].get(key) != value}
        self.assertEqual(differences, expected)
        stock["colors"].update(expected)
        self.assertEqual(actual, stock)

    def test_vscode_selection_and_button_contrast(self):
        colors = json.loads((ROOT / "vscode-theme.json").read_text())["colors"]
        for app in ("editor", "terminal"):
            fg = colors[f"{app}.selectionForeground"]
            for role in ("selectionBackground", "inactiveSelectionBackground"):
                bg = colors[f"{app}.{role}"]
                self.assertRegex(bg, r"^#[0-9A-F]{6}$")
                self.assertGreaterEqual(assets.contrast(fg, bg), 4.5)
        self.assertEqual(colors["button.secondaryBackground"], self.colors["selection"])
        for key in ("button.secondaryBackground", "button.secondaryHoverBackground"):
            bg = colors[key]
            alpha = int(bg[7:], 16) / 255 if len(bg) == 9 else 1
            for base in ("bg", "lighter_bg"):
                surface = "#" + bytes(round(x * alpha + y * (1 - alpha)) for x, y in zip(
                    bytes.fromhex(bg[1:7]), bytes.fromhex(self.colors[base][1:]))).hex()
                self.assertGreaterEqual(assets.contrast(colors["button.secondaryForeground"], surface), 4.5)

    def test_terminal_selection_unchanged(self):
        self.assertEqual(self.colors["selection_foreground"], "#1B171D")
        self.assertEqual(self.colors["selection_background"], "#C6DAA1")
        foot = configparser.ConfigParser(interpolation=None)
        foot.read_string(self.stock["foot.ini"])
        foot = foot["colors-dark"]
        al = tomllib.loads(self.stock["alacritty.toml"])["colors"]
        kitty = dict(line.split(None, 1) for line in self.stock["kitty.conf"].splitlines()
                     if line.strip() and not line.lstrip().startswith("#"))
        ghost = self.stock["ghostty.conf"].splitlines()
        helix = tomllib.loads(self.stock["helix.toml"])["palette"]
        for role, alias in (("foreground", "text"), ("background", "background")):
            key = "selection_" + role
            expected = self.colors[key]
            self.assertEqual("#" + foot["selection-" + role], expected)
            self.assertEqual(kitty[key], expected)
            self.assertEqual(helix[key], expected)
            self.assertEqual(al["selection"][alias], expected)
            self.assertIn(f"selection-{role} = {expected}", ghost)
        self.assertEqual(foot["cursor"], "1B171D F0EAD7")
        for i in range(16):
            value = self.colors[f"color{i}"]
            hue = "black red green yellow blue magenta cyan white".split()[i % 8]
            self.assertEqual("#" + foot[("regular" if i < 8 else "bright") + str(i % 8)], value)
            self.assertEqual(al["normal" if i < 8 else "bright"][hue], value)
            self.assertEqual(kitty[f"color{i}"], value)
            self.assertIn(f"palette = {i}={value}", ghost)

    def test_shell_contract(self):
        shell = tomllib.loads((ROOT / "shell.toml").read_text())
        self.assertEqual(set(shell), set(tomllib.loads(self.stock["shell.toml"])))
        for name in ("launcher", "menu", "controls"):
            self.assertIn(shell[name]["selected-border-width"],
                          (0, 1, "0 1 0 0", "1 0 0 0", "0 0 1 0", "0 0 0 1"))
        self.assertEqual(shell["menu"]["selected-background"], self.colors["accent"])
        self.assertEqual(self.colors["active_border_color"], self.colors["accent"])
        self.assertEqual(self.colors["active_tab_background"], self.colors["accent"])
        self.assertEqual(self.colors["cursor"], self.colors["bright_fg"])
        self.assertEqual(shell["launcher"]["selected-text"], self.colors["bg"])
        self.assertEqual(shell["launcher"]["selected-background"], self.colors["accent"])
        self.assertTrue(shell["controls"]["focus-border"].startswith("#"))
        self.assertEqual((ROOT / "icons.theme").read_text().strip(), "Adwaita")
        self.assertEqual((ROOT / "keyboard.rgb").read_text().strip().upper(), self.colors["accent"][1:])

    def test_builder_protects_editorial_art(self):
        with tempfile.TemporaryDirectory(prefix=".release-audit-", dir=ROOT) as tmp:
            work = Path(tmp)
            (work / "tools").mkdir()
            for name in ("tools/build-assets.py", "colors.toml", "btop.theme", "the-last-inch-base24.yaml"):
                shutil.copyfile(ROOT / name, work / name)
            art = ("palette-card.png", "wallpaper-contact-sheet.jpg", "preview.png")
            for name in art:
                (work / name).write_text(name)
            subprocess.run([sys.executable, str(work / "tools/build-assets.py")], check=True)
            for name in art:
                self.assertEqual((work / name).read_text(), name)
            for name in ("unlock.png", "preview-unlock.png", "backgrounds"):
                self.assertFalse((work / name).exists())

    def test_btop_palette_and_selected_states(self):
        text = (ROOT / "btop.theme").read_text()
        pairs = re.findall(r'^theme\[(\w+)\]="([^"]*)"$', text, re.MULTILINE)
        theme = dict(pairs)
        self.assertEqual(len(pairs), len(theme), "Duplicate btop keys")
        self.assertEqual(self.stock["btop.theme"], text)
        for key, color in theme.items():
            if key != "meter_bg" and color:
                self.assertIn(color, self.palette.values(), key)
        for key in ("cpu_box", "mem_box", "net_box", "proc_box", "div_line", "inactive_fg"):
            self.assertEqual(theme[key], self.colors["muted"])
        for fg, bg in (("selected_fg", "selected_bg"), ("proc_banner_fg", "proc_pause_bg"),
                       ("proc_banner_fg", "proc_follow_bg"), ("proc_banner_fg", "proc_banner_bg"),
                       ("followed_fg", "followed_bg")):
            self.assertGreaterEqual(assets.contrast(theme[fg], theme[bg]), 4.5)
        self.assertEqual(theme["meter_bg"], "#1D3642")
        self.assertEqual((theme["selected_fg"], theme["selected_bg"]), ("#1B171D", "#C6DAA1"))
        ramps = {"cpu": ("green", "yellow", "bright_red"),
                 "free": ("green", None, "bright_green"),
                 "cached": ("magenta", None, "bright_magenta")}
        for ramp, ref in zip(("process", "used", "temp", "available", "upload", "download"),
                             ("cpu", "cpu", "cpu", "free", "free", "cached")):
            ramps[ramp] = ramps[ref]
        for ramp, roles in ramps.items():
            self.assertEqual([theme[f"{ramp}_{k}"] for k in ("start", "mid", "end")],
                             [self.colors[k] if k else "" for k in roles])
            stops = [assets.luminance(theme[f"{ramp}_{stop}"]) for stop in ("start", "mid", "end")
                     if theme[f"{ramp}_{stop}"]]
            self.assertEqual(stops, sorted(stops), ramp)

    def test_identity_and_house_style(self):
        raw = (ROOT / "the-last-inch-base24.yaml").read_text()
        info = yaml.safe_load(raw)
        del info["palette"]
        self.assertEqual(info, dict(system="base24", name="The Last Inch", slug="the-last-inch",
                                    author="OldJobobo", variant="dark"))
        groups = raw.split("palette:\n", 1)[1].strip().split("\n\n")
        self.assertEqual(len(groups), 3)
        for i, group in enumerate(groups):
            title, *lines = group.splitlines()
            self.assertRegex(title, r"# --- .+ ---$")
            self.assertEqual(len(lines), 8)
            for j, line in enumerate(lines):
                self.assertRegex(line, f'^  base{8*i+j:02X}: "#[0-9A-F]{{6}}" # .+ - .+')
        self.assertEqual(title.strip(), "# --- base24 extension ---")
        meta = yaml.safe_load((ROOT / ".omarchy-theme.yml").read_text())
        for k in ("name", "author", "variant"):
            self.assertEqual(meta[k], info[k])
        self.assertIs(meta["gallery"], True)
        self.assertEqual(meta["category"], "novelty")
        self.assertTrue(meta["description"].strip())

    def test_restricted_install(self):
        omarchy = Path(os.environ.get("OMARCHY_PATH", "/usr/share/omarchy")).resolve()
        with tempfile.TemporaryDirectory(prefix=".release-audit-", dir=ROOT) as tmp:
            home = Path(tmp)
            env = assets.isolated_env(home, omarchy)
            source = home / ".config/omarchy/themes/the-last-inch"
            source.mkdir(parents=True)
            subprocess.run(["git", "init", "-q", "-b", "main", str(source)], env=env, check=True)
            keep = ("colors.toml", "shell.toml", "btop.theme", "gtk.css", "chromium.theme",
                    "keyboard.rgb", "vscode-theme.json", "icons.theme", "the-last-inch-base24.yaml")
            for name in (*keep, "hyprland.lua"):
                shutil.copyfile(ROOT / name, source / name)
            shutil.copytree(ROOT / "backgrounds", source / "backgrounds")
            denied = ("foot.ini", "kitty.conf", "alacritty.toml", "ghostty.conf", "neovim.lua")
            for name in (*denied, "vscode.json"):
                (source / name).write_text("denied fixture\n")
            subprocess.run(["omarchy", "theme", "set", "the-last-inch"], env=env,
                           check=True, capture_output=True)
            staged = home / ".local/state/omarchy/current/theme"
            for name in keep:
                self.assertEqual((staged / name).read_bytes(), (ROOT / name).read_bytes(), name)
            for path in (source / "backgrounds").rglob("*"):
                if path.is_file():
                    self.assertEqual((staged / path.relative_to(source)).read_bytes(), path.read_bytes())
            self.assertFalse((staged / "vscode.json").exists())
            for name in (*denied, "hyprland.lua"):
                self.assertEqual((staged / name).read_text(), self.stock[name])
            lua = self.stock["hyprland.lua"]
            custom = (ROOT / "hyprland.lua").read_text()
            stops = self.colors["hyprland_active_border"].split()
            for text in (lua, custom):
                self.assertIn(self.colors["hyprland_inactive_border"], text)
                self.assertIn("angle = " + stops[-1].removesuffix("deg"), text)
                self.assertEqual(re.findall(r'rgba\([a-fA-F0-9]{8}\)', text)[:len(stops)-1], stops[:-1])

    def test_builder_is_current(self):
        subprocess.run([sys.executable, str(ROOT / "tools/build-assets.py"), "--check"], check=True)

    def test_no_retired_art(self):
        for name in ("unlock.png", "preview-unlock.png", "backgrounds/omarchy.webp"):
            self.assertFalse((ROOT / name).exists(), name)


@unittest.skipIf(os.getenv("DESKTOP_ONLY") == "1", "Release artwork not assembled")
class ReleaseMediaTests(unittest.TestCase):
    def test_stills_and_editorial_assets(self):
        backgrounds = ROOT / "backgrounds"
        images = sorted(backgrounds.glob("*.jpg"))
        self.assertIn(len(images), range(4, 7))
        self.assertEqual(set(backgrounds.iterdir()), {*images, backgrounds / "loops", backgrounds / "intros"})
        with Image.open(ROOT / "preview.png") as preview:
            self.assertEqual((preview.format, preview.size), ("PNG", (2560, 1440)))
            screen = preview.convert("RGB")
        for i, path in enumerate(images, start=1):
            self.assertRegex(path.name, rf"^{i:02d}-[a-z0-9]+(?:-[a-z0-9]+)*\.jpg$")
            with Image.open(path) as im:
                self.assertEqual((im.format, im.size), ("JPEG", (3840, 2160)))
                diff = ImageChops.difference(im.convert("RGB").resize(screen.size), screen)
                self.assertIsNotNone(diff.getbbox(), "Wallpaper used as preview")
        for path, fmt in [("palette-card.png", "PNG"), ("wallpaper-contact-sheet.jpg", "JPEG")]:
            with Image.open(ROOT / path) as im:
                self.assertEqual(im.format, fmt)
                im.load()
        for document in ("README.md", "DESIGN.md"):
            text = (ROOT / document).read_text()
            targets = re.findall(r"""(?:src=["']|href=["']|\]\()([^)"']+)""", text)
            for target in targets:
                link = urlparse(target.split(' "', 1)[0])
                if not link.scheme and link.path:
                    self.assertTrue((ROOT / unquote(link.path)).is_file(), target)

    def test_motion(self):
        folder = ROOT / "backgrounds"
        stems = sorted(p.stem for p in folder.glob("*.jpg"))
        self.assertTrue(stems)
        for kind, wanted in (("intros", stems[:1]), ("loops", stems)):
            directory = folder / kind
            self.assertEqual(sorted(p.name for p in directory.iterdir()), [s + ".mp4" for s in wanted])
            for path in sorted(directory.iterdir()):
                with self.subTest(path=path):
                    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                                                     "-of", "json", str(path)])
                    streams = json.loads(probe)["streams"]
                    self.assertEqual(len(streams), 1)
                    video = streams[0]
                    self.assertEqual([video[k] for k in ("codec_type", "codec_name", "width", "height",
                                      "pix_fmt", "color_space", "color_transfer", "color_primaries")],
                                     ["video", "h264", 2560, 1440, "yuv420p", "bt709", "bt709", "bt709"])
                    self.assertEqual(Fraction(video["avg_frame_rate"]), 24)
                    self.assertEqual(Fraction(video["r_frame_rate"]), 24)
                    lo, hi = (4, 6) if kind == "intros" else (6, 8)
                    self.assertTrue(lo <= float(video["duration"]) <= hi)
                    data = path.read_bytes()
                    self.assertTrue(0 < data.index(b"moov") < data.index(b"mdat"))
                    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-i", str(path),
                                    "-f", "null", "-"], check=True)


if __name__ == "__main__":
    unittest.main()
