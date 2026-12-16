#!/usr/bin/env python3
"""
Cartão de compartilhamento (1200x630) pro site de cliente local.

É a imagem que aparece quando o link cai no WhatsApp, que é como a prévia é entregue.
Monta painel de marca à esquerda + foto da fachada à direita.

Exemplo:
  python3 tools/web/og-card.py \
    --foto fachada.jpg --saida site/public/og.jpg \
    --claro "Pet" --escuro "Central" \
    --linha "Banho, tosa e veterinário" --linha "no mesmo endereço." \
    --selo "4,8 · 312 avaliações no Google" \
    --rodape "Rua das Flores, 100 · Centro" --rodape "Sua Cidade/UF" \
    --cor-marca "#1f8a5a" --cor-escura "#14603f" --cor-destaque "#f2a33c"

Fontes: Noto Sans e DejaVu Sans (pacotes fonts-noto-core e fonts-dejavu no Debian e Ubuntu).
Regra: o selo só entra com número real (nota e quantidade do perfil do Google).
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
# Noto Sans não tem ★ (sai tofu). A estrela vem do DejaVu.
STAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H, PANEL = 1200, 630, 660


def clarear(hexa: str, f: float) -> str:
    r, g, b = (int(hexa[i:i + 2], 16) for i in (1, 3, 5))
    m = lambda v: round(v + (255 - v) * f)
    return f"#{m(r):02x}{m(g):02x}{m(b):02x}"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--foto", required=True, help="foto da fachada (a mais reconhecível)")
    p.add_argument("--saida", required=True)
    p.add_argument("--claro", required=True, help="primeira parte do nome")
    p.add_argument("--escuro", default="", help="segunda parte, em branco")
    p.add_argument("--linha", action="append", default=[], help="linha da descrição (repetível)")
    p.add_argument("--selo", default="", help="prova social real, sem a estrela")
    p.add_argument("--rodape", action="append", default=[], help="linha do rodapé (repetível)")
    p.add_argument("--cor-marca", default="#1f8a5a")
    p.add_argument("--cor-escura", default="#14603f")
    p.add_argument("--cor-destaque", default="#f2a33c")
    a = p.parse_args()

    card = Image.new("RGB", (W, H), a.cor_escura)
    foto = Image.open(a.foto).convert("RGB")
    fw = W - PANEL
    esc = max(fw / foto.width, H / foto.height)
    foto = foto.resize((round(foto.width * esc), round(foto.height * esc)), Image.LANCZOS)
    card.paste(foto.crop(((foto.width - fw) // 2, (foto.height - H) // 2,
                          (foto.width - fw) // 2 + fw, (foto.height - H) // 2 + H)), (PANEL, 0))

    d = ImageDraw.Draw(card)
    f_marca, f_sub = ImageFont.truetype(BOLD, 74), ImageFont.truetype(REG, 30)
    f_tag, f_star, f_pe = ImageFont.truetype(BOLD, 26), ImageFont.truetype(STAR, 26), ImageFont.truetype(REG, 25)
    claro, suave = clarear(a.cor_marca, 0.65), clarear(a.cor_marca, 0.45)

    x, y = 70, 150
    # Nome de pessoa ("Mikaela Kanhena") passa do painel em 74px: encolhe até caber.
    tam = 74
    while tam > 44 and d.textlength(a.claro + a.escuro, font=f_marca) > PANEL - x - 40:
        tam -= 2
        f_marca = ImageFont.truetype(BOLD, tam)
    d.text((x, y), a.claro, font=f_marca, fill=claro)
    if a.escuro:
        d.text((x + d.textlength(a.claro, font=f_marca), y), a.escuro, font=f_marca, fill="#FFFFFF")

    y += 110
    for linha in a.linha:
        d.text((x, y), linha, font=f_sub, fill=clarear(a.cor_marca, 0.75)); y += 44

    if a.selo:
        y += 28
        ls, lt = d.textlength("★", font=f_star), d.textlength(a.selo, font=f_tag)
        d.rounded_rectangle([x, y, x + ls + lt + 56, y + 54], radius=27, fill=a.cor_marca)
        d.text((x + 22, y + 13), "★", font=f_star, fill="#FFD98A")
        d.text((x + 22 + ls + 12, y + 13), a.selo, font=f_tag, fill="#FFFFFF")

    base = H - 62 - 34 * (len(a.rodape) - 1)
    for i, linha in enumerate(a.rodape):
        d.text((x, base + i * 34), linha, font=f_pe, fill=suave)

    d.rectangle([0, H - 10, PANEL, H], fill=a.cor_destaque)
    card.save(a.saida, "JPEG", quality=86, optimize=True)
    print(a.saida)


if __name__ == "__main__":
    main()
