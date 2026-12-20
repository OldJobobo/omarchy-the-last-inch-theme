# The Last Inch · Design notes

## The narrowing margin

In the first plate, try to finish the circle of the pit. How much paper would you need beyond the right edge of the page?

The next two plates give you something to measure by. Seven candles stand along a ledge. A man kneels at the well, small enough to fit inside a single arch. Across the room a painted hand reaches higher than his head. By the fourth plate the distance that matters is the one between a rat’s nose and a loose thread.

There’s just one picture between the binding on the boards and the cloth lying slack on the flags. In that picture the rim comes up from below and the walls close over the blue. The reader supplies the escape.

## Ink and paper

Imagine a private press given six pages to make a horror comic of Edgar Allan Poe’s *The Pit and the Pendulum*. The dark key is the drawing that would still tell the story if the colored inks ran out. It carries the weight of the plum shadows and the little breaks in the stone. It also has to leave room for four cold wicks and the holes between the threads.

Each picture has its own hand separation. The heat in the pit and along the closing walls takes its coral from Heated Iron (`#C77667`). Olive ties the dry stone to the painted figures. The printer can put blue into the wet patch below the boot without cooling the whole room. At the foot of the closing wall, the hot edge and the daylight each get their own narrow strip. Holding back the ink lets the paper show through. A chip on the rim and a whole path across the floor can be the same white.

Look closely at the pale side of the crescent. The gray breaks into small rosettes where the angled screens of cyan, magenta, yellow and black overlap. From a chair’s distance those dots settle into the muted color of steel. The CMYK screen is part of the illustration. The files are progressive sRGB JPEGs, 3840 × 2160 with full 4:4:4 color. Fine dots and the faint end of the smoke soften at smaller sizes.

## Light across the plates

The [opening](backgrounds/intros/01-the-pit.mp4) starts in near black. A line catches on a joint in the stone. The crescent comes clear before the dusty coral deep in the pit. The 132-frame opening lasts 5.5 seconds. Its last frame and the first frame of [the swing](backgrounds/loops/01-the-pit.mp4) decode identically.

In offscreen tests, OWE 0.2.21 faded through the matching still between the two films. On a cold start the still can also appear briefly before the opening begins.

| Plate | Follow the movement |
| --- | --- |
| 01 · The Pit | The crescent makes a full swing from left to right and back. A cold glint runs up to the rivet. Its shadow bends across three surfaces, the upright wall, the flat rim underfoot and the inner face of the pit. |
| 02 · Seven Candles | Count from the left. The first wick smokes. The plume hooks over the second. Wicks two through five stay cold. Six and seven dip in turn and keep burning. The brass, ledge and wet floor lose a little light with each dip. |
| 03 · The Well | Two drops fall from high on the wall and strike the wet flags just to the right of the well, close to the far edge of the floor. The first ring splits into two fine arcs. A bead rises above the second. Reflected light picks out a hand, a face and the higher hand in the fresco. |
| 04 · Frayed Bond | The crescent is out of sight. Its projected shadow catches the raised threads at a different height from the wood, passes over the rats and climbs the rim. The upper rat’s ears turn. On the return the nearer rat flicks an ear. |
| 05 · Closing Walls | Follow the scratch on the moving iron. The gap closes from the top. A broken slit of blue survives at the foot for twenty frames after the coral reflection fades. The opening widens again. |
| 06 · Daylight Beyond | A cloud crosses the doorway. Shade takes the sill, then the flags. The loose hem lifts, its last threads trailing behind it. A reflection lingers under the iron after the broad patch of sunlight has gone. |

Plates 01 and 04 show the same swing at separate moments. The light falls from the same angle in both views. The camera stays still. The rivet softens on the fastest part of the swing. At 24 fps that passage can look stepped on a sharp display. Compression can change individual dots near a moving edge.

Each eight-second loop holds 192 distinct frames. The next beat after frame 191 is frame 0. Some players can pause briefly when they seek back to the start. All seven films are silent H.264 High at 2560 × 1440 and 24 fps, limited-range BT.709 with 4:2:0 chroma. The six stills and seven films total 46,881,517 bytes in `backgrounds/`.

