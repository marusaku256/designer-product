#!/usr/bin/env python3
"""
preparar_imagens.py — deixa a imagem de abertura e a foto do corretor no ponto para o site.

Uso:
    python3 kit/preparar_imagens.py intro  origem.jpg  projetos/<cliente>/assets/intro.jpg
    python3 kit/preparar_imagens.py foto   origem.jpg  projetos/<cliente>/assets/corretor.jpg [--topo 0]

intro — a imagem que abre o passeio (a rua / fachada, que dá zoom e se dissolve no vídeo).
    As imagens do book saem do PDF com ~845 px de largura (72 ppi de layout). Em tela cheia isso fica
    borrado. Amplia para 1600 px com Lanczos + nitidez leve (unsharp) e salva JPEG 84.
    Ampliar NÃO cria detalhe: se o cliente tiver o kit em alta da incorporadora, use o kit.

foto — retrato do corretor para o selo (112×168) e o cartão da visita (56×84), proporção 2:3.
    Recorta 2:3 ANCORADO NO TOPO (nunca no centro): recorte central corta a cabeça — aconteceu na
    Rosalina. Com --topo N desce N px antes de recortar, se a foto tiver céu demais em cima.
    Sai em 400×600 (cobre telas 3×). Nunca estica a foto para "ganhar ombro": se o busto não
    cabe, peça outra foto. Ver hemisferio-designer/skills/foto-do-corretor.md.

Depende de Pillow.
"""
import os
import sys

from PIL import Image, ImageFilter, ImageOps


def intro(origem, destino):
    img = ImageOps.exif_transpose(Image.open(origem)).convert('RGB')
    w, h = img.size
    if w < 1600:
        img = img.resize((1600, round(h * 1600 / w)), Image.LANCZOS)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
        print(f'• ampliada de {w}px para 1600px (Lanczos + nitidez). Ampliar não cria detalhe: '
              'confira em tela cheia.')
    elif w > 2400:
        img = img.resize((2400, round(h * 2400 / w)), Image.LANCZOS)
        print(f'• reduzida de {w}px para 2400px')
    if img.width / img.height < 1.2:
        print('⚠️ imagem pouco horizontal: em tela de computador ela vai ser cortada em cima e embaixo.')
    os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
    img.save(destino, quality=84, optimize=True, progressive=True)
    print(f'✓ {destino} · {img.width}×{img.height} · {os.path.getsize(destino) // 1024} KB')


def foto(origem, destino, topo=0):
    img = ImageOps.exif_transpose(Image.open(origem)).convert('RGB')
    w, h = img.size
    if w / h > 2 / 3:      # mais larga que 2:3 → corta as laterais, centralizado na horizontal
        nw = round(h * 2 / 3)
        x = (w - nw) // 2
        img = img.crop((x, 0, x + nw, h))
    else:                  # mais alta que 2:3 → corta EMBAIXO, a partir do topo (+ --topo)
        nh = round(w * 3 / 2)
        y = min(max(topo, 0), h - nh)
        img = img.crop((0, y, w, y + nh))
    if img.width < 400:
        print(f'⚠️ foto pequena ({img.width}px de largura depois do recorte): pode ficar suave no selo.')
    img = img.resize((400, 600), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
    img.save(destino, quality=88, optimize=True)
    print(f'✓ {destino} · 400×600 · ABRA e confira: cabeça inteira com folga em cima, ombros visíveis.')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ('intro', 'foto'):
        print(__doc__)
        sys.exit(2)
    if not os.path.isfile(a[1]):
        print(f'✖ não encontrei: {a[1]}')
        sys.exit(1)
    if a[0] == 'intro':
        intro(a[1], a[2])
    else:
        t = int(a[a.index('--topo') + 1]) if '--topo' in a else 0
        foto(a[1], a[2], t)
