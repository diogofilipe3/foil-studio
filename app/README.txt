Foil Studio 1.3
===============

XFOIL and JavaFoil in the same app, in English and Portuguese.

HOW TO OPEN IT
  1. Extract the whole folder from the .zip wherever you like.
  2. Open "Foil Studio.exe". It needs no installation and no Internet.

  The app is not digitally signed, so Windows may show a warning the first
  time: "More info" and then "Run anyway".
  The "_internal" folder must stay next to the .exe.

LANGUAGE
  View > Language (Língua) switches between English and Portuguese. The app
  reopens with the same project.

WHAT YOU STILL NEED TO INSTALL (only for the JavaFoil part)
  XFOIL is included and works right away, and so do the Assembly and the Flow
  map. JavaFoil and Java are not in the .zip. Both are free:

  1. Java 8: https://adoptium.net/temurin/releases/?version=8
     Choose Windows, x64, JRE. Versions 8 to 25 work, but JavaFoil scripts
     only run with 8 to 14.
  2. JavaFoil: https://www.mh-aerotools.de/airfoils/javafoil.htm

  Then open the app: it finds both by itself. If it does not, go to the
  JavaFoil tab and choose the folder and java.exe.

FIRST STEPS
  Press F1 to open the help page of the tab you are in.

WHERE THE NUMBERS COME FROM
  XFOIL: the original xfoil.exe, unmodified (_internal\engine).
  JavaFoil: the one installed on your computer, also unmodified.
  Your JavaFoil preferences are not touched.
  Flow map with a single airfoil: the XFOIL solution, with boundary layer and
  wake. With several airfoils, ground or water: the app's own panel method,
  inviscid. The line above the map always says which one is in use.
  In the View menu, Ctrl+K shows what was sent to each program.

FILES IT CREATES
  Projects (.foil), airfoils and polars stay where you save them.
  The XFOIL console works in Documents\Foil Studio.
  It also opens XFOIL Studio projects (.xfs), without changing them.

LICENCES
  Foil Studio (c) 2026 diogofilipe3, GNU GPL v3 or later, with no warranty.
  The text is in _internal\docs\GPL-3.txt.
  XFOIL (c) Mark Drela and Harold Youngren, GNU GPL v2 or later.
  The licence text is in _internal\docs\GPL-2.txt and the source code in
  "xfoil-6.99-codigo-fonte.zip", in this folder.
  https://web.mit.edu/drela/Public/web/xfoil/
  JavaFoil (c) Martin Hepperle. Not included.
  The interface uses Python, Qt/PySide6 (LGPL v3), pyqtgraph (MIT), NumPy (BSD)
  and pywinpty (MIT).
