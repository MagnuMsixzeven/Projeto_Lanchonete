"""Algoritmos lineares aplicados ao gerenciamento de pedidos."""

from collections import deque


PRIORIDADES = {"Baixa": 1, "Normal": 2, "Alta": 3, "Urgente": 4}


def busca_linear(pedidos, termo="", campo=None):
    """Busca por codigo, cliente ou endereco em uma lista."""
    termo = str(termo).strip().casefold()
    if not termo:
        return list(pedidos)

    campos = [campo] if campo else ("id", "cliente_nome", "endereco_entrega")
    resultados = []
    for pedido in pedidos:
        for nome_campo in campos:
            valor = pedido[nome_campo] if hasattr(pedido, "__getitem__") and nome_campo in pedido.keys() else getattr(pedido, nome_campo, "")
            if termo in str(valor or "").casefold():
                resultados.append(pedido)
                break
    return resultados


def busca_binaria_por_codigo(pedidos_ordenados, codigo):
    """Busca binaria exige uma lista previamente ordenada por codigo."""
    inicio, fim = 0, len(pedidos_ordenados) - 1
    alvo = int(codigo)
    while inicio <= fim:
        meio = (inicio + fim) // 2
        pedido_codigo = int(pedidos_ordenados[meio]["id"])
        if pedido_codigo == alvo:
            return pedidos_ordenados[meio]
        if pedido_codigo < alvo:
            inicio = meio + 1
        else:
            fim = meio - 1
    return None


def ordenacao_por_selecao(pedidos, campo="prioridade", reverso=True):
    """Ordena por selecao com comparacao direta entre os elementos."""
    ordenados = list(pedidos)
    for i in range(len(ordenados)):
        indice_extremo = i
        for j in range(i + 1, len(ordenados)):
            candidato_maior = _maior(ordenados[j], ordenados[indice_extremo], campo)
            if candidato_maior if reverso else not candidato_maior:
                indice_extremo = j
        ordenados[i], ordenados[indice_extremo] = ordenados[indice_extremo], ordenados[i]
    return ordenados


def selecao_top(pedidos, quantidade=5, campo="prioridade"):
    """Seleciona os pedidos com os maiores valores do campo informado."""
    quantidade = max(0, int(quantidade))
    return ordenacao_por_selecao(pedidos, campo=campo, reverso=True)[:quantidade]


def criar_fila_entregas(pedidos):
    """Representa a fila de entregas em ordem FIFO."""
    fila = deque()
    for pedido in pedidos:
        if str(pedido["tipo"]).casefold() == "delivery" and pedido["status"] not in ("Fechado", "Cancelado", "Entregue"):
            fila.append(pedido)
    return fila


def nivel_prioridade(nome):
    return PRIORIDADES.get(str(nome).strip().title(), 2)


def _maior(primeiro, segundo, campo):
    primeiro_valor = primeiro[campo] if hasattr(primeiro, "__getitem__") and campo in primeiro.keys() else getattr(primeiro, campo, 0)
    segundo_valor = segundo[campo] if hasattr(segundo, "__getitem__") and campo in segundo.keys() else getattr(segundo, campo, 0)
    return int(primeiro_valor or 0) > int(segundo_valor or 0)
