#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) com PIL.

Cena: a folha sobre a mesa de madeira, a lupa deslizando sobre o texto
enquanto o cinza do rodapé escurece de #9aa0a6 (2.64:1, reprova) até
#73777c (4.51:1, passa no AA) — valores reais da demo.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
LARG, ALT = 820, 460
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


def interpolar(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def cena(t: float) -> Image.Image:
    img = Image.new("RGB", (LARG, ALT), (132, 102, 74))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, LARG, 92):
        d.line([(x, 0), (x, ALT)], fill=(110, 84, 58), width=3)
    d.text((28, 16), "ARA 547 — Acessibilidade", font=fonte(SERIF_B, 26),
           fill=(255, 248, 236))
    d.text((28, 50), "lupa sobre a página · contraste WCAG ajustável",
           font=fonte(SANS, 15), fill=(243, 227, 200))
    # folha
    d.rounded_rectangle([48, 92, 560, 428], 4, fill=(255, 253, 244),
                        outline=(90, 70, 50), width=2)
    d.rectangle([228, 82, 380, 106], fill=(245, 230, 184))
    cinza = interpolar((154, 160, 166), (115, 119, 124), t)
    d.text((84, 122), "Padaria do Bairro", font=fonte(SERIF_B, 34), fill=(26, 26, 26))
    d.text((84, 172), "O pão sai do forno às seis da manhã.", font=fonte(SERIF, 18),
           fill=(26, 26, 26))
    d.text((84, 200), "Texto corrido pede 4.5:1 no AA.", font=fonte(SERIF, 18),
           fill=(26, 26, 26))
    d.rounded_rectangle([84, 240, 252, 284], 8, fill=(29, 111, 184))
    d.text((106, 251), "Fazer pedido", font=fonte(SANS_B, 17), fill=(255, 255, 255))
    d.line([(84, 330), (524, 330)], fill=(200, 200, 200), width=2)
    d.text((84, 344), "Encomendas pelo telefone da loja.", font=fonte(SANS, 17),
           fill=cinza)
    d.text((84, 372), "Rodapé pequeno é onde reprova.", font=fonte(SANS, 17),
           fill=cinza)
    # lupa deslizando sobre o rodapé
    cx = 190 + int(150 * t)
    cy = 356
    r = 78
    # trecho ampliado dentro da lente (recorte ampliado da própria cena)
    recorte = img.crop((cx - 42, cy - 42, cx + 42, cy + 42)).resize((2 * r, 2 * r),
                                                                     Image.LANCZOS)
    mascara = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(mascara).ellipse([0, 0, 2 * r, 2 * r], fill=255)
    img.paste(recorte, (cx - r, cy - r), mascara)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(cx + 52, cy + 52), (cx + 118, cy + 118)], fill=(90, 65, 40), width=26)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(58, 44, 28), width=13)
    d.ellipse([cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7],
              outline=(201, 162, 39), width=3)
    # painel medidor
    d.rounded_rectangle([584, 92, 792, 428], 6, fill=(247, 239, 219),
                        outline=(90, 70, 50), width=2)
    d.text((606, 110), "Contraste", font=fonte(SERIF_B, 21), fill=(40, 32, 22))
    razao = 2.64 + (4.51 - 2.64) * t
    cor = (198, 40, 40) if razao < 4.5 else (46, 125, 50)
    d.rounded_rectangle([606, 148, 770, 236], 8, fill=(255, 255, 255),
                        outline=(58, 44, 28), width=2)
    d.text((688, 166), f"{razao:.2f}:1", font=fonte(SANS_B, 36), fill=cor,
           anchor="ma")
    d.text((688, 210), "AA normal: " + ("✓ passa" if razao >= 4.5 else "✗ reprova"),
           font=fonte(SANS_B, 13), fill=cor, anchor="ma")
    d.rectangle([606, 258, 648, 292], fill=cinza, outline=(120, 120, 120))
    d.rectangle([656, 258, 698, 292], fill=(255, 255, 255), outline=(120, 120, 120))
    d.text((606, 302), "#9aa0a6 → #73777c", font=fonte(SANS, 14), fill=(70, 60, 45))
    d.text((606, 330), "correção mínima", font=fonte(SANS, 14), fill=(70, 60, 45))
    d.text((606, 352), "só escurecendo o texto", font=fonte(SANS, 14),
           fill=(70, 60, 45))
    d.text((606, 392), "local · 127.0.0.1:5470", font=fonte(SANS, 13),
           fill=(120, 100, 70))
    return img


def main():
    assets = RAIZ / "assets"
    assets.mkdir(exist_ok=True)
    cena(1.0).save(assets / "print.png")
    quadros = [cena(i / 11) for i in range(12)]
    quadros[0].save(assets / "demo.gif", save_all=True, append_images=quadros[1:],
                    duration=180, loop=0)
    print("assets/print.png e assets/demo.gif gerados (820x460, 12 quadros)")


if __name__ == "__main__":
    main()
