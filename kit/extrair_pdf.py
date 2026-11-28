#!/usr/bin/env python3
"""
extrair_pdf.py — abre o book (PDF) do empreendimento e deixa tudo pronto para ESCOLHER.

Uso:
    python3 kit/extrair_pdf.py caminho/book.pdf projetos/<cliente>/pdf

Gera em <saida>/:
    paginas/folha-01.jpg …     folhas de contato (todas as páginas, numeradas) — olhar PRIMEIRO
    imagens/pXX-NNN.jpg         cada imagem grande do PDF, já em sRGB e com a cor CERTA
    texto/pagina-XX.txt         texto de cada página (fatos, comodidades, ficha técnica)
    texto/livro.txt             o texto inteiro
    CATALOGO.md                 lista das imagens (página, tamanho) e avisos

Por que existe: o PDF de incorporadora vem em CMYK de gráfica, com a instrução de inversão (/Decode)
guardada no próprio PDF. Extrair com `pdfimages -j` (stream cru) ignora essa instrução e a imagem sai em
NEGATIVO roxo. Este script extrai com `-png`, que aplica o /Decode e converte para RGB: cor certa, sem
palpite. Ver hemisferio-designer/skills/pdf-cmyk-invertido.md.

Imagens SEM COR (texturas de sombra, máscaras preto-e-branco do layout) vão para imagens/_sem-cor/ —
separadas, não apagadas: uma planta em tons de cinza pode ser útil.

Depende de: poppler-utils (pdfinfo, pdftoppm, pdfimages, pdftotext), ImageMagick (montage) e Pillow.
"""
import os
import re
import shutil
import subprocess
import sys

from PIL import Image, ImageStat

MIN_LADO = 500  # imagens menores que isto são ícones, logos e máscaras


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw).stdout


def media_rgb(img):
    return ImageStat.Stat(img.convert('RGB').resize((64, 64))).mean


def saturacao(img):
    """Saturação média 0-255. Abaixo de ~8 a imagem é cinza: textura, máscara ou sombra do layout."""
    return ImageStat.Stat(img.convert('RGB').resize((64, 64)).convert('HSV').split()[1]).mean[0]


def main(pdf, saida):
    if not os.path.isfile(pdf):
        print(f'✖ PDF não encontrado: {pdf}')
        return 1
    for d in ('paginas', 'imagens', os.path.join('imagens', '_sem-cor'), 'texto', '_bruto', '_render'):
        os.makedirs(os.path.join(saida, d), exist_ok=True)

    info = run(['pdfinfo', pdf])
    paginas = int(re.search(r'Pages:\s+(\d+)', info).group(1))
    print(f'• {paginas} páginas')

    # 1. renders das páginas (cor certa) + folhas de contato numeradas
    run(['pdftoppm', '-r', '40', '-jpeg', pdf, os.path.join(saida, '_render', 'pg')])
    renders = sorted(os.listdir(os.path.join(saida, '_render')))
    for i in range(0, len(renders), 20):
        lote = [os.path.join(saida, '_render', r) for r in renders[i:i + 20]]
        destino = os.path.join(saida, 'paginas', f'folha-{i // 20 + 1:02d}.jpg')
        subprocess.run(['montage', *lote, '-tile', '4x', '-geometry', '330x234+4+4',
                        '-pointsize', '16', '-label', '%t', destino], check=True)
    print(f'• folhas de contato em {saida}/paginas/')

    # 2. texto
    for p in range(1, paginas + 1):
        txt = run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', pdf, '-'])
        with open(os.path.join(saida, 'texto', f'pagina-{p:02d}.txt'), 'w', encoding='utf-8') as fh:
            fh.write(txt)
    run(['pdftotext', '-layout', pdf, os.path.join(saida, 'texto', 'livro.txt')])
    print(f'• texto em {saida}/texto/')

    # 3. imagens grandes. SEMPRE com -png: o Poppler aplica o /Decode do PDF (a inversão de CMYK de gráfica)
    #    e converte para RGB. Com -j o stream sai cru e a imagem vem em NEGATIVO — ver skill-pdf-cmyk-invertido.
    pw, ph = (float(x) for x in re.search(r'Page size:\s+([\d.]+) x ([\d.]+)', info).groups())
    linhas = []
    for p in range(1, paginas + 1):
        run(['pdfimages', '-f', str(p), '-l', str(p), '-png', pdf, os.path.join(saida, '_bruto', f'p{p:02d}')])
    vistos = set()
    for nome in sorted(os.listdir(os.path.join(saida, '_bruto'))):
        m = re.match(r'p(\d+)-(\d+)\.png$', nome)
        if not m:
            continue
        img = Image.open(os.path.join(saida, '_bruto', nome))
        img.load()
        w, h = img.size
        if min(w, h) < MIN_LADO * 0.6 or max(w, h) < MIN_LADO:
            continue  # ícones, logos, máscaras
        if abs(w - pw) <= pw * 0.05 and abs(h - ph) <= ph * 0.05:
            continue  # fundo de página inteira (textura do layout), não é cena
        assinatura = (w, h, round(sum(media_rgb(img)), 1))
        if assinatura in vistos:
            continue  # a mesma imagem repetida em várias páginas
        vistos.add(assinatura)
        sem_cor = saturacao(img) < 8  # medido no book real: texturas ≤5,1 · plantas humanizadas ≥16,8
        pasta = os.path.join('imagens', '_sem-cor') if sem_cor else 'imagens'
        nome_saida = f'p{int(m.group(1)):02d}-{m.group(2)}.jpg'
        img.convert('RGB').save(os.path.join(saida, pasta, nome_saida), quality=92)
        linhas.append((int(m.group(1)), f'{pasta}/{nome_saida}', w, h, sem_cor))

    shutil.rmtree(os.path.join(saida, '_bruto'))
    with open(os.path.join(saida, 'CATALOGO.md'), 'w', encoding='utf-8') as fh:
        fh.write(f'# Catálogo do PDF\n\nFonte: `{os.path.basename(pdf)}` · {paginas} páginas\n\n')
        fh.write('| página | arquivo | largura × altura |\n|---|---|---|\n')
        for pag, nome, w, h, sem_cor in linhas:
            if not sem_cor:
                fh.write(f'| {pag} | `{nome}` | {w} × {h} |\n')
        cinzas = [x for x in linhas if x[4]]
        if cinzas:
            fh.write(f'\n{len(cinzas)} imagens sem cor (texturas/máscaras/plantas) separadas em `imagens/_sem-cor/`: '
                     + ', '.join(f'`{x[1].split("/")[-1]}`' for x in cinzas) + '\n')
        pequenas = [x for x in linhas if x[2] < 1200 and not x[4]]
        if pequenas:
            fh.write(f'\n⚠️ {len(pequenas)} imagens com menos de 1200 px de largura: em tela cheia ficam suaves. '
                     'Peça o kit em alta à incorporadora sempre que puder.\n')
        fh.write('\n⚠️ Confira a cor de cada imagem escolhida ABRINDO a imagem — a correção é automática, não infalível.\n')
    cor = sum(1 for x in linhas if not x[4])
    print(f'• {cor} imagens com cor em {saida}/imagens/ · {len(linhas) - cor} sem cor em imagens/_sem-cor/ · '
          f'catálogo em {saida}/CATALOGO.md')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
