# Foil Studio

XFOIL e JavaFoil na mesma aplicação, em português, com mapa do escoamento. Versão 1.2, para Windows.

*A Portuguese-language Windows app that drives XFOIL and JavaFoil from one window: multi-element assemblies, ground effect, flow maps with streamlines and particles, polars and inverse design. XFOIL and JavaFoil are not included.*

![Escoamento de um NACA 4412 a 10°](docs/escoamento.png)

![O mesmo ponto no XFOIL e no JavaFoil](docs/ponto.png)

## O que faz

- **Montagem:** vários perfis na mesma geometria, com ou sem chão.
- **Escoamento:** mapa de cores, linhas de corrente e partículas. Com um só perfil, inclui a camada limite e a esteira.
- **Ponto, Superfície e Polares:** o XFOIL a traço cheio e o JavaFoil a tracejado.
- **Forma:** flap, espessura, flecha e gráfico da curvatura.
- **Projeto inverso:** o perfil todo, só um troço, ou vários ângulos ao mesmo tempo.
- **Explicações:** uma página para cada função, com pesquisa e sem Internet (F1).

## Como correr

Precisas do [Python 3.12](https://www.python.org/downloads/) em Windows de 64 bits.

```
git clone https://github.com/diogofilipe3/foil-studio.git
cd foil-studio
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python obter_programas.py
python app/run.py
```

O `obter_programas.py` descarrega o XFOIL dos sites oficiais e confere cada ficheiro antes de o usar. Os programas de cálculo **não estão neste repositório**.

Para a parte do JavaFoil, instala também:

- **[JavaFoil](https://www.mh-aerotools.de/airfoils/javafoil.htm)**, de Martin Hepperle, e **[Java 8](https://adoptium.net/temurin/releases/?version=8)** (JRE, x64). Instalam-se à parte. Sem eles, o resto da aplicação continua a funcionar.

Para fazer um `.exe`, usa `bash build.sh <pasta de trabalho>` (Git Bash).

## Limites

- Com vários perfis ou chão, o mapa do Escoamento não tem viscosidade e o CL sai exagerado.
- Depois da perda, o mapa é só aproximado.
- O JavaFoil serve para ver tendências, não para confiar no valor exato.
- Só foi testada num computador, com Windows 11.

## Testes

```
python tests/t_flow.py
python tests/t_visc.py
python tests/t_ajuda.py
```

Alguns testes precisam do JavaFoil instalado. O `t_pacote.py` testa o `.zip` final.

## Licença

Copyright (C) 2026 diogofilipe3

Software livre: podes usá-lo, mudá-lo e partilhá-lo nos termos da [GNU GPL 3 ou posterior](LICENSE). Vem sem qualquer garantia.

Os programas de cálculo e as bibliotecas são de outros autores e mantêm as licenças deles: ver [TERCEIROS.md](TERCEIROS.md). Este projeto é independente: não é feito nem aprovado pelos autores do XFOIL, do JavaFoil.

Feito com a ajuda do Claude, da Anthropic.
