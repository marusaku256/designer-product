# skill — PDF CMYK invertido

**Regra:** imagem do book se extrai com `pdfimages -png` (o `kit/extrair_pdf.py` já faz). Nunca `-j`.

**Caso (Rosalina, nov/2026):** book de incorporadora em CMYK de gráfica. `pdfimages -j` despejou o stream
JPEG cru e metade das imagens saiu em **negativo roxo**. Tentei duas heurísticas de "detectar e inverter"
(pela média da página, depois por votação da página inteira) — as duas erraram em imagens diferentes.
A causa real: o PDF guarda a inversão no array `/Decode` do objeto da imagem, e o `-j` ignora esse
array. O `-png` faz o Poppler aplicar o `/Decode` e converter para RGB: cor certa, sem palpite.

**Lição geral:** quando uma correção heurística erra uma vez, pare de ajustar o limiar e procure a causa.

**Como conferir:** abra a montagem das imagens escolhidas. Céu azul, vegetação verde, pele normal.
Se algo sair roxo/negativo mesmo com `-png`, renderize a página (`pdftoppm -r 150 -f N -l N`) e recorte
dela — o render da página é sempre a cor que o leitor de PDF mostra.

**Também saem do PDF:** texturas de sombra e máscaras preto-e-branco do layout. O extrator separa em
`imagens/_sem-cor/` por saturação (< 8, medido: texturas ≤ 5,1; plantas humanizadas ≥ 16,8). Plantas
em tons pastel podem cair lá — olhe a pasta antes de dizer que o book "não tem planta".
