"""Núcleo do ARA 934 — leilão reverso SIMULADO de tarefas entre agentes fictícios.

Modelo de brinquedo, 100% determinístico (sem aleatoriedade): nenhum lance
real é feito, nenhuma tarefa real é alocada e nenhum dinheiro se move.

Pontuação efetiva (menor vence)::

    pontuacao = lance + penalidade_prazo * prazo_dias
                      - bonus_qualidade * (qualidade / 10)

Formatos:
- ``ingles``       reverso aberto: o preço de referência desce do teto em
                   passos fixos; em cada rodada, quem sustenta o preço
                   (piso <= preço) registra lance; para quando ninguém
                   cobre o próximo preço. Vence a menor pontuação entre
                   quem sustentou a última rodada, pelo preço dela.
- ``holandes``     relógio sobe do piso ao teto em passos fixos; cada agente
                   aceita quando o relógio atinge seu preço de aceitação;
                   o primeiro aceite vence pelo preço do relógio.
- ``segundo_preco`` selado: cada agente lança uma vez; menor pontuação
                   vence e recebe o segundo menor lance válido (se só houver
                   um lance válido, recebe o próprio). Lances acima do teto
                   são eliminados.
"""

from __future__ import annotations

import html
import math

AVISO = (
    "SIMULAÇÃO — modelo de brinquedo: agentes, tarefas e lances são fictícios; "
    "não aloca tarefas reais nem movimenta dinheiro."
)
DATA_REFERENCIA = "2026-12-16"
FORMATOS = ("ingles", "holandes", "segundo_preco")

PARAMETROS_PADRAO = {
    "penalidade_prazo": 40.0,   # R$ somados por dia de prazo
    "bonus_qualidade": 30.0,    # R$ subtraídos por cada 10 pontos de qualidade
    "margem_minima": 0.05,      # piso do agente = custo_base * (1 + margem_minima)
    "passo_pct": 0.025,         # passo das rodadas/relógio, fração do teto
    "piso_pct": 0.25,           # relógio holandês começa em piso_pct * teto
}

AGENTES_DEMO = [
    {"nome": "Vetor Veloz", "custo_base": 620.0, "prazo_dias": 6,
     "qualidade": 72, "agressividade": 0.85},
    {"nome": "Casa Prisma", "custo_base": 640.0, "prazo_dias": 3,
     "qualidade": 94, "agressividade": 0.55},
    {"nome": "Oficina Lume", "custo_base": 560.0, "prazo_dias": 9,
     "qualidade": 65, "agressividade": 0.70},
    {"nome": "Tropa Calma", "custo_base": 780.0, "prazo_dias": 4,
     "qualidade": 88, "agressividade": 0.30},
]

TAREFAS_DEMO = [
    {"id": "lote-01", "titulo": "Revisar o catálogo fictício",
     "teto": 1200.0, "formato": "ingles"},
    {"id": "lote-02", "titulo": "Mapear o arquivo de brinquedo",
     "teto": 1000.0, "formato": "holandes"},
    {"id": "lote-03", "titulo": "Desenhar o mapa da sala imaginária",
     "teto": 1100.0, "formato": "segundo_preco"},
]


