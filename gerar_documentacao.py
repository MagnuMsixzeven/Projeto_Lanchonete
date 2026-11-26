from pathlib import Path

from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer


OUT = Path(__file__).with_name("documentacao")
OUT.mkdir(exist_ok=True)
PDF = OUT / "Projeto_Lanchonete.pdf"
PRINTS = OUT / "prints"


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="ABNT",
    fontName="Times-Roman",
    fontSize=12,
    leading=18,
    alignment=TA_JUSTIFY,
    spaceAfter=12,
))
styles.add(ParagraphStyle(
    name="TituloABNT",
    fontName="Times-Roman",
    fontSize=16,
    leading=20,
    alignment=1,
    spaceAfter=18,
))
styles.add(ParagraphStyle(
    name="LegendaImagem",
    fontName="Times-Roman",
    fontSize=9,
    leading=12,
    alignment=1,
    spaceAfter=2,
))
def par(texto):
    return Paragraph(texto, styles["ABNT"])

def imagem_anexo(caminho, legenda):
    imagem = Image(str(caminho))
    largura_max = A4[0] - 5 * cm
    altura_max = A4[1] - 5 * cm
    escala = min(largura_max / imagem.imageWidth, altura_max / imagem.imageHeight)
    imagem.drawWidth = imagem.imageWidth * escala
    imagem.drawHeight = imagem.imageHeight * escala
    altura_util = A4[1] - 5 * cm
    respiro_legenda = 1.5 * cm
    respiro_superior = max(0, (altura_util - imagem.drawHeight - respiro_legenda) / 2)
    return [
        Spacer(1, respiro_superior),
        imagem,
        Spacer(1, 0.4 * cm),
        Paragraph(legenda, styles["LegendaImagem"]),
        Paragraph("Fonte: captura de tela do sistema (2026).", styles["LegendaImagem"]),
    ]


story = []

story += [
    Spacer(1, 5 * cm),
    Paragraph("SISTEMA DE GERENCIAMENTO DE PEDIDOS<br/>SABOR CHIQUE DA SILVA", styles["TituloABNT"]),
    Spacer(1, 1 * cm),
    Paragraph("Projeto acadêmico aplicado a Estruturas de Dados", styles["ABNT"]),
    Spacer(1, 7 * cm),
    Paragraph(
        "INTEGRANTES:<br/>Carlos Magno<br/>Igor Gabriel Martins Bueno"
        "<br/>Vinicius de Mattos Xavier<br/>Yago Felipe Macedo de Oliveira"
        "<br/>Pedro Augusto Vieira Cardoso",
        styles["ABNT"],
    ),
    Spacer(1, 2 * cm),
    Paragraph("Porto Velho - RO<br/>2026", styles["ABNT"]),
    PageBreak(),
    Paragraph("SUMÁRIO", styles["TituloABNT"]),
    par("1 INTRODUÇÃO....................................................3"),
    par("2 OBJETIVO.......................................................4"),
    par("3 DESENVOLVIMENTO..............................................5"),
    par("4 TESTES E RESULTADOS.........................................8"),
    par("ANEXOS DO PROJETO FUNCIONANDO.................................9"),
    par("5 CONCLUSÃO...................................................15"),
    par("REFERÊNCIAS...................................................16"),
    PageBreak(),
]

