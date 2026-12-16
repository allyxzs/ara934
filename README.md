# ARA 934 — Leilões de Agentes

![demo do salão de leilão: o martelo bate e a placa 2 se levanta](assets/demo.gif)

![logo do ARA 934](assets/logo.svg)

> **Tarefas disputadas e alocadas por leilão inteligente** — num salão de
> madeira escura e veludo, com martelo, placas numeradas e quadro de lotes.

> ⚠️ **SIMULAÇÃO — modelo de brinquedo.** Agentes, tarefas e lances são
> fictícios. Este agente **não aloca tarefas reais, não contrata ninguém e
> não movimenta dinheiro**. Ele só simula, de forma determinística, como
> três formatos clássicos de leilão reverso alocariam tarefas entre agentes
> imaginários.

## O que faz

Cada agente fictício tem `custo_base` (R$), `prazo_dias`, `qualidade`
(0–100) e `agressividade` (0–1). Cada tarefa tem `id`, `titulo`, `teto`
(orçamento máximo) e `formato`. Quem vence não é necessariamente quem cobra
menos: a **pontuação efetiva** (menor vence) mistura preço, prazo e qualidade:

```
pontuacao = lance + penalidade_prazo * prazo_dias
                  - bonus_qualidade * (qualidade / 10)
```

com padrões `penalidade_prazo = 40` e `bonus_qualidade = 30`, configuráveis
no JSON de entrada. Os três formatos, todos determinísticos (sem
aleatoriedade):

1. **`ingles`** (reverso aberto) — o preço de referência começa no teto e
   desce em passos fixos (`passo_pct` do teto, padrão 2,5%); em cada rodada,
   quem sustenta o preço (piso = `custo_base × (1 + margem_minima)`) registra
   lance; para quando ninguém cobre o próximo preço. Vence a menor pontuação
   entre quem sustentou a última rodada, pelo preço dela.
2. **`holandes`** — um relógio sobe de `piso_pct × teto` (padrão 25%) até o
   teto em passos fixos; cada agente aceita quando o relógio atinge seu preço
   de aceitação (`custo_base × (1 + margem_minima + (1 − agressividade) × 0,30)`);
   o primeiro aceite vence pelo preço do relógio. Se ninguém aceita até o
   teto, o lote fica **sem alocação**.
3. **`segundo_preco`** (selado) — cada agente lança uma vez
   (`custo_base × (1 + margem_minima + (1 − agressividade) × 0,35)`);
   lances acima do teto são eliminados; a menor pontuação vence e recebe o
   **segundo menor lance** válido (se só houver um, recebe o próprio).

Cada lote devolve formato, lances/rodadas registrados, vencedor (ou sem
alocação + motivo), preço final, pontuação e economia vs teto.

## Demo (saída real, conferida)

`./bin/ara934 demo` — três lotes fictícios, um por formato, data de
referência fixa 2026-12-16. Repare no lote-03: a Casa Prisma vence **pela
qualidade**, sem ter o menor preço, e recebe o segundo menor lance.

```text
ARA 934 — Leilões de Agentes (salão com martelo e placas)
SIMULAÇÃO — modelo de brinquedo: agentes, tarefas e lances são fictícios; não aloca tarefas reais nem movimenta dinheiro.
data de referência: 2026-12-16
parâmetros: penalidade_prazo=40.0 bonus_qualidade=30.0 margem_minima=0.05 passo_pct=0.025 piso_pct=0.25
placas:
  placa 1: Vetor Veloz custo_base=R$ 620,00 prazo=6d qualidade=72 agressividade=0.85 piso=R$ 651,00
  placa 2: Casa Prisma custo_base=R$ 640,00 prazo=3d qualidade=94 agressividade=0.55 piso=R$ 672,00
  placa 3: Oficina Lume custo_base=R$ 560,00 prazo=9d qualidade=65 agressividade=0.7 piso=R$ 588,00
  placa 4: Tropa Calma custo_base=R$ 780,00 prazo=4d qualidade=88 agressividade=0.3 piso=R$ 819,00

[lote-01] Revisar o catálogo fictício — formato ingles, teto R$ 1.200,00
  rodadas registradas: 21
  lance Oficina Lume: R$ 600,00 pontuação 765.00 (valido)
  vencedor: Oficina Lume · preço final R$ 600,00 · pontuação 765.00 · economia vs teto R$ 600,00

[lote-02] Mapear o arquivo de brinquedo — formato holandes, teto R$ 1.000,00
  rodadas registradas: 17
  lance Vetor Veloz: R$ 678,90 pontuação 702.90 (aguardava)
  lance Casa Prisma: R$ 758,40 pontuação 596.40 (aguardava)
  lance Oficina Lume: R$ 638,40 pontuação 803.40 (aceitou)
  lance Tropa Calma: R$ 982,80 pontuação 878.80 (aguardava)
  vencedor: Oficina Lume · preço final R$ 650,00 · pontuação 815.00 · economia vs teto R$ 350,00

[lote-03] Desenhar o mapa da sala imaginária — formato segundo_preco, teto R$ 1.100,00
  lance Vetor Veloz: R$ 683,55 pontuação 707.55 (valido)
  lance Casa Prisma: R$ 772,80 pontuação 610.80 (valido)
  lance Oficina Lume: R$ 646,80 pontuação 811.80 (valido)
  lance Tropa Calma: R$ 1.010,10 pontuação 906.10 (valido)
  vencedor: Casa Prisma · preço final R$ 683,55 · pontuação 610.80 · economia vs teto R$ 416,45

resumo: 3/3 lotes alocados · total R$ 1.933,55 · economia R$ 1.366,45
```

