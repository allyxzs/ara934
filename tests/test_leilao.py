"""Testes do ARA 934 — núcleo, demo/grafico determinísticos e servidor."""

import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from leilao.core import demo, grafico_svg, leiloar, pontuacao, validar_parametros  # noqa: E402
from leilao.server import criar_servidor  # noqa: E402


def agente(nome="A", custo=500.0, prazo=5, qualidade=80, agressividade=0.5):
    return {"nome": nome, "custo_base": custo, "prazo_dias": prazo,
            "qualidade": qualidade, "agressividade": agressividade}


def entrada(agentes, formato="segundo_preco", teto=2000.0, parametros=None):
    e = {"agentes": agentes,
         "tarefas": [{"id": "lote-t", "titulo": "Tarefa fictícia",
                      "teto": teto, "formato": formato}]}
    if parametros:
        e["parametros"] = parametros
    return e


class TestPontuacao(unittest.TestCase):
    def test_formula_documentada(self):
        p = validar_parametros(None)
        # 1000 + 40*5 - 30*(80/10) = 1000 + 200 - 240
        self.assertEqual(pontuacao(1000.0, agente(), p), 960.0)

    def test_parametros_configuraveis(self):
        p = validar_parametros({"penalidade_prazo": 0, "bonus_qualidade": 0})
        self.assertEqual(pontuacao(1000.0, agente(), p), 1000.0)


class TestIngles(unittest.TestCase):
    def test_rodadas_descem_do_teto_e_vencedor_sustenta(self):
        r = leiloar(entrada([agente("Barato", 400), agente("Caro", 900)],
                            formato="ingles", teto=1000.0))
        lote = r["lotes"][0]
        precos = [rod["preco_referencia"] for rod in lote["rodadas"]]
        self.assertEqual(precos[0], 1000.0)
        self.assertTrue(all(a > b for a, b in zip(precos, precos[1:])))
        self.assertTrue(lote["alocado"])
        self.assertEqual(lote["vencedor"], "Barato")
        self.assertEqual(lote["preco_final"], precos[-1])
        self.assertGreaterEqual(lote["preco_final"], 400 * 1.05)
        self.assertEqual(lote["economia_vs_teto"], 1000.0 - lote["preco_final"])

    def test_sem_alocacao_quando_pisos_acima_do_teto(self):
        lote = leiloar(entrada([agente("Caro", 900)], formato="ingles",
                               teto=500.0))["lotes"][0]
        self.assertFalse(lote["alocado"])
        self.assertIsNone(lote["vencedor"])
        self.assertIn("sem alocação", lote["motivo"])


class TestHolandes(unittest.TestCase):
    def test_primeiro_aceite_vence_pelo_preco_do_relogio(self):
        lote = leiloar(entrada(
            [agente("Paciente", 800, agressividade=0.1),
             agente("Apressado", 500, agressividade=0.9)],
            formato="holandes", teto=1000.0))["lotes"][0]
        self.assertTrue(lote["alocado"])
        self.assertEqual(lote["vencedor"], "Apressado")
        relogios = [rod["relogio"] for rod in lote["rodadas"]]
        self.assertEqual(relogios[0], 250.0)  # piso_pct 0.25 do teto
        self.assertEqual(lote["preco_final"], relogios[-1])
        aceitacao = 500 * (1 + 0.05 + 0.1 * 0.30)
        self.assertGreaterEqual(lote["preco_final"], aceitacao)
        self.assertLess(relogios[-2], aceitacao)

    def test_sem_aceite_ate_o_teto(self):
        lote = leiloar(entrada([agente("Caro", 2000)], formato="holandes",
                               teto=1000.0))["lotes"][0]
        self.assertFalse(lote["alocado"])
        self.assertIn("ninguém aceitou", lote["motivo"])
        self.assertEqual(lote["rodadas"][-1]["relogio"], 1000.0)


class TestSegundoPreco(unittest.TestCase):
    def test_vencedor_recebe_o_segundo_menor_lance(self):
        # mesmo prazo/qualidade: ordem de pontuação = ordem de lance
        lote = leiloar(entrada([
            agente("Um", 400, agressividade=1.0),    # lance 420
            agente("Dois", 600, agressividade=1.0),  # lance 630
            agente("Três", 800, agressividade=1.0),  # lance 840
        ]))["lotes"][0]
        self.assertEqual(lote["vencedor"], "Um")
        self.assertEqual(lote["preco_final"], 630.0)

    def test_um_so_lance_recebe_o_proprio(self):
        lote = leiloar(entrada([agente("Solo", 400, agressividade=1.0)]))["lotes"][0]
        self.assertEqual(lote["vencedor"], "Solo")
        self.assertEqual(lote["preco_final"], 420.0)

    def test_teto_elimina_lances_acima_dele(self):
        lote = leiloar(entrada([
            agente("Dentro", 400, agressividade=1.0),
            agente("Fora", 5000, agressividade=1.0),
        ], teto=1000.0))["lotes"][0]
        status = {l["agente"]: l["status"] for l in lote["lances"]}
        self.assertEqual(status["Fora"], "eliminado_acima_do_teto")
        self.assertEqual(lote["vencedor"], "Dentro")

    def test_todos_acima_do_teto_sem_alocacao(self):
        lote = leiloar(entrada([agente("Caro", 5000)], teto=1000.0))["lotes"][0]
        self.assertFalse(lote["alocado"])
        self.assertIn("acima do teto", lote["motivo"])

    def test_qualidade_pode_vencer_preco_menor(self):
        lote = leiloar(entrada([
            agente("Barato e Lento", 500, prazo=10, qualidade=50, agressividade=0.8),
            agente("Caro e Caprichoso", 640, prazo=2, qualidade=97, agressividade=0.5),
        ], teto=1500.0))["lotes"][0]
        lances = {l["agente"]: l["lance"] for l in lote["lances"]}
        self.assertLess(lances["Barato e Lento"], lances["Caro e Caprichoso"])
        self.assertEqual(lote["vencedor"], "Caro e Caprichoso")