story += [
    Paragraph("1 INTRODUÇÃO", styles["TituloABNT"]),
    par("O gerenciamento adequado de pedidos é uma atividade essencial no funcionamento de uma lanchonete. O processo envolve o recebimento do pedido, a identificação do cliente e do tipo de atendimento, o registro dos itens, a preparação na cozinha e a entrega ao consumidor. Quando essas etapas não são organizadas, podem ocorrer atrasos, perda de informações e dificuldades no acompanhamento das solicitações."),
    par("Este trabalho apresenta o desenvolvimento de um sistema web para controlar pedidos de mesa, balcão e delivery. A solução utiliza uma estrutura linear para armazenar os pedidos em memória durante as operações de consulta e uma base de dados SQLite para a persistência das informações. O sistema também representa a fila de entregas como uma estrutura FIFO, isto é, o primeiro pedido incluído é o primeiro atendido."),
    par("A utilização de estruturas de dados e algoritmos permite ordenar as solicitações conforme a prioridade, localizar pedidos por diferentes critérios e selecionar os pedidos que exigem atendimento imediato. Dessa forma, o projeto relaciona a teoria estudada em sala de aula com um problema real do comércio de alimentos."),
    PageBreak(),
    Paragraph("2 OBJETIVO", styles["TituloABNT"]),
    par("O objetivo geral deste trabalho é desenvolver e documentar um sistema informatizado para gerenciar pedidos de uma lanchonete, aplicando conceitos de estruturas de dados lineares, algoritmos de busca, seleção e ordenação."),
    par("Os objetivos específicos são: registrar pedidos de mesa, balcão e delivery; pesquisar pedidos pelo código, nome do cliente ou endereço; organizar os pedidos pela prioridade definida pelo atendente; manter uma fila de entregas em ordem de chegada; disponibilizar uma interface administrativa; apresentar os resultados obtidos por meio de testes e demonstrações."),
    par("O trabalho foi realizado para compreender na prática como algoritmos e estruturas podem melhorar a organização de dados em uma aplicação. Também busca produzir uma solução útil para pequenos estabelecimentos, reduzindo a dependência de registros manuais."),
    PageBreak(),
    Paragraph("3 DESENVOLVIMENTO", styles["TituloABNT"]),
    par("O projeto foi desenvolvido em Python, utilizando o framework Flask para a interface web, SQLite para armazenamento persistente e HTML, CSS e JavaScript para a apresentação das páginas. A arquitetura separa as regras de acesso em rotas do servidor, os algoritmos em um módulo próprio e as telas em templates."),
    par("A entidade principal é o pedido. Cada registro possui código, tipo, cliente, status, endereço, total, observações e nível de prioridade. Os níveis utilizados são baixa, normal, alta e urgente. Os pedidos são tratados como uma coleção linear em cada operação de consulta, o que permite aplicar diretamente os algoritmos implementados."),
    par("A busca linear percorre os elementos da lista até encontrar ocorrências do termo informado. O sistema aplica esse algoritmo ao código, ao nome do cliente e ao endereço de entrega. Sua complexidade é O(n), pois o número de comparações cresce conforme a quantidade de pedidos."),
    par("A busca binária foi implementada como algoritmo complementar. Ela exige que a coleção esteja ordenada pelo código. A cada comparação, reduz-se pela metade o intervalo pesquisado, tendo complexidade média e pior caso O(log n)."),
    par("A ordenação por seleção foi aplicada ao campo prioridade. O algoritmo localiza o elemento de maior prioridade e realiza a troca com a posição inicial do trecho ainda não ordenado. Esse processo é repetido até finalizar a lista. Embora não seja o algoritmo mais rápido, seu funcionamento é simples e didático. Sua complexidade é O(n²)."),
    par("A seleção dos pedidos prioritários utiliza a mesma ordenação para recuperar os primeiros elementos. Esta operação pode ser usada para destacar os pedidos que devem ser atendidos com maior urgência."),
    par("A fila de entregas foi representada pelo tipo deque da biblioteca collections. Cada pedido ativo de delivery é inserido no final da fila e removido do início quando atendido. Esse comportamento caracteriza uma fila FIFO."),
    PageBreak(),
]

story += [
    Paragraph("3.1 Estrutura de dados linear", styles["TituloABNT"]),
    par("A estrutura linear principal é a lista de pedidos retornada pelas consultas ao banco de dados. Os registros mantêm uma ordem lógica e podem ser percorridos sequencialmente pelos algoritmos de busca, seleção e ordenação."),
    par("Exemplo de representação em Python:"),
    par("<font name='Courier'>pedido = {\"id\": 25, \"cliente_nome\": \"Ana\", \"tipo\": \"delivery\", \"status\": \"Aguardando\", \"prioridade\": 4}</font>"),
    par("Cada pedido é armazenado em SQLite e convertido em uma estrutura consultável pelo Flask. Dessa maneira, a persistência não elimina o uso da estrutura linear necessária às operações didáticas."),
    PageBreak(),
    Paragraph("3.2 Trechos relevantes da implementação", styles["TituloABNT"]),
    par("<b>Busca linear:</b> percorre todos os pedidos e compara o termo com código, cliente ou endereço."),
    par("<font name='Courier'>for pedido in pedidos:<br/>    for campo in campos:<br/>        if termo in str(pedido[campo]).casefold():<br/>            resultados.append(pedido)</font>"),
    par("<b>Ordenação por seleção:</b> compara cada elemento com os demais e troca o pedido de maior prioridade."),
    par("<font name='Courier'>for i in range(len(ordenados)):<br/>    indice_maior = i<br/>    for j in range(i + 1, len(ordenados)):<br/>        if prioridade[j] &gt; prioridade[indice_maior]:<br/>            indice_maior = j<br/>    trocar(ordenados[i], ordenados[indice_maior])</font>"),
    par("<b>Fila de entregas:</b>"),
    par("<font name='Courier'>fila = deque()<br/>fila.append(pedido)<br/>pedido_atendido = fila.popleft()</font>"),
    PageBreak(),
]

