"""Gera assets/print.png, assets/demo.gif e assets/logo.svg com PIL.

Desenho à mão do salão de leilão: madeira escura, cortina de veludo,
quadro de lotes, martelo do leiloeiro e placas numeradas.
O grafico.svg NÃO sai daqui: quem gera é o próprio código (`bin/ara934 grafico`).
"""

from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")

MADEIRA = (43, 26, 16)
MADEIRA_CLARA = (90, 58, 26)
VELUDO = (122, 31, 43)
VELUDO_ESCURO = (74, 13, 24)
CREME = (243, 229, 200)
OURO = (201, 162, 39)
TINTA = (58, 33, 16)


def fonte(nome: str, tamanho: int) -> ImageFont.FreeTypeFont:
    for base in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/liberation"):
        caminho = os.path.join(base, nome)
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


SERIF = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def martelo(angulo: float) -> Image.Image:
    """Martelo desenhado numa camada transparente, girado pelo ângulo dado."""
    camada = Image.new("RGBA", (340, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    d.rounded_rectangle([96, 26, 244, 84], 18, fill=(107, 68, 35, 255))
    d.rounded_rectangle([96, 26, 128, 84], 14, fill=OURO + (255,))
    d.rounded_rectangle([212, 26, 244, 84], 14, fill=OURO + (255,))
    d.rounded_rectangle([158, 74, 182, 226], 11, fill=(169, 116, 58, 255))
    return camada.rotate(angulo, resample=Image.BICUBIC, center=(170, 226))


def cena(angulo_martelo: float = -18, placa_levantada: int = 1,
         altura_placa: int = 34) -> Image.Image:
    img = Image.new("RGB", (1200, 760), MADEIRA)
    d = ImageDraw.Draw(img)
    # parede de tábuas de madeira escura
    for x in range(0, 1200, 92):
        tom = 8 if (x // 92) % 2 else 0
        d.rectangle([x, 0, x + 90, 760],
                    fill=(MADEIRA[0] + tom, MADEIRA[1] + tom // 2, MADEIRA[2]))
        d.line([x, 0, x, 760], fill=(24, 14, 8), width=3)
    # cortina de veludo com dobras e franja dourada
    for x in range(0, 1200, 46):
        cor = VELUDO if (x // 46) % 2 else VELUDO_ESCURO
        d.rectangle([x, 0, x + 46, 86], fill=cor)
        d.ellipse([x - 6, 62, x + 52, 112], fill=cor)
    d.rectangle([0, 104, 1200, 112], fill=OURO)

    d.text((600, 140), "Salão de Leilões de Agentes", font=fonte(SERIF, 44),
           fill=CREME, anchor="mm")
    d.text((600, 182), "ARA 934 · tarefas disputadas por leilão inteligente",
           font=fonte(SANS, 21), fill=(216, 185, 106), anchor="mm")
    # selo de simulação
    d.rounded_rectangle([414, 204, 786, 242], 19, fill=VELUDO, outline=OURO, width=3)
    d.text((600, 223), "SIMULAÇÃO · MODELO DE BRINQUEDO", font=fonte(SANS_B, 17),
           fill=(255, 233, 168), anchor="mm")

    # quadro de lotes emoldurado
    d.rectangle([64, 272, 700, 588], fill=MADEIRA_CLARA, outline=OURO, width=4)
    d.rectangle([84, 292, 680, 568], fill=CREME)
    d.text((382, 326), "Quadro de lotes", font=fonte(SERIF, 30), fill=TINTA, anchor="mm")
    d.line([120, 350, 644, 350], fill=(138, 90, 43), width=2)
    lotes = [
        ("lote-01", "inglês", "Oficina Lume", "R$ 600,00"),
        ("lote-02", "holandês", "Oficina Lume", "R$ 650,00"),
        ("lote-03", "segundo preço", "Casa Prisma", "R$ 683,55"),
    ]
    y = 392
    for lote, formato, vencedor, preco in lotes:
        d.text((116, y), lote, font=fonte(SANS_B, 21), fill=VELUDO, anchor="lm")
        d.text((228, y), formato, font=fonte(SANS, 20), fill=TINTA, anchor="lm")
        d.text((528, y), vencedor, font=fonte(SANS, 20), fill=TINTA, anchor="rm")
        d.text((652, y), preco, font=fonte(SANS_B, 20), fill=TINTA, anchor="rm")
        y += 52
        if y < 540:
            d.line([116, y - 26, 652, y - 26], fill=(180, 150, 105), width=1)
    d.text((382, 540), "placa 2 venceu pela qualidade, sem o menor preço",
           font=fonte(SANS, 18), fill=VELUDO, anchor="mm")

    # pupitre + base do martelo
    d.polygon([(760, 588), (1136, 588), (1096, 470), (800, 470)], fill=(74, 44, 18))
    d.rectangle([784, 446, 1112, 476], fill=MADEIRA_CLARA, outline=OURO, width=3)
    d.rounded_rectangle([846, 416, 1050, 448], 12, fill=(90, 58, 26), outline=OURO, width=2)
    camada = martelo(angulo_martelo)
    img.paste(camada, (778, 196), camada)
    d = ImageDraw.Draw(img)

    # placas numeradas dos agentes (uma levantada)
    nomes = ["Vetor", "Prisma", "Lume", "Calma"]
    for i, nome in enumerate(nomes):
        cx = 210 + i * 260
        sobe = altura_placa if i == placa_levantada else 0
        cy = 648 - sobe
        d.rectangle([cx - 5, cy + 40, cx + 5, 724], fill=MADEIRA_CLARA)
        cor = OURO if i == placa_levantada else (253, 246, 224)
        d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=cor,
                  outline=VELUDO if i == placa_levantada else MADEIRA_CLARA, width=6)
        d.text((cx, cy), str(i + 1), font=fonte(SERIF, 44), fill=TINTA, anchor="mm")
        d.text((cx, 742), nome, font=fonte(SANS_B, 18),
               fill=(255, 233, 168) if i == placa_levantada else (216, 185, 106),
               anchor="mm")
    return img


LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
  <rect width="240" height="240" rx="28" fill="#2b1a10"/>
  <rect x="0" y="0" width="240" height="34" fill="#7a1f2b"/>
  <rect x="0" y="34" width="240" height="5" fill="#c9a227"/>
  <g transform="rotate(-32 150 150)">
    <rect x="142" y="84" width="16" height="84" rx="8" fill="#a9743a"/>
    <rect x="102" y="48" width="96" height="40" rx="12" fill="#6b4423"/>
    <rect x="102" y="48" width="18" height="40" rx="9" fill="#c9a227"/>
    <rect x="180" y="48" width="18" height="40" rx="9" fill="#c9a227"/>
  </g>
  <rect x="34" y="196" width="96" height="12" rx="6" fill="#5a3a1a"/>
  <circle cx="66" cy="140" r="34" fill="#fdf6e0" stroke="#8a5a2b" stroke-width="6"/>
  <text x="66" y="154" text-anchor="middle" font-family="Georgia,serif"
        font-size="38" font-weight="bold" fill="#3a2110">2</text>
  <rect x="62" y="172" width="8" height="28" fill="#5a3a1a"/>
</svg>
"""


def main() -> None:
    os.makedirs(ASSETS, exist_ok=True)
    cena().save(os.path.join(ASSETS, "print.png"))

    quadros = []
    for passo in range(14):
        # martelo desce e bate; a placa 2 sobe no impacto e fica levantada
        fase = passo / 13
        angulo = -34 + 30 * math.sin(min(fase * 1.6, 1) * math.pi / 2) \
            if fase < 0.7 else -4 + 10 * math.sin((fase - 0.7) * math.pi * 3)
        altura = int(52 * max(0.0, min(1.0, (fase - 0.45) / 0.3)))
        quadros.append(cena(angulo, placa_levantada=1, altura_placa=altura))
    quadros[0].save(
        os.path.join(ASSETS, "demo.gif"), save_all=True,
        append_images=quadros[1:], duration=130, loop=0,
    )
    with open(os.path.join(ASSETS, "logo.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(LOGO_SVG)
    print("assets gerados: print.png, demo.gif, logo.svg")


if __name__ == "__main__":
    main()