## Framing

Use 16:9 to see the whole drawing. A centered 21:9 fill keeps about 76% of the height. It clips the kneeling figure’s feet and the top of the fresco in 03, and trims the loose ends of the cloth in 06. At 32:9 only the middle half survives. Almost all the crescent goes, the lower rat is cut, the rim disappears in 05 and the cloth disappears in 06.

[Seven Candles](backgrounds/02-seven-candles.jpg) keeps all seven wicks in both wide crops. The angled card in the Quattro picker can lose the seventh at the right edge and clip the left point of the crescent in 01. Open the still to see the full count.

## Chamber inks

The [Base24 scheme](the-last-inch-base24.yaml) and [Omarchy colors](colors.toml) agree on all 24 values. All 16 ANSI entries mirror the named colors. Each bright partner is lighter than its normal partner. Olive Fresco takes ANSI blue, Blade Steel takes magenta and Afterimage takes bright blue.

These ratios use sRGB relative luminance at full opacity on Chamber Black (`#1B171D`) and Raised Stone (`#28212C`). In Foot, read the first column of ratios in reverse for Chamber Black lettering on the Afterimage selection and Last Light cursor.

| Ink | Use | Chamber Black | Raised Stone |
| --- | --- | ---: | ---: |
| Limewash `#DCD5C6` | Reading | 12.112:1 | 10.696:1 |
| Worn Lettering `#B0A9A7` | Secondary text | 7.650:1 | 6.755:1 |
| Faded Inscription `#908993` | Comments and frames | 5.211:1 | 4.602:1 |
| Afterimage `#C6DAA1` | Focus and selection | 11.749:1 | 10.374:1 |
| Last Light `#F0EAD7` | Cursor | 14.707:1 | 12.986:1 |
| Verdigris `#609682` | Success and additions | 5.209:1 | 4.599:1 |
| Plaster Ochre `#A89772` | Warning | 6.180:1 | 5.457:1 |
| Blade Steel `#799FB2` | Information | 6.247:1 | 5.517:1 |
| Heated Iron `#C77667` | Errors and deletions | 5.237:1 | 4.624:1 |
| Olive Fresco `#A7AF7E` | Paths and functions | 7.647:1 | 6.753:1 |
| Raw Plaster `#C1A18F` | Hints and parameters | 7.382:1 | 6.519:1 |
| Old Bronze `#8D8834` | Numbers | 4.806:1 | 4.243:1 |
| Dried Mortar `#967F74` | Special syntax | 4.705:1 | 4.155:1 |

Faded Inscription and Heated Iron both clear 4.6:1 on Raised Stone. Keep Old Bronze and Dried Mortar on Chamber Black for ordinary text. Both fall below 4.5:1 on the raised surface.

## Quattro

The [shell](shell.toml) gives the right edge an extra pixel. Menu, launcher and notification borders measure 2 px on the right and 1 px on the other three sides. A selected menu row keeps just the one-pixel stroke on the right.

**Bar.** For dependable labels choose the 98% solid bar. Your bar setting takes precedence. The bar, menu and dialog measurements below come from the earlier print run, before the coral and olive corrections. Across all 1,152 loop frames at 2560 × 1440, modeled minimum contrast on the solid bar was 14.87:1 for labels, 11.88:1 for alerts and 4.57:1 for empty workspaces.

Over the pit and daylight stills at the same size, the lowest modeled label contrasts in the sampled areas were 14.90:1 and 14.93:1. With transparency they fell to 1.02:1 and 1.12:1 at individual pixels. The effect on a whole letter depends on placement. In sample layouts the bright marks in 03 broke up the left group and the pale upright in 06 crossed the clock.

**Selection.** The `[launcher]` settings pair dark type with solid Afterimage at 11.749:1. In Omarchy 4.6 the dock’s app grid takes its selection colors from `[menu]`. The menu and app grid share a 15% wash and an Afterimage label. The grid leaves the label unframed. In menu searches the secondary path stays at 52% opacity and would almost disappear on solid Afterimage. Over the pit and daylight, rendered menu samples gave 8.14:1 and 8.18:1 for the name, 3.50:1 and 3.52:1 for the path.

