import unittest

from algorithms import (
    busca_linear,
    busca_binaria_por_codigo,
    criar_fila_entregas,
    ordenacao_por_selecao,
    selecao_top,
)


PEDIDOS = [
    {"id": 10, "cliente_nome": "Ana Silva", "endereco_entrega": "Rua A", "tipo": "delivery", "status": "Aguardando", "prioridade": 2},
    {"id": 20, "cliente_nome": "Bruno Lima", "endereco_entrega": "Rua B", "tipo": "mesa", "status": "Aberto", "prioridade": 4},
    {"id": 30, "cliente_nome": "Carla Souza", "endereco_entrega": "Rua Centro", "tipo": "delivery", "status": "Aguardando", "prioridade": 3},
]


class AlgorithmsTest(unittest.TestCase):
    def test_busca_linear_por_codigo_cliente_e_endereco(self):
        self.assertEqual([p["id"] for p in busca_linear(PEDIDOS, "20")], [20])
        self.assertEqual([p["id"] for p in busca_linear(PEDIDOS, "ana")], [10])
        self.assertEqual([p["id"] for p in busca_linear(PEDIDOS, "centro")], [30])

    def test_busca_binaria_por_codigo(self):
        ordenados = sorted(PEDIDOS, key=lambda p: p["id"])
        self.assertEqual(busca_binaria_por_codigo(ordenados, "20")["cliente_nome"], "Bruno Lima")
        self.assertIsNone(busca_binaria_por_codigo(ordenados, "99"))

    def test_selecao_e_ordenacao_por_prioridade(self):
        ordenados = ordenacao_por_selecao(PEDIDOS)
        self.assertEqual([p["id"] for p in ordenados], [20, 30, 10])
        self.assertEqual([p["id"] for p in selecao_top(PEDIDOS, 2)], [20, 30])

    def test_fila_fifo_de_entregas(self):
        fila = criar_fila_entregas(PEDIDOS)
        self.assertEqual(fila.popleft()["id"], 10)
        self.assertEqual(fila.popleft()["id"], 30)


if __name__ == "__main__":
    unittest.main()
