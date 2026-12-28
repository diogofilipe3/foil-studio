# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Explanations of every feature, by tab. Names between “ ” are the ones shown in the app (t_ajuda checks it)."""


def _simple(*rows):
    """Basic features: one line each."""
    return "<table cellpadding='4'>" + "".join(f"<tr><td width='32%'><b>{a}</b></td><td>{b}</td></tr>" for a, b in rows) + "</table>"


def _full(serve, passos, ler, erros, exemplo, limites=""):
    li = lambda t, xs: f"<{t}>" + "".join(f"<li>{x}</li>" for x in xs) + f"</{t}>"
    return (f"""<h3>What it is for</h3><p>{serve}</p><h3>How to use it</h3>{li('ol', passos)}<h3>How to read the result</h3>{li('ul', ler)}<h3>Common mistakes</h3>{li('ul', erros)}<h3>Example</h3><p>{exemplo}</p>""" + (f"""<h3>Limits</h3><p>{limites}</p>""" if limites else ""))


def _a(k, t):
    return f"<a href='#{k}'>{t}</a>"


# (group, [(key, title, text, search words)]); the first page of each group is the one the “?” button opens
HELP = [
 ("Getting started", [
  ("inicio", "First steps", f"""
<p>Foil Studio brings together two programs that calculate the air around airfoils: <b>XFOIL</b> and <b>JavaFoil</b>.</p>
<h3>Usual workflow</h3>
<ol>
<li><b>Choose the airfoil.</b> In the panel on the left, type a NACA code, for example 4412, and press “Generate”.</li>
<li><b>Set the conditions.</b> Set the {_a('reynolds', 'Reynolds')}. It is the number that changes the results the most.</li>
<li><b>See the air.</b> In the “Flow” tab, change the angle and watch the map.</li>
<li><b>Read the numbers at one angle.</b> The “Point” tab has CL, CD and transition.</li>
<li><b>Calculate all the angles.</b> In the “Polars” tab, press “Calculate polar”.</li>
</ol>
<p>For several airfoils together, ground or water, start with “Assembly”.</p>
<h3>Help in each tab</h3>
<p>The “?” button, on the right of the tabs, opens the page of the tab you are in. The F1 key does the same. The search box looks through every page.</p>
""", "quick guide start workflow first steps"),
  ("palavras", "Words you will see often", _simple(
      ("Chord, c", "The straight line from the front tip to the back tip. Positions are fractions of it: x/c = 0.3 is at 30 % of "
                   "the chord."),
      ("Leading edge", "The front tip, the first the air meets."), ("Trailing edge", "The back tip."),
      ("Upper surface", "The top side of the airfoil."), ("Lower surface", "The bottom side."),
      ("Thickness", "The largest distance between the two sides, in % of chord."),
      ("Camber", "How far the mean line moves away from the chord, in %. A symmetric airfoil has camber 0."),
      ("Angle α", "The angle between the wind and the airfoil. Positive raises the leading edge."),
      ("CL", "Lift coefficient: the upward force, independent of size and speed. Negative is downforce."),
      ("CD", "Drag coefficient: the force that slows you down."),
      ("CM", "Moment coefficient: the tendency to rotate. Negative lowers the leading edge."),
      ("V", "The wind speed far from the airfoil. v/V = 1.5 is air 50 % faster than the wind."),
      ("Stall", "When the air no longer follows the upper side. CL stops rising and drag shoots up."),
      ("Converge", "The calculation works by successive attempts. It has converged when it no longer changes. If it does not "
                   "converge, there is no result."),
      ("Active airfoil", "The one selected in Assembly. That is the one XFOIL calculates."))
   + "<h3>From coefficients to forces</h3><p>Force = coefficient × ½ × air density × speed² × wing area. For "
     "example, with CL = 0.9, air at sea level (1.225 kg/m³), 15 m/s and 0.3 m²: 0.9 × 0.5 × 1.225 × 225 × 0.3 = 37 "
     "N, about 3.8 kg. This is for an infinite wing: on a real wing the force is smaller.</p>", "glossary vocabulary terms chord upper lower surface lift drag"),
  ("motores", "Which engine calculates what", _simple(
      ("XFOIL", "An isolated airfoil, with viscosity. It is the reference for CL, CD, CM and transition. Used in Point, in "
                "Polars and in the map of a single airfoil."),
      ("JavaFoil", "Several airfoils, ground, finite wing and roughness. The boundary layer is simpler and stall is an estimate. "
                   "Used in Surface, in the assembly polars and in Wing."),
      ("The app's own calculation", "The inviscid Flow map (several airfoils, ground or water) and the inverse design of one segment. These are "
                               "panel methods, like those of the other two."))
   + "<p>XFOIL and JavaFoil do not give the same CD. The difference between them is a good sign of the "
     "uncertainty.</p><h3>Limits of both</h3><p>These programs are for subsonic flow, without strong shock waves. "
     "Near stall, with very narrow gaps or very close to the ground, confirm with another method (wind tunnel or "
     "CFD). The app has no CFD.</p><p>In “Commands sent to the engines…”, in the View menu, you can read what was "
     "requested in each calculation.</p>", "xfoil javafoil difference accuracy limits cfd"),
  ("graficos", "Charts and mouse", _simple(
      ("Zoom", "Mouse wheel."), ("Pan", "Drag with the left button."), ("Reset the view", "Double-click."),
      ("Read a value", "Move the mouse over a curve."), ("Hide a curve", "Click its line in the legend. Another click shows it again."),
      ("Save", "File menu, “Save charts from this tab…”: PNG images at three times the screen resolution.")), "zoom pan image png legend"),
  ("falhas", "When a point does not converge", "\n"
                                             "<p>Sometimes XFOIL does not reach a solution. This is normal after stall, when the air is heavily "
                                             "separated.</p>\n"
                                             "<h3>What to try, in this order</h3>\n"
                                             "<ol>\n"
                                             "<li>A smaller angle.</li>\n"
                                             "<li>More “Iterations”, in “Calculation options”, on the left.</li>\n"
                                             "<li>More nodes, in “Panels”, on the left.</li>\n"
                                             "<li>With Reynolds below 100,000, “Acceleration” at 0.</li>\n"
                                             "<li>For airfoils from files with few points at the nose (Eppler, Selig), “Smooth corners”, in the “Shape” "
                                             "tab.</li>\n"
                                             "</ol>\n"
                                             "<p>In polars, the failed points are left out and the app says which ones.</p>", "did not converge convergence error failure"),
  ("menus", "Menus", _simple(
      ("“New project”", "Starts from scratch."), ("“Open project…”, “Save project”", ".foil file, with the airfoils, the conditions, the polars and the " + _a("resultados", "Results") + "."),
      ("“Save project as…”", "Saves under another name."),
      ("“Open airfoil (.dat)…”", "Reads the coordinates from a file into the active airfoil."), ("“Airfoil library…”", "Choose from the airfoils in a folder, with a drawing."),
      ("“Export geometry”", "“Full assembly (.txt, .xml, .dxf, .igs)…” is for CAD (everything except .txt needs JavaFoil). The other "
                               "options save only the active airfoil, in the XFOIL formats."),
      ("“Save charts from this tab…”", "PNG images."), ("“Report of the Results as PDF…”", "Ctrl+P. " + _a("relatorio", "What is chosen in Results") + "."), ("“Record Flow video…”", _a("video", "Particles in MP4 or GIF") + "."), ("“Flow in full screen”", "F11. Esc to exit."), ("“Undo airfoil change”, “Redo”", "Ctrl+Z and Ctrl+Y."),
      ("“Rename airfoil…”", "The name appears in the polars and in the files."), ("“Light or dark theme”", "Ctrl+T."),
      ("“Commands sent to the engines…”", "Shows what was requested from XFOIL and JavaFoil, and the reply."),
      ("“Calculate Reynolds and Mach…”", "Works them out from the speed and the chord."),
      ("“Use another xfoil.exe…”, “Use the included xfoil.exe”", "Only if you want another version of XFOIL.")), "file edit view tools export cad dxf iges save open shortcuts"),
  ("comandos", "Where each XFOIL and JavaFoil command is", "<h3>XFOIL</h3>" + _simple(
      ("NACA, LOAD", "Left panel"), ("PPAR, PANE, PCOP", "Left panel, Panels"),
      ("VISC, RE, MACH, TYPE, ITER, VPAR (N, XTR, VACC), DAMP, XYCM", "Left panel, Conditions and Calculation options"),
      ("ALFA, CL, CLI, CPWR, DUMP, VPLO, CPMN, VELS, FMOM, CREF", "Point"), ("ASEQ, CSEQ, PACC, PWRT, PGET, RGET, PREM, CINC, HINC", "Polars"),
      ("GDES: TSET, TFAC, HIGH, LERA, TGAP, FLAP, SCAL, TRAN, ADEG, DERO, UNIT, LINS, CADD, CAMB, MODI, CPLO; INTE, BEND", "Shape"),
      ("MDES: QSET, AQ, MODI, FILT, SYMM, EXEC", "Inverse design, whole airfoil"),
      ("QDES: MARK, MODI, EXEC, CPXX", "Inverse design, one segment only (same method, solved by the app)"),
      ("SAVE, PSAV, ISAV", "File menu, Export geometry"), ("BL, CPV", "Flow: Boundary layer and Cp vectors"), ("Everything else", "XFOIL console"))
   + "<h3>JavaFoil</h3>" + _simple(
      ("Geometry", "Assembly: generator, library and file"), ("Modify", "Assembly (position) and Shape (flap, thickness, camber, trailing edge, smooth)"), ("Design", "Inverse design, JavaFoil engine"),
      ("Velocity, Boundary Layer", "Surface"), ("Flowfield", "Flow"), ("Polar", "Polars"), ("Aircraft", "Wing"),
      ("Options", "Left panel, JavaFoil. Ground: Assembly"), ("Scripts", "JavaFoil")), "command gdes mdes qdes oper"),
 ]),
 ("Left panel", [
  ("painel", "What is in the panel", _simple(
      ("“NACA” and “Generate”", "Creates a 4 or 5 digit NACA airfoil. In 4412: 4 % camber, at 40 % of the chord, with 12 % thickness."),
      ("“Library…”, “Open file…”", "Use an airfoil from a coordinate file."),
      ("“Viscous flow”", "Turns on or off the " + _a("viscosidade", "viscosidade") + "."), ("“Reynolds”", _a("reynolds", "Size × speed.") + " “Calculate Re…” works it out."),
      ("“Mach”", _a("mach", "Speed relative to the speed of sound.")), ("“Ncrit”", _a("ncrit", "How clean the air is.") + " The list below has typical values."),
      ("“Upper transition”, “Lower transition”", _a("transicao", "Where the boundary layer turns turbulent") + ", if you want to force it."),
      ("“Type”", _a("tipo", "What stays fixed when CL changes.")), ("“Iterations”", "How many attempts XFOIL makes at each point. Raise it if it does not converge."),
      ("“Acceleration”", "A numerical trick of XFOIL. It does not change the converged result. With Reynolds below 100,000 try 0."),
      ("“Modified amplification (DAMP)”", "Variant of the transition calculation. It changes the results: leave it off unless you know why you want it."),
      ("“CM at x”, “CM at y”", "Point about which the moment is measured. The usual is 0.25 and 0."),
      ("“JavaFoil”", _a("opcoesjf", "Options for JavaFoil only.")), ("“Panels”", _a("paineis", "How many pieces the contour is divided into."))), "conditions naca"),
  ("reynolds", "Reynolds number", _full(
      "Compares the momentum of the air with its friction. It combines the speed, the size of the chord and the type "
      "of air in one number: Re = speed × chord ÷ viscosity. A small model and a large wing with the same shape have "
      "different Reynolds numbers, and so different results.",
      ["Press “Calculate Re…”.", "Enter the speed, the chord and the altitude.", "Accept the values. Or type the number directly in “Reynolds”: 1e6, 500k and 200 000 are all accepted.",
       "Calculate the polars again: the old ones keep the Re they were made with."],
      ["High Re (more than 1 million): thin boundary layer, less drag, higher maximum CL.", "Low Re (less than 200,000): the air separates easily and can form a separation bubble. Thick airfoils lose a "
                                                                                             "lot."],
      ["Leaving the default value (1 million) for a small model. The CD comes out too good.",
       "Forgetting the scale in Assembly. The Reynolds number is for a unit chord; each airfoil uses the one for its "
       "own chord. A flap with chord 0.3 works at 30 % of the Re.",
       "Comparing with a table made at another Re."],
      "Wing with a 200 mm chord at 15 m/s, at sea level: Re ≈ 205,000. A NACA 4412 at 4° in XFOIL: with Re = 100,000 "
      "it gives CD 0.0196; with 1 million, 0.0072; with 5 million, 0.0053. CL barely changes (0.89 to 0.93).",
      "Below about 50,000 the results are very sensitive and less reliable, in either engine."), "re speed velocity chord size viscosity calculate"),
  ("mach", "Mach", "<p>It is the speed divided by the speed of sound. Below 0.3 it hardly matters and you can leave "
                   "0.</p><p>XFOIL corrects the pressures with a formula for compressible air (Kármán-Tsien). It is only valid "
                   "while the air is subsonic almost everywhere: if the supersonic region near the airfoil is large, the result "
                   "is no longer reliable, and “Point” warns you. The velocities on the Flow map do not have this "
                   "correction.</p><p>The <b>critical Mach</b>, in the “Surface” tab, is the speed at which the air first reaches "
                   "the speed of sound.</p>", "sound compressible supersonic critical"),
  ("ncrit", "Ncrit: how clean the air is", _full(
      "The air next to the wing starts smooth (laminar) and ends agitated (turbulent). The change happens when small "
      "disturbances grow too much. Ncrit says how much they have to grow: it is the exponent n of the eⁿ method. "
      "Clean air takes longer to become turbulent, so its Ncrit is higher.",
      ["Choose an environment in the list below “Ncrit”, or type the number.", "Use 9 if you do not know: it is an average wind tunnel.", "Calculate with two values, for example 5 and 9. If the results change a lot, the airfoil is sensitive to "
                                                                                                                                       "dirty air."],
      ["Higher Ncrit: transition moves back, there is more laminar air and, as a rule, less drag.", "Lower Ncrit: transition moves forward. At low Re this can even help, because it shortens the separation "
                                                                                             "bubble."],
      ["Using 9 for very disturbed air. Behind another object, or close to the ground, a lower value makes sense (4 "
       "to 6).", "Thinking that it changes JavaFoil. Ncrit is for XFOIL only."],
      "NACA 4412 at 4°, Re = 500,000: with Ncrit 4 the upper transition is at 43 % of the chord; with 9, at 51 %; "
      "with 12, at 54 %. CD barely changes in this case (0.0092; 0.0089; 0.0090).",
      "It is a chosen value, not a measured one. It does not represent insects or scratches: for that, force the "
      "transition."), "critical n turbulence en eⁿ amplification environment"),
  ("transicao", "Transition: free or forced", _full(
      "Transition is the point where the boundary layer goes from laminar to turbulent. The laminar one has less "
      "drag, but separates easily. The turbulent one has more drag, but stays attached to the wing better. You can "
      "let XFOIL calculate the point (free) or impose it (forced), as a rough strip glued to the wing does.",
      ["Free: leave “Upper transition” and “Lower transition” at 1.", "Forced: type the position, for example 0.1 for 10 % of the chord.", "See where it ended up, in the “Point” tab, in “Upper transition” and “Lower transition”."],
      ["The number is x/c: 0.46 means there is laminar air over 46 % of the chord.", "1 means the air stays laminar to the end.", "When the angle increases, the upper transition moves forward."],
      ["Thinking that the value is an order. If the natural transition comes before that point, the natural one "
       "counts.", "Swapping the sides on an inverted airfoil: “Upper transition” is always the one on the side that is on top."],
      "NACA 4412 at 4°, Re = 500,000. Free: transition at 51 %, CD 0.0089. Forced at 10 % on both sides, as on a "
      "dirty wing: CD 0.0143, 60 % more, and CL drops from 0.91 to 0.86.",
      "XFOIL assumes that transition happens at a point. In reality it takes up a region."), "laminar turbulent turbulator trip strip forced xtr"),
  ("viscosidade", "With or without viscosity", _full(
      "Real air has friction. Without viscosity, the calculation pretends it does not: it is fast and shows the "
      "pressures well, but there is no drag, no boundary layer and no stall. With viscosity, XFOIL takes all of that "
      "into account.",
      ["Leave “Viscous flow” on to get design numbers.", "Turn it off to understand what viscosity changes, or when you only want pressures at small angles.",
       "In Flow, read the line above the map: it always says whether that map includes viscosity, and why."],
      ["Without viscosity CL is higher and CD does not exist.", "At small angles the difference is small. Near stall it is huge.",
       "In the pressure chart in Point, the grey “Inviscid” curve is the same wing without viscosity."],
      ["Believing the maximum CL without viscosity: with no stall, CL keeps rising.", "Comparing a map with viscosity to one without."],
      "NACA 4412, Re = 1 million. At 4°: CL 0.99 without viscosity and 0.91 with. At 16°: 2.40 without and 1.62 with.",
      "The Flow map only has viscosity with one airfoil, no ground and no water, because that is what XFOIL can "
      "calculate."), "inviscid potential friction drag viscous"),
  ("tipo", "Polar type: what stays fixed", _simple(
      ("1: Fixed Re and Mach", "Same speed and same chord at every angle. This is the wind tunnel case and the most used."),
      ("2: Fixed Re·√CL and Mach·√CL", "Aircraft in level flight: with more CL it flies slower, and the Reynolds number drops."),
      ("3: Fixed Re·CL", "Fixed lift and speed: it is the chord that changes."))
   + "<p>In types 2 and 3, the number you type is the product, that is, the Reynolds number for CL = 1. “Calculate "
     "Re…” does the right sum for each type. JavaFoil always uses fixed Re and Mach.</p>", "type 1 2 3 level flight"),
  ("opcoesjf", "JavaFoil options", _simple(
      ("“Stall”", "JavaFoil does not calculate stall: it estimates it with a rule. For several airfoils, the author recommends "
                  "Eppler."),
      ("“Transition”", "The rule that decides when the boundary layer turns turbulent. Drela's are the closest to XFOIL."),
      ("“Finish”", "Smooth, painted, rough or dirty surface. It changes transition and friction."),
      ("“Aspect ratio”", "Span divided by the mean chord. 0 is an " + _a("asafinita", "infinite wing") + "."), ("“Sweep angle”", "How far the wing is angled back."))
   + "<p>These options do not affect the XFOIL results.</p>", "stall eppler calcfoil roughness aspect ratio sweep"),
  ("paineis", "Panels", "<p>The contour is divided into straight segments, the panels. More panels give more detail and take longer. "
                         "The default, 160, is enough for almost everything.</p>" + _simple(
      ("“Number of nodes”", "Up to 494. Raise it to 200 to 300 if there are separation bubbles or if the calculation fails."), ("“Bunching”", "How much they gather where there is more curvature."),
      ("“TE/LE ratio”", "Relative size at the trailing edge and at the leading edge."), ("“Refined ratio”, “Refine upper”, “Refine lower”", "Finer panels in an x/c range, for example 0.4 to 0.6."),
      ("“Use the points in the file”", "Redistributes nothing. Only useful if the file has many well spaced points.")), "nodes mesh number of panels"),
 ]),
 ("Assembly", [
  ("montagem", "What you do in this tab", "<p>Here you put several airfoils together and place each one where it belongs. Even with a single airfoil, "
                                               "this is where you rotate it, invert it and turn on the ground.</p>" + _simple(
      ("“View”, “Move”, “Rotate”", "What the mouse does when you drag on the drawing. Rotation is about the pivot."), ("“Points”", "Shows the contour points."), ("“Fit”", "Resets the view."),
      ("“Add”", "Adds a NACA airfoil. It goes behind the others."), ("“Library…”, “File…”", "Add airfoils from files. A file can hold several."),
      ("“JavaFoil generator…”", "22 airfoil families, for example NACA, Joukowsky and Parsec. Needs JavaFoil."),
      ("Table", "Type the chord, the angle and the leading edge position directly. Untick an airfoil to leave it out of the "
                 "calculations."),
      ("“Duplicate”, “Delete”, “Edit shape”", "For the airfoil or airfoils selected in the table. The last one opens the Shape tab."),
      ("“Move”, “Rotate”, “Scale”", "The same as with the mouse, but with numbers, for the selection."),
      ("“Mirror vertically”", "Turns it upside down: the wing now makes downforce."), ("“horizontally”", "Swaps the front with the back."),
      ("Surface at y = 0", _a("solo", "Ground") + " or water. “Place” puts the assembly at the distance you type."))
   + "<h3>Angles</h3><p>The angle of each airfoil adds to that of the wind. Rotated −10° in the table and with α = "
     "4°, the airfoil meets the air at −6°. XFOIL already takes this into account. The coefficients of the whole "
     "assembly refer to a unit chord.</p>", "several airfoils move rotate scale mirror invert pivot duplicate generator table"),
  ("fenda", "Gap between airfoils", _full(
      "A wing with a flap or a second element lets air through the gap between the two. The airfoils help each "
      "other: the rear one pulls the air over the front one, and together they give much more force than each one "
      "alone.",
      ["Add the second airfoil with “Add”.", "In the table give it a chord and an angle, for example 0.3 and 25. A positive angle raises the front and "
                                                    "lowers the rear tip, like an open flap.",
       "Use “Move” to bring it to the trailing edge of the first.", "Read the “Minimum gap”, below the drawing. It is a fraction of a unit chord: 0.02 is 2 %.", "In Polars, calculate with “JavaFoil, full assembly”."],
      ["Usual gaps are between 1 and 3 % of the chord.", "The “Surface” tab shows the pressure on each airfoil.", "In Polars, the option “JavaFoil, selection within the assembly” tells you how much each one does."],
      ["Airfoils touching: the app warns you and does not calculate.", "Looking for the best gap with JavaFoil alone. It does not see the boundary layers mixing, so it thinks that "
                                                                "narrower is almost always as good or better."],
      "NACA 4412 with a 4412 of chord 0.3 behind it, rotated 25°, at 0° in JavaFoil (Re = 1 million): alone CL 0.51. "
      "With the flap and a 2 % gap, 2.55; with 8 %, 2.28.",
      "The values are for comparing ideas. In reality, below about 1 % the two boundary layers merge and the force "
      "drops. XFOIL only calculates one airfoil at a time and is not used here."), "flap slot several elements two airfoils distance minimum gap"),
  ("solo", "Ground effect", _full(
      "Close to the ground, the air passing under the airfoil is squeezed. On an inverted wing it speeds up, the "
      "pressure drops and downforce grows.",
      ["Turn the airfoil over with “Mirror vertically”, if you want downforce.", "In Surface at y = 0, choose “Ground”.", "Type the “Distance” and press “Place”. It is the distance from the lowest point to the ground, in chords: 0.2 "
                                                                                                                    "on a 300 mm chord is 60 mm.",
       "See the map in Flow.", "For the numbers, calculate in Polars with “JavaFoil, full assembly”."],
      ["Negative CL is downforce. More negative is more force.", "The ground is the line y = 0. The wind stays horizontal and the angle α " + _a("roda", "tilts the assembly") + " about the pivot."],
      ["Believing the map CL with the wing almost touching the ground. Without viscosity there is no stall and the "
       "value grows without limit.", "Choosing XFOIL in Polars: it ignores the ground.", "Changing the angle and forgetting that it changes the height. The distance you type in “Distance” is at α = "
                                                                                                                                                                            "0°. Flow tells you what it is at each angle; if the wing hits the ground, the app warns you and does not "
                                                                                                                                                                            "calculate."],
      "Inverted NACA 4412 at 0°, JavaFoil, Re = 1 million. Far from the ground: CL −0.51. At 0.5 chords: −0.67. At "
      "0.2: −1.12. At 0.1: −2.01.",
      "The ground behaves as if it moved with the air, with no boundary layer of its own. Below about 0.1 chords, or "
      "near stall, the values are exaggerated: in reality the boundary layer blocks the passage and the force ends "
      "up dropping."), "ground height distance downforce inverted wing surface"),
  ("agua", "Water", "<p>“Water, with the airfoil below” is for a hydrofoil: the water surface is at y = 0 and the assembly is "
                   "below it.</p><p>It is only valid at high speed (infinite Froude number, where the surface makes no waves that "
                   "matter) and only exists in the Flow map, without viscosity. There are no polars with water: version 2.25 of "
                   "JavaFoil gives impossible velocities in that mode, so the app does not use it.</p>", "hydrofoil froude free surface"),
 ]),
 ("Shape", [
  ("forma", "What you do in this tab", "<p>Changes the shape of the active airfoil. Each change goes into a list, and the airfoil is always rebuilt "
                                            "from the original: you can remove one from the middle without losing the others.</p>" + _simple(
      ("“Show panels”", "The points used in the calculation."), ("“Mean line”", "The line halfway through the thickness."), ("“Original airfoil”", "The airfoil before the changes, dashed."), ("“Curvature”", _a("curvatura", "Chart for catching defects in the contour.")),
      ("“Edit contour with the mouse”", "Drag the contour to deform it. The slider next to it sets the width of the area that moves."),
      ("“Apply”", "Makes the " + _a("modificar", "modification") + " chosen in the list."), ("“Invert airfoil”", "Turns the airfoil upside down. Another click restores it."),
      ("“Remove”, “Remove all”", "Take changes off the list."), ("Properties", "Thickness, camber, nose radius, area and inertias. The inertias are for wing strength calculations.")), "geometry edit invert thickness"),
  ("modificar", "List of modifications", _simple(
      ("“Maximum thickness and camber”", "You type the new values, in % of chord."), ("“Scale thickness and camber”", "Multiplies the current values."), ("“Position of the maximums”", "Pulls the thickest area or the camber forward or back."),
      ("“Leading edge radius”", "Rounder or sharper nose. Rounder usually delays stall."), ("“Trailing edge thickness”", "Opens or closes the rear tip. Useful for being able to build it."),
      ("“Flap”", "Bends the rear part. Positive is down. It does not open a gap."), ("“Smooth corners”", "Adds points where the contour has corners."),
      ("“Add camber line”", "Adds a mean line written by you, one x y pair per line."), ("“Add ΔCp load”", "Adds the camber that gives a certain pressure difference between the two sides."),
      ("“Blend with another airfoil”", "0 is the current one, 1 is the other, 0.5 is halfway."), ("“Linear vertical scale”", "Thickens or thins differently at the front and the back."),
      ("“Scale x and y”", "Stretches the airfoil. Note: the Reynolds number is still that of a unit chord."), ("“Translate”", "Moves the airfoil."), ("“Rotate”", "Rotates it about the origin."), ("“Level the chord”", "Makes the chord horizontal."), ("“Normalise the chord”", "Unit chord, with the nose at the origin."),
      ("“JavaFoil: plain flap”", "Another flap, with the hinge at mid thickness."), ("“JavaFoil: thickness”, “JavaFoil: camber”", "Change one without touching the other."), ("“JavaFoil: trailing edge”", "Opens or closes the rear tip."),
      ("“JavaFoil: smooth”", "Removes irregularities. Try 0.1.")), "flap thickness camber edge radius blend rotate normalise smooth"),
  ("curvatura", "Curvature chart", _full(
      "Shows how much the contour bends at each point. The air feels curvature more than shape: a defect you cannot "
      "see in the drawing shows up here as a tooth, and then as a pressure spike.",
      ["Turn on “Curvature”. The chart appears below the airfoil.", "Look for teeth or steps along the two lines.", "If there are any, use “Smooth corners” or “JavaFoil: smooth” and compare with the grey dashed line, which is "
                                                                                                                          "the original."],
      ["Positive value: the contour is convex, like a ball. Negative: it is concave, with a hollow.", "Zero: it is a straight line.", "A smooth line is a good sign. A run of teeth usually comes from a file with few decimals.",
       "Near the nose the value is tens of times larger and goes out of view. Double-click shows everything."],
      ["Being alarmed by the spike at a flap hinge: there really is a corner there.", "Smoothing too much: the thickness and the nose change too. Check in Properties."],
      "The nose radius is 1 divided by the maximum curvature. On the NACA 0012 the maximum curvature is about 64, "
      "which gives a radius of 0.0157 of the chord.",
      "It is the curvature of the panels used in the calculation, worked out as in XFOIL's CPLO command and "
      "multiplied by the chord. With very few panels, the line loses detail."), "cplo radius nose defects waviness smooth"),
 ]),
 ("Flow", [
  ("escoamento", "What you do in this tab", "<p>Shows the air around the assembly. Change the angle with the slider or the arrow keys.</p>" + _simple(
      ("“Rotate the wind”, “Rotate the airfoil”", _a("roda", "What tilts in the drawing") + ". The numbers are the same."),
      ("Colour", "“Pressure Cp”, “Velocity v/V” or “No colour”. The list next to it chooses the " + _a("cores", "paleta") + "."), ("Scale ±", "Raise it to see the peaks, lower it to see small differences."),
      ("“Streamlines”", "The path of the air. The number next to it says how many. Close together: fast air. Far apart: slow air."), ("“Time marks”", "Points at equal time intervals. They show that the air on top arrives first."),
      ("“Particles”", "Air in motion."), ("“Tufts”", "Short threads that point where the air is going."), ("“Cp contours”", "Join points with the same pressure."),
      ("“Cp vectors”", "Arrows on the surface: blue pulls outwards, orange pushes inwards."), ("“Boundary layer”", _a("mapa", "Thickness, transition and separation.")),
      ("Mouse over the map", "Reads the velocity, the pressure and the direction at that point."), ("“Fit”", "Resets the view."), ("“Measure”", _a("medir", "Charts of the air along a line, next to the wall, in the wake and in slots") + "."), ("“Pin map” and “Subtract”", _a("subtrair", "The difference between two maps") + "."),
      ("“Check with JavaFoil”", "Compares the inviscid calculation with JavaFoil's at 1200 points and gives the difference.")), "map colour lines particles tufts"),
  ("roda", "The angle rotates the wind or the airfoil", _full(
      "The angle of attack is the angle between the wind and the airfoil. To draw it, you can tilt either one. "
      "Choose the view that feels most natural to you.",
      ["In “Flow”, choose in the list next to the angle.", "“Rotate the wind”: the airfoil stays horizontal and the air comes in tilted. This is how XFOIL works.",
       "“Rotate the airfoil”: the air comes in horizontal and the airfoil raises its nose when α is positive, as in a "
       "wind tunnel.", "The choice is saved and also applies to the airfoil drawing in “Point”."],
      ["CL, CD, CM and pressures are the same in both modes. Only the view changes.", "Lines, particles, vectors, boundary layer and wake rotate with the airfoil.",
       "Several airfoils rotate as a single body, about the Assembly pivot, marked with a cross.", "The value under the mouse is the same at the same point of the airfoil. The x and y coordinates and the air "
                                                                                                    "direction are those of the drawing."],
      ["Confusing this with rotating the airfoil in Assembly or in Shape. There the shape or the position really "
       "change, and the angle adds to α.", "Thinking that positive α is always more downforce on an inverted airfoil. It is the opposite: there, more "
                                                                                                                                   "downforce needs negative α."],
      "NACA 4412 at 6°, Re = 1 million: XFOIL gives the same CL and the same CD with the wind at 6° and with the "
      "airfoil tilted 6°.",
      "With ground or water there is only “Rotate the airfoil”, because the ground is parallel to the wind. In that "
      "case it is not just the view: tilting brings one end closer to the ground, and the result changes. The line "
      "above the map gives the distance to the ground at that angle. If the assembly hits the ground, there is no "
      "map, and the polars only cover the possible angles."), "horizontal wind angle of attack tilt rotate view tunnel"),
  ("cores", "Colour palettes", _simple(
      ("“Blue and orange”", "The default. Blue is always faster air, in pressure and in velocity. The middle is neutral: air equal to the "
                           "wind. It also works for most colour-blind people."),
      ("“Blue and red”", "Similar, with red at the highest value."), ("“Rainbow (CFD)”", "The one you see in many CFD programs: from blue, the lowest value, to red, the highest."),
      ("“Viridis”, “Inferno”", "Brightness rises evenly from the lowest value to the highest. They do not create borders that do not exist."),
      ("“Cividis (colour-blind)”", "Made to read the same way with or without colour blindness."), ("“Greys”", "Good for printing in black and white."), ("“Invert colours”", "Swaps the ends of the scale."))
   + "<h3>How to read it</h3><p>The scale next to it always shows the lowest value on the left and the highest on "
     "the right. Note: in pressure, fast air is the <b>low</b> value; in velocity, it is the <b>high</b> value. So, "
     "in the rainbow, fast air is blue on the pressure map and red on the velocity "
     "map.</p><h3>Limits</h3><p>Colours do not change any calculation. In the rainbow, yellow and cyan look like "
     "bands that the air does not have: to compare values, read the number with the mouse. The Cp vectors always "
     "have the same colours: blue pulls, orange pushes. The choice is saved for next time.</p>", "palette colormap rainbow viridis colour color blind blindness grey invert jet legend"),
  ("mapa", "Map with boundary layer and wake", _full(
      "With a single airfoil, the map uses the XFOIL solution and shows the air slowed next to the wall (boundary "
      "layer) and behind the airfoil (wake). That is where drag comes from.",
      ["Use a single visible airfoil, no ground or water, with “Viscous flow” on.", "Choose the angle and wait. While you move it, the map is inviscid; when you stop, XFOIL calculates and the "
                                                                                        "map changes.",
       "Turn on “Boundary layer” to see the green line (δ*), the triangle (transition) and the red square "
       "(separation).", "Zoom in next to the wall to see the velocity profiles, as thin lines."],
      ["Band of slow air that thickens towards the back (orange, in the default colours): the boundary layer growing.", "Thick band leaving the wing before the trailing edge: separated air, near stall.", "The line above the map always says whether there is viscosity. If there is not, it says why."],
      ["Reading the inviscid map as if it were real air: it has no wake and no stall.", "Drawing conclusions beyond stall. The real air there is unsteady and the map is only an average."],
      "NACA 4412, Re = 1 million. At 4° you see only a thin band and a narrow wake. At 16° the air on top is "
      "separated over more than a third of the chord, and the app warns you.",
      "The surface velocity, the thicknesses and the drag are XFOIL's. The shape of the velocity inside the layer "
      "and the wake is a model fitted to those values. A layer thinner than the points of the drawing does not show: "
      "zoom in to see it."), "viscosity wake separation boundary layer solution xfoil"),
  ("medir", "Measuring the air on the map", "<p>The “Measure” list opens a chart next to the map. The values come from the solution and not from the picture: they do not change with the zoom.</p>" + _simple(
      ("“Cut line”", "The air along a line. Drag ends A and B, or type the positions. “Vertical” and “Horizontal” straighten it."),
      ("“Boundary layer”", "The air speed from the wall outwards, at a point on the surface. Only on the map with viscosity."),
      ("“Wake”", "The slower air behind the airfoil. The wider and slower it is, the higher the drag. Only on the map with viscosity."),
      ("“Slot and ground”", "The air at the narrowest place between two airfoils, or between an airfoil and the ground. It is a calculation without viscosity: in reality less air gets through."),
      ("“Zoom in”", "Brings the map closer to the place measured. “Fit” goes back."), ("“Table…”", "The points on the chart, for Excel."))
   + "<h3>Boundary layer: the numbers</h3>" + _simple(
      ("δ", "The thickness: the height where the air already moves at 99 % of the outside speed."), ("δ* and θ", "How much the layer pushes the air outwards, and how much momentum the air lost in it."),
      ("H", "It is δ* divided by θ. In a healthy turbulent layer it is around 1.4 to 1.6. Above 2.4 it is close to separating. In a laminar one, 2.6 is normal."))
   + "<p>δ*, θ, H and Cf are the XFOIL ones at that point. The curve is the model of the " + _a("mapa", "map with viscosity") + ", fitted to them.</p>", "measure cut boundary layer wake slot ground flow rate thickness velocity profile"),
  ("subtrair", "Pinning and subtracting maps", _full(
      "Shows what changed in the air between two cases: two angles, with and without a flap, or two airfoils.",
      ["With the first case on screen, press “Pin map”.", "Change the angle, the flap or the airfoil.", "Under “Subtract”, choose the map you pinned."],
      ["Zero is the neutral colour, in the middle of the scale. Above zero, the map on screen has more than the pinned one.", "The difference in CL is below the map.", "The pinned airfoil is drawn dashed where it does not match this one.", "With “Measure” on, the chart shows the curves of both."],
      ["Subtracting a map without viscosity from one with viscosity. The name of the pinned map says when it has no viscosity."],
      "NACA 4412, Re = 1 million, 8° minus 4°: CL rises by 0.39, the air gets faster on top and the upper boundary layer thickens.",
      "Pinned maps are not saved with the project. Palettes with no neutral colour in the middle are replaced by “Blue and orange”."), "difference subtract pin compare maps flap before after"),
  ("video", "Full screen and video", "<p>“Full screen”, or F11, shows only the map. “Show controls” brings back the angle and the colours. Esc to exit.</p>"
      "<p>“Record video…” saves the particles moving with the air, with the view and the colours on screen. The MP4 lasts 6 seconds and the GIF 4. The air stays the same from start to end: XFOIL gives a solution that does not change in time.</p>", "full screen video mp4 gif record particles f11"),
 ]),
 ("Point", [
  ("ponto", "What you do in this tab", "<p>Calculates the active airfoil at a single angle, with XFOIL.</p>" + _simple(
      ("“Angle α”, “CL”, “Inviscid CL”", "What you want to set. With CL, XFOIL finds the angle that gives it."), ("“Calculate”, “Recalculate on change”", "By hand, or by itself at each change."),
      ("“Pin curve”, “Clear pinned”", "Keeps the pressure curve on the chart to compare it with the next one."), ("“Reference Cp…”", "Adds measurements from a text file with two columns: x/c and Cp."), ("“Table…”", "All the numbers, to copy to Excel or save as CSV."),
      ("“Compare with JavaFoil”", "Adds the JavaFoil curves, dashed. Its pressure ignores the boundary layer: compare it with the Inviscid curve."),
      ("Velocity at point, “Read”", "Velocity at an x, y point of your choice. Here XFOIL ignores the wake; the Flow map includes it."))
   + "<h3>The numbers at the top</h3>" + _simple(
      ("CL, CD, CM", "Lift, drag and moment."), ("CL/CD", "How much lift there is for each unit of drag. More is better."),
      ("Friction CD, pressure CD", "The two parts of drag. The pressure part grows when the air separates."), ("Upper and lower transition", _a("transicao", "Where the air turns turbulent") + ", in x/c."),
      ("Minimum Cp", "The suction peak."), ("Hinge", "The effort needed to hold the flap, if there is one.")), "angle cl cd cm table pin"),
  ("cp", "Pressure Cp", _full(
      "Shows the pressure along the airfoil. This is where lift comes from. Cp = 0 is the pressure of the air far "
      "away, Cp = 1 is the air stopped against the nose, and negative values are suction.",
      ["Choose the angle.", "Look at the “Pressure distribution” chart. The axis is upside down, with suction at the top, as is customary.", "Use “Pin curve”, change the angle and compare."],
      ["The area between the two curves is the lift.", "High peak at the nose followed by a steep rise in pressure: the air has to slow down quickly and may separate.", "Flat region followed by a step: separation bubble.", "Almost flat line up to the trailing edge: separated air."],
      ["Reading the chart the wrong way round: up is less pressure.", "On an inverted airfoil, the larger suction is on the bottom side."],
      "NACA 4412, Re = 1 million: at 4° the minimum Cp is −1.2; at 10° it is −4.1. Suction grows a lot and "
      "concentrates at the nose.",
      "With Mach, a line marks the critical Cp, beyond which the air is supersonic. If the area past it is large, "
      "the result is not reliable."), "pressure suction distribution pressure coefficient"),
  ("camadalimite", "Boundary layer", _full(
      "It is the thin film of air slowed by the surface. Friction comes from it, and it decides when the air "
      "separates. The chart on the right shows its quantities along the airfoil.",
      ["Choose the quantity in the list above the chart on the right.", "“Include wake” also shows the air behind the airfoil.", "“Log scale” helps when the values vary a lot.", "In the drawing below the pressures, the orange line is the effective body: the shape that the outside air "
                                                                                                                                                                                     "feels."],
      ["<b>“Displacement thickness δ*”</b>: how far the film pushes the outside air away.", "<b>“Momentum thickness θ”</b>: how much momentum the air has lost. At the end of the wake it gives the drag.",
       "<b>“Skin friction Cf”</b>: at zero or below, the air is separated.", "<b>“Shape factor H”</b>: " + _a("fatorh", "tells you if it is close to separating") + ".",
       "<b>“Amplification N (transition)”</b>: grows up to Ncrit, and that is where transition happens.", "<b>“Edge velocity Ue/V”</b>: the speed of the air just outside the film.",
       "<b>“Local Reynolds Reθ”</b>, <b>“Dissipation CD′”</b> and <b>“Maximum shear stress √Cτ”</b>: internal "
       "quantities of the method, for those who want to study it."],
      ["Confusing δ* with the total thickness of the film. The total is several times larger.", "Looking for the boundary layer with “Viscous flow” off: it does not exist."],
      "NACA 4412, Re = 1 million, at 90 % of the chord, on top: at 4° δ* is 0.4 % of the chord; at 14° it is 5 %. "
      "The outside air now goes around a much thicker body, and CL stops rising.",
      "XFOIL uses a two-equation model, well tested for small separation. With large separation, CL is usually too "
      "high."), "delta theta cf friction thickness film separation dstar"),
  ("fatorh", "Shape factor H", _full(
      "Describes the shape of the velocity inside the boundary layer: H = δ* ÷ θ. A low H is a full film, with fast "
      "air almost down to the wall. A high H is a tired film, about to separate.",
      ["In “Point”, choose “Shape factor H”.", "Follow the curve of the upper side, from the nose to the back.", "Raise the angle and see where H starts to grow near the trailing edge."],
      ["Laminar: 2.2 to 2.6 is normal. Near 4, it separates.", "Turbulent: 1.3 to 1.8 is healthy. Above about 2.5 to 3 it is separating.", "Sudden drop, from 3 or 4 to 1.5: that is transition.", "High peak followed by a drop: separation bubble."],
      ["Using the same limit for laminar and turbulent. An H of 2.5 is good in one and bad in the other. Check first "
       "where transition is.", "Being alarmed by the wake: just behind the trailing edge H changes quickly and that is normal."],
      "NACA 4412, Re = 1 million, on top, at 90 % of the chord: 1.6 at 4°, 2.2 at 10° and 6.2 at 14°. Between 10° "
      "and 14° the air separated at the back.",
      "In the “Surface” tab, JavaFoil shows H₁₂, which is the same H, and H₃₂, which goes the other way: it drops "
      "when the air is close to separating."), "h12 h32 separation shape delta theta"),
 ]),
 ("Surface", [
  ("superficie", "Surface: all the airfoils at once", _full(
      "Shows a quantity along all the airfoils of the assembly, at several angles, calculated by JavaFoil. This is "
      "the tab for seeing how a flap or the ground changes the pressure on the front airfoil.",
      ["Choose the quantity in the list.", "Type the angle range and the step. The maximum is 8 angles.", "Press “Calculate”. “Table…” gives the numbers."],
      ["Each colour is an angle and each line style is an airfoil.", "Cp: suction at the top, as in Point.", "For pressure, velocity and Mach, the critical Mach of each angle appears below.",
       "“First cell height for CFD, y⁺ = 1” gives the height that the first mesh layer should have, in % of chord, if "
       "you are going to do CFD in another program."],
      ["Comparing this Cp with the one in Point. This one ignores viscosity.", "Trying with water: it is not available."],
      "NACA 4412 at 0, 4 and 8°: the suction peak grows and moves closer to the nose, just as in Point.",
      "The pressures and velocities are inviscid. The boundary layer is calculated afterwards, with simpler formulas "
      "than XFOIL's, and does not change the pressures."), "javafoil distribution pressure velocity cfd mesh y+ critical mach"),
 ]),
 ("Polars", [
  ("polares", "Polars", _full(
      "A polar is the airfoil calculated at many angles in a row. It is the full picture: how much it lifts, how "
      "much drag it has, when it stalls and at what angle it works best.",
      ["In “Calculate with”, choose the engine. “XFOIL and JavaFoil, active airfoil” gives both to compare.", "Type the range and the step of the angle. From −6 to 16, in steps of 0.5, is a good start.",
       "In Re, leave it empty to use the one in Conditions, or type several, for example 100k 200k 500k.", "Press “Calculate polar”.", "Choose what each chart shows in the list above it."],
      ["<b>CL vs α</b>: rises almost in a straight line. Where it bends and drops is stall.", "<b>CL vs CD</b>: the further left, the less drag for the same lift.", "<b>CL/CD vs α</b>: the highest point is the most efficient angle.", "<b>CM vs α</b>: sudden changes warn you that the air is separating.",
       "<b>A solid line with filled dots is XFOIL. A dashed line with empty squares is JavaFoil.</b> When both are "
       "calculated, the same colour is the same airfoil at the same Re.",
       "In the table, the ≥ sign on maximum CL warns that the maximum is at the end of the range: sweep more angles."],
      ["A step that is too large and skips the CL peak.", "Believing the maximum CL to the last decimal. XFOIL usually gives it too high.", "Putting polars with different Reynolds numbers on the same chart without noticing."],
      "NACA 4412, Re = 1 million, XFOIL: CL = 0 at −4.3°, best CL/CD of 133 at 5.5° and maximum CL of 1.63 at 15°. "
      "This is an infinite wing: on a real wing CL/CD is much lower (see " + _a("asafinita", "Finite wing") + ").",
      "Beyond stall the points fail or are only approximate. “Retry failed points” tries again from the neighbours; "
      "the ones still missing are listed."), "polar cl cd efficiency stall sweep compare xfoil javafoil legend reynolds"),
  ("paracima", "Downforce in the polars", "<p>With the airfoil inverted, downforce is <b>negative</b> CL.</p><ol><li>Invert the airfoil: “Invert "
                                               "airfoil” in Shape, or “Mirror vertically” in Assembly.</li><li>Sweep negative angles, for example from −16 to "
                                               "6.</li><li>In the table, read the <b>Downforce</b> columns: the minimum CL and the best ratio to "
                                               "drag.</li></ol><h3>Example</h3><p>Inverted NACA 4412, Re = 1 million: XFOIL gives a minimum CL of −1.62 at "
                                               "−15° and JavaFoil −1.65 at −13°. The best CL/CD is −133 in XFOIL and −109 in JavaFoil.</p><p>The polar name "
                                               "includes the word “inverted”, in both engines.</p>", "inverted downforce negative wing"),
  ("botoespolar", "Table buttons and engines", _simple(
      ("“XFOIL, active airfoil”", "An isolated airfoil."), ("“XFOIL and JavaFoil, active airfoil”", "The same airfoil in both engines."), ("“JavaFoil, full assembly”", "All the visible airfoils, with ground if it is on."),
      ("“JavaFoil, selection within the assembly”", "The air includes every airfoil, but the coefficients are only for those selected in Assembly."), ("Sweep CL", "Goes through values of CL instead of the angle. Only in XFOIL."), ("“Cancel”", "Stops the calculation and keeps what is already done."),
      ("Box in the table", "Shows or hides the polar."), ("“View points…”", "The numbers, to copy. You can also delete bad points."), ("“Rename…”", "Changes the name of the polar."), ("“Use this geometry”", "Restores the airfoil and the conditions the polar was made with."),
      ("“Export…”, “Import polar…”", "XFOIL or CSV files. It also reads measurements in the XFOIL reference format."), ("“Delete”", "Takes the polar off the list.")), "export import csv delete cancel"),
 ]),
 ("Results", [
  ("resultados", "Results: XFOIL and JavaFoil together", _full(
      "Puts XFOIL and JavaFoil on the same charts, for the same airfoil and the same conditions. It also works for seeing just one of them, comparing assemblies and making a report.",
      ["In the column on the right, under “Simulators”, choose which ones to see. The choice applies to every chart and to the table.",
       "Under “Calculate angles”, type the range and press “Calculate”.",
       "“Hide left” and “Hide right” give the charts more room. The app remembers how you left them."],
      ["<b>CL, CD, CL/CD and CM against α</b>, and <b>CL against CD</b>. Move the mouse over them to read the values.",
       "“XFOIL, fully turbulent” treats the boundary layer as turbulent from the nose: use it for a dirty or rough airfoil. It can be switched on and calculated without “XFOIL”.",
       "Below each simulator it says how many points it has, where they come from, or why it does not apply.",
       "In <b>More charts</b> you have the separation and the centre of pressure. In “Free chart” you choose what goes on each axis.",
       "In <b>Summary</b> you have the maximum and minimum CL, the best CL/CD, the minimum CD, the zero-lift angle and the stall of each simulator."],
      ["Waiting for XFOIL with several airfoils or with ground: it does not calculate them.", "Changing Ncrit or the transition and not calculating again. The column warns you.",
       "Comparing the CM of an airfoil that was moved or rotated: the XFOIL one is hidden because it does not refer to the same point."],
      "NACA 4412, Re = 1 million, from −4 to 16 in steps of 2: three curves in a few seconds, with XFOIL and JavaFoil almost together in CL and further apart in CD.",
      "If the Polars tab already has an equal polar, with the same shape and the same conditions, it shows up here without calculating again. Polars made before version 1.4 and imported ones do not. "
      "Finite wings are not included: everything here is 2D. The separation is the JavaFoil one, which gives it at every angle."), "results compare charts column hide simulators cl cd cm efficiency table summary stall free chart centre of pressure separation"),
  ("forcas", "Forces in newtons", "<p>In <b>Forces</b>, choose an angle already calculated and type the real chord, span and speed. The force is ½ · density · speed² · chord · span · CL. "
      "With 300 mm, 1 m, 30 m/s and CL = 1 it gives 165 N, the weight of some 17 kg. Negative values pull down. The app warns you if the Re of those values is not the one calculated.</p>"
      "<p>Pressure drag grows when the air separates. Friction drag comes from the air rubbing on the surface. Only XFOIL gives both. With several airfoils, JavaFoil gives the force of each one.</p>"
      "<h3>Points on the surface</h3><p>With a single airfoil, XFOIL calculates at that angle the highest suction, the stagnation point (where the air stops and splits) and the stretches with separated air. Positions are measured along the chord: 0 is the nose, 1 is the trailing edge.</p>"
      "<h3>Example</h3><p>NACA 4412 at 14°, Re = 1 million: the highest suction is almost at the nose, with Cp −6.7, and the air is separated on top from 0.80 to the end.</p>"
      "<h3>Limits</h3><p>It is a 2D estimate: on a real wing the force is smaller, because of the tips. For those, use the " + _a("asafinita", "Wing") + " tab.</p>", "forces newtons weight kg chord span speed pressure friction stagnation suction"),
  ("comparar", "Comparing assemblies", "<p>1. Calculate an assembly and press “Add”. 2. Change the flap, the airfoil or Ncrit and calculate again. 3. Both show up in the same charts, in the summary, in the forces and in the table.</p>"
      "<p>Colour is the assembly and line style is the simulator. The tick hides an assembly and “Remove” deletes it from the list. Double-click to change the name. To change the colour, select the assembly in the list and press “Colour…”: if another one already has that colour, they swap.</p>"
      "<p>Add as many as you like, and they are saved with the project. Use the same Reynolds number in all of them: the app warns you if it is not equal.</p>", "compare assemblies add flap colour remove list"),
  ("alturas", "Heights above ground", _full(
      "Shows how the force changes with the distance to the ground, at the same angle. It is for inverted wings close to the ground.",
      ["Place the airfoils correctly relative to each other, in Assembly. The height does not matter: the app moves the whole set up and down.", "In <b>Heights above ground</b>, type the angle and the heights.", "Press “Calculate”. Change the flap or the angle and press again: the series stay on the same chart."],
      ["The height is that of the lowest point of the assembly, with the angle already applied, in chords.", "If the force is downwards, the chart shows −CL: higher means more force.", "Above the charts it says at which height the force is largest."],
      ["Using the values below 0.1 chords. JavaFoil does not see the boundary layer blocking the passage, and the force keeps rising when in reality it already falls."],
      "Inverted NACA 4412 at −4°, Re = 1 million: CL −1.13 at 1 chord from the ground and −3.70 at 0.1.",
      "It always uses JavaFoil and includes the ground, even if you have not chosen it in Assembly."), "height ground effect downforce inverted wing series"),
  ("relatorio", "PDF report", "<p>“PDF report…” saves what is chosen in Results: the shape of the assemblies, the conditions, the charts, the summary, the forces at the angle chosen in <b>Forces</b>, the XFOIL pressure at that angle, the heights above ground and all the points.</p>"
      "<p>It is also in the File menu, with Ctrl+P. If the PDF is open in another program, close it before saving over it.</p>", "report pdf print save"),
 ]),
 ("Inverse design", [
  ("inverso", "Inverse design: the idea", f"""
<p>In the other tabs you give the shape and get the air. Here it is the other way round: you draw the velocity you want next to the surface and the program finds the shape that gives it.</p>
<h3>What it is used for</h3><p>To lower a suction peak at the nose, to make the air slow down more gently and not separate, or to extend the laminar region.</p>
<h3>The three engines</h3>""" + _simple(
      ("“XFOIL, whole airfoil (MDES)”", _a("mdes", "The whole airfoil can move.") + " Fast. Accepts several angles."), ("“XFOIL, one segment only (QDES)”", _a("qdes", "Only one piece changes.") + " The rest stays the same."),
      ("“JavaFoil (Design)”", _a("designjf", "Approaches by iteration") + " and moves only the height of the points.")) + "<h3>Buttons</h3>" + _simple(
      ("“Read current velocity”", "Reads the airfoil curves again and erases what you drew."), ("Area", "Width of what moves when you drag."), ("“Undo”, “Reset”", "Undoes the last drag, or all of them."),
      ("“Generate airfoil”", "Calculates the shape. It does not apply it yet."), ("“Apply to airfoil”", "Starts using it. Ctrl+Z undoes.")) + f"""
<h3>Limits</h3><p>The calculation is inviscid and for low speeds. After applying, always check in “Point” and in “Polars”. Not every velocity you draw is possible: the curve obtained moves away from the requested one when the shape does not close.</p>
""", "inverse draw velocity design"),
  ("mdes", "Whole airfoil, at one or several angles", _full(
      "Changes the whole airfoil from the velocity curve. With several angles you see at once what an improvement at "
      "one angle costs at the others.",
      ["Choose “XFOIL, whole airfoil (MDES)” and the angle α.", "For more angles, type up to three in “and also at”, separated by spaces. For example: 0 8.", "Drag a curve. When you let go, XFOIL updates those of the other angles.",
       "If the curve became irregular, raise “Smooth”. “Force symmetry” cancels the camber of the changes.", "Press “Generate airfoil”, look at the result and, if you like it, “Apply to airfoil”."],
      ["The grey dashed line is the starting velocity.", "With one angle, the colours are the sides. With several, each colour is an angle: solid is the upper surface, "
                                                             "dotted the lower one.", "“Obtained” is the velocity of the generated airfoil, calculated by XFOIL.", "|q|/V above 1 is air faster than the wind."],
      ["Expecting to draw each angle freely. There is only one airfoil: the velocity at one angle already fixes all "
       "the others. The last curve you dragged always counts.",
       "Making large changes in one go. Several small ones give a better result.", "Forgetting that the thickness changes. Read it in the line above the chart."],
      "NACA 4412 at 2, 8 and 0°. Lowering the velocity by 0.1 V at 30 % of the chord, on the 8° curve, lowers the 2° "
      "one by about 0.085 V and the 0° one by 0.08 V, at the same place.",
      "It is not an optimisation: the program does not look for the best shape for every angle on its own. Near the "
      "trailing edge, the curve obtained may move away from the requested one so that the airfoil closes."), "mdes several angles multipoint symmetry smooth filter"),
  ("qdes", "Only one segment of the airfoil", _full(
      "Improves one piece of the airfoil without spoiling the rest. It is XFOIL's second inverse design mode, QDES.",
      ["Choose “XFOIL, one segment only (QDES)”.", "Set the side and the limits of the segment, in x/c. The dashed lines show them on the chart.", "Drag the curve between the lines.", "Press “Generate airfoil” and, if you like it, “Apply to airfoil”.", "Repeat with another segment, if you want."],
      ["Outside the segment, the shape stays exactly the same. The velocity may change a little, because the air "
       "feels the change.",
       "“Obtained” comes from XFOIL. The curve obtained does not match the requested one: so that the segment fits "
       "the rest, the method adds a small correction. The text line says how much, on average."],
      ["Segment too short: it needs at least half a dozen panels.", "Asking for a large change: the correction also grows, or the calculation does not reach a possible shape.",
       "Seeing a velocity spike at the ends of the segment. “Smooth fit” flattens it, but moves the curve obtained "
       "further from the requested one."],
      "NACA 4412 at 4°, upper surface from 0.2 to 0.7. Lowering the velocity by 0.1 V in the middle of the segment "
      "takes about 0.6 % of the chord off the height of the airfoil there. The nose and the back do not change.",
      "In the original XFOIL, QDES only works with mouse clicks in its own window. That is why the app solves the "
      "same equations, and XFOIL checks the final shape. The segment cannot include the stagnation point, at the "
      "nose, or the trailing edge. It only works with one angle at a time."), "qdes mixed segment part local cpxx"),
  ("designjf", "With JavaFoil", "<p>JavaFoil starts from the current airfoil and changes the height of the points until the velocity gets "
                                 "close to the requested one.</p>" + _simple(
      ("“Iterations”", "How many attempts. More gets closer and takes longer."), ("“Relaxation”", "How much changes in each attempt. High values can make it diverge."))
   + "<p>Use it when XFOIL does not accept the request, or to compare. It only works with one angle at a time, and "
     "needs JavaFoil installed.</p>", "design iterations relaxation"),
 ]),
 ("Wing", [
  ("asafinita", "Finite wing and wing loading", _full(
      "Airfoils are calculated as if the wing had no tips. On a real wing, the air goes around the tips: lift is "
      "lost and extra drag appears, the induced drag. This tab adds that and calculates the flight speed and the "
      "sink rate for a given weight.",
      ["Type the “Wing loading (kg/m²) from” … “to” … : it is the weight divided by the wing area. The maximum is 8 "
       "values.", "Type the mean “Chord” and the “Aspect ratio”, which is the span divided by the chord.",
       "Set the “Density” and the “Viscosity (10⁻⁶ m²/s)” if it is not air at sea level.", "Press “Calculate”."],
      ["CL/CD: the best efficiency of the wing. In a glide, it is how many metres it moves forward for each metre it "
       "drops.", "Sink rate against speed: the highest point is the minimum sink rate.", "Reynolds against CL: with more CL you fly slower and Re drops.", "The line at the bottom sums up the best efficiency and the minimum sink rate of each loading."],
      ["Using the CL/CD of an airfoil polar for an aircraft.", "Confusing span with aspect ratio. A 2 m wing with a 0.2 m chord has an aspect ratio of 10.", "Forgetting that the fuselage and the tail also cause drag: only the wing is here."],
      "NACA 4412 at 4°, Re = 1 million, JavaFoil. Infinite wing: CL 0.99 and CD 0.011. Aspect ratio 10: CL 0.83 and "
      "CD 0.033. Aspect ratio 6: CL 0.74 and CD 0.040.",
      "It is a simple JavaFoil correction, for ordinary untwisted wings. It does not work for delta wings or very "
      "short ones. XFOIL has no finite wing. The “Aspect ratio” in the left panel is another field: it applies to "
      "the JavaFoil polars."), "aspect ratio span induced tips glide sink rate wing loading weight aircraft"),
 ]),
 ("JavaFoil", [
  ("javafoil", "Link to JavaFoil and scripts", "<p>JavaFoil is another program, by Martin Hepperle, and does not come with Foil Studio. The app uses the one "
                                                "installed on the computer, without changing it.</p>" + _simple(
      ("“Search again”", "Looks for JavaFoil and Java in the usual places."), ("“Choose JavaFoil folder…”, “Choose Java…”", "If they are somewhere else. Any Java from 8 to 25 works."),
      ("“JavaFoil page”, “Java page”", "Open the browser. Only these two buttons use the internet."))
   + "<h3>Scripts</h3><p>A script is a list of JavaFoil commands, to repeat the same calculation many times. It "
     "starts from the visible assembly.</p>" + _simple(
      ("“Run script”", "Runs the text. The last polar calculated appears below. It needs an old Java: 8 is the best."), ("“Use the script geometry”", "The assembly becomes the one the script ended with. Ctrl+Z undoes."), ("“Open…”, “Save…”", "Reads or saves the script in a file."))
   + "<p>In the Move, Rotate and SetPivot commands, the coordinates are in % of chord. Airfoils are counted from "
     "1.</p><p>Without JavaFoil, XFOIL, Assembly and the Flow map still work.</p>", "java install script automation"),
 ]),
 ("XFOIL console", [
  ("consola", "XFOIL console", "<p>This is the original XFOIL, with the commands typed by hand. It is for anything that has no button.</p>" + _simple(
      ("Typing a command", "Type it and press Enter, or “Send”. An empty Enter goes back to the previous menu. A question mark shows the "
                              "menu. The up and down arrows repeat commands."),
      ("“Send the current airfoil”", "Loads the active airfoil into the console."), ("“Bring the airfoil from the console”", "Uses the airfoil that is in the console in the app."),
      ("“Restart XFOIL”", "Starts again."), ("“Open working folder”", "Where the files you save go: Documents, Foil Studio folder."))
   + "<h3>Example</h3><p>Press “Send the current airfoil” and type, one per line: OPER, VISC 1e6, ALFA 4. XFOIL "
     "replies with CL and CD.</p><p>The console is independent of the other tabs: what you change there does not "
     "change their results, unless you bring the airfoil back. The full manual is in the Help menu.</p>", "commands terminal manual oper"),
 ]),
]

PAGES = {k: (g, t, h, w) for g, ps in HELP for k, t, h, w in ps}
FIRST = {g: ps[0][0] for g, ps in HELP}
