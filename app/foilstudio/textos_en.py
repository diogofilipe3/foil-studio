# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""English interface texts. The key is the Portuguese text used in the code."""
EN = {
    "bate no chão":
        "hits the ground",
    "sai da água":
        "comes out of the water",
    "Com α = {0:g}°, o perfil {1} {2}.":
        "At α = {0:g}°, airfoil {1} {2}.",
    "Os perfis {0} e {1} sobrepõem-se.":
        "Airfoils {0} and {1} overlap.",
    "O perfil {0} toca no solo (y = 0).":
        "Airfoil {0} touches the ground (y = 0).",
    "O perfil {0} não está todo debaixo de água (y < 0).":
        "Airfoil {0} is not fully under water (y < 0).",
    "Espessura t/c (%)":
        "Thickness t/c (%)",
    "Flecha f/c (%)":
        "Camber f/c (%)",
    "CL de projeto":
        "Design CL",
    "Posição da espessura (%)":
        "Thickness position (%)",
    "Posição da flecha (%)":
        "Camber position (%)",
    "Ângulo do bordo de fuga (°)":
        "Trailing edge angle (°)",
    "NACA 4 dígitos":
        "NACA 4-digit",
    "Por exemplo 2412.":
        "For example 2412.",
    "NACA 4 dígitos modificado":
        "Modified NACA 4-digit",
    "Por exemplo 0012-74. O raio normal é 1,1019·(t/c)².":
        "For example 0012-74. The normal radius is 1.1019·(t/c)².",
    "Raio do bordo de ataque (%)":
        "Leading edge radius (%)",
    "NACA 5 dígitos":
        "NACA 5-digit",
    "Por exemplo 23012.":
        "For example 23012.",
    "NACA 5 dígitos refletido":
        "Reflexed NACA 5-digit",
    "Por exemplo 23112: linha média com ponta levantada, CM perto de zero.":
        "For example 23112: mean line with a raised tail, CM close to zero.",
    "NACA série 07":
        "NACA 07-series",
    "NACA série 16":
        "NACA 16-series",
    "NACA série 6":
        "NACA 6-series",
    "Por exemplo 64-212: espessura em 40 %.":
        "For example 64-212: thickness at 40 %.",
    "Posição da pressão mínima (30 a 70 %)":
        "Minimum pressure position (30 to 70 %)",
    "a da linha média (0 a 1)":
        "a of the mean line (0 to 1)",
    "Modificação A (0 ou 1)":
        "A modification (0 or 1)",
    "TsAGI série B":
        "TsAGI B-series",
    "NPL EQ e EQH":
        "NPL EQ and EQH",
    "Posição da espessura (40, 50, 60 %)":
        "Thickness position (40, 50, 60 %)",
    "Modificação H (0 ou 1)":
        "H modification (0 or 1)",
    "NPL EC e ECH":
        "NPL EC and ECH",
    "Biconvexo":
        "Biconvex",
    "Dois arcos, para regime supersónico.":
        "Two arcs, for supersonic flow.",
    "Cunha dupla":
        "Double wedge",
    "Para regime supersónico.":
        "For supersonic flow.",
    "Raio de curvatura (%)":
        "Radius of curvature (%)",
    "Placa curva":
        "Curved plate",
    "Placa fina com linha média da série NACA de 4 dígitos.":
        "Thin plate with a NACA 4-digit mean line.",
    "Simétrico, por transformação conforme.":
        "Symmetric, by conformal mapping.",
    "Nariz circular e lados retos.":
        "Round nose and straight sides.",
    "Por transformação conforme.":
        "By conformal mapping.",
    "Parsec, 11 parâmetros":
        "Parsec, 11 parameters",
    "Controlo de curvatura":
        "Curvature control",
    "Roßner, 4 parâmetros":
        "Roßner, 4 parameters",
    "Irmãos Horten":
        "Horten brothers",
    "Usado em asas voadoras.":
        "Used on flying wings.",
    "Cunha suave":
        "Smooth wedge",
    "DHMTU, efeito de solo":
        "DHMTU, ground effect",
    "Base quase plana, para veículos de efeito de solo.":
        "Almost flat bottom, for ground effect vehicles.",
    "Altura do ponto U (%)":
        "Height of point U (%)",
    "Posição do ponto U (%)":
        "Position of point U (%)",
    "Altura do ponto L1 (%)":
        "Height of point L1 (%)",
    "Posição do ponto L1 (%)":
        "Position of point L1 (%)",
    "Altura do ponto L2 (%)":
        "Height of point L2 (%)",
    "Inclinação no bordo de fuga (0 a 1)":
        "Slope at the trailing edge (0 to 1)",
    "Fator do raio do nariz (0 a 1)":
        "Nose radius factor (0 to 1)",
    "Biblioteca de perfis":
        "Airfoil library",
    "Usar este perfil":
        "Use this airfoil",
    "Escolher pasta…":
        "Choose folder…",
    "Procurar por nome de ficheiro, p. ex. e387 ou naca":
        "Search by file name, e.g. e387 or naca",
    "Pasta com ficheiros .dat":
        "Folder with .dat files",
    "{0}  ({1} perfis)":
        "{0}  ({1} airfoils)",
    "Escolhe uma pasta com ficheiros de coordenadas (.dat).":
        "Choose a folder with coordinate files (.dat).",
    "Nenhum perfil encontrado":
        "No airfoils found",
    "Sem perfis nesta pasta":
        "No airfoils in this folder",
    "Ficheiro ilegível":
        "Unreadable file",
    "{0}\nEspessura {1:.2f} % em x/c = {2:.2f}.  Flecha {3:.2f} %.  {4} pontos.":
        "{0}\nThickness {1:.2f} % at x/c = {2:.2f}.  Camber {3:.2f} %.  {4} points.",
    "Calcular Reynolds e Mach":
        "Calculate Reynolds and Mach",
    "Tipo 1: velocidade e corda fixas":
        "Type 1: fixed speed and chord",
    "Tipo 2: voo nivelado, sustentação fixa":
        "Type 2: level flight, fixed lift",
    "Tipo 3: sustentação e velocidade fixas, corda variável":
        "Type 3: fixed lift and speed, variable chord",
    "Atmosfera padrão ISA até 11 km":
        "ISA standard atmosphere up to 11 km",
    "Diferença em relação à temperatura ISA":
        "Difference from the ISA temperature",
    "Tipo de polar":
        "Polar type",
    "Velocidade":
        "Speed",
    "Corda":
        "Chord",
    "Massa":
        "Mass",
    "Área da asa":
        "Wing area",
    "Alongamento":
        "Aspect ratio",
    "Altitude":
        "Altitude",
    "Desvio de temperatura":
        "Temperature offset",
    "Usar estes valores":
        "Use these values",
    "Ar: ρ = {0:.4f} kg/m³,  μ = {1:.3e} Pa·s,  velocidade do som = {2:.1f} m/s":
        "Air: ρ = {0:.4f} kg/m³,  μ = {1:.3e} Pa·s,  speed of sound = {2:.1f} m/s",
    "Explicações":
        "Explanations",
    "Procurar em todas as páginas, por exemplo: camada limite":
        "Search every page, for example: boundary layer",
    "Nada encontrado. Experimenta outra palavra, ou só o princípio dela.":
        "Nothing found. Try another word, or just the start of it.",
    "Procurar no texto e premir Enter":
        "Search the text and press Enter",
    "Perfil":
        "Airfoil",
    "O ficheiro está vazio.":
        "The file is empty.",
    "Não encontrei coordenadas suficientes neste ficheiro.":
        "I could not find enough coordinates in this file.",
    "Não consegui iniciar o XFOIL em:\n{0}\n\n{1}":
        "Could not start XFOIL at:\n{0}\n\n{1}",
    "Cancelado.":
        "Cancelled.",
    "Este ficheiro não parece ser uma polar do XFOIL.":
        "This file does not look like an XFOIL polar.",
    "Geometria":
        "Geometry",
    "O XFOIL não conseguiu gerar este perfil. Verifica o código NACA, o ficheiro ou a última modificação.":
        "XFOIL could not generate this airfoil. Check the NACA code, the file or the last modification.",
    "A geometria resultante não é válida.":
        "The resulting geometry is not valid.",
    "Exportar perfil":
        "Export airfoil",
    "O XFOIL não gravou o ficheiro.":
        "XFOIL did not write the file.",
    "Ponto de análise":
        "Analysis point",
    "O XFOIL ficou bloqueado neste ponto e foi interrompido. Costuma acontecer com formas irregulares: revê a "
    "última modificação do perfil ou aplica «Suavizar cantos» na Geometria.":
        "XFOIL got stuck at this point and was stopped. This usually happens with irregular shapes: review the last "
        "airfoil modification or apply “Smooth corners” in Geometry.",
    "Demasiados pontos: aumenta o passo ou reduz o intervalo.":
        "Too many points: increase the step or reduce the range.",
    "Ler distribuição de velocidade":
        "Read velocity distribution",
    "O MDES não devolveu a distribuição de velocidade.":
        "MDES did not return the velocity distribution.",
    "Sem correção":
        "No correction",
    "Eppler padrão":
        "Standard Eppler",
    "Eppler alargado":
        "Extended Eppler",
    "Drela eⁿ (XFOIL até 1991)":
        "Drela eⁿ (XFOIL until 1991)",
    "Drela eⁿ (XFOIL depois de 1991)":
        "Drela eⁿ (XFOIL after 1991)",
    "Lisa":
        "Smooth",
    "Tecido pintado":
        "Painted fabric",
    "Rugosidade padrão NACA":
        "NACA standard roughness",
    "Suja, com insetos":
        "Dirty, with insects",
    "Não encontrei coordenadas neste ficheiro.":
        "I could not find coordinates in this file.",
    "O JavaFoil não está ligado. Vê o separador JavaFoil para saber o que falta.":
        "JavaFoil is not connected. See the JavaFoil tab for what is missing.",
    "Não consegui abrir o Java em {0}.\n{1}":
        "Could not open Java at {0}.\n{1}",
    "O JavaFoil não arrancou com este Java":
        "JavaFoil did not start with this Java",
    ". Usa um Java entre 8 e 25, de preferência o 8.":
        ". Use Java 8 to 25, preferably 8.",
    "O JavaFoil deixou de responder e foi reiniciado. Tenta de novo com um intervalo menor.":
        "JavaFoil stopped responding and was restarted. Try again with a smaller range.",
    "O processo do JavaFoil terminou inesperadamente. Usa um Java entre 8 e 25, de preferência o 8.":
        "The JavaFoil process ended unexpectedly. Use Java 8 to 25, preferably 8.",
    "O processo do JavaFoil terminou inesperadamente.":
        "The JavaFoil process ended unexpectedly.",
    "O JavaFoil recusou {0}.{1}.":
        "JavaFoil rejected {0}.{1}.",
    "O JavaFoil não escreveu o resultado.":
        "JavaFoil did not write the result.",
    "Ligação ao JavaFoil":
        "Link to JavaFoil",
    "Gerador de perfis":
        "Airfoil generator",
    "Modificar geometria":
        "Modify geometry",
    "O JavaFoil não escreveu o ficheiro.":
        "JavaFoil did not write the file.",
    "Exportar geometria":
        "Export geometry",
    "Importar geometria":
        "Import geometry",
    "Velocidade na superfície":
        "Surface velocity",
    "Camada limite":
        "Boundary layer",
    "Carga alar constante":
        "Constant wing loading",
    "Projeto inverso":
        "Inverse design",
    "Campo de velocidade":
        "Velocity field",
    "Este Java não tem motor de JavaScript. Os scripts precisam de um Java entre 8 e 14.":
        "This Java has no JavaScript engine. Scripts need Java 8 to 14.",
    "O JavaFoil não devolveu a distribuição de velocidade.":
        "JavaFoil did not return the velocity distribution.",
    "O JavaFoil não devolveu a camada limite.":
        "JavaFoil did not return the boundary layer.",
    "O JavaFoil não devolveu nenhum ponto da polar.":
        "JavaFoil did not return any polar point.",
    "Projeto Foil Studio (*.foil)":
        "Foil Studio project (*.foil)",
    "Montagem":
        "Assembly",
    "Forma":
        "Shape",
    "Escoamento":
        "Flow",
    "Ponto":
        "Point",
    "Superfície":
        "Surface",
    "Polares":
        "Polars",
    "Asa":
        "Wing",
    "Consola XFOIL":
        "XFOIL console",
    "Explicação deste separador":
        "Explanation of this tab",
    "Explicação deste separador (F1)":
        "Explanation of this tab (F1)",
    "Pronto":
        "Ready",
    "4 ou 5 dígitos":
        "4 or 5 digits",
    "Gerar":
        "Generate",
    "Biblioteca…":
        "Library…",
    "Abrir ficheiro…":
        "Open file…",
    "Condições":
        "Conditions",
    "Escoamento viscoso":
        "Viscous flow",
    "Desligado: só escoamento potencial, sem resistência nem camada limite":
        "Off: potential flow only, with no drag or boundary layer",
    "Aceita 1e6, 500k ou 200 000. Referido a uma corda unitária.":
        "Accepts 1e6, 500k or 200 000. Based on a unit chord.",
    "Correção de Kármán-Tsien. Só fiável em regime subsónico.":
        "Kármán-Tsien correction. Only reliable in subsonic flow.",
    "Calcular Re…":
        "Calculate Re…",
    "Expoente do método eⁿ: quanto maior, mais limpo o escoamento e mais tarde a transição":
        "Exponent of the eⁿ method: the higher it is, the cleaner the flow and the later the transition",
    "Ambiente típico…":
        "Typical environment…",
    "Planador (13)":
        "Sailplane (13)",
    "Motoplanador (12)":
        "Motor glider (12)",
    "Túnel de vento limpo (11)":
        "Clean wind tunnel (11)",
    "Túnel de vento médio (9)":
        "Average wind tunnel (9)",
    "Túnel de vento turbulento (6)":
        "Turbulent wind tunnel (6)",
    "Transição sup.":
        "Upper transition",
    "x/c da transição forçada no extradorso. 1 = transição livre. Negativo = s/c.":
        "x/c of forced transition on the upper surface. 1 = free transition. Negative = s/c.",
    "Transição inf.":
        "Lower transition",
    "x/c da transição forçada no intradorso. 1 = transição livre. Negativo = s/c.":
        "x/c of forced transition on the lower surface. 1 = free transition. Negative = s/c.",
    "Opções de cálculo":
        "Calculation options",
    "1: Re e Mach fixos":
        "1: Fixed Re and Mach",
    "2: Re·√CL e Mach·√CL fixos":
        "2: Fixed Re·√CL and Mach·√CL",
    "3: Re·CL fixo":
        "3: Fixed Re·CL",
    "Tipo":
        "Type",
    "Tipo 1: velocidade e corda fixas. Tipo 2: voo nivelado, sustentação fixa. Tipo 3: corda variável.":
        "Type 1: fixed speed and chord. Type 2: level flight, fixed lift. Type 3: variable chord.",
    "Iterações":
        "Iterations",
    "Limite de iterações de Newton por ponto (ITER)":
        "Limit of Newton iterations per point (ITER)",
    "Aceleração":
        "Acceleration",
    "VACCEL. Com Re abaixo de 100 000 experimenta 0. Não altera a solução convergida.":
        "VACCEL. With Re below 100,000 try 0. It does not change the converged solution.",
    "Amplificação modificada (DAMP)":
        "Modified amplification (DAMP)",
    "Variante da equação de amplificação incluída no XFOIL 6.99. Altera os resultados.":
        "Variant of the amplification equation included in XFOIL 6.99. It changes the results.",
    "CM em x":
        "CM at x",
    "Ponto de referência do momento (XYCM)":
        "Moment reference point (XYCM)",
    "CM em y":
        "CM at y",
    "Perda":
        "Stall",
    "Correção empírica da perda. O autor do JavaFoil recomenda o modelo de Eppler para vários perfis.":
        "Empirical stall correction. The author of JavaFoil recommends the Eppler model for several airfoils.",
    "Transição":
        "Transition",
    "Critério de transição. Os de Drela (eⁿ) são os mais próximos do XFOIL, com n = 9 menos a rugosidade.":
        "Transition criterion. Drela's (eⁿ) are the closest to XFOIL, with n = 9 minus the roughness.",
    "Acabamento":
        "Finish",
    "Efeito da rugosidade na transição e no atrito":
        "Effect of roughness on transition and friction",
    "Envergadura / corda média. 0 é asa infinita. Aplica-se às polares do JavaFoil.":
        "Span / mean chord. 0 is an infinite wing. Applies to the JavaFoil polars.",
    "Enflechamento":
        "Sweep angle",
    "Ângulo de enflechamento da asa":
        "Sweep angle of the wing",
    "Painéis":
        "Panels",
    "Número de nós":
        "Number of nodes",
    "Máximo {0}. Mais painéis resolvem melhor bolhas de separação.":
        "Maximum {0}. More panels resolve separation bubbles better.",
    "Concentração":
        "Bunching",
    "Concentração de painéis onde há curvatura (P)":
        "Panel bunching where there is curvature (P)",
    "Razão BF/BA":
        "TE/LE ratio",
    "Densidade no bordo de fuga face ao bordo de ataque (T)":
        "Trailing edge density relative to the leading edge (T)",
    "Razão refinada":
        "Refined ratio",
    "Densidade na zona refinada face ao bordo de ataque (R)":
        "Density in the refined area relative to the leading edge (R)",
    "Refinar sup.":
        "Refine upper",
    "Refinar inf.":
        "Refine lower",
    "Intervalo x/c com painéis mais finos, por exemplo 0.4 a 0.6 sobre uma bolha":
        "x/c range with finer panels, for example 0.4 to 0.6 over a bubble",
    "Usar os pontos do ficheiro":
        "Use the points in the file",
    "Não redistribui os painéis (PCOP em vez de PANE)":
        "Does not redistribute the panels (PCOP instead of PANE)",
    "Não percebi o número de Reynolds. Exemplos válidos: 1e6, 500k, 200000.":
        "I did not understand the Reynolds number. Valid examples: 1e6, 500k, 200000.",
    "Este perfil está rodado {0:g}° na montagem, por isso recebe o ar a α {1} {2:g}°. ":
        "This airfoil is rotated {0:g}° in the assembly, so it meets the air at α {1} {2:g}°. ",
    "&Ficheiro":
        "&File",
    "Novo projeto":
        "New project",
    "Abrir projeto…":
        "Open project…",
    "Guardar projeto":
        "Save project",
    "Guardar projeto como…":
        "Save project as…",
    "Abrir perfil (.dat)…":
        "Open airfoil (.dat)…",
    "Biblioteca de perfis…":
        "Airfoil library…",
    "Montagem completa (.txt, .xml, .dxf, .igs)…":
        "Full assembly (.txt, .xml, .dxf, .igs)…",
    "Com nome (SAVE)…":
        "With name (SAVE)…",
    "Só coordenadas (PSAV)…":
        "Coordinates only (PSAV)…",
    "Guardar gráficos do separador…":
        "Save charts from this tab…",
    "Sair":
        "Quit",
    "&Editar":
        "&Edit",
    "Desfazer alteração ao perfil":
        "Undo airfoil change",
    "Refazer":
        "Redo",
    "Mudar nome do perfil…":
        "Rename airfoil…",
    "&Ver":
        "&View",
    "Tema claro ou escuro":
        "Light or dark theme",
    "Comandos enviados aos motores…":
        "Commands sent to the engines…",
    "Ferra&mentas":
        "&Tools",
    "Calcular Reynolds e Mach…":
        "Calculate Reynolds and Mach…",
    "Usar outro xfoil.exe…":
        "Use another xfoil.exe…",
    "Usar o xfoil.exe incluído":
        "Use the included xfoil.exe",
    "A&juda":
        "&Help",
    "Manual do XFOIL (inglês)":
        "XFOIL manual",
    "Manual do XFOIL":
        "XFOIL manual",
    "Exemplos de sessões XFOIL":
        "Example XFOIL sessions",
    "Exemplos de sessões":
        "Example sessions",
    "Acerca":
        "About",
    "JavaFoil não encontrado":
        "JavaFoil not found",
    "<b>{0} {1}</b><br>XFOIL 6.99 e JavaFoil na mesma janela.<br><br>© 2026 diogofilipe3. Software livre, licença GNU GPL 3 ou posterior, sem qualquer garantia.<br><br>XFOIL © Mark Drela e Harold Youngren, "
    "distribuído sob a licença GNU GPL. O executável original é usado sem alterações e o código-fonte está em "
    "web.mit.edu/drela/Public/web/xfoil.<br><br>JavaFoil © Martin Hepperle, www.mh-aerotools.de. Não vem com esta "
    "aplicação: é usado o que estiver instalado neste computador, sem alterações.<br><br>Motores em "
    "uso:<br>{2}<br>{3}":
        "<b>{0} {1}</b><br>XFOIL 6.99 and JavaFoil in one window.<br><br>© 2026 diogofilipe3. Free software, GNU GPL 3 or later license, with no warranty.<br><br>XFOIL © Mark Drela and Harold Youngren, "
        "distributed under the GNU GPL. The original executable is used unchanged and the source code is at "
        "web.mit.edu/drela/Public/web/xfoil.<br><br>JavaFoil © Martin Hepperle, www.mh-aerotools.de. It does not come "
        "with this app: the copy installed on this computer is used, unchanged.<br><br>Engines in use:<br>{2}<br>{3}",
    "Não há perfis visíveis na montagem.":
        "There are no visible airfoils in the assembly.",
    "Esta montagem não pode ser calculada:\n\n":
        "This assembly cannot be calculated:\n\n",
    "\n\nCorrige a posição no separador Montagem.":
        "\n\nFix the position in the Assembly tab.",
    "Perfil ativo: {0} de {1}":
        "Active airfoil: {0} of {1}",
    "Corda {0:.4g}, ângulo {1:.4g}°":
        "Chord {0:.4g}, angle {1:.4g}°",
    ", espelhado":
        ", mirrored",
    "O XFOIL calcula só este perfil, isolado, já com este ângulo e com o Reynolds da corda dele.":
        "XFOIL calculates only this airfoil, isolated, already at this angle and with the Reynolds number of its chord.",
    "{0:.2f} % de espessura, {1:.2f} % de flecha":
        "{0:.2f} % thick, {1:.2f} % camber",
    "\n{0} modificação(ões)":
        "\n{0} modification(s)",
    "\n\nA geometria anterior foi reposta.":
        "\n\nThe previous geometry was restored.",
    "Sem título":
        "Untitled",
    "O gerador do XFOIL aceita códigos NACA de 4 ou 5 dígitos, por exemplo 2412 ou 23012.\n"
    "Para a série 6, usa a Biblioteca.":
        "The XFOIL generator accepts 4 or 5 digit NACA codes, for example 2412 or 23012.\n"
        "For the 6-series, use the Library.",
    "Nos códigos de 5 dígitos, o XFOIL só gera as séries 210, 220, 230, 240 e 250 (por exemplo 23012).":
        "For 5-digit codes, XFOIL only generates the 210, 220, 230, 240 and 250 series (for example 23012).",
    "Abrir perfil":
        "Open airfoil",
    "Coordenadas (*.dat *.txt *.cor);;Todos (*)":
        "Coordinates (*.dat *.txt *.cor);;All (*)",
    "Não consegui ler {0}.\n{1}":
        "Could not read {0}.\n{1}",
    "Perfil {0}":
        "Airfoil {0}",
    "Texto (*.txt)":
        "Text (*.txt)",
    ";;XML (*.xml);;DXF, para CAD (*.dxf);;IGES, para CAD (*.igs)":
        ";;XML (*.xml);;DXF, for CAD (*.dxf);;IGES, for CAD (*.igs)",
    "Exportar montagem":
        "Export assembly",
    "Montagem gravada em {0}":
        "Assembly saved to {0}",
    "Coordenadas (*.dat)":
        "Coordinates (*.dat)",
    "Perfil gravado em {0}":
        "Airfoil saved to {0}",
    "Guardar gráficos":
        "Save charts",
    "Imagem PNG (*.png)":
        "PNG image (*.png)",
    "Não consegui gravar {0}":
        "Could not save {0}",
    "{0} imagem(ns) gravada(s).":
        "{0} image(s) saved.",
    "Este separador não tem gráficos.":
        "This tab has no charts.",
    "Mudar nome":
        "Rename",
    "Nome do perfil":
        "Airfoil name",
    "Escolher xfoil.exe":
        "Choose xfoil.exe",
    "Este executável não respondeu como o XFOIL. Mantive o anterior.\n\n{0}":
        "This executable did not reply like XFOIL. I kept the previous one.\n\n{0}",
    "A usar o xfoil.exe incluído na aplicação.":
        "Using the xfoil.exe included with the app.",
    "Guardar as alterações deste projeto?":
        "Save the changes to this project?",
    "Guardar":
        "Save",
    "Não guardar":
        "Don't save",
    "Cancelar":
        "Cancel",
    "Não consegui guardar.\n{0}":
        "Could not save.\n{0}",
    "Projeto guardado.":
        "Project saved.",
    "Abrir projeto":
        "Open project",
    "Projetos (*.foil *.xfs);;":
        "Projects (*.foil *.xfs);;",
    ";;Projeto XFOIL Studio (*.xfs)":
        ";;XFOIL Studio project (*.xfs)",
    "Os dados da montagem não estão completos.":
        "The assembly data is incomplete.",
    "Este ficheiro não é um projeto válido.\n{0}":
        "This file is not a valid project.\n{0}",
    "Esta função usa o JavaFoil, que não está ligado.\n\n":
        "This function uses JavaFoil, which is not connected.\n\n",
    "Ainda não foi enviado nenhum comando.":
        "No commands have been sent yet.",
    "{0}\n{1}\n{2}\n\nCOMANDOS\n--------\n{3}\n\nRESPOSTA\n--------\n{4}\n":
        "{0}\n{1}\n{2}\n\nCOMMANDS\n--------\n{3}\n\nREPLY\n-----\n{4}\n",
    "Comandos enviados ao XFOIL e ao JavaFoil (mais recentes primeiro)":
        "Commands sent to XFOIL and JavaFoil (newest first)",
    "O troço é demasiado curto. Afasta os limites.":
        "The segment is too short. Move the limits apart.",
    "Não há solução para este pedido. Faz uma alteração menor.":
        "There is no solution for this request. Make a smaller change.",
    "O cálculo divergiu. Pede uma alteração menor ou um troço maior.":
        "The calculation diverged. Ask for a smaller change or a longer segment.",
    "O cálculo não convergiu. Pede uma alteração menor ou um troço maior.":
        "The calculation did not converge. Ask for a smaller change or a longer segment.",
    "Espessura e flecha máximas":
        "Maximum thickness and camber",
    "Define os novos máximos, em % da corda.":
        "Sets the new maximums, in % of chord.",
    "Espessura":
        "Thickness",
    "Flecha":
        "Camber",
    "Escalar espessura e flecha":
        "Scale thickness and camber",
    "Multiplica os valores atuais.":
        "Multiplies the current values.",
    "Fator de espessura":
        "Thickness factor",
    "Fator de flecha":
        "Camber factor",
    "Posição dos máximos":
        "Position of the maximums",
    "Desloca os pontos de espessura e flecha máximas ao longo da corda.":
        "Moves the points of maximum thickness and camber along the chord.",
    "x/c da espessura":
        "x/c of thickness",
    "x/c da flecha":
        "x/c of camber",
    "Raio do bordo de ataque":
        "Leading edge radius",
    "Fator aproximado entre o raio novo e o atual.":
        "Approximate factor between the new and current radius.",
    "Raio novo / atual":
        "New / current radius",
    "Distância de transição":
        "Blending distance",
    "Espessura do bordo de fuga":
        "Trailing edge thickness",
    "Abre ou fecha o bordo de fuga.":
        "Opens or closes the trailing edge.",
    "Abertura":
        "Gap",
    "Deflexão positiva para baixo. O momento de charneira aparece em Ponto e Polares.":
        "Positive deflection is down. The hinge moment appears in Point and Polars.",
    "Charneira x/c":
        "Hinge x/c",
    "Altura na espessura (0 a 1)":
        "Height within thickness (0 to 1)",
    "Deflexão":
        "Deflection",
    "Suavizar cantos":
        "Smooth corners",
    "Acrescenta pontos onde o contorno faz ângulos grandes. Recomendado para perfis Eppler e Selig.":
        "Adds points where the contour makes sharp angles. Recommended for Eppler and Selig airfoils.",
    "Ângulo limite":
        "Angle limit",
    "Spline (1 uniforme, 2 arco)":
        "Spline (1 uniform, 2 arc)",
    "Somar linha de flecha":
        "Add camber line",
    "Um par x/c  y/c por linha, de 0 a 1.":
        "One x/c  y/c pair per line, from 0 to 1.",
    "Somar carga ΔCp":
        "Add ΔCp load",
    "Um par x/c  ΔCp por linha. Repete um x/c para criar uma quebra.":
        "One x/c  ΔCp pair per line. Repeat an x/c to create a break.",
    "Misturar com outro perfil":
        "Blend with another airfoil",
    "0 mantém o atual, 1 passa a ser o outro. Fora de 0 a 1 extrapola.":
        "0 keeps the current one, 1 becomes the other. Outside 0 to 1 it extrapolates.",
    "Fração":
        "Fraction",
    "Escala vertical linear":
        "Linear vertical scale",
    "Escala y que varia linearmente entre duas posições.":
        "y scale that varies linearly between two positions.",
    "Escala 1":
        "Scale 1",
    "Escala 2":
        "Scale 2",
    "Escalar x e y":
        "Scale x and y",
    "Atenção: Re e os coeficientes do XFOIL referem-se a uma corda unitária.":
        "Note: Re and the XFOIL coefficients refer to a unit chord.",
    "Fator x":
        "x factor",
    "Fator y":
        "y factor",
    "Transladar":
        "Translate",
    "Rodar":
        "Rotate",
    "Roda em torno da origem.":
        "Rotates about the origin.",
    "Ângulo":
        "Angle",
    "Nivelar a corda":
        "Level the chord",
    "Roda o perfil até a corda ficar horizontal.":
        "Rotates the airfoil until the chord is horizontal.",
    "Normalizar a corda":
        "Normalise the chord",
    "Corda unitária com o bordo de ataque na origem.":
        "Unit chord with the leading edge at the origin.",
    "JavaFoil: flap simples":
        "JavaFoil: plain flap",
    "Deflexão positiva para baixo, com charneira a meio da espessura.":
        "Positive deflection is down, with the hinge at mid thickness.",
    "Corda do flap":
        "Flap chord",
    "JavaFoil: espessura":
        "JavaFoil: thickness",
    "Escala o perfil até esta espessura máxima.":
        "Scales the airfoil to this maximum thickness.",
    "JavaFoil: flecha":
        "JavaFoil: camber",
    "Escala a linha média até esta flecha.":
        "Scales the mean line to this camber.",
    "JavaFoil: bordo de fuga":
        "JavaFoil: trailing edge",
    "JavaFoil: suavizar":
        "JavaFoil: smooth",
    "Positivo aplica uma spline (0,1 é razoável). Negativo filtra ondulações.":
        "Positive applies a spline (0.1 is reasonable). Negative filters out waviness.",
    "Fator":
        "Factor",
    "Perfil invertido":
        "Inverted airfoil",
    "Contorno editado com o rato":
        "Contour edited with the mouse",
    "Projeto inverso (α = {0:g}°)":
        "Inverse design (α = {0:g}°)",
    "outro perfil":
        "other airfoil",
    "Mistura {0:g} com {1}":
        "Blend of {0:g} with {1}",
    "Mostrar painéis":
        "Show panels",
    "Linha média":
        "Mean line",
    "Perfil original":
        "Original airfoil",
    "Curvatura":
        "Curvature",
    "Gráfico de quanto o contorno curva em cada ponto. Serve para apanhar defeitos que não se veem na forma":
        "Chart of how much the contour bends at each point. Helps to find defects that cannot be seen in the shape",
    "Curvatura do contorno: positiva onde é convexo, negativa onde é côncavo":
        "Contour curvature: positive where it is convex, negative where it is concave",
    "Editar contorno com o rato":
        "Edit contour with the mouse",
    "Extensão da zona arrastada, em % da corda":
        "Size of the dragged area, in % of chord",
    "Zona 15 %":
        "Area 15 %",
    "Zona {0} %":
        "Area {0} %",
    "O XFOIL repete estas operações por ordem, a partir do perfil original":
        "XFOIL repeats these operations in order, starting from the original airfoil",
    "Modificar":
        "Modify",
    "Aplicar":
        "Apply",
    "Inverter perfil":
        "Invert airfoil",
    "Vira o perfil de cabeça para baixo, para força para baixo (asa de carro). Carrega outra vez para o repor":
        "Turns the airfoil upside down, for downforce. Press again to restore it",
    "Modificações aplicadas":
        "Applied modifications",
    "Remover":
        "Remove",
    "Remover todas":
        "Remove all",
    "Propriedades":
        "Properties",
    "Escolher perfil…":
        "Choose airfoil…",
    "Outro perfil":
        "Other airfoil",
    "Escolher o outro perfil":
        "Choose the other airfoil",
    "Escolher":
        "Choose",
    "Escreve um par de números por linha, por exemplo: 0.4 0.02":
        "Type one pair of numbers per line, for example: 0.4 0.02",
    "Escolhe primeiro o outro perfil.":
        "Choose the other airfoil first.",
    "Perfil invertido. A força para baixo é o CL negativo: nas Polares, varre por exemplo de -16 a 6.":
        "Airfoil inverted. Downforce is negative CL: in Polars, sweep from -16 to 6 for example.",
    "Arrasta o contorno para o deformar. Ctrl+Z desfaz.":
        "Drag the contour to deform it. Ctrl+Z undoes.",
    "Começa a arrastar mais perto do contorno.":
        "Start dragging closer to the contour.",
    "Perfil atual":
        "Current airfoil",
    "Nova forma":
        "New shape",
    "Extradorso":
        "Upper surface",
    "Intradorso":
        "Lower surface",
    "Ainda sem modificações":
        "No modifications yet",
    "Espessura máxima":
        "Maximum thickness",
    "{0:.3f} % em {1:.3f}":
        "{0:.3f} % at {1:.3f}",
    "Flecha máxima":
        "Maximum camber",
    "Raio do bordo de ataque / c":
        "Leading edge radius / c",
    "Bordo de fuga":
        "Trailing edge",
    "Nós de painel":
        "Panel nodes",
    "Área / c²":
        "Area / c²",
    "Perímetro / c":
        "Perimeter / c",
    "Centroide x":
        "Centroid x",
    "Centroide y":
        "Centroid y",
    "Ixx sólido / c⁴":
        "Solid Ixx / c⁴",
    "Iyy sólido / c⁴":
        "Solid Iyy / c⁴",
    "J sólido / c⁴":
        "Solid J / c⁴",
    "Módulo de flexão sólido / c³":
        "Solid section modulus / c³",
    "Ixx casca / (t c³)":
        "Shell Ixx / (t c³)",
    "Iyy casca / (t c³)":
        "Shell Iyy / (t c³)",
    "J casca / (t c³)":
        "Shell J / (t c³)",
    "Módulo de flexão casca / (t c²)":
        "Shell section modulus / (t c²)",
    "Fator de forma H":
        "Shape factor H",
    "Atrito superficial Cf":
        "Skin friction Cf",
    "Amplificação N (transição)":
        "Amplification N (transition)",
    "Espessura de deslocamento δ*":
        "Displacement thickness δ*",
    "Espessura de quantidade de movimento θ":
        "Momentum thickness θ",
    "Velocidade na fronteira Ue/V":
        "Edge velocity Ue/V",
    "Dissipação CD′":
        "Dissipation CD′",
    "Tensão de corte máxima √Cτ":
        "Maximum shear stress √Cτ",
    "Reynolds local Reθ":
        "Local Reynolds Reθ",
    "Ângulo α":
        "Angle α",
    "CL invíscido":
        "Inviscid CL",
    "Grandeza que queres impor":
        "Quantity you want to set",
    "Comparar com o JavaFoil":
        "Compare with JavaFoil",
    "Junta a pressão e a camada limite do JavaFoil, a tracejado, para o mesmo perfil e as mesmas condições.\n"
    "A pressão do JavaFoil não conta com a camada limite: compara-a com a curva «Invíscido».":
        "Adds the JavaFoil pressure and boundary layer, dashed, for the same airfoil and the same conditions.\n"
        "The JavaFoil pressure ignores the boundary layer: compare it with the “Inviscid” curve.",
    "Recalcular ao mudar":
        "Recalculate on change",
    "Calcular":
        "Calculate",
    "Fixar curva":
        "Pin curve",
    "Mantém este resultado no gráfico para comparar com o próximo":
        "Keeps this result on the chart to compare with the next one",
    "Limpar fixadas":
        "Clear pinned",
    "Cp de referência…":
        "Reference Cp…",
    "Ficheiro de texto com duas colunas: x/c e Cp":
        "Text file with two columns: x/c and Cp",
    "Tabela…":
        "Table…",
    "Ângulo de ataque":
        "Angle of attack",
    "Coeficiente de sustentação":
        "Lift coefficient",
    "Coeficiente de resistência total":
        "Total drag coefficient",
    "Eficiência aerodinâmica":
        "Aerodynamic efficiency",
    "Momento em torno do ponto definido em Condições (0,25 por omissão)":
        "Moment about the point set in Conditions (0.25 by default)",
    "CD atrito":
        "Friction CD",
    "Parcela de atrito":
        "Friction part",
    "CD pressão":
        "Pressure CD",
    "Parcela de pressão":
        "Pressure part",
    "x/c onde o extradorso passa a turbulento":
        "x/c where the upper surface becomes turbulent",
    "x/c onde o intradorso passa a turbulento":
        "x/c where the lower surface becomes turbulent",
    "Cp mínimo":
        "Minimum Cp",
    "Pico de sucção":
        "Suction peak",
    "Charneira":
        "Hinge",
    "Momento de charneira / (½ρV²c²)":
        "Hinge moment / (½ρV²c²)",
    "Distribuição de pressão":
        "Pressure distribution",
    "Perfil e camada limite (δ*)":
        "Airfoil and boundary layer (δ*)",
    "Incluir esteira":
        "Include wake",
    "Escala log":
        "Log scale",
    "Velocidade no ponto  x":
        "Velocity at point  x",
    "Ler":
        "Read",
    "Comando VELS. Com viscosidade, o XFOIL não conta aqui com o ar empurrado pela camada limite nem com a "
    "esteira.\n"
    "O mapa do Escoamento conta: passa lá o rato para leres o valor completo.":
        "VELS command. With viscosity, XFOIL does not count the air displaced by the boundary layer or the wake here.\n"
        "The Flow map does: move the mouse over it to read the full value.",
    "O perfil ou as condições mudaram desde este cálculo. Carrega em Calcular para atualizar.":
        "The airfoil or the conditions changed since this calculation. Press Calculate to update it.",
    "A calcular…":
        "Calculating…",
    "Não convergiu para {0}, nem com aproximação gradual. Costuma indicar perda ou muita separação. Experimenta um "
    "ângulo menor, mais iterações ou mais painéis.":
        "Did not converge for {0}, even with a gradual approach. This usually means stall or heavy separation. Try a "
        "smaller angle, more iterations or more panels.",
    " O gráfico mostra o último resultado válido.":
        " The chart shows the last valid result.",
    "invíscido":
        "inviscid",
    "Só o perfil ativo, isolado: o XFOIL não conta com os outros. Para a montagem inteira usa a Superfície ou as "
    "Polares, com o JavaFoil.":
        "Only the active airfoil, isolated: XFOIL ignores the others. For the whole assembly use Surface or Polars, "
        "with JavaFoil.",
    "O ar está separado em {0:.0f} % da corda. Perto da perda e depois dela, o XFOIL costuma dar CL a mais e estes "
    "valores são só aproximados.":
        "The flow is separated over {0:.0f} % of the chord. Near stall and beyond it, XFOIL usually gives too much CL "
        "and these values are only approximate.",
    "Este ponto só convergiu com aproximação gradual do ângulo.":
        "This point only converged by approaching the angle gradually.",
    "Há escoamento supersónico local (Cp abaixo do valor crítico). Se for extenso, o resultado deixa de ser fiável.":
        "There is local supersonic flow (Cp below the critical value). If it is extensive, the result is no longer "
        "reliable.",
    "     Transição sup. {0:.3f}, inf. {1:.3f}":
        "     Transition upper {0:.3f}, lower {1:.3f}",
    "Carrega em Calcular para ver a pressão":
        "Press Calculate to see the pressure",
    "Invíscido":
        "Inviscid",
    "JavaFoil, extradorso":
        "JavaFoil, upper surface",
    "JavaFoil, intradorso":
        "JavaFoil, lower surface",
    "Referência":
        "Reference",
    "Cp crítico {0:.2f}":
        "Critical Cp {0:.2f}",
    "Corpo efetivo (δ*)":
        "Effective body (δ*)",
    "x, ao longo do vento":
        "x, along the wind",
    "A camada limite só existe no modo viscoso":
        "The boundary layer only exists in viscous mode",
    "sup.":
        "upper",
    "inf.":
        "lower",
    "Já há 6 curvas fixadas. Limpa-as para fixar outras.":
        "There are already 6 pinned curves. Clear them to pin others.",
    "Cp de referência (x, Cp)":
        "Reference Cp (x, Cp)",
    "Texto (*.txt *.dat *.csv *.cp);;Todos (*)":
        "Text (*.txt *.dat *.csv *.cp);;All (*)",
    "O ficheiro precisa de duas colunas de números: x/c e Cp.":
        "The file needs two columns of numbers: x/c and Cp.",
    "Transição extradorso (x/c)":
        "Upper surface transition (x/c)",
    "Transição intradorso (x/c)":
        "Lower surface transition (x/c)",
    "Momento de charneira":
        "Hinge moment",
    "CL máx (α)":
        "Max CL (α)",
    "CL/CD máx (α)":
        "Max CL/CD (α)",
    "CL mín (α)":
        "Min CL (α)",
    "CL/CD mín (α)":
        "Min CL/CD (α)",
    "CD mín":
        "Min CD",
    "Pontos":
        "Points",
    "XFOIL, perfil ativo":
        "XFOIL, active airfoil",
    "XFOIL e JavaFoil, perfil ativo":
        "XFOIL and JavaFoil, active airfoil",
    "JavaFoil, montagem completa":
        "JavaFoil, full assembly",
    "JavaFoil, seleção dentro da montagem":
        "JavaFoil, selection within the assembly",
    "O XFOIL calcula um perfil isolado. Para vários perfis, solo e asa finita usa-se o JavaFoil.\n"
    "Na seleção, o escoamento inclui todos os perfis mas os coeficientes só somam os selecionados na Montagem.":
        "XFOIL calculates an isolated airfoil. JavaFoil is used for several airfoils, ground and finite wings.\n"
        "With the selection, the flow includes every airfoil but the coefficients only add up those selected in "
        "Assembly.",
    "Vazio usa o Re das Condições. Para uma família, separa por espaços: 100k 200k 500k":
        "Empty uses the Re from Conditions. For a family, separate with spaces: 100k 200k 500k",
    "o das Condições, ou p. ex. 100k 200k 500k":
        "the one in Conditions, or e.g. 100k 200k 500k",
    "Repetir pontos falhados":
        "Retry failed points",
    "Volta a tentar cada ponto não convergido a partir do vizinho mais próximo, com passos de um quarto":
        "Tries each unconverged point again from its nearest neighbour, in quarter steps",
    "Calcular polar":
        "Calculate polar",
    "Força para baixo máxima: o CL mais negativo da polar, e o seu ângulo":
        "Maximum downforce: the most negative CL of the polar, and its angle",
    "Melhor relação entre força para baixo e resistência, e o seu ângulo":
        "Best ratio between downforce and drag, and its angle",
    "Força para baixo\n":
        "Downforce\n",
    "Ainda não há polares. Define o intervalo em cima e carrega em Calcular polar.":
        "There are no polars yet. Set the range above and press Calculate polar.",
    "Ver pontos…":
        "View points…",
    "Mudar nome…":
        "Rename…",
    "Usar esta geometria":
        "Use this geometry",
    "Repõe a geometria e as condições desta polar":
        "Restores the geometry and conditions of this polar",
    "Exportar…":
        "Export…",
    "Apagar":
        "Delete",
    "Importar polar…":
        "Import polar…",
    "Calcular com":
        "Calculate with",
    "Varrer":
        "Sweep",
    "de":
        "from",
    "a":
        "to",
    "passo":
        "step",
    "Não percebi a lista de Re. Exemplo: 100k 200k 500k":
        "I did not understand the Re list. Example: 100k 200k 500k",
    "O início e o fim do intervalo são iguais.":
        "The start and end of the range are the same.",
    "O JavaFoil só varre o ângulo α. Muda «Varrer» para α ou calcula só com o XFOIL.":
        "JavaFoil can only sweep the angle α. Change “Sweep” to α or calculate with XFOIL only.",
    "O JavaFoil usa Re e Mach fixos, mas o XFOIL está a variá-los com o CL (tipo escolhido nas Condições). As "
    "curvas dos dois não são para as mesmas condições.":
        "JavaFoil uses fixed Re and Mach, but XFOIL is varying them with CL (type chosen in Conditions). The two sets "
        "of curves are not for the same conditions.",
    " invertido":
        " inverted",
    "O modo de água do JavaFoil 2.25 dá velocidades impossíveis, por isso não faço polares com ele. O efeito da "
    "água está no separador Escoamento.":
        "The water mode of JavaFoil 2.25 gives impossible velocities, so I do not make polars with it. The effect of "
        "water is in the Flow tab.",
    "Em nenhum destes ângulos a montagem fica acima do chão. Sobe-a no separador Montagem.":
        "At none of these angles is the assembly above the ground. Raise it in the Assembly tab.",
    "Só calculo de {0:g} a {1:g}°: fora desse intervalo, a montagem inclinada bate no chão.":
        "Only calculating from {0:g} to {1:g}°: outside this range, the tilted assembly hits the ground.",
    "Montagem: ":
        "Assembly: ",
    "Seleciona na Montagem os perfis a contar nos coeficientes.":
        "Select in Assembly the airfoils to count in the coefficients.",
    "Na montagem: ":
        "In the assembly: ",
    ", com solo":
        ", with ground",
    "Perda: {0}. Transição: {1}. Acabamento: {2}.":
        "Stall: {0}. Transition: {1}. Finish: {2}.",
    " e mais {0}":
        " and {0} more",
    "Re {0}: nenhum ponto convergiu":
        "Re {0}: no point converged",
    "Pontos sem convergência, que ficaram fora da polar (habitual na perda). ":
        "Points that did not converge, left out of the polar (usual at stall). ",
    " (faltam {0})":
        " ({0} missing)",
    "O máximo está no fim do intervalo varrido: o CL máximo real pode ser maior":
        "The maximum is at the end of the swept range: the real maximum CL may be higher",
    "O mínimo está no fim do intervalo varrido: a força para baixo máxima real pode ser maior":
        "The minimum is at the end of the swept range: the real maximum downforce may be higher",
    "Esta grandeza não existe nestas polares":
        "This quantity does not exist in these polars",
    "Cp mín":
        "Min Cp",
    "x Cp mín":
        "x of min Cp",
    "C charneira":
        "Hinge C",
    "Nome da polar":
        "Polar name",
    "Exportar polar":
        "Export polar",
    "Polar XFOIL (*.pol *.txt);;CSV (*.csv)":
        "XFOIL polar (*.pol *.txt);;CSV (*.csv)",
    "Pasta para as polares":
        "Folder for the polars",
    "{0} polar(es) exportada(s).":
        "{0} polar(s) exported.",
    "Importar polares":
        "Import polars",
    "Polares (*.pol *.txt *.dat *.plr);;Todos (*)":
        "Polars (*.pol *.txt *.dat *.plr);;All (*)",
    "A polar não tem pontos.":
        "The polar has no points.",
    "Não é uma polar do XFOIL nem um ficheiro de referência do PPLOT.":
        "This is not an XFOIL polar or a PPLOT reference file.",
    "{0} (referência)":
        "{0} (reference)",
    "Desenhas a velocidade que queres em todo o perfil e o XFOIL encontra a forma que a produz. Com vários "
    "ângulos, arrasta a curva de qualquer um: as outras acompanham, porque a forma é a mesma.":
        "You draw the velocity you want over the whole airfoil and XFOIL finds the shape that produces it. With "
        "several angles, drag the curve of any of them: the others follow, because the shape is the same.",
    "Só o troço entre as linhas tracejadas muda de forma; o resto do perfil fica igual. É o método do QDES do "
    "XFOIL, resolvido pela aplicação e conferido no fim pelo XFOIL.":
        "Only the segment between the dashed lines changes shape; the rest of the airfoil stays the same. This is "
        "XFOIL's QDES method, solved by the app and checked at the end by XFOIL.",
    "Desenhas a velocidade que queres e o JavaFoil aproxima-se dela por iterações, mexendo só na altura dos pontos.":
        "You draw the velocity you want and JavaFoil approaches it by iteration, moving only the height of the points.",
    "XFOIL, perfil todo (MDES)":
        "XFOIL, whole airfoil (MDES)",
    "XFOIL, só um troço (QDES)":
        "XFOIL, one segment only (QDES)",
    "Perfil todo: o XFOIL resolve a forma de uma vez e ajusta a curva para o perfil fechar.\n"
    "Só um troço: o resto do perfil não se mexe.\n"
    "JavaFoil: aproxima-se por iterações e mexe só na altura dos pontos.":
        "Whole airfoil: XFOIL solves the shape in one go and adjusts the curve so the airfoil closes.\n"
        "One segment only: the rest of the airfoil does not move.\n"
        "JavaFoil: approaches by iteration and moves only the height of the points.",
    "Iterações do JavaFoil. Quanto mais, mais perto do pretendido.":
        "JavaFoil iterations. The more there are, the closer to the target.",
    "Fator de relaxação. Valores altos podem divergir.":
        "Relaxation factor. High values may diverge.",
    "Ângulo a que a velocidade é especificada":
        "Angle at which the velocity is specified",
    "Até mais três ângulos, separados por espaços. Por exemplo: 0 8":
        "Up to three more angles, separated by spaces. For example: 0 8",
    "ex.: 0 8":
        "e.g. 0 8",
    "e também a":
        "and also at",
    "Largura da zona que se mexe quando arrastas, em % do contorno":
        "Width of the area that moves when you drag, in % of the contour",
    "Zona 12 %":
        "Area 12 %",
    "Quantas vezes aplicar o filtro de Hanning (FILT) antes de gerar":
        "How many times to apply the Hanning filter (FILT) before generating",
    "Forçar simetria":
        "Force symmetry",
    "Comando SYMM: anula a flecha das alterações":
        "SYMM command: cancels the camber of the changes",
    "Extradorso (cima)":
        "Upper surface (top)",
    "Intradorso (baixo)":
        "Lower surface (bottom)",
    "O lado do perfil onde fica o troço. Num perfil invertido, conta o lado que está em cima":
        "The side of the airfoil where the segment is. For an inverted airfoil, what counts is the side on top",
    "Início do troço, em x/c":
        "Start of the segment, in x/c",
    "Fim do troço, em x/c":
        "End of the segment, in x/c",
    "Encaixe suave":
        "Smooth fit",
    "Opção CPXX do QDES: evita um bico na velocidade nas pontas do troço, à custa de afastar mais a curva obtida "
    "da pedida":
        "QDES CPXX option: avoids a velocity spike at the ends of the segment, at the cost of moving the obtained "
        "curve further from the requested one",
    "Velocidade na superfície: arrasta as curvas para a forma desejada":
        "Surface velocity: drag the curves to the shape you want",
    "Perfil resultante":
        "Resulting airfoil",
    "Aplicar ao perfil":
        "Apply to airfoil",
    "Motor":
        "Engine",
    "Ler velocidade atual":
        "Read current velocity",
    "Suavizar":
        "Smooth",
    "Relaxação":
        "Relaxation",
    "Troço":
        "Segment",
    "de x/c":
        "from x/c",
    "Desfazer":
        "Undo",
    "Repor":
        "Reset",
    "Gerar perfil":
        "Generate airfoil",
    "Escreve até três ângulos entre -20 e 20, separados por espaços. Por exemplo: 0 8":
        "Type up to three angles between -20 and 20, separated by spaces. For example: 0 8",
    "α = {0:g}°, intradorso":
        "α = {0:g}°, lower surface",
    "Extradorso pretendido":
        "Requested upper surface",
    "Intradorso pretendido":
        "Requested lower surface",
    "Obtido":
        "Obtained",
    "Velocidade na superfície: arrasta as curvas":
        "Surface velocity: drag the curves",
    " (extradorso cheio, intradorso ponteado)":
        " (upper surface solid, lower surface dotted)",
    " para a forma desejada":
        " to the shape you want",
    "Atual":
        "Current",
    "Novo":
        "New",
    "Arrasta dentro do troço, entre as linhas tracejadas.":
        "Drag inside the segment, between the dashed lines.",
    "Começa a arrastar mais perto de uma curva.":
        "Start dragging closer to a curve.",
    "Espera um instante: as curvas dos outros ângulos ainda estão a ser atualizadas.":
        "Wait a moment: the curves of the other angles are still being updated.",
    "A atualizar as curvas dos outros ângulos…":
        "Updating the curves of the other angles…",
    "extradorso":
        "upper surface",
    "intradorso":
        "lower surface",
    "{0} de {1} a {2}":
        "{0} from {1} to {2}",
    "O JavaFoil divergiu. Pede uma alteração menor ou baixa a relaxação.":
        "JavaFoil diverged. Ask for a smaller change or lower the relaxation.",
    "JavaFoil: projeto inverso (α = {0:g}°)":
        "JavaFoil: inverse design (α = {0:g}°)",
    "Com este pedido as duas superfícies cruzavam-se. Pede uma alteração menor.":
        "With this request the two surfaces would cross. Ask for a smaller change.",
    "Projeto inverso por troço (α = {0:g}°, {1})":
        "Segment inverse design (α = {0:g}°, {1})",
    " Fora do troço, a forma é a mesma. No troço, a velocidade obtida afasta-se em média {0:.3f} V da pedida, para "
    "ele encaixar no resto.":
        " Outside the segment, the shape is the same. Inside it, the velocity obtained differs from the requested one "
        "by {0:.3f} V on average, so that it fits the rest.",
    "Novo perfil: espessura {0:.2f} % em {1:.2f}, flecha {2:.2f} % em {3:.2f}.{4} Ainda não foi aplicado.":
        "New airfoil: thickness {0:.2f} % at {1:.2f}, camber {2:.2f} % at {3:.2f}.{4} Not applied yet.",
    "Perfil do projeto inverso aplicado. Ctrl+Z desfaz.":
        "Inverse design airfoil applied. Ctrl+Z undoes.",
    "Comando XFOIL. Enter vazio volta ao menu anterior, ? mostra o menu.":
        "XFOIL command. Empty Enter goes back to the previous menu, ? shows the menu.",
    "Ligação ao resto da aplicação":
        "Link to the rest of the app",
    "Enviar o perfil atual":
        "Send the current airfoil",
    "Carrega na consola o perfil que estás a editar":
        "Loads the airfoil you are editing into the console",
    "Trazer o perfil da consola":
        "Bring the airfoil from the console",
    "Grava o perfil da consola (SAVE) e usa-o na aplicação":
        "Saves the console airfoil (SAVE) and uses it in the app",
    "Reiniciar o XFOIL":
        "Restart XFOIL",
    "Abrir pasta de trabalho":
        "Open working folder",
    "Projeto inverso misto (QDES)":
        "Mixed inverse design (QDES)",
    "Para alterar só uma parte do perfil, o mais simples é o separador Projeto inverso, motor «XFOIL, só um troço "
    "(QDES)».\n"
    "\n"
    "Também o podes fazer aqui, na janela gráfica original do XFOIL:\n"
    "\n"
    "1. Enviar o perfil atual\n"
    "2. OPER, depois ALFA 4 e Enter vazio\n"
    "3. QDES\n"
    "4. MARK e dois cliques na janela gráfica\n"
    "5. MODI: marca pontos, termina com Done\n"
    "6. EXEC 3\n"
    "7. Enter vazio\n"
    "8. Trazer o perfil da consola":
        "To change only part of the airfoil, the simplest way is the Inverse design tab, engine “XFOIL, one segment "
        "only (QDES)”.\n"
        "\n"
        "You can also do it here, in the original XFOIL graphics window:\n"
        "\n"
        "1. Send the current airfoil\n"
        "2. OPER, then ALFA 4 and an empty Enter\n"
        "3. QDES\n"
        "4. MARK and two clicks in the graphics window\n"
        "5. MODI: mark points, finish with Done\n"
        "6. EXEC 3\n"
        "7. Empty Enter\n"
        "8. Bring the airfoil from the console",
    "Enviar":
        "Send",
    "Ficheiros gravados nesta consola: {0}":
        "Files saved in this console: {0}",
    "Não consegui abrir a consola: {0}\n":
        "Could not open the console: {0}\n",
    "\n[O XFOIL terminou. Usa «Reiniciar o XFOIL» para começar outra sessão.]\n":
        "\n[XFOIL has ended. Use “Restart XFOIL” to start another session.]\n",
    "A consola não está a correr.":
        "The console is not running.",
    "Perfil «{0}» trazido da consola.":
        "Airfoil “{0}” brought from the console.",
    "A consola não tem um perfil para gravar, ou está à espera de outra resposta.":
        "The console has no airfoil to save, or is waiting for another answer.",
    "Gerador de perfis do JavaFoil":
        "JavaFoil airfoil generator",
    "Pontos do contorno":
        "Contour points",
    "Fechar o bordo de fuga":
        "Close the trailing edge",
    "Altera as séries NACA para o bordo de fuga acabar em bico":
        "Changes the NACA series so the trailing edge ends in a point",
    "Acrescentar":
        "Add",
    "O JavaFoil não consegue gerar um perfil com estes valores.":
        "JavaFoil cannot generate an airfoil with these values.",
    "{0}\nEspessura {1:.2f} % em x/c = {2:.2f}.  Flecha {3:.2f} %.":
        "{0}\nThickness {1:.2f} % at x/c = {2:.2f}.  Camber {3:.2f} %.",
    "Sem perfil":
        "No airfoil",
    "Ver":
        "View",
    "Arrastar desloca a vista":
        "Dragging pans the view",
    "Mover":
        "Move",
    "Arrasta um perfil para o mudar de sítio":
        "Drag an airfoil to move it",
    "Arrasta em volta do pivô para rodar os perfis selecionados":
        "Drag around the pivot to rotate the selected airfoils",
    "Enquadrar":
        "Fit",
    "Acrescentar perfil":
        "Add airfoil",
    "NACA, p. ex. 2412":
        "NACA, e.g. 2412",
    "Ficheiro…":
        "File…",
    "Um ou vários perfis no mesmo ficheiro. Com o JavaFoil ligado, também .xml, .dxf e .igs":
        "One or more airfoils in the same file. With JavaFoil connected, also .xml, .dxf and .igs",
    "Gerador do JavaFoil…":
        "JavaFoil generator…",
    "22 famílias de perfis: NACA, TsAGI, NPL, Joukowsky, Parsec, DHMTU e outras":
        "22 airfoil families: NACA, TsAGI, NPL, Joukowsky, Parsec, DHMTU and others",
    "Perfis da montagem":
        "Airfoils in the assembly",
    "Desmarca para o deixar fora dos cálculos":
        "Untick to leave it out of the calculations",
    "Tamanho em relação a uma corda unitária":
        "Size relative to a unit chord",
    "Graus. Positivo levanta o bordo de ataque":
        "Degrees. Positive raises the leading edge",
    "Posição do bordo de ataque":
        "Position of the leading edge",
    "Duplicar":
        "Duplicate",
    "Editar forma":
        "Edit shape",
    "Espessura, flecha, flap e as outras alterações à forma do perfil ativo":
        "Thickness, camber, flap and the other changes to the shape of the active airfoil",
    "Transformar a seleção":
        "Transform the selection",
    "Pivô x, y":
        "Pivot x, y",
    "Mover Δx, Δy":
        "Move Δx, Δy",
    "Rodar (°)":
        "Rotate (°)",
    "Escalar (×)":
        "Scale (×)",
    "Escalar":
        "Scale",
    "Espelhar na vertical":
        "Mirror vertically",
    "Troca cima com baixo em torno do pivô: força para baixo":
        "Swaps top and bottom about the pivot: downforce",
    "na horizontal":
        "horizontally",
    "Troca frente com trás em torno do pivô":
        "Swaps front and back about the pivot",
    "Superfície em y = 0":
        "Surface at y = 0",
    "Nenhuma: escoamento livre":
        "None: free flow",
    "Solo":
        "Ground",
    "Água, com o perfil por baixo":
        "Water, with the airfoil below",
    "Com solo ou água, o ângulo α roda a montagem em torno do pivô e o vento fica horizontal":
        "With ground or water, the angle α rotates the assembly about the pivot and the wind stays horizontal",
    "Distância livre entre a montagem e a superfície":
        "Clearance between the assembly and the surface",
    "Distância":
        "Distance",
    "Colocar":
        "Place",
    "Desloca todos os perfis até o ponto mais próximo ficar a esta distância":
        "Moves all airfoils until the closest point is at this distance",
    "Cópia colocada por baixo do original. Usa Mover para a pôr no sítio.":
        "Copy placed below the original. Use Move to position it.",
    "A montagem precisa de pelo menos um perfil.":
        "The assembly needs at least one airfoil.",
    "Perfil acrescentado atrás dos outros. Ajusta a corda e a posição na tabela ou arrasta-o com Mover.":
        "Airfoil added behind the others. Adjust the chord and position in the table or drag it with Move.",
    "Escreve um código NACA de 4 dígitos (2412) ou de 5 dígitos das séries 210 a 250 (23012). Para as outras "
    "séries usa o Gerador do JavaFoil.":
        "Type a 4-digit NACA code (2412) or a 5-digit one from the 210 to 250 series (23012). For the other series use "
        "the JavaFoil generator.",
    "Acrescentar perfis":
        "Add airfoils",
    "Coordenadas (*.dat *.txt *.cor{0});;Todos (*)":
        "Coordinates (*.dat *.txt *.cor{0});;All (*)",
    "Começa a arrastar em cima de um perfil.":
        "Start dragging on top of an airfoil.",
    "Rotação {0:+.1f}°":
        "Rotation {0:+.1f}°",
    " (fora dos cálculos)":
        " (left out of the calculations)",
    "Pivô":
        "Pivot",
    "Superfície da água":
        "Water surface",
    "O efeito da água vale para velocidades altas (número de Froude infinito) e só existe no separador Escoamento.":
        "The water effect is for high speeds (infinite Froude number) and only exists in the Flow tab.",
    "Fenda mínima {0:.4f}, entre os perfis {1} e {2}":
        "Minimum gap {0:.4f}, between airfoils {1} and {2}",
    "Distância à superfície {0:.4f}, com α = 0°":
        "Distance to the surface {0:.4f}, at α = 0°",
    "Comprimento total {0:.4f}":
        "Total length {0:.4f}",
    "Azul e laranja":
        "Blue and orange",
    "Azul e vermelho":
        "Blue and red",
    "Arco-íris (CFD)":
        "Rainbow (CFD)",
    "Cividis (daltónicos)":
        "Cividis (colour-blind)",
    "Cinzentos":
        "Greys",
    "Arrasta, ou usa as setas do teclado":
        "Drag, or use the arrow keys",
    "Pressão Cp":
        "Pressure Cp",
    "Velocidade v/V":
        "Velocity v/V",
    "Sem cor":
        "No colour",
    "Amplitude da escala de cor":
        "Range of the colour scale",
    "Cores do mapa. Em «Azul e laranja», azul é sempre ar mais rápido.\n"
    "Nas outras, a escala vai do valor mais baixo ao mais alto: no arco-íris, vermelho é o valor maior.":
        "Map colours. In “Blue and orange”, blue is always faster air.\n"
        "In the others, the scale goes from the lowest to the highest value: in the rainbow, red is the largest value.",
    "Inverter cores":
        "Invert colours",
    "Troca as duas pontas da escala de cor":
        "Swaps the two ends of the colour scale",
    "Roda o vento":
        "Rotate the wind",
    "Roda o perfil":
        "Rotate the airfoil",
    "Linhas de corrente":
        "Streamlines",
    "Caminho do ar":
        "The path of the air",
    "Número de linhas de corrente":
        "Number of streamlines",
    "Marcas de tempo":
        "Time marks",
    "Pontos a intervalos de tempo iguais: mais afastados onde o ar anda mais depressa":
        "Points at equal time intervals: further apart where the air moves faster",
    "Partículas":
        "Particles",
    "Partículas a moverem-se com o ar":
        "Particles moving with the air",
    "Tufos":
        "Tufts",
    "Fios curtos que mostram a direção do ar":
        "Short threads that show the direction of the air",
    "Isolinhas de Cp":
        "Cp contours",
    "Linhas de pressão igual":
        "Lines of equal pressure",
    "Vetores de Cp":
        "Cp vectors",
    "Pressão na superfície: azul puxa para fora, laranja empurra para dentro":
        "Pressure on the surface: blue pulls outwards, orange pushes inwards",
    "Espessura de deslocamento δ*, transição e separação.\n"
    "No mapa com viscosidade vêm do XFOIL, com os perfis de velocidade; nos outros, do JavaFoil":
        "Displacement thickness δ*, transition and separation.\n"
        "On the viscous map they come from XFOIL, with the velocity profiles; on the others, from JavaFoil",
    "Com um só perfil, sem solo nem água e com «Escoamento viscoso» ligado, o mapa usa a solução do XFOIL: camada "
    "limite e esteira.\n"
    "Nos outros casos, e enquanto se arrasta o ângulo, é um cálculo sem viscosidade.":
        "With a single airfoil, no ground or water, and “Viscous flow” on, the map uses the XFOIL solution: boundary "
        "layer and wake.\n"
        "In other cases, and while the angle is being dragged, it is an inviscid calculation.",
    "Cor":
        "Colour",
    "Escala ±":
        "Scale ±",
    "Conferir com o JavaFoil":
        "Check with JavaFoil",
    "Compara a velocidade do cálculo sem viscosidade com a do JavaFoil em 1200 pontos":
        "Compares the velocity of the inviscid calculation with JavaFoil at 1200 points",
    "Com solo ou água, o vento é sempre horizontal e roda o perfil, porque o chão não se inclina.\n"
    "Inclinar muda mesmo a distância ao chão, e por isso muda o resultado.":
        "With ground or water, the wind is always horizontal and the airfoil rotates, because the ground does not "
        "tilt.\n"
        "Tilting really changes the distance to the ground, and so it changes the result.",
    "«Roda o vento»: o perfil fica parado e o vento vem inclinado.\n"
    "«Roda o perfil»: o vento fica horizontal e o perfil levanta o nariz, em torno do pivô.\n"
    "É só a vista: os coeficientes e as pressões são os mesmos. Também se aplica ao desenho do separador Ponto.":
        "“Rotate the wind”: the airfoil stays still and the wind comes in tilted.\n"
        "“Rotate the airfoil”: the wind stays horizontal and the airfoil raises its nose, about the pivot.\n"
        "It is only the view: the coefficients and pressures are the same. It also applies to the drawing in the Point "
        "tab.",
    "Sem mapa: não há nenhum perfil visível.":
        "No map: there is no visible airfoil.",
    "Mostra um perfil na tabela do separador Montagem.":
        "Show an airfoil in the table of the Assembly tab.",
    "Sem mapa: a posição dos perfis não é possível.":
        "No map: the position of the airfoils is not possible.",
    " Corrige a posição no separador Montagem para veres o escoamento.":
        " Fix the position in the Assembly tab to see the flow.",
    "Sem mapa: a este ângulo, a montagem não cabe acima do chão.":
        "No map: at this angle, the assembly does not fit above the ground.",
    "Sem mapa: a este ângulo, a montagem sai da água.":
        "No map: at this angle, the assembly comes out of the water.",
    " Muda o ângulo, ou afasta a montagem da superfície no separador Montagem.":
        " Change the angle, or move the assembly away from the surface in the Assembly tab.",
    "o XFOIL não calcula com solo":
        "XFOIL does not calculate with ground",
    "o XFOIL não calcula com água":
        "XFOIL does not calculate with water",
    "o XFOIL só calcula um perfil de cada vez, e aqui há vários":
        "XFOIL only calculates one airfoil at a time, and there are several here",
    "«Escoamento viscoso» está desligado nas Condições":
        "“Viscous flow” is off in Conditions",
    "o número de Reynolds não é válido":
        "the Reynolds number is not valid",
    "o XFOIL não convergiu neste ângulo":
        "XFOIL did not converge at this angle",
    "Com viscosidade: solução do XFOIL, Re {0}. Inclui camada limite e esteira.":
        "Viscous: XFOIL solution, Re {0}. Includes boundary layer and wake.",
    "O ar está separado em {0:.0f} % da corda. Com tanta separação, e depois da perda, este mapa é só aproximado: "
    "o ar real é instável.":
        "The flow is separated over {0:.0f} % of the chord. With this much separation, and beyond stall, this map is "
        "only approximate: the real flow is unsteady.",
    "Sem viscosidade: {0}.":
        "Inviscid: {0}.",
    "do chão":
        "from the ground",
    "da superfície":
        "from the surface",
    " O vento é horizontal e quem roda é o perfil: a α = {0:g}° fica a {1:.3f} {2}.":
        " The wind is horizontal and the airfoil rotates: at α = {0:g}° it is {1:.3f} {2}.",
    "\n"
    "Tão perto do chão, o CL sem viscosidade pode sair muito exagerado: confirma-o nas Polares com o JavaFoil, que "
    "estima a perda.":
        "\n"
        "This close to the ground, the inviscid CL can be greatly overestimated: check it in Polars with JavaFoil, "
        "which estimates stall.",
    "O mapa abaixo não tem camada limite nem esteira. Falhar a convergência costuma indicar perda ou muita "
    "separação: experimenta um ângulo menor.":
        "The map below has no boundary layer or wake. Failing to converge usually means stall or heavy separation: try "
        "a smaller angle.",
    "Sem viscosidade, por agora: falta o cálculo do XFOIL para este ângulo.":
        "Inviscid, for now: the XFOIL calculation for this angle is missing.",
    "Sem viscosidade:  CL {0:.4f}   CM {1:.4f}":
        "Inviscid:  CL {0:.4f}   CM {1:.4f}",
    "   (referidos à corda do perfil)":
        "   (based on the airfoil chord)",
    "perfil {0}: CL {1:.3f}":
        "airfoil {0}: CL {1:.3f}",
    "   As velocidades do mapa não têm a correção de Mach.":
        "   The map velocities do not have the Mach correction.",
    "Passa o rato pelo mapa para ler a velocidade e a pressão em cada ponto.":
        "Move the mouse over the map to read the velocity and pressure at each point.",
    "fora do escoamento":
        "outside the flow",
    "v/V = {0:.4f}    Cp = {1:.4f}    u/V = {2:.4f}    w/V = {3:.4f}    direção {4:.2f}°":
        "v/V = {0:.4f}    Cp = {1:.4f}    u/V = {2:.4f}    w/V = {3:.4f}    direction {4:.2f}°",
    "    ar travado pela viscosidade":
        "    air slowed by viscosity",
    " Linhas finas: perfis de velocidade; amplia para os veres.":
        " Thin lines: velocity profiles; zoom in to see them.",
    "A camada limite do JavaFoil não está disponível com água: a versão 2.25 dá velocidades impossíveis nesse modo.":
        "The JavaFoil boundary layer is not available with water: version 2.25 gives impossible velocities in that "
        "mode.",
    "Camada limite ({0}): linha verde δ*, triângulo transição, quadrado vermelho separação.":
        "Boundary layer ({0}): green line δ*, triangle transition, red square separation.",
    "No modo de água não há comparação: o JavaFoil 2.25 dá velocidades impossíveis nesse caso.":
        "There is no comparison in water mode: JavaFoil 2.25 gives impossible velocities in that case.",
    "Comparação com o JavaFoil, sem viscosidade, em {0} pontos: diferença média {1:.5f} V, e abaixo de {2:.5f} V "
    "em 99 % deles.":
        "Comparison with JavaFoil, inviscid, at {0} points: mean difference {1:.5f} V, and below {2:.5f} V at 99 % of "
        "them.",
    "O modo de água do JavaFoil 2.25 dá velocidades impossíveis (várias vezes V no nariz de um perfil simétrico a "
    "0°), por isso não é usado aqui. O efeito da água está no separador Escoamento.":
        "The water mode of JavaFoil 2.25 gives impossible velocities (several times V at the nose of a symmetric "
        "airfoil at 0°), so it is not used here. The effect of water is in the Flow tab.",
    "Mach local":
        "Local Mach",
    "Espessura de energia δ₃":
        "Energy thickness δ₃",
    "Fator de forma H₁₂":
        "Shape factor H₁₂",
    "Fator de forma H₃₂":
        "Shape factor H₃₂",
    "Altura da primeira célula para CFD, y⁺ = 1":
        "First cell height for CFD, y⁺ = 1",
    "Calculado pelo JavaFoil para todos os perfis visíveis da montagem, com solo se estiver ligado.":
        "Calculated by JavaFoil for all visible airfoils in the assembly, with ground if it is on.",
    "α de":
        "α from",
    "Este separador precisa do JavaFoil. ":
        "This tab needs JavaFoil. ",
    "Sem JavaFoil":
        "No JavaFoil",
    " Corrige a posição no separador Montagem.":
        " Fix the position in the Assembly tab.",
    "São no máximo 8 ângulos de cada vez, para o gráfico se conseguir ler. Aumenta o passo.":
        "At most 8 angles at a time, so the chart stays readable. Increase the step.",
    " Muda o intervalo de ângulos ou sobe a montagem.":
        " Change the angle range or raise the assembly.",
    ", perfil {0}":
        ", airfoil {0}",
    "Cada cor é um ângulo":
        "Each colour is an angle",
    " e cada traço é um perfil.":
        " and each line style is an airfoil.",
    "   Mach crítico: ":
        "   Critical Mach: ",
    "Ainda não há resultados.":
        "There are no results yet.",
    "Corda média da asa":
        "Mean chord of the wing",
    "1,225 é o ar ao nível do mar":
        "1.225 is air at sea level",
    "Viscosidade cinemática, em 10⁻⁶ m²/s. Ar ao nível do mar: 14,6. Água a 20 °C: 1,0. Muda com a altitude e a "
    "temperatura.":
        "Kinematic viscosity, in 10⁻⁶ m²/s. Air at sea level: 14.6. Water at 20 °C: 1.0. It changes with altitude and "
        "temperature.",
    "Envergadura / corda média. 0 é asa infinita, sem resistência induzida.":
        "Span / mean chord. 0 is an infinite wing, with no induced drag.",
    "Velocidade (m/s)":
        "Speed (m/s)",
    "Descida (m/s)":
        "Sink rate (m/s)",
    "Uma asa em voo muda de velocidade quando muda de CL, porque o peso é fixo. Aqui o JavaFoil acerta o Reynolds "
    "em cada ponto para a carga alar indicada e junta a resistência induzida do alongamento. A velocidade e a "
    "descida são tiradas do CL e do CD dele.":
        "A wing in flight changes speed when its CL changes, because the weight is fixed. Here JavaFoil sets the "
        "Reynolds number at each point for the given wing loading and adds the induced drag of the aspect ratio. Speed "
        "and sink rate are taken from its CL and CD.",
    "Carga alar (kg/m²) de":
        "Wing loading (kg/m²) from",
    "Densidade":
        "Density",
    "Viscosidade (10⁻⁶ m²/s)":
        "Viscosity (10⁻⁶ m²/s)",
    "Carrega em Calcular":
        "Press Calculate",
    "A geometria ou as condições mudaram desde este cálculo.":
        "The geometry or the conditions changed since this calculation.",
    "São no máximo 8 cargas alares de cada vez. Aumenta o passo.":
        "At most 8 wing loadings at a time. Increase the step.",
    "Esta montagem puxa para baixo na maior parte dos ângulos. A velocidade e a descida só existem onde o CL é "
    "positivo.":
        "This assembly pulls down at most angles. Speed and sink rate only exist where CL is positive.",
    "{0:g} kg/m²:  melhor CL/CD {1:.1f} a {2:.1f} m/s,  descida mínima {3:.2f} m/s a {4:.1f} m/s":
        "{0:g} kg/m²:  best CL/CD {1:.1f} at {2:.1f} m/s,  minimum sink rate {3:.2f} m/s at {4:.1f} m/s",
    "Asa com carga constante":
        "Wing with constant loading",
    "Carga alar (kg/m²)":
        "Wing loading (kg/m²)",
    "O JavaFoil não devolveu nenhum ponto.":
        "JavaFoil did not return any points.",
    "// Exemplo: roda o perfil 1 de 5 em 5 graus e grava as polares.\n"
    "// Os comandos são os do JavaFoil 2.25. As coordenadas de Move, Rotate e SetPivot são em % da corda.\n"
    "Options.StallModel(1);\n"
    "for (var i = 0; i < 3; i++) {\n"
    "    Modify.Select([1]);\n"
    "    Modify.Rotate(25, 0, 5);\n"
    "    Polar.Analyze(500000, 500000, 100000, -4, 12, 2, 100, 100, 0, i > 0 ? 1 : 0);\n"
    "}\n":
        "// Example: rotates airfoil 1 in steps of 5 degrees and saves the polars.\n"
        "// The commands are those of JavaFoil 2.25. Move, Rotate and SetPivot coordinates are in % of chord.\n"
        "Options.StallModel(1);\n"
        "for (var i = 0; i < 3; i++) {\n"
        "    Modify.Select([1]);\n"
        "    Modify.Rotate(25, 0, 5);\n"
        "    Polar.Analyze(500000, 500000, 100000, -4, 12, 2, 100, 100, 0, i > 0 ? 1 : 0);\n"
        "}\n",
    "Aqui aparece a polar que o script deixar calculada e as mensagens do JavaFoil.":
        "The polar calculated by the script and the JavaFoil messages appear here.",
    "Correr script":
        "Run script",
    "Usar a geometria do script":
        "Use the script geometry",
    "Substitui a montagem pela geometria com que o script terminou. Ctrl+Z desfaz.":
        "Replaces the assembly with the geometry the script ended with. Ctrl+Z undoes.",
    "Procurar outra vez":
        "Search again",
    "Escolher pasta do JavaFoil…":
        "Choose JavaFoil folder…",
    "Escolher Java…":
        "Choose Java…",
    "Página do JavaFoil":
        "JavaFoil page",
    "Página do Java":
        "Java page",
    "Abrir…":
        "Open…",
    "Guardar…":
        "Save…",
    "Falta o JavaFoil. É gratuito e instala-se a partir de www.mh-aerotools.de (JavaFoil, página de instalação). "
    "Se já o tens noutra pasta, escolhe-a no separador JavaFoil.":
        "JavaFoil is missing. It is free and can be installed from www.mh-aerotools.de (JavaFoil, installation page). "
        "If you already have it in another folder, choose it in the JavaFoil tab.",
    "O Java que encontrei (versão {0}) não serve. ":
        "The Java I found (version {0}) will not work. ",
    "Falta o Java. ":
        "Java is missing. ",
    "O JavaFoil precisa de um Java entre 8 e 25; o 8 é o melhor, porque também corre scripts. É gratuito em "
    "adoptium.net (Temurin 8, JRE).":
        "JavaFoil needs Java 8 to 25; 8 is the best, because it also runs scripts. It is free at adoptium.net (Temurin "
        "8, JRE).",
    "JavaFoil ligado":
        "JavaFoil connected",
    ", versão {0}":
        ", version {0}",
    "JavaFoil: {0}\nJava {1}: {2}\nÉ usado sem alterações e as preferências dele não são tocadas.":
        "JavaFoil: {0}\nJava {1}: {2}\nIt is used unchanged and its preferences are not touched.",
    "JavaFoil não ligado":
        "JavaFoil not connected",
    "\nO XFOIL, a Montagem e o Escoamento funcionam sem ele.":
        "\nXFOIL, Assembly and Flow work without it.",
    "O script parte da montagem visível, com as opções do painel lateral. Os números dos perfis começam em 1.":
        "The script starts from the visible assembly, with the options in the side panel. Airfoil numbers start at 1.",
    "Os scripts precisam de um Java entre 8 e {0}, porque o motor de JavaScript saiu das versões seguintes. Tudo o "
    "resto funciona com este Java.":
        "Scripts need Java 8 to {0}, because the JavaScript engine was removed from later versions. Everything else "
        "works with this Java.",
    "O JavaFoil não respondeu":
        "JavaFoil did not reply",
    "Pasta onde o JavaFoil está instalado":
        "Folder where JavaFoil is installed",
    "Não encontrei o javafoil.jar e o mhclasses.jar nesta pasta. Escolhe a pasta JavaFoil que o instalador criou.":
        "I could not find javafoil.jar and mhclasses.jar in this folder. Choose the JavaFoil folder created by the "
        "installer.",
    "Escolher java.exe":
        "Choose java.exe",
    "Este ficheiro não respondeu como o Java.":
        "This file did not reply like Java.",
    "É o Java {0}. O JavaFoil precisa de um Java entre {1} e {2}.":
        "This is Java {0}. JavaFoil needs Java {1} to {2}.",
    "A correr…":
        "Running…",
    "O script terminou sem polares calculadas.":
        "The script ended with no calculated polars.",
    "A montagem passou a ser a geometria do script. Ctrl+Z desfaz.":
        "The assembly is now the script geometry. Ctrl+Z undoes.",
    "Abrir script":
        "Open script",
    "Scripts do JavaFoil (*.jfscript *.js *.txt);;Todos (*)":
        "JavaFoil scripts (*.jfscript *.js *.txt);;All (*)",
    "Guardar script":
        "Save script",
    "Scripts do JavaFoil (*.jfscript)":
        "JavaFoil scripts (*.jfscript)",
    "Copiar tudo":
        "Copy all",
    "Guardar CSV…":
        "Save CSV…",
    "Remover linhas selecionadas":
        "Remove selected rows",
    "Fechar":
        "Close",
    "Guardar CSV":
        "Save CSV",
    "Língua (Language)":
        "Language (Língua)",
    "A aplicação tem de reiniciar para mudar de língua. Os cálculos a decorrer param.":
        "The app has to restart to change the language. Running calculations stop.",
    "Reiniciar agora":
        "Restart now",
    "       JavaFoil      no formato do XFOIL":
        "       JavaFoil      in XFOIL format",
    "{0:.2f} a {1:g}°":
        "{0:.2f} at {1:g}°",
    "{0} a {1:g}°":
        "{0} at {1:g}°",
    "  (não convergiu)":
        "  (did not converge)",
    " (à vista)":
        " (on view)",
    " É a altura mais baixa da série: a força pode ainda subir mais abaixo.":
        " It is the lowest height in the series: the force may still grow further down.",
    "(diferença)":
        "(difference)",
    ", com água":
        ", with water",
    ", na ponta":
        ", at the end",
    ", não convergiu":
        ", did not converge",
    ", sem viscosidade":
        ", no viscosity",
    "1,225 é o ar ao nível do mar, a 15 °C":
        "1.225 is air at sea level, at 15 °C",
    "A calcular a diferença…":
        "Calculating the difference…",
    "A coluna do perfil e das condições. Só se esconde neste separador.":
        "The column with the airfoil and the conditions. It only hides in this tab.",
    "A coluna onde escolhes os simuladores":
        "The column where you choose the simulators",
    "A cor é a da montagem e o traço é o do simulador.":
        "Colour is the assembly and line style is the simulator.",
    "A esta velocidade o Mach é {0:.2f}: calcula também com esse Mach.":
        "At this speed Mach is {0:.2f}: calculate with that Mach too.",
    "A gravar o vídeo…":
        "Recording video…",
    "A linha está toda fora do ar.":
        "The whole line is outside the air.",
    "A travar (N)":
        "Drag (N)",
    "Abertura (% da corda)":
        "Opening (% of chord)",
    "Ainda não há pontos para juntar. Carrega em «Calcular».":
        "There are no points to add yet. Press “Calculate”.",
    "Ainda não há pontos para o relatório. Carrega em «Calcular».":
        "There are no points for the report yet. Press “Calculate”.",
    "Ainda não há resultado":
        "There is no result yet",
    "Ainda sem pontos.":
        "No points yet.",
    "Altura (cordas)":
        "Height (chords)",
    "Altura ao chão (cordas)":
        "Height above ground (chords)",
    "Altura de":
        "Height from",
    "Altura do meio (cordas)":
        "Height of the middle (chords)",
    "Altura em relação ao bordo de fuga (cordas)":
        "Height relative to the trailing edge (chords)",
    "Altura {0} de {1}…":
        "Height {0} of {1}…",
    "Alturas ao chão":
        "Heights above ground",
    "Amarelo":
        "Yellow",
    "Aproxima o mapa do sítio medido. «Enquadrar» volta atrás.":
        "Brings the map closer to the place measured. “Fit” goes back.",
    "Aqui já não se vê a esteira.":
        "The wake can no longer be seen here.",
    "Aqui o mapa não tem viscosidade: {0}.":
        "The map has no viscosity here: {0}.",
    "Ar separado":
        "Separated flow",
    "Arrasta as pontas A e B no mapa, ou escreve as posições. O gráfico mostra o ar de A até B.":
        "Drag ends A and B on the map, or type the positions. The chart shows the air from A to B.",
    "Arrasta o ponto ao longo da superfície. O gráfico mostra a velocidade do ar desde a parede para fora.":
        "Drag the point along the surface. The chart shows the air speed from the wall outwards.",
    "Arrasta o ponto para trás ou para a frente. O gráfico atravessa a esteira na perpendicular ao vento.":
        "Drag the point backwards or forwards. The chart crosses the wake at right angles to the wind.",
    "As condições mudaram desde este cálculo. Calcula outra vez.":
        "The conditions changed since this calculation. Calculate again.",
    "As posições medem-se na corda de cada perfil: 0 é o nariz, 1 é o bordo de fuga.":
        "Positions are measured on the chord of each airfoil: 0 is the nose, 1 is the trailing edge.",
    "Atenção: as montagens não têm todas o mesmo Reynolds e Mach.":
        "Warning: the assemblies do not all have the same Reynolds and Mach.",
    "Atenção: as séries não têm todas o mesmo Reynolds e Mach.":
        "Warning: the series do not all have the same Reynolds and Mach.",
    "Atrito Cf":
        "Friction Cf",
    "Até":
        "To",
    "Azul":
        "Blue",
    "CD mínimo":
        "Minimum CD",
    "CL máximo":
        "Maximum CL",
    "CL mínimo":
        "Minimum CL",
    "Cada «Calcular» junta uma série: muda o flap ou o ângulo e compara. Abaixo de {0} cordas o JavaFoil exagera a força: na realidade a camada limite tapa a passagem e a força acaba por cair.":
        "Each “Calculate” adds a series: change the flap or the angle and compare. Below {0} chords JavaFoil exaggerates the force: in reality the boundary layer blocks the passage and the force ends up falling.",
    "Calcula com o JavaFoil a montagem de agora, com solo, mesmo que na Montagem não haja solo":
        "Runs the current assembly in JavaFoil, with ground, even if the Assembly tab has no ground",
    "Calcula o XFOIL e o JavaFoil, os que estiverem escolhidos, nestes ângulos":
        "Runs XFOIL and JavaFoil, whichever are chosen, at these angles",
    "Calcular ângulos":
        "Calculate angles",
    "Caudal (V × corda)":
        "Flow rate (V × chord)",
    "Centro (x/c)":
        "Centre (x/c)",
    "Centro de pressão (x/c)":
        "Centre of pressure (x/c)",
    "Com esta corda e esta velocidade o Re é {0}, e o caso foi calculado a {1}: muda o Reynolds e calcula outra vez para teres a força certa.":
        "With this chord and this speed Re is {0}, and the case was calculated at {1}: change the Reynolds number and calculate again to get the right force.",
    "Com viscosidade, XFOIL":
        "With viscosity, XFOIL",
    "Comparar montagens":
        "Compare assemblies",
    "Comprimento da asa, de ponta a ponta":
        "Length of the wing, from tip to tip",
    "Comprimento real da corda unitária da montagem: a do perfil com escala 1":
        "Real length of the unit chord of the assembly: that of the airfoil with scale 1",
    "Conta só os ângulos calculados e convergidos: um passo mais pequeno dá valores mais certos. O ângulo de CL zero é lido entre dois ângulos vizinhos. «Na ponta» quer dizer que o valor está no primeiro ou no último ângulo: fora dali pode haver outro maior ou menor.":
        "It only counts calculated, converged angles: a smaller step gives better values. The zero-lift angle is read between two neighbouring angles. “At the end” means that the value is at the first or the last angle: beyond it there may be a larger or smaller one.",
    "Convergiu":
        "Converged",
    "Cor da montagem":
        "Assembly colour",
    "Corda {0}, envergadura {1}, velocidade {2}, densidade do ar {3}.":
        "Chord {0}, span {1}, speed {2}, air density {3}.",
    "Cordas atrás do bordo de fuga":
        "Chords behind the trailing edge",
    "Cor…":
        "Colour…",
    "Cp mais baixo":
        "Lowest Cp",
    "Curva":
        "Curve",
    "Cálculo cancelado.":
        "Calculation cancelled.",
    "De":
        "From",
    "Densidade do ar":
        "Air density",
    "Deslocamento δ* (‰)":
        "Displacement δ* (‰)",
    "Distância (% da corda)":
        "Distance (% of chord)",
    "Distância a partir de A (cordas)":
        "Distance from A (chords)",
    "Distância ao perfil {0} (% da corda)":
        "Distance to airfoil {0} (% of chord)",
    "Distância atrás do bordo de fuga, em cordas":
        "Distance behind the trailing edge, in chords",
    "Distância à parede (‰ da corda)":
        "Distance from the wall (‰ of chord)",
    "Do ponto mais baixo da montagem até ao chão, já com o ângulo, em cordas":
        "From the lowest point of the assembly to the ground, with the angle already applied, in chords",
    "Ecrã inteiro":
        "Full screen",
    "Energia perdida (%)":
        "Energy lost (%)",
    "Entregar":
        "Hand over",
    "Envergadura":
        "Span",
    "Esc para sair":
        "Esc to exit",
    "Escoamento em ecrã inteiro":
        "Flow in full screen",
    "Escolhe o XFOIL ou o JavaFoil.":
        "Choose XFOIL or JavaFoil.",
    "Escolhe um simulador":
        "Choose a simulator",
    "Esconder direita":
        "Hide right",
    "Esconder esquerda":
        "Hide left",
    "Espessura δ (‰ da corda)":
        "Thickness δ (‰ of chord)",
    "Esta ferramenta precisa de dois perfis a menos de uma corda um do outro, ou de chão.":
        "This tool needs two airfoils less than one chord apart, or ground.",
    "Esta montagem já está na lista. Fica sempre com os últimos pontos.":
        "This assembly is already in the list. It always keeps the latest points.",
    "Estagnação":
        "Stagnation",
    "Este":
        "This one",
    "Este Windows não traz o codificador de vídeo. Guarda como GIF.":
        "This Windows does not include the video encoder. Save as GIF.",
    "Este mapa menos «{0}».  ΔCL = {1:+.4f}.  Acima de zero, aqui é maior.":
        "This map minus “{0}”.  ΔCL = {1:+.4f}.  Above zero, this one is higher.",
    "Este ângulo não convergiu: não uses estes números.":
        "This angle did not converge: do not use these numbers.",
    "Esteira":
        "Wake",
    "Fenda e chão":
        "Slot and ground",
    "Fixar mapa":
        "Pin map",
    "Força para baixo (−CL)":
        "Downforce (−CL)",
    "Forças":
        "Forces",
    "Forças a {0}":
        "Forces at {0}",
    "GIF animado (*.gif)":
        "Animated GIF (*.gif)",
    "Grandeza":
        "Quantity",
    "Grava as partículas a moverem-se com o ar, num vídeo MP4 ou num GIF":
        "Records the particles moving with the air, as an MP4 video or a GIF",
    "Gravar vídeo do Escoamento…":
        "Record Flow video…",
    "Gravar vídeo…":
        "Record video…",
    "Gráfico livre":
        "Free chart",
    "Gráficos":
        "Charts",
    "Guarda a montagem que está à vista, para a comparar com outras":
        "Keeps the assembly on view, to compare it with others",
    "Guarda o mapa que está à vista. Depois mudas o ângulo, o flap ou o perfil, e subtrais um ao outro.":
        "Keeps the map on screen. Then change the angle, the flap or the airfoil, and subtract one from the other.",
    "Guardar relatório":
        "Save report",
    "H acima de 2,4: o ar está perto de se separar.":
        "H above 2.4: the air is close to separating.",
    "Horizontal":
        "Horizontal",
    "Junta a montagem à vista, muda o flap ou o perfil, calcula, e vês as duas nos mesmos gráficos.":
        "Add the assembly on view, change the flap or the airfoil, calculate, and see both in the same charts.",
    "Juntar":
        "Add",
    "Laranja":
        "Orange",
    "Largura (cordas)":
        "Width (chords)",
    "Limpar":
        "Clear",
    "Linha de corte":
        "Cut line",
    "Maior sucção":
        "Strongest suction",
    "Maior sucção (Cp)":
        "Strongest suction (Cp)",
    "Mais gráficos":
        "More charts",
    "Mapa fixado: {0}. Muda alguma coisa e escolhe-o em «Subtrair».":
        "Map pinned: {0}. Change something and choose it in “Subtract”.",
    "Mede o ar no mapa: abre um gráfico ao lado":
        "Measures the air on the map: opens a chart next to it",
    "Medir":
        "Measure",
    "Melhor CL/CD":
        "Best CL/CD",
    "Montagem e condições":
        "Assembly and conditions",
    "Montagens e condições":
        "Assemblies and conditions",
    "Mostra a diferença entre o mapa à vista e um que fixaste":
        "Shows the difference between the map on screen and one you pinned",
    "Mostra só o mapa, a ocupar o ecrã todo (F11)":
        "Shows only the map, filling the whole screen (F11)",
    "Mostrar controlos":
        "Show controls",
    "Mostrar direita":
        "Show right",
    "Mostrar esquerda":
        "Show left",
    "Muda a cor da montagem escolhida na lista. Se outra já tiver essa cor, trocam.":
        "Changes the colour of the assembly selected in the list. If another one already has that colour, they swap.",
    "Nada":
        "None",
    "Nenhum ponto convergiu.":
        "No point converged.",
    "No desenho: o ponto cheio é a maior sucção, o quadrado vazio é a estagnação e o traço grosso é ar separado. As posições medem-se na corda de cada perfil: 0 é o nariz, 1 é o bordo de fuga.":
        "In the drawing: the filled dot is the strongest suction, the empty square is the stagnation and the thick line is separated air. Positions are measured on the chord of each airfoil: 0 is the nose, 1 is the trailing edge.",
    "Não consegui gravar o relatório. Se o PDF estiver aberto, fecha-o e tenta outra vez.":
        "Could not save the report. If the PDF is open, close it and try again.",
    "Não consegui gravar o vídeo.\n{0}":
        "Could not record the video.\n{0}",
    "Não há fenda nem chão":
        "There is no slot and no ground",
    "Não há mapa para gravar.":
        "No map to record.",
    "Não se aplica: {0}.":
        "Does not apply: {0}.",
    "O CM do XFOIL não se compara porque o perfil está deslocado ou rodado na montagem.":
        "XFOIL's CM cannot be compared because the airfoil is moved or rotated in the assembly.",
    "O JavaFoil não deu nenhum ponto.":
        "JavaFoil gave no points.",
    "O JavaFoil não está ligado. Vê o separador JavaFoil.":
        "JavaFoil is not connected. See the JavaFoil tab.",
    "O JavaFoil só calcula abaixo de Mach 1.":
        "JavaFoil only works below Mach 1.",
    "O Windows não conseguiu criar o vídeo (erro {0}). Experimenta guardar como GIF.":
        "Windows could not create the video (error {0}). Try saving as GIF.",
    "O XFOIL com a camada limite turbulenta desde o nariz. Serve para um perfil sujo ou rugoso, ou para comparar com um cálculo todo turbulento.":
        "XFOIL with the boundary layer turbulent from the nose. Useful for a dirty or rough airfoil, or to compare with a fully turbulent calculation.",
    "O XFOIL não convergiu neste ângulo":
        "XFOIL did not converge at this angle",
    "O XFOIL só calcula abaixo de Mach 1.":
        "XFOIL only works below Mach 1.",
    "O XFOIL {0}":
        "XFOIL {0}",
    "O ar junto à parede anda para trás: está separado aqui.":
        "The air next to the wall moves backwards: it is separated here.",
    "O ar no sítio mais apertado entre dois perfis, ou entre o ponto mais baixo de um perfil e o chão.":
        "The air at the narrowest place between two airfoils, or between the lowest point of an airfoil and the ground.",
    "O visto mostra ou esconde a montagem. Dois cliques, ou F2, mudam o nome.":
        "The tick shows or hides the assembly. Double-click, or F2, to change the name.",
    "Onde":
        "Where",
    "Onde a força atua: 0 é o nariz, 1 é o bordo de fuga. Sem ponto quando quase não há força.":
        "Where the force acts: 0 is the nose, 1 is the trailing edge. No point when there is almost no force.",
    "Os pontos do gráfico, para copiar ou guardar em CSV":
        "The points on the chart, to copy or save as CSV",
    "Outra cor…":
        "Other colour…",
    "Para cima (N)":
        "Up (N)",
    "Parte da corda com o ar a andar para trás, no lado pior. O XFOIL não a dá quando calcula vários ângulos.":
        "Part of the chord where the air moves backwards, on the worse side. XFOIL does not give it when it runs several angles.",
    "Parte do CL":
        "Share of CL",
    "Passo":
        "Step",
    "Perda, a descer o nariz":
        "Stall, nose down",
    "Perda, a subir o nariz":
        "Stall, nose up",
    "Perfil {0} e chão":
        "Airfoil {0} and ground",
    "Perfis":
        "Airfoils",
    "Perfis {0} e {1}":
        "Airfoils {0} and {1}",
    "Pontos na superfície, no XFOIL":
        "Points on the surface, from XFOIL",
    "Posição ao longo da corda, a partir do nariz":
        "Position along the chord, from the nose",
    "Precisa do mapa com viscosidade":
        "Needs the map with viscosity",
    "Preto":
        "Black",
    "Quadrados vazios: o cálculo não convergiu nesse ponto.":
        "Empty squares: the calculation did not converge at that point.",
    "Quantas alturas calcular. Ficam mais juntas perto do chão, onde a força muda mais depressa.":
        "How many heights to calculate. They are closer near the ground, where the force changes faster.",
    "Quantidade de movimento θ (‰)":
        "Momentum θ (‰)",
    "Relatório do Foil Studio {0}, {1}. Cálculos 2D.":
        "Foil Studio report {0}, {1}. 2D calculations.",
    "Relatório dos Resultados em PDF…":
        "Report of the Results as PDF…",
    "Relatório em PDF…":
        "PDF report…",
    "Relatório gravado em {0}":
        "Report saved to {0}",
    "Resultados":
        "Results",
    "Resumo":
        "Summary",
    "Rosa":
        "Pink",
    "Sair do ecrã inteiro":
        "Exit full screen",
    "Sem convergir em {0}°.":
        "Not converged at {0}°.",
    "Sem valores para este gráfico":
        "No values for this chart",
    "Sem viscosidade":
        "No viscosity",
    "Sem viscosidade: na realidade a camada limite tapa parte da passagem, e passa menos ar.":
        "No viscosity: in reality the boundary layers block part of the passage, and less air gets through.",
    "Separado em baixo":
        "Separated below",
    "Separado em cima":
        "Separated on top",
    "Separação (% da corda)":
        "Separation (% of chord)",
    "Separação (%)":
        "Separation (%)",
    "Simulador":
        "Simulator",
    "Simuladores":
        "Simulators",
    "Subtrair":
        "Subtract",
    "Superfície no XFOIL, a {0}":
        "Surface in XFOIL, at {0}",
    "Série":
        "Series",
    "Tabela":
        "Table",
    "Tira da lista a montagem escolhida. Os cálculos ficam.":
        "Removes the chosen assembly from the list. The calculations stay.",
    "Tira do gráfico todas as séries de alturas":
        "Removes all the height series from the charts",
    "Tirar":
        "Remove",
    "Todos os pontos":
        "All the points",
    "Total":
        "Total",
    "Um ficheiro com o que está escolhido aqui: gráficos, resumo, forças e tabela":
        "A file with what is chosen here: charts, summary, forces and table",
    "Velocidade ao longo da superfície v/V":
        "Speed along the surface v/V",
    "Velocidade máxima":
        "Maximum speed",
    "Velocidade média":
        "Average speed",
    "Velocidade mínima":
        "Minimum speed",
    "Velocidade sem perdas":
        "Speed without losses",
    "Ver de perto":
        "Zoom in",
    "Verde":
        "Green",
    "Vermelho":
        "Red",
    "Vertical":
        "Vertical",
    "Vídeo MP4 (*.mp4)":
        "MP4 video (*.mp4)",
    "Vídeo gravado: {0}":
        "Video recorded: {0}",
    "XFOIL, todo turbulento":
        "XFOIL, fully turbulent",
    "até":
        "to",
    "de {0:.2f} a {1:.2f}":
        "from {0:.2f} to {1:.2f}",
    "de {0:.2f} ao fim":
        "from {0:.2f} to the end",
    "em baixo":
        "below",
    "em cima":
        "on top",
    "escoamento":
        "flow",
    "laminar":
        "laminar",
    "não":
        "no",
    "não aparece até {0:g}°":
        "not seen up to {0:g}°",
    "não calcula com solo":
        "does not calculate with ground",
    "não está ligado":
        "is not connected",
    "não há":
        "none",
    "o XFOIL só calcula abaixo de Mach 1":
        "XFOIL only calculates below Mach 1",
    "o modo de água dá velocidades impossíveis":
        "the water mode gives impossible velocities",
    "quantas":
        "how many",
    "separada":
        "separated",
    "sim":
        "yes",
    "só calcula um perfil de cada vez":
        "only calculates one airfoil at a time",
    "turbulenta":
        "turbulent",
    "x da ponta A":
        "x of end A",
    "x da ponta B":
        "x of end B",
    "y da ponta A":
        "y of end A",
    "y da ponta B":
        "y of end B",
    "{0:.2f} a {1:.3f}":
        "{0:.2f} at {1:.3f}",
    "{0:.3f}, {1}":
        "{0:.3f}, {1}",
    "{0} perfis":
        "{0} airfoils",
    "{0} pontos, de {1:g} a {2:g}°.":
        "{0} points, from {1:g} to {2:g}°.",
    "{0} pontos, do separador Polares.":
        "{0} points, from the Polars tab.",
    "{0}, de {1:g} a {2:g}°":
        "{0}, from {1:g} to {2:g}°",
    "{0}: maior força a {1:g} cordas, CL {2:.3f}.":
        "{0}: largest force at {1:g} chords, CL {2:.3f}.",
    "{0}: {1:.3g} N para baixo, como o peso de {2:.3g} kg, e {3:.3g} N a travar.":
        "{0}: {1:.3g} N down, like the weight of {2:.3g} kg, and {3:.3g} N of drag.",
    "{0}: {1:.3g} N para cima, como o peso de {2:.3g} kg, e {3:.3g} N a travar.":
        "{0}: {1:.3g} N up, like the weight of {2:.3g} kg, and {3:.3g} N of drag.",
    "À espera do cálculo do XFOIL para este ângulo.":
        "Waiting for XFOIL to calculate this angle.",
    "Ângulo de CL zero":
        "Zero-lift angle",
    "Ângulo, cores e linhas":
        "Angle, colours and lines",
    "Ângulos usados":
        "Angles used",
    "É uma estimativa 2D: numa asa real a força é menor, por causa das pontas.":
        "This is a 2D estimate: on a real wing the force is smaller, because of the tips.",
}
