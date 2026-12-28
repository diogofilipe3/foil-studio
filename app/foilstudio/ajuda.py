# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Explicações de todas as funções, por separador. Os nomes entre « » são os que se veem na aplicação (o teste t_ajuda confirma-o)."""


def _simple(*rows):
    """Funções básicas: uma linha cada."""
    return "<table cellpadding='4'>" + "".join(f"<tr><td width='32%'><b>{a}</b></td><td>{b}</td></tr>" for a, b in rows) + "</table>"


def _full(serve, passos, ler, erros, exemplo, limites=""):
    li = lambda t, xs: f"<{t}>" + "".join(f"<li>{x}</li>" for x in xs) + f"</{t}>"
    return (f"<h3>Para que serve</h3><p>{serve}</p><h3>Como se usa</h3>{li('ol', passos)}<h3>Como ler o resultado</h3>{li('ul', ler)}"
            f"<h3>Erros comuns</h3>{li('ul', erros)}<h3>Exemplo</h3><p>{exemplo}</p>" + (f"<h3>Limites</h3><p>{limites}</p>" if limites else ""))


def _a(k, t):
    return f"<a href='#{k}'>{t}</a>"


# (grupo, [(chave, título, texto, palavras para a pesquisa)]); o primeiro artigo de cada grupo é o que o botão «?» abre
HELP = [
 ("Começar", [
  ("inicio", "Primeiros passos", f"""
<p>O Foil Studio junta dois programas que calculam o ar à volta de perfis de asa: o <b>XFOIL</b> e o <b>JavaFoil</b>.</p>
<h3>Percurso habitual</h3>
<ol>
<li><b>Escolhe o perfil.</b> No painel da esquerda escreve um código NACA, por exemplo 4412, e carrega em «Gerar».</li>
<li><b>Diz as condições.</b> Acerta o {_a('reynolds', 'Reynolds')}. É o número que mais muda os resultados.</li>
<li><b>Vê o ar.</b> No separador «Escoamento», muda o ângulo e observa o mapa.</li>
<li><b>Lê os números de um ângulo.</b> No separador «Ponto» estão o CL, o CD e a transição.</li>
<li><b>Calcula todos os ângulos.</b> No separador «Polares», carrega em «Calcular polar».</li>
</ol>
<p>Para vários perfis juntos, solo ou água, começa pela «Montagem».</p>
<h3>Ajuda em cada separador</h3>
<p>O botão «?», no canto direito dos separadores, abre a página do separador onde estás. A tecla F1 faz o mesmo. A caixa de pesquisa procura em todas as páginas.</p>
""", "guia rápido começar percurso"),
  ("palavras", "Palavras que aparecem muito", _simple(
      ("Corda, c", "A linha reta do bico da frente ao bico de trás. As posições são frações dela: x/c = 0,3 é a 30 % da corda."),
      ("Bordo de ataque", "A ponta da frente, a primeira que o ar encontra."), ("Bordo de fuga", "A ponta de trás."),
      ("Extradorso", "O lado de cima do perfil."), ("Intradorso", "O lado de baixo."),
      ("Espessura", "A maior distância entre os dois lados, em % da corda."),
      ("Flecha", "Quanto a linha média se afasta da corda, em %. Um perfil simétrico tem flecha 0."),
      ("Ângulo α", "O ângulo entre o vento e o perfil. Positivo levanta o bordo de ataque."),
      ("CL", "Coeficiente de sustentação: a força para cima, sem depender do tamanho nem da velocidade. Negativo é força para baixo."),
      ("CD", "Coeficiente de resistência: a força que trava."),
      ("CM", "Coeficiente de momento: a tendência para rodar. Negativo baixa o bordo de ataque."),
      ("V", "A velocidade do vento longe do perfil. v/V = 1,5 é ar 50 % mais rápido do que o vento."),
      ("Perda", "Quando o ar já não segue o lado de cima. O CL deixa de subir e a resistência dispara."),
      ("Converge", "O cálculo faz-se por tentativas sucessivas. Convergiu quando já não muda. Se não convergir, não há resultado."),
      ("Perfil ativo", "O que está escolhido na Montagem. É esse que o XFOIL calcula."))
   + "<h3>Das forças aos coeficientes</h3><p>Força = coeficiente × ½ × densidade do ar × velocidade² × área da asa. Por exemplo, com CL = 0,9, ar ao nível do mar (1,225 kg/m³), "
     "15 m/s e 0,3 m²: 0,9 × 0,5 × 1,225 × 225 × 0,3 = 37 N, cerca de 3,8 kg. É a conta da asa infinita: numa asa real a força é menor.</p>", "glossário vocabulário termos corda extradorso intradorso sustentação resistência"),
  ("motores", "Que motor calcula o quê", _simple(
      ("XFOIL", "Um perfil isolado, com viscosidade. É a referência para CL, CD, CM e transição. Usado no Ponto, nas Polares, nos Resultados e no mapa de um só perfil."),
      ("JavaFoil", "Vários perfis, solo, asa finita e rugosidade. A camada limite é mais simples e a perda é uma estimativa. Usado na Superfície, nas Polares da montagem, nos Resultados e na Asa."),
      ("Cálculo da aplicação", "O mapa do Escoamento sem viscosidade (vários perfis, solo ou água) e o projeto inverso por troço. São métodos de painéis, como os dos outros dois."))
   + "<p>O XFOIL e o JavaFoil não dão o mesmo CD. A diferença entre os dois é um bom sinal da incerteza.</p>"
     "<h3>Limites dos dois</h3><p>São programas para escoamento subsónico, sem ondas de choque fortes. Perto da perda, com fendas muito estreitas ou muito perto do solo, confirma com outro método "
     "(túnel de vento ou CFD). A aplicação não tem CFD.</p><p>Em «Comandos enviados aos motores…», no menu Ver, podes ler o que foi pedido em cada cálculo.</p>", "xfoil javafoil diferença precisão limites cfd"),
  ("graficos", "Gráficos e rato", _simple(
      ("Ampliar", "Roda do rato."), ("Mover", "Arrastar com o botão esquerdo."), ("Repor a vista", "Duplo clique."),
      ("Ler um valor", "Passar o rato por cima de uma curva."), ("Esconder uma curva", "Clicar no traço dela, na legenda. Outro clique volta a mostrá-la."),
      ("Guardar", "Menu Ficheiro, «Guardar gráficos do separador…»: imagens PNG com o triplo da resolução do ecrã.")), "zoom ampliar mover imagem png legenda"),
  ("falhas", "Quando um ponto não converge", """
<p>O XFOIL às vezes não chega a uma solução. É normal depois da perda, quando o ar está muito separado.</p>
<h3>O que experimentar, por esta ordem</h3>
<ol>
<li>Um ângulo menor.</li>
<li>Mais «Iterações», em «Opções de cálculo», à esquerda.</li>
<li>Mais nós, em «Painéis», à esquerda.</li>
<li>Com Reynolds abaixo de 100 000, «Aceleração» a 0.</li>
<li>Em perfis de ficheiro com poucos pontos no nariz (Eppler, Selig), «Suavizar cantos», no separador «Forma».</li>
</ol>
<p>Nas polares, os pontos falhados ficam de fora e a aplicação diz quais são.</p>""", "não convergiu convergência erro falha"),
  ("menus", "Menus", _simple(
      ("«Novo projeto»", "Começa do zero."), ("«Abrir projeto…», «Guardar projeto»", "Ficheiro .foil, com os perfis, as condições, as polares e os " + _a("resultados", "Resultados") + "."),
      ("«Guardar projeto como…»", "Guarda com outro nome."),
      ("«Abrir perfil (.dat)…»", "Lê as coordenadas de um ficheiro para o perfil ativo."), ("«Biblioteca de perfis…»", "Escolhe entre os perfis de uma pasta, com desenho."),
      ("«Exportar geometria»", "«Montagem completa (.txt, .xml, .dxf, .igs)…» serve para CAD (tudo menos .txt precisa do JavaFoil). As outras opções gravam só o perfil ativo, nos formatos do XFOIL."),
      ("«Guardar gráficos do separador…»", "Imagens PNG."), ("«Relatório dos Resultados em PDF…»", "Ctrl+P. " + _a("relatorio", "O que está escolhido em Resultados") + "."), ("«Gravar vídeo do Escoamento…»", _a("video", "Partículas em MP4 ou GIF") + "."), ("«Escoamento em ecrã inteiro»", "F11. Esc para sair."), ("«Desfazer alteração ao perfil», «Refazer»", "Ctrl+Z e Ctrl+Y."),
      ("«Mudar nome do perfil…»", "O nome aparece nas polares e nos ficheiros."), ("«Tema claro ou escuro»", "Ctrl+T."),
      ("«Comandos enviados aos motores…»", "Mostra o que foi pedido ao XFOIL e ao JavaFoil, e a resposta."),
      ("«Calcular Reynolds e Mach…»", "Faz a conta a partir da velocidade e da corda."),
      ("«Usar outro xfoil.exe…», «Usar o xfoil.exe incluído»", "Só se quiseres outra versão do XFOIL.")), "ficheiro editar ver ferramentas exportar cad dxf iges guardar abrir atalhos"),
  ("comandos", "Onde está cada comando do XFOIL e do JavaFoil", "<h3>XFOIL</h3>" + _simple(
      ("NACA, LOAD", "Painel da esquerda"), ("PPAR, PANE, PCOP", "Painel da esquerda, Painéis"),
      ("VISC, RE, MACH, TYPE, ITER, VPAR (N, XTR, VACC), DAMP, XYCM", "Painel da esquerda, Condições e Opções de cálculo"),
      ("ALFA, CL, CLI, CPWR, DUMP, VPLO, CPMN, VELS, FMOM, CREF", "Ponto"), ("ASEQ, CSEQ, PACC, PWRT, PGET, RGET, PREM, CINC, HINC", "Polares"),
      ("GDES: TSET, TFAC, HIGH, LERA, TGAP, FLAP, SCAL, TRAN, ADEG, DERO, UNIT, LINS, CADD, CAMB, MODI, CPLO; INTE, BEND", "Forma"),
      ("MDES: QSET, AQ, MODI, FILT, SYMM, EXEC", "Projeto inverso, perfil todo"),
      ("QDES: MARK, MODI, EXEC, CPXX", "Projeto inverso, só um troço (mesmo método, resolvido pela aplicação)"),
      ("SAVE, PSAV, ISAV", "Menu Ficheiro, Exportar geometria"), ("BL, CPV", "Escoamento: Camada limite e Vetores de Cp"), ("Tudo o resto", "Consola XFOIL"))
   + "<h3>JavaFoil</h3>" + _simple(
      ("Geometry", "Montagem: gerador, biblioteca e ficheiro"), ("Modify", "Montagem (posição) e Forma (flap, espessura, flecha, bordo de fuga, suavizar)"), ("Design", "Projeto inverso, motor JavaFoil"),
      ("Velocity, Boundary Layer", "Superfície"), ("Flowfield", "Escoamento"), ("Polar", "Polares"), ("Aircraft", "Asa"),
      ("Options", "Painel da esquerda, JavaFoil. Solo: Montagem"), ("Scripts", "JavaFoil")), "comando gdes mdes qdes oper"),
 ]),
 ("Painel da esquerda", [
  ("painel", "O que há no painel", _simple(
      ("«NACA» e «Gerar»", "Cria um perfil NACA de 4 ou 5 dígitos. Em 4412: 4 % de flecha, a 40 % da corda, com 12 % de espessura."),
      ("«Biblioteca…», «Abrir ficheiro…»", "Usam um perfil de um ficheiro de coordenadas."),
      ("«Escoamento viscoso»", "Liga ou desliga a " + _a("viscosidade", "viscosidade") + "."), ("«Reynolds»", _a("reynolds", "Tamanho × velocidade.") + " «Calcular Re…» faz a conta."),
      ("«Mach»", _a("mach", "Velocidade em relação à do som.")), ("«Ncrit»", _a("ncrit", "Limpeza do ar.") + " A lista por baixo tem valores típicos."),
      ("«Transição sup.», «Transição inf.»", _a("transicao", "Onde a camada limite passa a turbulenta") + ", se a quiseres forçar."),
      ("«Tipo»", _a("tipo", "O que fica fixo quando o CL muda.")), ("«Iterações»", "Quantas tentativas o XFOIL faz em cada ponto. Sobe se não convergir."),
      ("«Aceleração»", "Truque numérico do XFOIL. Não altera o resultado convergido. Com Reynolds abaixo de 100 000 experimenta 0."),
      ("«Amplificação modificada (DAMP)»", "Variante do cálculo da transição. Altera os resultados: deixa desligada, a não ser que saibas porque a queres."),
      ("«CM em x», «CM em y»", "Ponto em torno do qual se mede o momento. O habitual é 0,25 e 0."),
      ("«JavaFoil»", _a("opcoesjf", "Opções só do JavaFoil.")), ("«Painéis»", _a("paineis", "Em quantos bocados se divide o contorno."))), "condições naca"),
  ("reynolds", "Número de Reynolds", _full(
      "Compara o embalo do ar com o atrito dele. Junta numa só conta a velocidade, o tamanho da corda e o tipo de ar: Re = velocidade × corda ÷ viscosidade. "
      "Um modelo pequeno e uma asa grande com a mesma forma têm Reynolds diferentes, e por isso resultados diferentes.",
      ["Carrega em «Calcular Re…».", "Escreve a velocidade, a corda e a altitude.", "Aceita os valores. Ou escreve o número diretamente em «Reynolds»: 1e6, 500k e 200 000 são todos aceites.",
       "Volta a calcular as polares: as antigas ficam com o Re com que foram feitas."],
      ["Re alto (mais de 1 milhão): camada limite fina, menos resistência, mais CL máximo.", "Re baixo (menos de 200 000): o ar descola com facilidade e pode formar uma bolha de separação. Os perfis grossos perdem muito."],
      ["Deixar o valor de origem (1 milhão) para um modelo pequeno. O CD sai bom de mais.",
       "Esquecer a escala na Montagem. O Reynolds é o de uma corda igual a 1; cada perfil usa o da sua corda. Um flap com corda 0,3 trabalha com 30 % do Re.",
       "Comparar com uma tabela feita a outro Re."],
      "Asa com 200 mm de corda a 15 m/s, ao nível do mar: Re ≈ 205 000. Um NACA 4412 a 4° no XFOIL: com Re = 100 000 dá CD 0,0196; com 1 milhão, 0,0072; com 5 milhões, 0,0053. O CL quase não muda (0,89 a 0,93).",
      "Abaixo de cerca de 50 000 os resultados são muito sensíveis e menos fiáveis, em qualquer dos dois motores."), "re velocidade corda tamanho viscosidade calcular"),
  ("mach", "Mach", "<p>É a velocidade a dividir pela do som. Abaixo de 0,3 quase não conta e podes deixar 0.</p>"
   "<p>O XFOIL corrige as pressões com uma fórmula para ar que se comprime (Kármán-Tsien). Só vale enquanto o ar for subsónico em quase todo o lado: se a zona supersónica junto ao perfil for grande, "
   "o resultado deixa de ser fiável, e o «Ponto» avisa. As velocidades do mapa do Escoamento não têm esta correção.</p>"
   "<p>O <b>Mach crítico</b>, no separador «Superfície», é a velocidade a que o ar chega à do som pela primeira vez.</p>", "som compressível supersónico crítico"),
  ("ncrit", "Ncrit: a limpeza do ar", _full(
      "O ar junto à asa começa liso (laminar) e acaba agitado (turbulento). A passagem dá-se quando pequenas perturbações crescem demasiado. O Ncrit diz quanto têm de crescer: "
      "é o expoente n do método eⁿ. Ar limpo leva mais tempo a ficar turbulento, por isso o Ncrit é maior.",
      ["Escolhe um ambiente na lista por baixo de «Ncrit», ou escreve o número.", "Usa 9 se não souberes: é um túnel de vento médio.", "Calcula com dois valores, por exemplo 5 e 9. Se os resultados mudarem muito, o perfil é sensível à sujidade do ar."],
      ["Ncrit maior: a transição recua, há mais ar laminar e, em regra, menos resistência.", "Ncrit menor: a transição avança. Com Re baixo isso até pode ajudar, porque encurta a bolha de separação."],
      ["Usar 9 para ar muito agitado. Atrás de outro objeto, ou perto do chão, faz sentido um valor mais baixo (4 a 6).", "Pensar que muda o JavaFoil. O Ncrit é só do XFOIL."],
      "NACA 4412 a 4°, Re = 500 000: com Ncrit 4 a transição de cima fica a 43 % da corda; com 9, a 51 %; com 12, a 54 %. O CD quase não muda neste caso (0,0092; 0,0089; 0,0090).",
      "É um valor escolhido, não medido. Não representa insetos nem riscos: para isso força a transição."), "n crítico turbulência en eⁿ amplificação ambiente"),
  ("transicao", "Transição: livre ou forçada", _full(
      "A transição é o ponto onde a camada limite passa de laminar a turbulenta. A laminar trava menos, mas descola com facilidade. A turbulenta trava mais, mas aguenta-se melhor agarrada à asa. "
      "Podes deixar o XFOIL calcular o ponto (livre) ou impô-lo (forçada), como faz uma fita rugosa colada na asa.",
      ["Livre: deixa «Transição sup.» e «Transição inf.» em 1.", "Forçada: escreve a posição, por exemplo 0,1 para 10 % da corda.", "Vê onde ficou, no separador «Ponto», em «Transição sup.» e «Transição inf.»."],
      ["O número é x/c: 0,46 quer dizer que há ar laminar em 46 % da corda.", "1 quer dizer que o ar vai laminar até ao fim.", "Quando o ângulo sobe, a transição de cima anda para a frente."],
      ["Pensar que o valor é uma ordem. Se a transição natural for antes desse ponto, é a natural que conta.", "Trocar os lados num perfil invertido: a «Transição sup.» é sempre a do lado que está em cima."],
      "NACA 4412 a 4°, Re = 500 000. Livre: transição a 51 %, CD 0,0089. Forçada a 10 % nos dois lados, como numa asa suja: CD 0,0143, mais 60 %, e o CL desce de 0,91 para 0,86.",
      "O XFOIL supõe que a transição acontece num ponto. Na realidade ocupa uma zona."), "laminar turbulenta turbulador fita forçada xtr"),
  ("viscosidade", "Com ou sem viscosidade", _full(
      "O ar real tem atrito. Sem viscosidade, o cálculo finge que não tem: é rápido e mostra bem as pressões, mas não há resistência, nem camada limite, nem perda. "
      "Com viscosidade, o XFOIL conta com tudo isso.",
      ["Deixa «Escoamento viscoso» ligado para teres números de projeto.", "Desliga-o para perceberes o que a viscosidade muda, ou quando só queres pressões a ângulos pequenos.",
       "No Escoamento, lê a linha por cima do mapa: diz sempre se aquele mapa conta com a viscosidade, e porquê."],
      ["Sem viscosidade o CL sai mais alto e o CD não existe.", "A ângulos pequenos a diferença é pequena. Perto da perda é enorme.",
       "No gráfico de pressões do Ponto, a curva cinzenta «Invíscido» é a mesma asa sem viscosidade."],
      ["Acreditar no CL máximo sem viscosidade: sem perda, o CL sobe sempre.", "Comparar um mapa com viscosidade com outro sem."],
      "NACA 4412, Re = 1 milhão. A 4°: CL 0,99 sem viscosidade e 0,91 com. A 16°: 2,40 sem e 1,62 com.",
      "No mapa do Escoamento só há viscosidade com um perfil, sem solo nem água, porque é o que o XFOIL sabe calcular."), "invíscido potencial atrito resistência viscoso"),
  ("tipo", "Tipo de polar: o que fica fixo", _simple(
      ("1: Re e Mach fixos", "Mesma velocidade e mesma corda em todos os ângulos. É o caso do túnel de vento e o mais usado."),
      ("2: Re·√CL e Mach·√CL fixos", "Avião em voo nivelado: com mais CL voa mais devagar, e o Reynolds desce."),
      ("3: Re·CL fixo", "Sustentação e velocidade fixas: a corda é que muda."))
   + "<p>Nos tipos 2 e 3, o número que escreves é o do produto, ou seja, o Reynolds para CL = 1. «Calcular Re…» faz a conta certa para cada tipo. O JavaFoil usa sempre Re e Mach fixos.</p>", "type 1 2 3 voo nivelado"),
  ("opcoesjf", "Opções do JavaFoil", _simple(
      ("«Perda»", "O JavaFoil não calcula a perda: estima-a com uma regra. Para vários perfis, o autor recomenda Eppler."),
      ("«Transição»", "A regra que decide quando a camada limite fica turbulenta. As de Drela são as mais parecidas com o XFOIL."),
      ("«Acabamento»", "Superfície lisa, pintada, rugosa ou suja. Muda a transição e o atrito."),
      ("«Alongamento»", "Envergadura a dividir pela corda média. 0 é " + _a("asafinita", "asa infinita") + "."), ("«Enflechamento»", "Ângulo da asa para trás."))
   + "<p>Estas opções não mexem nos resultados do XFOIL.</p>", "perda stall eppler calcfoil rugosidade alongamento enflechamento"),
  ("paineis", "Painéis", "<p>O contorno é dividido em segmentos direitos, os painéis. Mais painéis dão mais pormenor e demoram mais. O valor de origem, 160, chega para quase tudo.</p>" + _simple(
      ("«Número de nós»", "Até 494. Sobe para 200 a 300 se houver bolhas de separação ou se o cálculo falhar."), ("«Concentração»", "Quanto se juntam onde há mais curva."),
      ("«Razão BF/BA»", "Tamanho relativo no bordo de fuga e no bordo de ataque."), ("«Razão refinada», «Refinar sup.», «Refinar inf.»", "Painéis mais finos num intervalo de x/c, por exemplo 0,4 a 0,6."),
      ("«Usar os pontos do ficheiro»", "Não redistribui nada. Só presta se o ficheiro tiver muitos pontos bem espaçados.")), "nós malha número de painéis"),
 ]),
 ("Montagem", [
  ("montagem", "O que se faz neste separador", "<p>Aqui juntas vários perfis e pões cada um no seu sítio. Mesmo com um só perfil, é aqui que se roda, se inverte e se liga o solo.</p>" + _simple(
      ("«Ver», «Mover», «Rodar»", "O que o rato faz quando arrastas no desenho. Rodar é em torno do pivô."), ("«Pontos»", "Mostra os pontos do contorno."), ("«Enquadrar»", "Repõe a vista."),
      ("«Acrescentar»", "Junta um perfil NACA. Fica atrás dos outros."), ("«Biblioteca…», «Ficheiro…»", "Juntam perfis de ficheiros. Um ficheiro pode trazer vários."),
      ("«Gerador do JavaFoil…»", "22 famílias de perfis, por exemplo NACA, Joukowsky e Parsec. Precisa do JavaFoil."),
      ("Tabela", "Escreve diretamente a corda, o ângulo e a posição do bordo de ataque. Desmarca um perfil para o deixar fora dos cálculos."),
      ("«Duplicar», «Apagar», «Editar forma»", "Para o perfil ou perfis escolhidos na tabela. O último abre o separador Forma."),
      ("«Mover», «Rodar», «Escalar»", "O mesmo que com o rato, mas com números, para a seleção."),
      ("«Espelhar na vertical»", "Vira de cabeça para baixo: a asa passa a fazer força para baixo."), ("«na horizontal»", "Troca a frente com a parte de trás."),
      ("Superfície em y = 0", _a("solo", "Solo") + " ou água. «Colocar» põe a montagem à distância que escreveres."))
   + "<h3>Ângulos</h3><p>O ângulo de cada perfil soma-se ao do vento. Rodado −10° na tabela e com α = 4°, o perfil recebe o ar a −6°. O XFOIL já conta com isso. "
     "Os coeficientes da montagem inteira referem-se a uma corda igual a 1.</p>", "vários perfis mover rodar escalar espelhar inverter pivô duplicar gerador tabela"),
  ("fenda", "Fenda entre perfis", _full(
      "Uma asa com um flap ou um segundo elemento deixa passar ar pela fenda entre os dois. Os perfis ajudam-se: o de trás puxa o ar por cima do da frente, e o conjunto dá muito mais força do que cada um sozinho.",
      ["Junta o segundo perfil com «Acrescentar».", "Na tabela dá-lhe corda e ângulo, por exemplo 0,3 e 25. Um ângulo positivo levanta a frente e baixa a ponta de trás, como um flap aberto.",
       "Usa «Mover» para o chegar ao bordo de fuga do primeiro.", "Lê a «Fenda mínima», por baixo do desenho. É uma fração da corda 1: 0,02 são 2 %.", "Nas Polares, calcula com «JavaFoil, montagem completa»."],
      ["Fendas habituais estão entre 1 e 3 % da corda.", "O separador «Superfície» mostra a pressão em cada perfil.", "Nas Polares, a opção «JavaFoil, seleção dentro da montagem» diz quanto faz cada um."],
      ["Perfis a tocarem-se: a aplicação avisa e não calcula.", "Procurar a melhor fenda só com o JavaFoil. Ele não vê as camadas limite a misturarem-se e por isso acha que mais estreito é quase sempre igual ou melhor."],
      "NACA 4412 com um 4412 de corda 0,3 atrás, rodado 25°, a 0° no JavaFoil (Re = 1 milhão): sozinho CL 0,51. Com o flap e uma fenda de 2 %, 2,55; com 8 %, 2,28.",
      "Os valores servem para comparar ideias. Na realidade, abaixo de cerca de 1 % as duas camadas limite juntam-se e a força cai. O XFOIL só calcula um perfil de cada vez e não entra nesta conta."), "flap slot vários elementos dois perfis distância fenda mínima"),
  ("solo", "Efeito do solo", _full(
      "Perto do chão, o ar que passa por baixo do perfil fica apertado. Numa asa invertida acelera, a pressão desce e a força para baixo cresce.",
      ["Vira o perfil com «Espelhar na vertical», se quiseres força para baixo.", "Em Superfície, escolhe «Solo».", "Escreve a «Distância» e carrega em «Colocar». É a distância do ponto mais baixo ao chão, em cordas: 0,2 numa corda de 300 mm são 60 mm.",
       "Vê o mapa no Escoamento.", "Para os números, calcula nas Polares com «JavaFoil, montagem completa»."],
      ["CL negativo é força para baixo. Mais negativo é mais força.", "O chão é a linha y = 0. O vento fica horizontal e o ângulo α " + _a("roda", "inclina a montagem") + " em torno do pivô."],
      ["Acreditar no CL do mapa com a asa quase a tocar no chão. Sem viscosidade não há perda e o valor cresce sem fim.", "Escolher XFOIL nas Polares: ele ignora o solo.", "Mudar o ângulo e esquecer que isso muda a altura. A distância que escreves em «Distância» é com α = 0°. O Escoamento diz a que há em cada ângulo; se a asa bater no chão, a aplicação avisa e não calcula."],
      "NACA 4412 invertido a 0°, JavaFoil, Re = 1 milhão. Longe do chão: CL −0,51. A 0,5 cordas: −0,67. A 0,2: −1,12. A 0,1: −2,01.",
      "O chão comporta-se como se andasse com o ar, sem camada limite própria. Abaixo de cerca de 0,1 cordas, ou perto da perda, os valores são exagerados: na realidade a camada limite tapa a passagem e a força acaba por cair."), "chão altura distância downforce força para baixo asa invertida superfície"),
  ("agua", "Água", "<p>«Água, com o perfil por baixo» é para um hidrofólio: a superfície da água fica em y = 0 e a montagem por baixo dela.</p>"
   "<p>Vale só para velocidades altas (número de Froude infinito, em que a superfície não faz ondas que contem) e só existe no mapa do Escoamento, sem viscosidade. "
   "Não há polares com água: a versão 2.25 do JavaFoil dá velocidades impossíveis nesse modo, por isso a aplicação não o usa.</p>", "hidrofólio hydrofoil froude superfície livre"),
 ]),
 ("Forma", [
  ("forma", "O que se faz neste separador", "<p>Altera a forma do perfil ativo. Cada alteração entra numa lista, e o perfil refaz-se sempre a partir do original: podes tirar uma do meio sem perder as outras.</p>" + _simple(
      ("«Mostrar painéis»", "Os pontos usados no cálculo."), ("«Linha média»", "A linha a meio da espessura."), ("«Perfil original»", "O perfil antes das alterações, a tracejado."), ("«Curvatura»", _a("curvatura", "Gráfico para apanhar defeitos no contorno.")),
      ("«Editar contorno com o rato»", "Arrasta o contorno para o deformar. O cursor ao lado diz a largura da zona que se mexe."),
      ("«Aplicar»", "Faz a " + _a("modificar", "modificação") + " escolhida na lista."), ("«Inverter perfil»", "Vira o perfil ao contrário. Outro clique repõe-no."),
      ("«Remover», «Remover todas»", "Tiram alterações da lista."), ("Propriedades", "Espessura, flecha, raio do nariz, área e inércias. As inércias servem para contas de resistência da asa.")), "geometria editar inverter espessura"),
  ("modificar", "Lista de modificações", _simple(
      ("«Espessura e flecha máximas»", "Escreves os valores novos, em % da corda."), ("«Escalar espessura e flecha»", "Multiplica os valores atuais."), ("«Posição dos máximos»", "Puxa a zona mais grossa ou a flecha para a frente ou para trás."),
      ("«Raio do bordo de ataque»", "Nariz mais redondo ou mais fino. Mais redondo costuma atrasar a perda."), ("«Espessura do bordo de fuga»", "Abre ou fecha a ponta de trás. Útil para a poder fabricar."),
      ("«Flap»", "Dobra a parte de trás. Positivo é para baixo. Não abre fenda."), ("«Suavizar cantos»", "Junta pontos onde o contorno faz esquinas."),
      ("«Somar linha de flecha»", "Acrescenta uma linha média escrita por ti, um par x y por linha."), ("«Somar carga ΔCp»", "Acrescenta a flecha que dá uma certa diferença de pressão entre os dois lados."),
      ("«Misturar com outro perfil»", "0 é o atual, 1 é o outro, 0,5 é o meio-termo."), ("«Escala vertical linear»", "Engrossa ou afina de forma diferente à frente e atrás."),
      ("«Escalar x e y»", "Estica o perfil. Atenção: o Reynolds continua a ser o de uma corda igual a 1."), ("«Transladar»", "Desloca o perfil."), ("«Rodar»", "Roda-o em torno da origem."), ("«Nivelar a corda»", "Põe a corda na horizontal."), ("«Normalizar a corda»", "Corda igual a 1, com o nariz na origem."),
      ("«JavaFoil: flap simples»", "Outro flap, com a charneira a meio da espessura."), ("«JavaFoil: espessura», «JavaFoil: flecha»", "Mudam uma sem mexer na outra."), ("«JavaFoil: bordo de fuga»", "Abre ou fecha a ponta de trás."),
      ("«JavaFoil: suavizar»", "Tira irregularidades. Experimenta 0,1.")), "flap espessura flecha bordo raio misturar rodar normalizar suavizar"),
  ("curvatura", "Gráfico da curvatura", _full(
      "Mostra quanto o contorno curva em cada ponto. O ar sente a curvatura mais do que a forma: um defeito que não se vê no desenho aparece aqui como um dente, e depois como um pico na pressão.",
      ["Liga «Curvatura». O gráfico aparece por baixo do perfil.", "Procura dentes ou degraus ao longo das duas linhas.", "Se os houver, usa «Suavizar cantos» ou «JavaFoil: suavizar» e compara com o tracejado cinzento, que é o original."],
      ["Valor positivo: o contorno é convexo, como numa bola. Negativo: é côncavo, com uma cova.", "Zero: é uma reta.", "Uma linha suave é bom sinal. Dentes seguidos costumam vir de um ficheiro com poucas casas decimais.",
       "Junto ao nariz o valor é dezenas de vezes maior e sai da vista. Duplo clique mostra tudo."],
      ["Assustar-se com o pico na charneira de um flap: há mesmo uma esquina.", "Suavizar demais: a espessura e o nariz também mudam. Confirma nas Propriedades."],
      "O raio do nariz é 1 a dividir pela curvatura máxima. No NACA 0012 a curvatura máxima é cerca de 64, o que dá um raio de 0,0157 da corda.",
      "É a curvatura dos painéis usados no cálculo, com a mesma conta do comando CPLO do XFOIL, multiplicada pela corda. Com muito poucos painéis, a linha perde pormenor."), "cplo raio nariz defeitos ondulações suavizar"),
 ]),
 ("Escoamento", [
  ("escoamento", "O que se faz neste separador", "<p>Mostra o ar à volta da montagem. Muda o ângulo com a barra ou com as setas do teclado.</p>" + _simple(
      ("«Roda o vento», «Roda o perfil»", _a("roda", "O que se inclina no desenho") + ". Os números são os mesmos."),
      ("Cor", "«Pressão Cp», «Velocidade v/V» ou «Sem cor». A lista ao lado escolhe a " + _a("cores", "paleta") + "."), ("Escala ±", "Aumenta para ver os picos, diminui para ver as diferenças pequenas."),
      ("«Linhas de corrente»", "O caminho do ar. O número ao lado diz quantas são. Juntas: ar rápido. Afastadas: ar lento."), ("«Marcas de tempo»", "Pontos a intervalos de tempo iguais. Mostram que o ar de cima chega primeiro."),
      ("«Partículas»", "Ar em movimento."), ("«Tufos»", "Fios curtos que apontam para onde o ar vai."), ("«Isolinhas de Cp»", "Unem pontos com a mesma pressão."),
      ("«Vetores de Cp»", "Setas na superfície: azul puxa para fora, laranja empurra para dentro."), ("«Camada limite»", _a("mapa", "Espessura, transição e separação.")),
      ("Rato sobre o mapa", "Lê a velocidade, a pressão e a direção nesse ponto."), ("«Enquadrar»", "Repõe a vista."), ("«Medir»", _a("medir", "Gráficos do ar numa linha, junto à parede, na esteira e nas fendas") + "."), ("«Fixar mapa» e «Subtrair»", _a("subtrair", "A diferença entre dois mapas") + "."),
      ("«Conferir com o JavaFoil»", "Compara o cálculo sem viscosidade com o do JavaFoil em 1200 pontos e diz a diferença.")), "mapa cor linhas partículas tufos"),
  ("roda", "O ângulo roda o vento ou o perfil", _full(
      "O ângulo de ataque é o ângulo entre o vento e o perfil. Para o desenhar, tanto faz inclinar um como o outro. Escolhe a vista que te for mais natural.",
      ["No «Escoamento», escolhe na lista ao lado do ângulo.", "«Roda o vento»: o perfil fica na horizontal e o ar chega inclinado. É como o XFOIL trabalha.",
       "«Roda o perfil»: o ar chega na horizontal e o perfil levanta o nariz quando α é positivo, como num túnel de vento.", "A escolha fica guardada e aplica-se também ao desenho do perfil no «Ponto»."],
      ["CL, CD, CM e pressões são iguais nos dois modos. Só a vista muda.", "Linhas, partículas, vetores, camada limite e esteira rodam com o perfil.",
       "Vários perfis rodam como um só corpo, em torno do pivô da Montagem, marcado com uma cruz.", "O valor debaixo do rato é o mesmo no mesmo ponto do perfil. As coordenadas x e y e a direção do ar são as do desenho."],
      ["Confundir isto com rodar o perfil na Montagem ou na Forma. Aí a forma ou a posição mudam mesmo, e o ângulo soma-se ao α.", "Pensar que α positivo é sempre mais força para baixo num perfil invertido. É o contrário: aí, mais força para baixo pede α negativo."],
      "NACA 4412 a 6°, Re = 1 milhão: o XFOIL dá o mesmo CL e o mesmo CD com o vento a 6° e com o perfil inclinado 6°.",
      "Com solo ou água só existe «Roda o perfil», porque o chão é paralelo ao vento. Nesse caso não é só a vista: inclinar aproxima uma ponta do chão, e o resultado muda. "
      "A linha por cima do mapa diz a distância ao chão nesse ângulo. Se a montagem bater no chão, não há mapa, e as polares ficam só pelos ângulos possíveis."), "vento horizontal ângulo de ataque inclinar rodar vista túnel"),
  ("cores", "Paletas de cores", _simple(
      ("«Azul e laranja»", "A de origem. Azul é sempre ar mais rápido, na pressão e na velocidade. O meio é neutro: ar igual ao vento. Também serve para a maioria dos daltónicos."),
      ("«Azul e vermelho»", "Parecida, com vermelho no valor mais alto."), ("«Arco-íris (CFD)»", "A que se vê em muitos programas de CFD: do azul, o valor mais baixo, ao vermelho, o mais alto."),
      ("«Viridis», «Inferno»", "O brilho sobe de forma regular, do valor mais baixo ao mais alto. Não criam fronteiras que não existem."),
      ("«Cividis (daltónicos)»", "Feita para se ler da mesma forma com ou sem daltonismo."), ("«Cinzentos»", "Boa para imprimir a preto e branco."), ("«Inverter cores»", "Troca as pontas da escala."))
   + "<h3>Como ler</h3><p>A escala ao lado mostra sempre o valor mais baixo à esquerda e o mais alto à direita. Atenção: na pressão, o ar rápido é o valor <b>baixo</b>; na velocidade, é o valor <b>alto</b>. "
     "Por isso, no arco-íris, o ar rápido é azul no mapa de pressão e vermelho no de velocidade.</p>"
     "<h3>Limites</h3><p>As cores não mudam nenhum cálculo. No arco-íris, o amarelo e o ciano parecem riscas que o ar não tem: para comparar valores, lê o número com o rato. "
     "Os vetores de Cp têm sempre as mesmas cores: azul puxa, laranja empurra. A escolha fica guardada para a próxima vez.</p>", "paleta colormap arco-íris viridis daltónico daltonismo cinzento inverter jet legenda"),
  ("mapa", "Mapa com camada limite e esteira", _full(
      "Com um só perfil, o mapa usa a solução do XFOIL e mostra o ar travado junto à parede (camada limite) e atrás do perfil (esteira). É aí que nasce a resistência.",
      ["Usa um só perfil visível, sem solo nem água, com «Escoamento viscoso» ligado.", "Escolhe o ângulo e espera. Enquanto mexes, o mapa é sem viscosidade; quando paras, o XFOIL calcula e o mapa troca.",
       "Liga «Camada limite» para ver a linha verde (δ*), o triângulo (transição) e o quadrado vermelho (separação).", "Amplia junto à parede para veres os perfis de velocidade, em linhas finas."],
      ["Faixa de ar lento que engrossa para trás (laranja, nas cores de origem): camada limite a crescer.", "Faixa grossa a sair da asa antes do bordo de fuga: ar separado, perto da perda.", "A linha por cima do mapa diz sempre se há viscosidade. Se não houver, diz porquê."],
      ["Ler o mapa sem viscosidade como se fosse o ar real: nele não há esteira nem perda.", "Tirar conclusões depois da perda. O ar real aí é instável e o mapa é só uma média."],
      "NACA 4412, Re = 1 milhão. A 4° vê-se só uma faixa fina e uma esteira estreita. A 16° o ar de cima está separado em mais de um terço da corda, e a aplicação avisa.",
      "A velocidade na superfície, as espessuras e a resistência são as do XFOIL. A forma da velocidade dentro da camada e da esteira é um modelo acertado com esses valores. "
      "Uma camada mais fina do que os pontos do desenho não aparece: amplia para a ver."), "viscosidade esteira separação camada limite solução xfoil"),
  ("medir", "Medir o ar no mapa", "<p>A lista «Medir» abre um gráfico ao lado do mapa. Os valores saem da solução e não da imagem: não mudam com o zoom.</p>" + _simple(
      ("«Linha de corte»", "O ar ao longo de uma linha. Arrasta as pontas A e B, ou escreve as posições. «Vertical» e «Horizontal» endireitam-na."),
      ("«Camada limite»", "A velocidade do ar desde a parede para fora, num ponto da superfície. Só no mapa com viscosidade."),
      ("«Esteira»", "O ar mais lento atrás do perfil. Quanto mais larga e lenta, maior a resistência. Só no mapa com viscosidade."),
      ("«Fenda e chão»", "O ar no sítio mais apertado entre dois perfis, ou entre um perfil e o chão. É um cálculo sem viscosidade: na realidade passa menos ar."),
      ("«Ver de perto»", "Aproxima o mapa do sítio medido. «Enquadrar» volta atrás."), ("«Tabela…»", "Os pontos do gráfico, para o Excel."))
   + "<h3>Camada limite: os números</h3>" + _simple(
      ("δ", "A espessura: a altura onde o ar já vai a 99 % da velocidade de fora."), ("δ* e θ", "Quanto a camada empurra o ar para fora, e quanta força o ar perdeu nela."),
      ("H", "É δ* a dividir por θ. Numa camada turbulenta saudável anda por 1,4 a 1,6. Acima de 2,4 está perto de se separar. Numa laminar, 2,6 é normal."))
   + "<p>δ*, θ, H e Cf são os do XFOIL nesse ponto. A curva é o modelo do " + _a("mapa", "mapa com viscosidade") + ", acertado com eles.</p>", "medir corte camada limite esteira fenda chão caudal espessura perfil de velocidades"),
  ("subtrair", "Fixar e subtrair mapas", _full(
      "Mostra o que mudou no ar entre dois casos: dois ângulos, com e sem flap, ou dois perfis.",
      ["Com o primeiro caso à vista, carrega em «Fixar mapa».", "Muda o ângulo, o flap ou o perfil.", "Em «Subtrair», escolhe o mapa que fixaste."],
      ["Zero é a cor neutra, ao meio da escala. Acima de zero, o mapa à vista tem mais do que o fixado.", "Por baixo do mapa está a diferença de CL.", "O perfil fixado aparece a tracejado onde não coincide com este.", "Com «Medir» ligado, o gráfico mostra as curvas dos dois."],
      ["Subtrair um mapa sem viscosidade a um com viscosidade. O nome do mapa fixado avisa quando não tem viscosidade."],
      "NACA 4412, Re = 1 milhão, a 8° menos a 4°: o CL sobe 0,39, o ar fica mais rápido por cima e a camada limite de cima engrossa.",
      "Os mapas fixados não se guardam com o projeto. As paletas sem cor neutra ao meio são trocadas pela «Azul e laranja»."), "diferença subtrair fixar comparar mapas flap antes depois"),
  ("video", "Ecrã inteiro e vídeo", "<p>«Ecrã inteiro», ou F11, mostra só o mapa. «Mostrar controlos» traz de volta o ângulo e as cores. Esc para sair.</p>"
      "<p>«Gravar vídeo…» grava as partículas a moverem-se com o ar, com a vista e as cores que estão no ecrã. O MP4 tem 6 segundos e o GIF tem 4. O ar mantém-se igual do princípio ao fim: o XFOIL dá uma solução parada no tempo.</p>", "ecrã inteiro vídeo mp4 gif gravar partículas f11"),
 ]),
 ("Ponto", [
  ("ponto", "O que se faz neste separador", "<p>Calcula o perfil ativo num só ângulo, com o XFOIL.</p>" + _simple(
      ("«Ângulo α», «CL», «CL invíscido»", "O que queres impor. Com CL, o XFOIL procura o ângulo que o dá."), ("«Calcular», «Recalcular ao mudar»", "À mão, ou sozinho a cada mudança."),
      ("«Fixar curva», «Limpar fixadas»", "Guarda a curva de pressão no gráfico para a comparar com a seguinte."), ("«Cp de referência…»", "Junta medições de um ficheiro de texto com duas colunas: x/c e Cp."), ("«Tabela…»", "Os números todos, para copiar para o Excel ou gravar em CSV."),
      ("«Comparar com o JavaFoil»", "Junta as curvas do JavaFoil, a tracejado. A pressão dele não conta com a camada limite: compara-a com a curva Invíscido."),
      ("Velocidade no ponto, «Ler»", "Velocidade num ponto x, y à tua escolha. O XFOIL não conta aqui com a esteira; o mapa do Escoamento conta."))
   + "<h3>Os números no topo</h3>" + _simple(
      ("CL, CD, CM", "Sustentação, resistência e momento."), ("CL/CD", "Quanta sustentação há por cada unidade de resistência. Mais é melhor."),
      ("CD atrito, CD pressão", "As duas parcelas da resistência. A de pressão cresce quando o ar se separa."), ("Transição sup. e inf.", _a("transicao", "Onde o ar passa a turbulento") + ", em x/c."),
      ("Cp mínimo", "O pico de sucção."), ("Charneira", "O esforço para segurar o flap, se houver um.")), "ângulo cl cd cm tabela fixar"),
  ("cp", "Pressão Cp", _full(
      "Mostra a pressão ao longo do perfil. É daqui que vem a sustentação. Cp = 0 é a pressão do ar ao longe, Cp = 1 é o ar parado contra o nariz, e valores negativos são sucção.",
      ["Escolhe o ângulo.", "Olha para o gráfico «Distribuição de pressão». O eixo está ao contrário, com a sucção para cima, como é costume.", "Usa «Fixar curva», muda o ângulo e compara."],
      ["A área entre as duas curvas é a sustentação.", "Pico alto no nariz seguido de subida brusca: o ar tem de travar depressa e pode descolar.", "Zona plana seguida de um degrau: bolha de separação.", "Linha quase plana até ao bordo de fuga: ar separado."],
      ["Ler o gráfico ao contrário: para cima é menos pressão.", "Num perfil invertido, a sucção maior fica no lado de baixo."],
      "NACA 4412, Re = 1 milhão: a 4° o Cp mínimo é −1,2; a 10° é −4,1. A sucção cresce muito e concentra-se no nariz.",
      "Com Mach, uma linha marca o Cp crítico, a partir do qual o ar é supersónico. Se a zona para lá dela for grande, o resultado não é fiável."), "pressão sucção distribuição coeficiente de pressão"),
  ("camadalimite", "Camada limite", _full(
      "É a película fina de ar travada pela superfície. O atrito nasce nela, e é ela que decide quando o ar descola. O gráfico da direita mostra as suas grandezas ao longo do perfil.",
      ["Escolhe a grandeza na lista por cima do gráfico da direita.", "«Incluir esteira» mostra também o ar atrás do perfil.", "«Escala log» ajuda quando os valores variam muito.", "No desenho por baixo das pressões, a linha laranja é o corpo efetivo: a forma que o ar de fora sente."],
      ["<b>«Espessura de deslocamento δ*»</b>: quanto a película afasta o ar de fora.", "<b>«Espessura de quantidade de movimento θ»</b>: quanto embalo o ar perdeu. No fim da esteira dá a resistência.",
       "<b>«Atrito superficial Cf»</b>: a zero ou negativo, o ar está separado.", "<b>«Fator de forma H»</b>: " + _a("fatorh", "diz se está perto de descolar") + ".",
       "<b>«Amplificação N (transição)»</b>: cresce até ao Ncrit, e aí dá-se a transição.", "<b>«Velocidade na fronteira Ue/V»</b>: a velocidade do ar logo por fora da película.",
       "<b>«Reynolds local Reθ»</b>, <b>«Dissipação CD′»</b> e <b>«Tensão de corte máxima √Cτ»</b>: grandezas internas do método, para quem o quiser estudar."],
      ["Confundir δ* com a espessura total da película. A total é várias vezes maior.", "Procurar a camada limite com «Escoamento viscoso» desligado: não existe."],
      "NACA 4412, Re = 1 milhão, a 90 % da corda, em cima: a 4° o δ* é 0,4 % da corda; a 14° é 5 %. O ar de fora passa a contornar um corpo muito mais grosso, e o CL deixa de subir.",
      "O XFOIL usa um modelo de duas equações, muito testado para separação pequena. Com separação grande, o CL costuma sair alto demais."), "delta theta cf atrito espessura película separação dstar"),
  ("fatorh", "Fator de forma H", _full(
      "Diz a forma da velocidade dentro da camada limite: H = δ* ÷ θ. Um H baixo é uma película cheia, com o ar rápido até perto da parede. Um H alto é uma película cansada, quase a descolar.",
      ["No «Ponto», escolhe «Fator de forma H».", "Segue a curva do lado de cima, do nariz para trás.", "Sobe o ângulo e vê onde o H começa a crescer junto ao bordo de fuga."],
      ["Laminar: 2,2 a 2,6 é normal. Perto de 4, separa.", "Turbulenta: 1,3 a 1,8 é saudável. Acima de cerca de 2,5 a 3 está a separar.", "Queda brusca, de 3 ou 4 para 1,5: é a transição.", "Pico alto seguido de queda: bolha de separação."],
      ["Usar o mesmo limite para laminar e turbulenta. Um H de 2,5 é bom numa e mau na outra. Vê primeiro onde está a transição.", "Alarmar-se com a esteira: logo atrás do bordo de fuga o H muda depressa e isso é normal."],
      "NACA 4412, Re = 1 milhão, em cima, a 90 % da corda: 1,6 a 4°, 2,2 a 10° e 6,2 a 14°. Entre 10° e 14° o ar descolou na parte de trás.",
      "No separador «Superfície», o JavaFoil mostra H₁₂, que é o mesmo H, e H₃₂, que anda ao contrário: desce quando o ar está perto de separar."), "h12 h32 separação forma delta theta"),
 ]),
 ("Superfície", [
  ("superficie", "Superfície: todos os perfis de uma vez", _full(
      "Mostra uma grandeza ao longo de todos os perfis da montagem, a vários ângulos, calculada pelo JavaFoil. É o separador para ver como um flap ou o solo mudam a pressão no perfil da frente.",
      ["Escolhe a grandeza na lista.", "Escreve o intervalo de ângulos e o passo. São no máximo 8 ângulos.", "Carrega em «Calcular». «Tabela…» dá os números."],
      ["Cada cor é um ângulo e cada tipo de traço é um perfil.", "Cp: sucção para cima, como no Ponto.", "Na pressão, na velocidade e no Mach, aparece por baixo o Mach crítico de cada ângulo.",
       "«Altura da primeira célula para CFD, y⁺ = 1» diz a altura que a primeira camada da malha deve ter, em % da corda, se fores fazer CFD noutro programa."],
      ["Comparar o Cp daqui com o do Ponto. Este não conta com a viscosidade.", "Tentar com água: não está disponível."],
      "NACA 4412 a 0, 4 e 8°: o pico de sucção cresce e aproxima-se do nariz, tal como no Ponto.",
      "As pressões e velocidades são sem viscosidade. A camada limite é calculada depois, com fórmulas mais simples do que as do XFOIL, e não altera as pressões."), "javafoil distribuição pressão velocidade cfd malha y+ mach crítico"),
 ]),
 ("Polares", [
  ("polares", "Polares", _full(
      "Uma polar é o perfil calculado em muitos ângulos seguidos. É o retrato completo: quanto sustenta, quanto trava, quando entra em perda e a que ângulo rende mais.",
      ["Em «Calcular com», escolhe o motor. «XFOIL e JavaFoil, perfil ativo» dá os dois para comparar.", "Escreve o intervalo e o passo do ângulo. De −6 a 16, de 0,5 em 0,5, é um bom começo.",
       "Em Re, deixa vazio para usar o das Condições, ou escreve vários, por exemplo 100k 200k 500k.", "Carrega em «Calcular polar».", "Escolhe o que mostra cada gráfico na lista por cima dele."],
      ["<b>CL vs α</b>: sobe quase em linha reta. Onde dobra e desce é a perda.", "<b>CL vs CD</b>: quanto mais à esquerda, menos resistência para a mesma sustentação.", "<b>CL/CD vs α</b>: o ponto mais alto é o ângulo que rende mais.", "<b>CM vs α</b>: mudanças bruscas avisam que o ar se está a separar.",
       "<b>Traço cheio com pontos cheios é XFOIL. Tracejado com quadrados vazios é JavaFoil.</b> No cálculo dos dois, a mesma cor é o mesmo perfil ao mesmo Re.",
       "Na tabela, o sinal ≥ no CL máximo avisa que o máximo está no fim do intervalo: varre mais ângulos."],
      ["Um passo grande demais, que salta o pico do CL.", "Acreditar no CL máximo ao décimo. O XFOIL costuma dá-lo alto demais.", "Juntar no mesmo gráfico polares com Reynolds diferentes sem reparar."],
      "NACA 4412, Re = 1 milhão, XFOIL: CL = 0 a −4,3°, melhor CL/CD de 133 a 5,5° e CL máximo de 1,63 a 15°. É a asa infinita: numa asa real o CL/CD é muito menor (vê " + _a("asafinita", "Asa finita") + ").",
      "Depois da perda os pontos falham ou são só aproximados. «Repetir pontos falhados» tenta outra vez a partir dos vizinhos; os que faltarem são indicados."), "polar cl cd eficiência perda varrer comparar xfoil javafoil legenda reynolds"),
  ("paracima", "Força para baixo nas polares", "<p>Com o perfil invertido, a força para baixo é o CL <b>negativo</b>.</p><ol><li>Inverte o perfil: «Inverter perfil» na Forma, ou «Espelhar na vertical» na Montagem.</li>"
   "<li>Varre ângulos negativos, por exemplo de −16 a 6.</li><li>Lê na tabela as colunas <b>Força para baixo</b>: o CL mínimo e a melhor relação com a resistência.</li></ol>"
   "<h3>Exemplo</h3><p>NACA 4412 invertido, Re = 1 milhão: o XFOIL dá CL mínimo de −1,62 a −15° e o JavaFoil −1,65 a −13°. O melhor CL/CD é −133 no XFOIL e −109 no JavaFoil.</p>"
   "<p>O nome da polar leva a palavra «invertido», nos dois motores.</p>", "invertido downforce negativo asa"),
  ("botoespolar", "Botões da tabela e motores", _simple(
      ("«XFOIL, perfil ativo»", "Um perfil isolado."), ("«XFOIL e JavaFoil, perfil ativo»", "O mesmo perfil nos dois motores."), ("«JavaFoil, montagem completa»", "Todos os perfis visíveis, com solo se estiver ligado."),
      ("«JavaFoil, seleção dentro da montagem»", "O ar conta com todos os perfis, mas os coeficientes são só dos escolhidos na Montagem."), ("Varrer CL", "Em vez do ângulo, percorre valores de CL. Só no XFOIL."), ("«Cancelar»", "Para o cálculo e guarda o que já está feito."),
      ("Caixa na tabela", "Mostra ou esconde a polar."), ("«Ver pontos…»", "Os números, para copiar. Também dá para apagar pontos maus."), ("«Mudar nome…»", "Muda o nome da polar."), ("«Usar esta geometria»", "Repõe o perfil e as condições com que a polar foi feita."),
      ("«Exportar…», «Importar polar…»", "Ficheiros do XFOIL ou CSV. Também lê medições no formato de referência do XFOIL."), ("«Apagar»", "Tira a polar da lista.")), "exportar importar csv apagar cancelar"),
 ]),
 ("Resultados", [
  ("resultados", "Resultados: XFOIL e JavaFoil juntos", _full(
      "Põe o XFOIL e o JavaFoil nos mesmos gráficos, para o mesmo perfil e as mesmas condições. Também serve para ver só um deles, comparar montagens e fazer um relatório.",
      ["Na coluna da direita, em «Simuladores», escolhe quais queres ver. A escolha vale para todos os gráficos e para a tabela.",
       "Em «Calcular ângulos», escreve o intervalo e carrega em «Calcular».",
       "«Esconder esquerda» e «Esconder direita» dão mais espaço aos gráficos. A aplicação lembra-se de como as deixaste."],
      ["<b>CL, CD, CL/CD e CM em função de α</b>, e <b>CL em função de CD</b>. Passa o rato para ler os valores.",
       "«XFOIL, todo turbulento» trata a camada limite como turbulenta desde o nariz: serve para um perfil sujo ou rugoso. Liga-se e calcula-se sem precisar do «XFOIL».",
       "Por baixo de cada simulador está escrito quantos pontos tem, de onde vêm, ou porque não se aplica.",
       "Em <b>Mais gráficos</b> estão a separação e o centro de pressão. No «Gráfico livre» escolhes o que vai em cada eixo.",
       "Em <b>Resumo</b> estão o CL máximo e mínimo, o melhor CL/CD, o CD mínimo, o ângulo de CL zero e a perda de cada simulador."],
      ["Esperar pelo XFOIL com vários perfis ou com solo: ele não os calcula.", "Mudar o Ncrit ou a transição e não calcular outra vez. A coluna avisa.",
       "Comparar o CM de um perfil deslocado ou rodado: o do XFOIL fica escondido porque não se refere ao mesmo ponto."],
      "NACA 4412, Re = 1 milhão, de −4 a 16 com passo 2: três curvas em poucos segundos, com o XFOIL e o JavaFoil quase juntos no CL e mais afastados no CD.",
      "Se já houver uma polar igual no separador Polares, com a mesma forma e as mesmas condições, ela aparece aqui sem calcular outra vez. As polares feitas antes da versão 1.4 e as importadas não. "
      "As asas finitas não entram: aqui é tudo 2D. A separação é a do JavaFoil, que a dá em todos os ângulos."), "resultados comparar gráficos coluna esconder simuladores cl cd cm eficiência tabela resumo perda gráfico livre centro de pressão separação"),
  ("forcas", "Forças em newtons", "<p>Em <b>Forças</b>, escolhe um ângulo já calculado e escreve a corda, a envergadura e a velocidade reais. A força é ½ · densidade · velocidade² · corda · envergadura · CL. "
      "Com 300 mm, 1 m, 30 m/s e CL = 1 dá 165 N, o peso de uns 17 kg. Valores negativos puxam para baixo. A aplicação avisa se o Re desses valores não for o do cálculo.</p>"
      "<p>A resistência de pressão cresce quando o ar se separa. A de atrito vem do ar a raspar na superfície. Só o XFOIL dá as duas. Com vários perfis, o JavaFoil diz a força de cada um.</p>"
      "<h3>Pontos na superfície</h3><p>Com um só perfil, o XFOIL calcula nesse ângulo a maior sucção, a estagnação (onde o ar pára e se divide) e os troços com o ar separado. As posições medem-se na corda: 0 é o nariz, 1 é o bordo de fuga.</p>"
      "<h3>Exemplo</h3><p>NACA 4412 a 14°, Re = 1 milhão: a maior sucção fica quase no nariz, com Cp −6,7, e o ar está separado em cima de 0,80 ao fim.</p>"
      "<h3>Limites</h3><p>É uma estimativa 2D: numa asa real a força é menor, por causa das pontas. Para elas, usa o separador " + _a("asafinita", "Asa") + ".</p>", "forças newtons peso kg corda envergadura velocidade pressão atrito estagnação sucção"),
  ("comparar", "Comparar montagens", "<p>1. Calcula uma montagem e carrega em «Juntar». 2. Muda o flap, o perfil ou o Ncrit e calcula outra vez. 3. As duas aparecem nos mesmos gráficos, no resumo, nas forças e na tabela.</p>"
      "<p>A cor é a da montagem e o traço é o do simulador. O visto esconde uma montagem e «Tirar» apaga-a da lista. Dois cliques mudam o nome. Para mudar a cor, escolhe a montagem na lista e carrega em «Cor…»: se outra já tiver essa cor, trocam.</p>"
      "<p>Podes juntar as que quiseres, e guardam-se com o projeto. Usa o mesmo Reynolds em todas: a aplicação avisa se não for igual.</p>", "comparar montagens juntar flap cor tirar lista"),
  ("alturas", "Alturas ao chão", _full(
      "Mostra como a força muda com a distância ao chão, no mesmo ângulo. Serve para asas invertidas perto do solo.",
      ["Põe os perfis na posição certa entre eles, em Montagem. A altura não interessa: a aplicação sobe e desce o conjunto.", "Em <b>Alturas ao chão</b>, escreve o ângulo e as alturas.", "Carrega em «Calcular». Muda o flap ou o ângulo e carrega outra vez: as séries ficam no mesmo gráfico."],
      ["A altura é a do ponto mais baixo da montagem, já com o ângulo, em cordas.", "Se a força for para baixo, o gráfico mostra −CL: mais alto é mais força.", "Por cima dos gráficos está a altura onde a força é maior."],
      ["Usar os valores abaixo de 0,1 cordas. O JavaFoil não vê a camada limite tapar a passagem, e a força continua a subir quando na realidade já cai."],
      "NACA 4412 invertido a −4°, Re = 1 milhão: CL −1,13 a 1 corda do chão e −3,70 a 0,1.",
      "Usa sempre o JavaFoil e conta com o solo, mesmo que na Montagem não o tenhas escolhido."), "altura chão solo efeito downforce asa invertida série"),
  ("relatorio", "Relatório em PDF", "<p>«Relatório em PDF…» grava o que está escolhido em Resultados: a forma das montagens, as condições, os gráficos, o resumo, as forças no ângulo escolhido em <b>Forças</b>, a pressão do XFOIL nesse ângulo, as alturas ao chão e todos os pontos.</p>"
      "<p>Está também no menu Ficheiro, com Ctrl+P. Se o PDF estiver aberto noutro programa, fecha-o antes de gravar por cima.</p>", "relatório pdf imprimir entregar gravar"),
 ]),
 ("Projeto inverso", [
  ("inverso", "Projeto inverso: a ideia", f"""
<p>Nos outros separadores dás a forma e recebes o ar. Aqui é ao contrário: desenhas a velocidade que queres junto à superfície e o programa procura a forma que a dá.</p>
<h3>Para que se usa</h3><p>Para baixar um pico de sucção no nariz, para o ar travar mais devagar e não descolar, ou para prolongar a zona laminar.</p>
<h3>Os três motores</h3>""" + _simple(
      ("«XFOIL, perfil todo (MDES)»", _a("mdes", "Todo o perfil se pode mexer.") + " Rápido. Aceita vários ângulos."), ("«XFOIL, só um troço (QDES)»", _a("qdes", "Só um bocado muda.") + " O resto fica igual."),
      ("«JavaFoil (Design)»", _a("designjf", "Aproxima-se por iterações") + " e mexe só na altura dos pontos.")) + "<h3>Botões</h3>" + _simple(
      ("«Ler velocidade atual»", "Volta a ler as curvas do perfil e apaga o desenho feito."), ("Zona", "Largura do que se mexe quando arrastas."), ("«Desfazer», «Repor»", "Desfaz o último arrasto, ou todos."),
      ("«Gerar perfil»", "Calcula a forma. Ainda não a aplica."), ("«Aplicar ao perfil»", "Passa a usá-la. Ctrl+Z desfaz.")) + f"""
<h3>Limites</h3><p>O cálculo é sem viscosidade e para velocidades baixas. Depois de aplicares, confirma sempre no «Ponto» e nas «Polares». Nem toda a velocidade desenhada é possível: a curva obtida afasta-se da pedida quando a forma não fecha.</p>
""", "inverso desenhar velocidade design"),
  ("mdes", "Perfil todo, a um ou vários ângulos", _full(
      "Muda o perfil inteiro a partir da curva de velocidade. Com vários ângulos vês logo o que uma melhoria a um ângulo custa nos outros.",
      ["Escolhe «XFOIL, perfil todo (MDES)» e o ângulo α.", "Para mais ângulos, escreve até três em «e também a», separados por espaços. Por exemplo: 0 8.", "Arrasta uma curva. Quando largas, o XFOIL atualiza as dos outros ângulos.",
       "Se a curva ficou irregular, sobe «Suavizar». «Forçar simetria» anula a flecha das alterações.", "Carrega em «Gerar perfil», vê o resultado e, se gostares, «Aplicar ao perfil»."],
      ["A tracejado cinzento está a velocidade de partida.", "Com um ângulo, as cores são os lados. Com vários, cada cor é um ângulo: cheio é o extradorso, ponteado o intradorso.", "«Obtido» é a velocidade do perfil gerado, calculada pelo XFOIL.", "|q|/V acima de 1 é ar mais rápido do que o vento."],
      ["Esperar poder desenhar cada ângulo à vontade. O perfil é um só: a velocidade a um ângulo já fixa todas as outras. Conta sempre a última curva que arrastaste.",
       "Fazer alterações grandes de uma vez. Várias pequenas dão melhor resultado.", "Esquecer que a espessura muda. Lê-a na linha por cima do gráfico."],
      "NACA 4412 a 2, 8 e 0°. Baixar a velocidade em 0,1 V a 30 % da corda, na curva de 8°, baixa a de 2° em cerca de 0,085 V e a de 0° em 0,08 V, no mesmo sítio.",
      "Não é uma otimização: o programa não procura sozinho a melhor forma para todos os ângulos. Perto do bordo de fuga, a curva obtida pode afastar-se da pedida para o perfil fechar."), "mdes vários ângulos multiponto simetria suavizar filtro"),
  ("qdes", "Só um troço do perfil", _full(
      "Melhora um bocado do perfil sem estragar o resto. É o segundo modo de projeto inverso do XFOIL, o QDES.",
      ["Escolhe «XFOIL, só um troço (QDES)».", "Diz o lado e os limites do troço, em x/c. As linhas tracejadas mostram-nos no gráfico.", "Arrasta a curva entre as linhas.", "Carrega em «Gerar perfil» e, se gostares, «Aplicar ao perfil».", "Repete com outro troço, se quiseres."],
      ["Fora do troço, a forma fica exatamente igual. A velocidade é que pode mudar um pouco, porque o ar sente a alteração.",
       "«Obtido» vem do XFOIL. A curva obtida não coincide com a pedida: para o troço encaixar no resto, o método soma-lhe uma pequena correção. A linha de texto diz quanto, em média."],
      ["Troço curto demais: pede-se pelo menos meia dúzia de painéis.", "Pedir uma mudança grande: a correção também cresce, ou o cálculo não chega a uma forma possível.",
       "Ver um bico na velocidade nas pontas do troço. «Encaixe suave» alisa-o, mas afasta mais a curva obtida da pedida."],
      "NACA 4412 a 4°, extradorso de 0,2 a 0,7. Baixar a velocidade em 0,1 V a meio do troço tira cerca de 0,6 % da corda à altura do perfil nesse sítio. O nariz e a parte de trás não mudam.",
      "No XFOIL original, o QDES só funciona com cliques do rato na janela dele. Por isso é a aplicação que resolve as mesmas equações, e o XFOIL confere a forma final. "
      "O troço não pode incluir o ponto de estagnação, no nariz, nem o bordo de fuga. Só trabalha com um ângulo de cada vez."), "qdes misto mixed segmento parte local cpxx"),
  ("designjf", "Com o JavaFoil", "<p>O JavaFoil parte do perfil atual e vai mudando a altura dos pontos até a velocidade se aproximar da pedida.</p>" + _simple(
      ("«Iterações»", "Quantas tentativas. Mais chega mais perto e demora mais."), ("«Relaxação»", "Quanto muda em cada tentativa. Valores altos podem fazê-lo divergir."))
   + "<p>Usa-o quando o XFOIL não aceitar o pedido, ou para comparar. Só trabalha com um ângulo de cada vez, e precisa do JavaFoil instalado.</p>", "design iterações relaxação"),
 ]),
 ("Asa", [
  ("asafinita", "Asa finita e carga alar", _full(
      "Os perfis são calculados como se a asa não tivesse pontas. Numa asa real, o ar dá a volta nas pontas: perde-se sustentação e aparece mais resistência, a induzida. "
      "Este separador junta isso e calcula a velocidade de voo e a descida para um certo peso.",
      ["Escreve a «Carga alar (kg/m²) de» … «a» … : é o peso a dividir pela área da asa. São no máximo 8 valores.", "Escreve a «Corda» média e o «Alongamento», que é a envergadura a dividir pela corda.",
       "Acerta a «Densidade» e a «Viscosidade (10⁻⁶ m²/s)» se não for ar ao nível do mar.", "Carrega em «Calcular»."],
      ["CL/CD: a melhor eficiência da asa. Num voo planado, é quantos metros avança por cada metro que desce.", "Descida contra velocidade: o ponto mais alto é a descida mínima.", "Reynolds contra CL: com mais CL voa-se mais devagar e o Re desce.", "A linha em baixo resume a melhor eficiência e a descida mínima de cada carga."],
      ["Usar o CL/CD de uma polar de perfil para um avião.", "Trocar envergadura com alongamento. Uma asa de 2 m com 0,2 m de corda tem alongamento 10.", "Esquecer que o corpo do avião e a cauda também travam: aqui só está a asa."],
      "NACA 4412 a 4°, Re = 1 milhão, JavaFoil. Asa infinita: CL 0,99 e CD 0,011. Alongamento 10: CL 0,83 e CD 0,033. Alongamento 6: CL 0,74 e CD 0,040.",
      "É uma correção simples do JavaFoil, para asas comuns sem torção. Não serve para asas em delta nem muito curtas. O XFOIL não tem asa finita. "
      "O «Alongamento» do painel da esquerda é outro campo: aplica-se às polares do JavaFoil."), "alongamento envergadura induzida pontas planar descida carga alar peso avião aspect ratio"),
 ]),
 ("JavaFoil", [
  ("javafoil", "Ligação ao JavaFoil e scripts", "<p>O JavaFoil é outro programa, de Martin Hepperle, e não vem com o Foil Studio. A aplicação usa o que estiver instalado no computador, sem o alterar.</p>" + _simple(
      ("«Procurar outra vez»", "Procura o JavaFoil e o Java nos sítios habituais."), ("«Escolher pasta do JavaFoil…», «Escolher Java…»", "Se estiverem noutro sítio. Serve um Java entre 8 e 25."),
      ("«Página do JavaFoil», «Página do Java»", "Abrem o navegador. Só estes dois botões usam a internet."))
   + "<h3>Scripts</h3><p>Um script é uma lista de comandos do JavaFoil, para repetir o mesmo cálculo muitas vezes. Parte da montagem visível.</p>" + _simple(
      ("«Correr script»", "Executa o texto. Em baixo aparece a última polar calculada. Precisa de um Java antigo: o 8 é o melhor."), ("«Usar a geometria do script»", "A montagem passa a ser a que o script deixou. Ctrl+Z desfaz."), ("«Abrir…», «Guardar…»", "Lê ou grava o script num ficheiro."))
   + "<p>Nos comandos Move, Rotate e SetPivot, as coordenadas são em % da corda. Os perfis contam-se a partir de 1.</p><p>Sem o JavaFoil continuam a funcionar o XFOIL, a Montagem e o mapa do Escoamento.</p>", "java instalar script automação"),
 ]),
 ("Consola XFOIL", [
  ("consola", "Consola XFOIL", "<p>É o XFOIL original, com os comandos escritos à mão. Serve para o que não tem botão.</p>" + _simple(
      ("Escrever um comando", "Escreve e carrega em Enter, ou em «Enviar». Enter vazio volta ao menu anterior. Um ponto de interrogação mostra o menu. As setas para cima e para baixo repetem comandos."),
      ("«Enviar o perfil atual»", "Carrega na consola o perfil ativo."), ("«Trazer o perfil da consola»", "Usa na aplicação o perfil que está na consola."),
      ("«Reiniciar o XFOIL»", "Começa de novo."), ("«Abrir pasta de trabalho»", "Onde ficam os ficheiros que gravares: Documentos, pasta Foil Studio."))
   + "<h3>Exemplo</h3><p>Carrega em «Enviar o perfil atual» e escreve, um por linha: OPER, VISC 1e6, ALFA 4. O XFOIL responde com o CL e o CD.</p>"
     "<p>A consola é independente dos outros separadores: o que lá mudares não muda os resultados deles, a não ser que tragas o perfil. O manual completo, em inglês, está no menu Ajuda.</p>", "comandos terminal manual oper"),
 ]),
]

PAGES = {k: (g, t, h, w) for g, ps in HELP for k, t, h, w in ps}
FIRST = {g: ps[0][0] for g, ps in HELP}
