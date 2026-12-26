# Third-party programs and libraries

## Calculation programs

None is in this repository. The app runs them as separate programs.

| Program | Authors | License | How it gets to your computer |
|---|---|---|---|
| [XFOIL 6.99](https://web.mit.edu/drela/Public/web/xfoil/) | Mark Drela and Harold Youngren | GPL 2 or later | Downloaded separately, unmodified |
| [JavaFoil](https://www.mh-aerotools.de/airfoils/javafoil.htm) | Martin Hepperle | The author's own; I found no permission to redistribute it | Installed by you |

## Included in this repository

- `app/docs/xfoil_doc.txt` and `app/docs/sessions.txt`: XFOIL manual and examples, © Mark Drela and Harold Youngren, GPL 2 or later, unmodified. The license is in `app/docs/GPL-2.txt`.
- `app/docs/GPL-library.txt`: license of the XFOIL graphics library (plotlib), LGPL 2.
- `app/java/*.class`: this project's `FoilHost.java`, already compiled. It contains no JavaFoil code.

Some methods follow those of XFOIL, with their own Python code: the inverse design of one segment (`mixed.py`) and the reconstruction of the boundary layer (`viscous.py`).

## Python libraries

Installed by `pip`; they are not in this repository.

| Library | License |
|---|---|
| PySide6 (Qt) | LGPL 3 |
| pyqtgraph | MIT |
| NumPy | 3-clause BSD |
| pywinpty | MIT |
| PyInstaller, only to build the `.exe` | GPL 2 or later, with an exception for the generated apps |

## Additional permission for JavaFoil

Under section 7 of the GNU GPL 3, the author of this project also allows `FoilHost.java` and `FoilHost.class` to be combined with JavaFoil, by Martin Hepperle, and the result to be distributed, as long as the GPL is followed in everything else. This gives no rights over JavaFoil.

## If you want to distribute an `.exe`

The `.exe` carries programs by other authors, and their licenses ask for more than this repository has:

- **XFOIL** (GPL): include the complete source code and the license text.
- **Qt and PySide6** (LGPL 3): include the LGPL 3 and GPL 3 texts and keep the libraries in separate files, as `build.sh` already does.
- **JavaFoil:** do not include it.