(No holandês, os "lances" listados são os preços de aceitação de cada
placa; o preço final é o do relógio no primeiro aceite.)

![salão de leilão com quadro de lotes, martelo e placas numeradas](assets/print.png)

![gráfico preço final × teto por lote](assets/grafico.svg)

## Como rodar

Só Python 3 (biblioteca padrão, zero dependências), tudo local e offline:

```bash
./bin/ara934 demo                          # três lotes fictícios (simulação)
./bin/ara934 leiloar exemplo/leilao.json   # seu JSON com agentes + tarefas
./bin/ara934 grafico assets/grafico.svg    # SVG preço final × teto da demo
./bin/ara934 serve                         # salão web em http://127.0.0.1:9340
./bin/ara934 --version
./bin/ara934 --help
```

Ou pelos atalhos do `Makefile`: `make demo`, `make serve`, `make grafico`,
`make test`, `make check`.

O arquivo de entrada (veja `exemplo/leilao.json`) tem `agentes`, `tarefas`
e, opcionalmente, `parametros` (`penalidade_prazo`, `bonus_qualidade`,
`margem_minima`, `passo_pct`, `piso_pct`). Entradas inválidas — formato
desconhecido, qualidade fora de 0–100, agressividade fora de 0–1, teto ≤ 0,
sem agentes/tarefas, nomes repetidos — falham com erro claro.

No salão web dá para trocar o formato, o teto e os agentes (presets ou JSON
editável) e "bater o martelo": a placa vencedora se levanta e os lances,
o vencedor e o preço final aparecem no pupitre — sempre com o selo
**simulação / modelo de brinquedo** à vista.

## API local

Servidor só em `127.0.0.1:9340` (`http.server` da stdlib), sem rede externa:

| Rota | Resposta |
| --- | --- |
| `GET /` | salão de leilão (HTML/CSS/JS embutidos, sem CDN) |
| `GET /api/health` | `{"ok": true, "agente": "ara934", "porta": 9340}` |
| `GET /api/demo` | resultado completo da demo (JSON, `simulacao: true`) |
| `POST /api/leiloar` | JSON `{agentes, tarefas, parametros?}` → resultado; `400` em erro |

Rotas desconhecidas respondem `404` e métodos não suportados, `405`.

## Testes

```bash
python3 -m unittest discover -s tests -v   # ou: make test
make check                                 # testes + grafico byte a byte + demo + exemplo
```

27 testes cobrem os três formatos (rodadas descendentes do inglês, primeiro
aceite e sem-aceite do holandês, segundo preço pagando o segundo lance, teto
eliminando lances, qualidade vencendo preço, lote sem alocação), as
validações, a demo e o gráfico determinísticos e o servidor
(health/demo/POST/página/404/405).

## Privacidade

Local e privado por construção: roda só na sua máquina, escuta apenas em
`127.0.0.1`, não faz nenhuma chamada de rede externa, não tem telemetria e
não guarda nada. Os dados que você digitar no salão web ou no JSON ficam no
processo e somem ao fechar.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja `LICENSE`.
