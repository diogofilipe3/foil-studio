# Foil Studio

XFOIL and JavaFoil in the same app, with a map of the flow. Version 1.3, for Windows.

![Flow around a NACA 4412 at 10°](docs/flow.png)

![The same point in XFOIL and JavaFoil](docs/point.png)

## What it does

- **Assembly:** several airfoils in the same geometry, with or without ground.
- **Flow:** colour map, streamlines and particles. With a single airfoil it includes the boundary layer and the wake.
- **Point, Surface and Polars:** XFOIL in solid lines, JavaFoil in dashed lines.
- **Shape:** flap, thickness, camber and curvature chart.
- **Inverse design:** the whole airfoil, one segment only, or several angles at once.
- **Help:** one page for each function, searchable and offline (F1).

The app is in English and Portuguese: **View > Language**. The code comments are in Portuguese.

## How to run it

Requires [Python 3.12](https://www.python.org/downloads/) on 64-bit Windows.

```
git clone https://github.com/diogofilipe3/foil-studio.git
cd foil-studio
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python get_programs.py
python app/run.py
```

`get_programs.py` downloads XFOIL from the official sites and checks each file before using it. The calculation programs are **not in this repository**.

For the JavaFoil part, also install:

- **[JavaFoil](https://www.mh-aerotools.de/airfoils/javafoil.htm)**, by Martin Hepperle, and **[Java 8](https://adoptium.net/temurin/releases/?version=8)** (JRE, x64). They are installed separately. Without them, the rest of the app still works.

To build an `.exe`, run `bash build.sh <work folder>` (Git Bash).

## Limits

- With several airfoils or ground, the Flow map is inviscid and the CL comes out too high.
- After stall, the map is only approximate.
- Use JavaFoil to see trends, not to trust the exact value.
- Only tested on one computer, with Windows 11.

## Tests

```
python tests/t_flow.py
python tests/t_visc.py
python tests/t_ajuda.py
python tests/t_ingles.py
```

Some tests need JavaFoil installed. `t_pacote.py` tests the final `.zip`.

## License

Copyright (C) 2026 diogofilipe3

Free software: you can use, change and share it under the terms of the [GNU GPL 3 or later](LICENSE). It comes with no warranty.

The calculation programs and libraries belong to other authors and keep their own licenses: see [THIRD_PARTY.md](THIRD_PARTY.md). This is an independent project, not made or endorsed by the authors of XFOIL or JavaFoil.

Made with the help of Claude, by Anthropic.
