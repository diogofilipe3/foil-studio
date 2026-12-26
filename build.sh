#!/bin/bash
# Gera a pasta "Foil Studio" com o PyInstaller.
# Antes: uv venv --python 3.12 .venv && uv pip install -r requirements.txt   (ou PY=<python com os pacotes>)
# Uso: bash build.sh <pasta de trabalho com caminho curto>   (o Windows limita os caminhos a 260 caracteres)
set -e; cd "$(dirname "$0")"; mkdir -p "$1"; cp -r app "$1"/; PY="${PY:-$PWD/.venv/Scripts/python}"; cd "$1"; R="$(pwd -W)"
"$PY" -m PyInstaller --noconfirm --clean --windowed --onedir --name "Foil Studio" --icon "$R/app/docs/icon.ico" --paths app \
 --add-data "$R/app/engine;engine" --add-data "$R/app/docs;docs" --add-data "$R/app/java;java" --collect-all winpty \
 --exclude-module tkinter --exclude-module OpenGL --exclude-module matplotlib \
 --distpath dist --workpath build --specpath build app/run.py
rm -rf "dist/Foil Studio/_internal/pyqtgraph/colors" "dist/Foil Studio/_internal/pyqtgraph/examples"
cp "$R/app/LEIA-ME.txt" "dist/Foil Studio/"
