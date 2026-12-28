# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
import os
# As contas do mapa já se dividem por várias linhas de execução (flow.POOL). Se o NumPy abrir mais em cada uma,
# atropelam-se e a janela fica presa vários segundos. Tem de vir antes do primeiro «import numpy».
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
