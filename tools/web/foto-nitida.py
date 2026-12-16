#!/usr/bin/env python3
"""
Prepara foto de perfil do Google pro site: 2x com Lanczos + máscara de nitidez.

Foto de perfil do Google vem em tamanhos muito diferentes (de 480x848 a 3024x4032 num teste
de 2026-09). Quando a foto é menor que o degrau, num topo
de 1920px o navegador estica sozinho, com filtro burro, e o resultado é o borrão granulado. Aqui
o trabalho é feito uma vez, com Lanczos e unsharp: não inventa detalhe (nada inventa), mas
devolve borda definida em vez de papa.

  python3 tools/web/foto-nitida.py orig/*.png --saida public/fotos
  python3 tools/web/foto-nitida.py orig/*.png --saida public/fotos --larguras 720 1080 1440

Saída por foto: <nome>.webp na menor largura (base do srcset) e <nome>-<largura>.webp nas
demais. O degrau do meio existe pro celular não baixar a maior à toa.
Se o cliente mandar foto do celular dele, jogue fora tudo isso e use a original.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageFilter


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("fotos", nargs="+")
    p.add_argument("--saida", default="")
    p.add_argument("--larguras", type=int, nargs="+", default=[720, 1080, 1440],
                   help="larguras do srcset; a menor vira o arquivo base")
    p.add_argument("--nitidez", type=int, default=90, help="percent do unsharp (0 desliga)")
    p.add_argument("--qualidade", type=int, default=86)
    a = p.parse_args()

    for caminho in a.fotos:
        src = Path(caminho)
        destino = Path(a.saida) if a.saida else src.parent
        destino.mkdir(parents=True, exist_ok=True)
        im = Image.open(src).convert("RGB")

        larguras = sorted(set(a.larguras))
        saidas = []
        for i, larg in enumerate(larguras):
            saida = im if im.width == larg else im.resize(
                (larg, round(im.height * larg / im.width)), Image.LANCZOS)
            # só faz sentido afiar o que foi ampliado; reduzir já sai nítido
            if a.nitidez and larg > im.width:
                saida = saida.filter(ImageFilter.UnsharpMask(radius=1.6, percent=a.nitidez, threshold=3))
            nome = f"{src.stem}.webp" if i == 0 else f"{src.stem}-{larg}.webp"
            caminho_saida = destino / nome
            saida.save(caminho_saida, "WEBP", quality=a.qualidade, method=6)
            saidas.append(f"{nome} {larg}px {caminho_saida.stat().st_size//1024}KB")
        print("   ".join(saidas))


if __name__ == "__main__":
    main()