**Dialogs.** The selected destructive action needs care. Quattro draws the red Remove label on its own red tint, independent of the menu wash. It measured only 3.78:1 over the pit and 3.83:1 over daylight. The authentication placeholder at 36% opacity reached just 2.92:1 and 2.93:1. Selected text in a focused field reached at least 4.64:1. These Omarchy 4.6 checks used offscreen components and a simulated authentication prompt, without compositor blur.

## What the installer loads

On Omarchy 4.6, the [installer](README.md#install) clones the theme from GitHub. Omarchy generates the Hyprland Lua from its template. The eight stops of the active border run at 37° from Afterimage through Last Light, Pendulum Edge, Blade Steel and Olive Fresco to a fine corner of Heated Iron. The inactive border uses Faded Inscription at 136/255 opacity. Both survive installation. Your system supplies the geometry and effects.

A trusted local link loads [the supplied Lua](hyprland.lua). It sets 2 px borders and corners, 5 px inner gaps and 11 px outer gaps. A plum shadow falls 2 px right and 6 px down. Blur runs in two passes and extends behind selected shell surfaces and their popups. Locked groups use Last Light when active and translucent Faded Inscription when inactive. Windows enter at 97% scale and leave at 98%, with a short settling motion.

The [GTK stylesheet](gtk.css) defines named colors for GTK 3 and 4 applications that import it. The theme requests [Adwaita icons](icons.theme), sets [Chromium](chromium.theme) to Chamber Black and uses Afterimage for [keyboard lighting](keyboard.rgb).

## Applications

**[btop](btop.theme)** sets gray Faded Inscription frames around blue `#1D3642` meter tracks. Afterimage picks out titles, shortcuts and selected rows. Load, used capacity and temperature rise from Verdigris through Plaster Ochre to Closing Walls. Free space, available memory and uploads run from Verdigris to Verdigris Bloom. Cache and downloads run from Blade Steel to Pendulum Edge.

**[VS Code](vscode-theme.json)** changes five colors from the 4.6 template. The editor and integrated terminal use opaque Afterimage for active selections and Olive Fresco for inactive ones. With dark text these give 11.749:1 and 7.647:1. The secondary button puts Limewash on Fresco Shadow at 8.840:1. Calculated hover contrast falls to 5.356:1 over Chamber Black and 4.918:1 over Raised Stone. Other panel colors can give lower results.

**Splinterm** can take Fresco Shadow from `base02` ahead of the explicit selection background. The tested configuration paired it with Chamber Black at just 1.370:1.

**Neovim** with Aether gave 8.840:1 on `Visual`, 7.294:1 on `CursorLine` and 3.191:1 on `PmenuSel` with inherited Limewash. If syntax colors persist, Old Bronze numbers fall to 3.507:1 on `Visual` and 2.894:1 on `CursorLine`. Aether also maps ANSI 7, 8 and 15 to `base04`, `base01` and `base05`.

## Printed matter

The rim climbs into the [specimen of inks](palette-card.png). Five stones fit across each of the first two rows, four across the next two and three across the last two. Sample the flat center of each stone for its exact sRGB value. The [index of plates](wallpaper-contact-sheet.jpg) gives the pit and the open door equal space. All six JPEGs appear in full.

Both sheets measure 3200 × 2400. Above the rule, the intervals halve from 32 units down to one. A stroke of Heated Iron closes the last interval. A broken circle signs the foot of each sheet. Newsreader sets the titles, names and italic plate numbers. IBM Plex Mono sets the codes, measures and times.

## Sources

Theme and palette by OldJobobo. The thread and cuff passage in the [README](README.md) is original to this edition. Edgar Allan Poe wrote *The Pit and the Pendulum*.

The original PNGs for 02, 04, 05 and 06 carry OpenAI content credentials naming ChatGPT as the creation software. Local checks verified the signatures and their binding to those source files. The credentials cover only the original PNGs and give no human credit. The originals for 01 and 03 carry no embedded artwork attribution. Their authorship remains unknown.