def _numero(valor, campo: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{campo} precisa ser um número")
    valor = float(valor)
    if not math.isfinite(valor):
        raise ValueError(f"{campo} precisa ser finito")
    return valor


def _texto(valor, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{campo} precisa ser um texto não vazio")
    return valor.strip()


def validar_parametros(brutos) -> dict:
    if brutos is None:
        brutos = {}
    if not isinstance(brutos, dict):
        raise ValueError("parametros precisa ser um objeto JSON")
    desconhecidos = set(brutos) - set(PARAMETROS_PADRAO)
    if desconhecidos:
        raise ValueError(f"parâmetros desconhecidos: {sorted(desconhecidos)}")
    p = dict(PARAMETROS_PADRAO)
    for chave, valor in brutos.items():
        p[chave] = _numero(valor, f"parametros.{chave}")
    if p["penalidade_prazo"] < 0:
        raise ValueError("parametros.penalidade_prazo não pode ser negativa")
    if p["bonus_qualidade"] < 0:
        raise ValueError("parametros.bonus_qualidade não pode ser negativo")
    if not 0 <= p["margem_minima"] <= 2:
        raise ValueError("parametros.margem_minima precisa estar entre 0 e 2")
    if not 0 < p["passo_pct"] <= 0.5:
        raise ValueError("parametros.passo_pct precisa estar entre 0 (exclusive) e 0.5")
    if not 0 <= p["piso_pct"] < 1:
        raise ValueError("parametros.piso_pct precisa estar entre 0 e 1 (exclusive)")
    return p


def validar_agentes(brutos) -> list[dict]:
    if not isinstance(brutos, list) or not brutos:
        raise ValueError("agentes precisa ser uma lista com ao menos um agente")
    agentes, nomes = [], set()
    for i, bruto in enumerate(brutos):
        if not isinstance(bruto, dict):
            raise ValueError(f"agentes[{i}] precisa ser um objeto")
        nome = _texto(bruto.get("nome"), f"agentes[{i}].nome")
        if nome in nomes:
            raise ValueError(f"nome de agente repetido: {nome}")
        nomes.add(nome)
        custo = _numero(bruto.get("custo_base"), f"{nome}.custo_base")
        if custo <= 0:
            raise ValueError(f"{nome}.custo_base precisa ser maior que zero")
        prazo = _numero(bruto.get("prazo_dias"), f"{nome}.prazo_dias")
        if prazo < 0:
            raise ValueError(f"{nome}.prazo_dias não pode ser negativo")
        qualidade = _numero(bruto.get("qualidade"), f"{nome}.qualidade")
        if not 0 <= qualidade <= 100:
            raise ValueError(f"{nome}.qualidade precisa estar entre 0 e 100")
        agressividade = _numero(bruto.get("agressividade"), f"{nome}.agressividade")
        if not 0 <= agressividade <= 1:
            raise ValueError(f"{nome}.agressividade precisa estar entre 0 e 1")
        agentes.append({
            "nome": nome, "custo_base": custo, "prazo_dias": prazo,
            "qualidade": qualidade, "agressividade": agressividade,
        })
    return agentes


def validar_tarefas(brutos) -> list[dict]:
    if not isinstance(brutos, list) or not brutos:
        raise ValueError("tarefas precisa ser uma lista com ao menos uma tarefa")
    tarefas, ids = [], set()
    for i, bruto in enumerate(brutos):
        if not isinstance(bruto, dict):
            raise ValueError(f"tarefas[{i}] precisa ser um objeto")
        tid = _texto(bruto.get("id"), f"tarefas[{i}].id")
        if tid in ids:
            raise ValueError(f"id de tarefa repetido: {tid}")
        ids.add(tid)
        titulo = _texto(bruto.get("titulo"), f"{tid}.titulo")
        teto = _numero(bruto.get("teto"), f"{tid}.teto")
        if teto <= 0:
            raise ValueError(f"{tid}.teto precisa ser maior que zero")
        formato = bruto.get("formato")
        if formato not in FORMATOS:
            raise ValueError(
                f"{tid}.formato inválido: {formato!r} "
                f"(use um de: {', '.join(FORMATOS)})"
            )
        tarefas.append({"id": tid, "titulo": titulo, "teto": teto, "formato": formato})
    return tarefas


def pontuacao(lance: float, agente: dict, p: dict) -> float:
    """Menor pontuação vence (preço + prazo penalizado − qualidade premiada)."""
    return round(
        lance
        + p["penalidade_prazo"] * agente["prazo_dias"]
        - p["bonus_qualidade"] * (agente["qualidade"] / 10.0),
        2,
    )


def piso_agente(agente: dict, p: dict) -> float:
    return round(agente["custo_base"] * (1 + p["margem_minima"]), 2)


def _lance(agente: dict, valor: float, p: dict, status: str = "valido") -> dict:
    valor = round(valor, 2)
    return {
        "agente": agente["nome"], "lance": valor,
        "pontuacao": pontuacao(valor, agente, p), "status": status,
    }


def _ordenar(lances: list[dict]) -> list[dict]:
    return sorted(lances, key=lambda l: (l["pontuacao"], l["lance"], l["agente"]))


def _resultado(tarefa: dict, p: dict, lances, rodadas,
               vencedor=None, preco_final=None, pont=None, motivo=None) -> dict:
    alocado = vencedor is not None
    return {
        "tarefa": tarefa["id"], "titulo": tarefa["titulo"],
        "formato": tarefa["formato"], "teto": round(tarefa["teto"], 2),
        "alocado": alocado, "vencedor": vencedor,
        "preco_final": round(preco_final, 2) if alocado else None,
        "pontuacao": pont if alocado else None,
        "economia_vs_teto": round(tarefa["teto"] - preco_final, 2) if alocado else 0.0,
        "motivo": motivo,
        "lances": lances, "rodadas": rodadas,
    }


def _ingles(tarefa: dict, agentes: list[dict], p: dict) -> dict:
    teto, passo = tarefa["teto"], round(tarefa["teto"] * p["passo_pct"], 2)
    if passo <= 0:
        raise ValueError("passo do leilão inglês ficou zero; aumente passo_pct ou o teto")
    rodadas, ultima = [], []
    preco, numero = round(teto, 2), 1
    while preco > 0:
        sustentam = [a for a in agentes if piso_agente(a, p) <= preco + 1e-9]
        if not sustentam:
            break
        ultima = [_lance(a, preco, p) for a in sustentam]
        rodadas.append({
            "rodada": numero, "preco_referencia": preco,
            "lances": [dict(l) for l in ultima],
            "desistiram": [a["nome"] for a in agentes if a not in sustentam],
        })
        preco = round(preco - passo, 2)
        numero += 1
    if not rodadas:
        lances = [_lance(a, piso_agente(a, p), p, "acima_do_teto") for a in agentes]
        return _resultado(
            tarefa, p, lances, rodadas,
            motivo="sem alocação: o piso de todos os agentes está acima do teto",
        )
    vencedor = _ordenar(ultima)[0]
    preco_final = rodadas[-1]["preco_referencia"]
    return _resultado(
        tarefa, p, ultima, rodadas, vencedor["agente"], preco_final,
        vencedor["pontuacao"],
    )


def _holandes(tarefa: dict, agentes: list[dict], p: dict) -> dict:
    teto = round(tarefa["teto"], 2)
    passo = round(tarefa["teto"] * p["passo_pct"], 2)
    if passo <= 0:
        raise ValueError("passo do relógio holandês ficou zero; aumente passo_pct ou o teto")
    aceitacao = {
        a["nome"]: round(
            a["custo_base"] * (1 + p["margem_minima"] + (1 - a["agressividade"]) * 0.30), 2
        )
        for a in agentes
    }
    rodadas, preco, numero = [], round(tarefa["teto"] * p["piso_pct"], 2), 1
    while True:
        preco = min(preco, teto)
        aceites = [a for a in agentes if aceitacao[a["nome"]] <= preco + 1e-9]
        rodadas.append({
            "rodada": numero, "relogio": preco,
            "aceites": [a["nome"] for a in aceites],
        })
        if aceites:
            lances = [_lance(a, preco, p) for a in aceites]
            vencedor = _ordenar(lances)[0]
            todos = [
                _lance(a, aceitacao[a["nome"]], p,
                       "aceitou" if a in aceites else "aguardava")
                for a in agentes
            ]
            return _resultado(
                tarefa, p, todos, rodadas, vencedor["agente"], preco,
                vencedor["pontuacao"],
            )
        if preco >= teto:
            break
        preco = round(preco + passo, 2)
        numero += 1
    lances = [_lance(a, aceitacao[a["nome"]], p, "nao_aceitou") for a in agentes]
    return _resultado(
        tarefa, p, lances, rodadas,
        motivo="sem alocação: ninguém aceitou até o relógio atingir o teto",
    )


def _segundo_preco(tarefa: dict, agentes: list[dict], p: dict) -> dict:
    lances = []
    for a in agentes:
        margem = p["margem_minima"] + (1 - a["agressividade"]) * 0.35
        valor = round(a["custo_base"] * (1 + margem), 2)
        status = "valido" if valor <= tarefa["teto"] + 1e-9 else "eliminado_acima_do_teto"
        lances.append(_lance(a, valor, p, status))
    validos = [l for l in lances if l["status"] == "valido"]
    if not validos:
        return _resultado(
            tarefa, p, lances, [],
            motivo="sem alocação: todos os lances selados ficaram acima do teto",
        )
    vencedor = _ordenar(validos)[0]
    valores = sorted(l["lance"] for l in validos)
    preco_final = valores[1] if len(valores) > 1 else valores[0]
    return _resultado(
        tarefa, p, lances, [], vencedor["agente"], preco_final, vencedor["pontuacao"]
    )


_FORMATOS_IMPL = {"ingles": _ingles, "holandes": _holandes, "segundo_preco": _segundo_preco}


def leiloar(entrada) -> dict:
    """Roda a simulação a partir de {agentes, tarefas, parametros?}."""
    if not isinstance(entrada, dict):
        raise ValueError("a entrada precisa ser um objeto JSON com agentes e tarefas")
    p = validar_parametros(entrada.get("parametros"))
    agentes = validar_agentes(entrada.get("agentes"))
    tarefas = validar_tarefas(entrada.get("tarefas"))
    lotes = [_FORMATOS_IMPL[t["formato"]](t, agentes, p) for t in tarefas]
    alocados = [l for l in lotes if l["alocado"]]
    return {
        "simulacao": True, "aviso": AVISO, "data_referencia": DATA_REFERENCIA,
        "parametros": p,
        "agentes": [
            {**a, "placa": i + 1, "piso": piso_agente(a, p)}
            for i, a in enumerate(agentes)
        ],
        "lotes": lotes,
        "resumo": {
            "lotes": len(lotes), "alocados": len(alocados),
            "sem_alocacao": len(lotes) - len(alocados),
            "total_precos_finais": round(sum(l["preco_final"] for l in alocados), 2),
            "economia_total_vs_teto": round(
                sum(l["economia_vs_teto"] for l in alocados), 2
            ),
        },
    }


def demo() -> dict:
    """Três lotes fictícios, um por formato, sempre iguais."""
    return leiloar({"agentes": AGENTES_DEMO, "tarefas": TAREFAS_DEMO})


def grafico_svg(resultado: dict | None = None) -> str:
    """Barras determinísticas: preço final (veludo) vs teto (madeira) por lote."""
    r = resultado or demo()
    lotes = r["lotes"]
    largura, altura = 880, 120 + 92 * len(lotes)
    maior = max([l["teto"] for l in lotes] + [1.0])
    escala = 520.0 / maior
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#2b1a10"/>',
        '<rect x="18" y="18" width="844" height="{}" fill="#f3e5c8" '
        'stroke="#8a5a2b" stroke-width="6"/>'.format(altura - 36),
        '<text x="44" y="58" font-family="Georgia,serif" font-size="25" '
        'font-weight="bold" fill="#3a2110">Quadro de lotes — preço final × teto</text>',
        '<text x="44" y="84" font-family="Georgia,serif" font-size="14" '
        'fill="#7a1f2b">SIMULAÇÃO · modelo de brinquedo · '
        f'{html.escape(r["data_referencia"])}</text>',
    ]
    y = 112
    for lote in lotes:
        rotulo = html.escape(f'{lote["tarefa"]} · {lote["formato"]}')
        vencedor = html.escape(lote["vencedor"] or "sem alocação")
        partes.append(
            f'<text x="44" y="{y + 16}" font-family="Georgia,serif" font-size="15" '
            f'fill="#3a2110">{rotulo} — {vencedor}</text>'
        )
        largura_teto = lote["teto"] * escala
        partes.append(
            f'<rect x="44" y="{y + 26}" width="{largura_teto:.1f}" height="16" '
            'fill="#8a5a2b"/>'
            f'<text x="{52 + largura_teto:.1f}" y="{y + 39}" '
            'font-family="Georgia,serif" font-size="13" fill="#3a2110">'
            f'teto R$ {lote["teto"]:.2f}</text>'
        )
        if lote["alocado"]:
            largura_preco = lote["preco_final"] * escala
            partes.append(
                f'<rect x="44" y="{y + 48}" width="{largura_preco:.1f}" height="16" '
                'fill="#7a1f2b"/>'
                f'<text x="{52 + largura_preco:.1f}" y="{y + 61}" '
                'font-family="Georgia,serif" font-size="13" fill="#7a1f2b">'
                f'final R$ {lote["preco_final"]:.2f}</text>'
            )
        else:
            partes.append(
                f'<text x="44" y="{y + 61}" font-family="Georgia,serif" '
                'font-size="13" fill="#7a1f2b">sem alocação</text>'
            )
        y += 92
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
