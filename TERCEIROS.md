# Programas e bibliotecas de terceiros

## Programas de cálculo

Nenhum está neste repositório. A aplicação corre-os como programas separados.

| Programa | Autores | Licença | Como chega ao teu computador |
|---|---|---|---|
| [XFOIL 6.99](https://web.mit.edu/drela/Public/web/xfoil/) | Mark Drela e Harold Youngren | GPL 2 ou posterior | Descarregado à parte, sem alterações |
| [JavaFoil](https://www.mh-aerotools.de/airfoils/javafoil.htm) | Martin Hepperle | Do autor; não encontrei permissão para redistribuir | Instalado por ti |

## Incluído neste repositório

- `app/docs/xfoil_doc.txt` e `app/docs/sessions.txt`: manual e exemplos do XFOIL, © Mark Drela e Harold Youngren, GPL 2 ou posterior, sem alterações. A licença está em `app/docs/GPL-2.txt`.
- `app/docs/GPL-library.txt`: licença da biblioteca gráfica do XFOIL (plotlib), LGPL 2.
- `app/java/*.class`: o `FoilHost.java` deste projeto, já compilado. Não contém código do JavaFoil.

Alguns métodos seguem os do XFOIL, com código próprio em Python: o projeto inverso de um troço (`mixed.py`) e a reconstrução da camada limite (`viscous.py`).

## Bibliotecas de Python

Instaladas pelo `pip`; não estão neste repositório.

| Biblioteca | Licença |
|---|---|
| PySide6 (Qt) | LGPL 3 |
| pyqtgraph | MIT |
| NumPy | BSD de 3 cláusulas |
| pywinpty | MIT |
| PyInstaller, só para fazer o `.exe` | GPL 2 ou posterior, com exceção para as aplicações geradas |

## Permissão adicional para o JavaFoil

Nos termos da secção 7 da GNU GPL 3, o autor deste projeto autoriza também a combinação do `FoilHost.java` e do `FoilHost.class` com o JavaFoil, de Martin Hepperle, e a distribuição do resultado, desde que se cumpra a GPL em tudo o resto. Isto não dá direitos sobre o JavaFoil.

## Se quiseres distribuir um `.exe`

O `.exe` leva programas de outros autores, e as licenças pedem mais do que este repositório:

- **XFOIL** (GPL): junta o código-fonte completo e o texto da licença.
- **Qt e PySide6** (LGPL 3): junta os textos da LGPL 3 e da GPL 3 e mantém as bibliotecas em ficheiros separados, como o `build.sh` já faz.
- **JavaFoil:** não o incluas.