class TestValidacoes(unittest.TestCase):
    def test_formato_invalido(self):
        with self.assertRaisesRegex(ValueError, "formato inválido"):
            leiloar(entrada([agente()], formato="secreto"))

    def test_qualidade_fora_da_faixa(self):
        with self.assertRaisesRegex(ValueError, "qualidade"):
            leiloar(entrada([agente(qualidade=101)]))

    def test_agressividade_fora_da_faixa(self):
        with self.assertRaisesRegex(ValueError, "agressividade"):
            leiloar(entrada([agente(agressividade=1.5)]))

    def test_teto_nao_positivo(self):
        with self.assertRaisesRegex(ValueError, "teto"):
            leiloar(entrada([agente()], teto=0))

    def test_sem_agentes(self):
        with self.assertRaisesRegex(ValueError, "agentes"):
            leiloar({"agentes": [], "tarefas": [
                {"id": "x", "titulo": "X", "teto": 10, "formato": "ingles"}]})

    def test_sem_tarefas_e_nomes_repetidos(self):
        with self.assertRaisesRegex(ValueError, "tarefas"):
            leiloar({"agentes": [agente()], "tarefas": []})
        with self.assertRaisesRegex(ValueError, "repetido"):
            leiloar(entrada([agente("A"), agente("A")]))

    def test_parametro_desconhecido(self):
        with self.assertRaisesRegex(ValueError, "desconhecidos"):
            leiloar(entrada([agente()], parametros={"sorte": 1}))


class TestDemoEGrafico(unittest.TestCase):
    def test_demo_deterministica_e_rotulada(self):
        self.assertEqual(demo(), demo())
        d = demo()
        self.assertTrue(d["simulacao"])
        self.assertIn("SIMULAÇÃO", d["aviso"])
        self.assertEqual([l["formato"] for l in d["lotes"]],
                         ["ingles", "holandes", "segundo_preco"])
        self.assertEqual(d["resumo"]["alocados"], 3)

    def test_demo_qualidade_vence_no_segundo_preco(self):
        lote = demo()["lotes"][2]
        self.assertEqual(lote["vencedor"], "Casa Prisma")
        menor_lance = min(l["lance"] for l in lote["lances"])
        lance_vencedor = next(l["lance"] for l in lote["lances"]
                              if l["agente"] == "Casa Prisma")
        self.assertGreater(lance_vencedor, menor_lance)
        self.assertEqual(lote["preco_final"], 683.55)  # segundo menor lance

    def test_grafico_deterministico(self):
        svg = grafico_svg()
        self.assertEqual(svg, grafico_svg())
        self.assertIn("SIMULAÇÃO", svg)
        self.assertIn("Casa Prisma", svg)

    def test_exemplo_bate_com_a_demo(self):
        caminho = os.path.join(os.path.dirname(__file__), "..", "exemplo", "leilao.json")
        with open(caminho, encoding="utf-8") as f:
            r = leiloar(json.load(f))
        self.assertEqual(r["lotes"], demo()["lotes"])


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _pedir(self, rota, dados=None, metodo=None):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{rota}",
            data=json.dumps(dados).encode() if dados is not None else None,
            headers={"Content-Type": "application/json"},
            method=metodo or ("POST" if dados is not None else "GET"),
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, resp.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._pedir("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara934", "porta": 9340})

    def test_demo_e_pagina(self):
        status, corpo = self._pedir("/api/demo")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(corpo)["simulacao"])
        status, corpo = self._pedir("/")
        self.assertEqual(status, 200)
        self.assertIn("Salão de Leilões", corpo)
        self.assertIn("SIMULAÇÃO", corpo)
        self.assertIn("placa", corpo.lower())

    def test_post_leiloar(self):
        status, corpo = self._pedir("/api/leiloar", entrada([agente("A", 400)]))
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo)["lotes"][0]["vencedor"], "A")

    def test_post_invalido_400(self):
        status, corpo = self._pedir("/api/leiloar", {"agentes": [], "tarefas": []})
        self.assertEqual(status, 400)
        self.assertIn("erro", json.loads(corpo))

    def test_404_e_405(self):
        self.assertEqual(self._pedir("/nada")[0], 404)
        self.assertEqual(self._pedir("/api/leiloar", metodo="PUT")[0], 405)


if __name__ == "__main__":
    unittest.main()