story += [
    Paragraph("4 TESTES E RESULTADOS", styles["TituloABNT"]),
    par("Os algoritmos foram separados em um módulo denominado algorithms.py. Os testes unitários foram escritos em tests_algorithms.py com o módulo unittest da biblioteca padrão do Python."),
    par("Os casos testados foram: busca por código, busca por nome do cliente, busca por endereço, busca binária de código existente e inexistente, ordenação por prioridade, seleção dos pedidos prioritários e funcionamento da fila FIFO."),
    par("Os testes podem ser executados pelo comando:"),
    par("<font name='Courier'>python -m unittest tests_algorithms.py</font>"),
    par("O resultado esperado é a identificação dos pedidos corretos e a manutenção da ordem da fila. Além dos testes automatizados, é necessário executar a aplicação e registrar imagens das telas para comprovar o funcionamento da interface."),
    PageBreak(),
    Paragraph("ANEXOS DO PROJETO FUNCIONANDO:", styles["TituloABNT"]),
    PageBreak(),
]

capturas = [
    ("Página inicial do restaurante.", PRINTS / "inicio.png"),
    ("Dashboard administrativo e indicadores do sistema.", PRINTS / "dashboard.png"),
    ("Organização das mesas e seus estados.", PRINTS / "mesas.png"),
    ("Lista de pedidos e filtros de consulta.", PRINTS / "pedidos.png"),
    ("Painel da cozinha e acompanhamento do preparo.", PRINTS / "cozinha.png"),
]

for indice, (legenda, caminho) in enumerate(capturas):
    story.extend(imagem_anexo(caminho, f"Figura {indice + 1} - {legenda}"))
    if indice < len(capturas) - 1:
        story.append(PageBreak())

story += [
    PageBreak(),
    Paragraph("5 CONCLUSÃO", styles["TituloABNT"]),
    par("O projeto permitiu aplicar na prática os conceitos de estrutura de dados linear, busca, seleção e ordenação em uma aplicação voltada ao gerenciamento de pedidos de uma lanchonete. A implementação combina persistência em banco de dados com coleções lineares processadas pelos algoritmos."),
    par("A busca linear mostrou-se adequada para consultas simples sobre listas pequenas. A busca binária demonstrou a importância de manter os dados ordenados antes da pesquisa. A ordenação por seleção organizou os pedidos por prioridade, enquanto a estrutura deque permitiu representar corretamente a fila de entregas."),
    par("Como trabalho em grupo, o desenvolvimento exigiu divisão de responsabilidades, integração das funcionalidades e testes após alterações no projeto. Como melhorias futuras, podem ser incluídos relatórios gráficos, geolocalização das entregas, controle de entregadores e armazenamento em um banco de dados em rede."),
    par("Conclui-se que os algoritmos estudados são úteis em sistemas reais quando utilizados no contexto adequado e que o desenvolvimento integrado entre teoria e prática contribui para uma compreensão mais consistente das estruturas de dados."),
    PageBreak(),
    Paragraph("REFERÊNCIAS", styles["TituloABNT"]),
    par("FLASK. Flask documentation. Disponível em: https://flask.palletsprojects.com/. Acesso em: nov. 2026."),
    par("PYTHON SOFTWARE FOUNDATION. Python documentation. Disponível em: https://docs.python.org/. Acesso em: nov. 2026."),
    par("SQLITE. SQLite documentation. Disponível em: https://www.sqlite.org/docs.html. Acesso em: nov. 2026."),
]

doc = SimpleDocTemplate(str(PDF), pagesize=A4,
                        rightMargin=2 * cm, leftMargin=3 * cm,
                        topMargin=3 * cm, bottomMargin=2 * cm)
doc.build(story)
print(PDF)
