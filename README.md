# Sistema de Pedidos — Sabor Chique da Silva

Sistema web desenvolvido para o gerenciamento de pedidos de uma lanchonete. O projeto contempla pedidos de mesa, balcão e delivery, cadastro de clientes e cardápio, acompanhamento da cozinha e organização da fila de entregas.

## Integrantes

- Carlos Magno
- Igor Gabriel Martins Bueno
- Vinicius de Mattos Xavier
- Yago Felipe Macedo de Oliveira
- Pedro Augusto Vieira Cardoso

## Estruturas e algoritmos

- **Estruturas lineares:** listas Python, filas FIFO com `collections.deque` e registros obtidos em consultas SQLite.
- **Busca linear:** localiza pedidos pelo código, nome do cliente ou endereço.
- **Busca binária:** localiza pedidos por código em uma lista previamente ordenada.
- **Ordenação por seleção:** organiza os pedidos por prioridade, da maior para a menor.
- **Seleção:** recupera os pedidos mais prioritários para destaque.

## Funcionalidades

- Cadastro e consulta de pedidos;
- filtro por tipo, status, prioridade e termo de busca;
- fila automática de pedidos de delivery;
- organização da produção na cozinha;
- cadastro de clientes e cardápio;
- interface administrativa e página pública de delivery.

## Tecnologias

- Python 3;
- Flask;
- SQLite;
- HTML, CSS e JavaScript.

## Como executar

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Acesse `http://127.0.0.1:5000`.

## Testes

```bash
python -m unittest tests_algorithms.py
```

Os testes verificam busca linear, busca binária, ordenação por seleção, seleção dos pedidos prioritários e fila FIFO.

## Documentação acadêmica

O relatório do projeto está em [`documentacao/Projeto_Lanchonete.pdf`](documentacao/Projeto_Lanchonete.pdf) e inclui capturas da página inicial, do dashboard, das mesas, dos pedidos e do painel da cozinha.
