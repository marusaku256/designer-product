# designer-product

Do **book (PDF) de um empreendimento** a uma **landing page de corretor(a) de imóveis** em que o passeio em
vídeo, guiado pela rolagem, é o tema — com CRECI em destaque, cards de comodidades no tempo do vídeo e
contato de um toque direto no WhatsApp do corretor (sem formulário).

É um **cérebro** para o Claude Code: a persona *designer-product* (em `CEREBRO.md`) mais as ferramentas
(`kit/`). Para trabalhar, abra o Claude Code nesta pasta e peça para ele entrar no cérebro — ou use
`/nova-landing <cliente> <book.pdf>`.

## Requisitos

- poppler-utils (`pdfinfo`, `pdftoppm`, `pdfimages`, `pdftotext`), ImageMagick, ffmpeg
- Python 3 com `pip install -r requirements.txt`, e um Chrome/Chromium (ou `playwright install chromium`)
- Para o vídeo: conta no Kling (o vídeo é gerado lá, a partir de imagens do book)

## Caminho em 6 comandos

```bash
python3 kit/extrair_pdf.py      projetos/<c>/book.pdf projetos/<c>/pdf
python3 kit/preparar_imagens.py intro <imagem-da-rua> projetos/<c>/assets/intro.jpg
python3 kit/preparar_imagens.py foto  <foto>          projetos/<c>/assets/corretor.jpg
bash    kit/preparar_video.sh   <video-kling.mp4>     projetos/<c>/assets/frames
python3 kit/montar.py           projetos/<c>/config.json      # a partir de kit/config.example.json
python3 kit/verificar.py        projetos/<c>/config.json
```

O site sai em `projetos/<c>/dist/`, pronto para GitHub Pages. O passo a passo completo, com o que conferir
em cada etapa, está em `hemisferio-designer/METODO-PDF-PARA-LANDING.md`.

`projetos/` é ignorado pelo git: book, fotos e dados do corretor nunca entram neste repositório.
