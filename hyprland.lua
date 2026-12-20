-- The Last Inch · a thread of heat at the far corner of a cold plate.
local margin = {
  colors = {
    "rgba(c6daa1ff)", "rgba(c6daa1ff)", "rgba(f0ead7ff)", "rgba(afccdbff)",
    "rgba(799fb2ff)", "rgba(a7af7eff)", "rgba(a7af7eff)", "rgba(c77667ff)",
  },
  angle = 37,
}
local ash = "rgba(90899388)"

hl.config({
  general = {
    col = { active_border = margin, inactive_border = ash },
    border_size = 2,
    gaps_in = 5,
    gaps_out = 11,
  },
  group = {
    col = {
      border_active = margin,
      border_inactive = ash,
      border_locked_active = "rgb(f0ead7)",
      border_locked_inactive = ash,
    },
  },
  decoration = {
    rounding = 2,
    rounding_power = 2,
    blur = {
      enabled = true,
      size = 5,
      passes = 2,
      noise = 0.009,
      brightness = 0.86,
      contrast = 0.98,
      vibrancy = 0.06,
      ignore_opacity = true,
    },
    shadow = {
      enabled = true,
      color = "rgba(1b171dd6)",
      range = 18,
      render_power = 3,
      offset = "2 6",
    },
  },
})

-- The press takes up the last three percent without bouncing.
hl.curve("inchPress", { type = "bezier", points = { { 0.28, 0.68 }, { 0.24, 1 } } })
hl.animation({ leaf = "windowsIn", enabled = true, speed = 3.0, bezier = "inchPress", style = "popin 97%" })
hl.animation({ leaf = "windowsOut", enabled = true, speed = 2.1, bezier = "inchPress", style = "popin 98%" })
hl.animation({ leaf = "border", enabled = true, speed = 2.6, bezier = "inchPress" })
hl.animation({ leaf = "workspaces", enabled = true, speed = 3.4, bezier = "inchPress", style = "slide" })

hl.layer_rule({
  name = "last-inch-damp-stone",
  match = { namespace = "^omarchy-(bar|menu|image-selector|emojis|clipboard|keyboard-panel|notifications|osd|polkit|reminders|network-qr|network-speedtest|disk-speedtest|speed-test)$" },
  blur = true,
  blur_popups = true,
  ignore_alpha = 0.18,
})
