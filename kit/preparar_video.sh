#!/usr/bin/env bash
# preparar_video.sh — transforma o vídeo do Kling na sequência de quadros que a rolagem "raspa".
#
# Uso:
#   bash kit/preparar_video.sh entrada.mp4 projetos/<cliente>/assets/frames [quadros] [corte]
#
#   quadros  quantos quadros gerar (padrão 121 — o que a Rosalina usa: 5 s × 24 fps + 1)
#   corte    fração da imagem mantida, a partir do canto superior esquerdo (padrão 0.9).
#            O Kling grava a marca d'água no canto INFERIOR DIREITO; 0.9 tira 10% da direita e
#            de baixo e leva a marca junto. Use 1 se o vídeo veio sem marca.
#
# Por que quadros e não <video>: o navegador não consegue voltar um <video> quadro a quadro com
# fluidez (o seek esbarra nos keyframes). Quadros WebP desenhados num <canvas> andam para a frente
# e para trás sem engasgo. Ver hemisferio-designer/skills/scroll-por-quadros.md.
#
# Gera: f001.webp … fNNN.webp (1280 px de largura) + _contato.jpg (folha para conferir a marca d'água
# e o começo/fim do passeio). Depende de ffmpeg, ffprobe e ImageMagick (montage).
set -euo pipefail

if [ $# -lt 2 ]; then sed -n '2,18p' "$0"; exit 2; fi
ENTRADA="$1"; SAIDA="$2"; QUADROS="${3:-121}"; CORTE="${4:-0.9}"

[ -f "$ENTRADA" ] || { echo "✖ vídeo não encontrado: $ENTRADA"; exit 1; }
[[ "$QUADROS" =~ ^[0-9]+$ ]] && [ "$QUADROS" -ge 24 ] && [ "$QUADROS" -le 240 ] \
  || { echo "✖ quadros deve ser um inteiro entre 24 e 240 (mais que isso pesa no celular)"; exit 1; }

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$ENTRADA")
FPS=$(python3 -c "print(round($QUADROS / float('$DUR'), 4))")  # pede um pouco a mais; -frames:v corta no número exato
echo "• duração ${DUR}s → ${QUADROS} quadros (${FPS} fps)"

mkdir -p "$SAIDA"
rm -f "$SAIDA"/f[0-9][0-9][0-9].webp

ffmpeg -v error -y -i "$ENTRADA" \
  -vf "crop=trunc(iw*${CORTE}/2)*2:trunc(ih*${CORTE}/2)*2:0:0,fps=${FPS},scale=1280:-2:flags=lanczos" \
  -frames:v "$QUADROS" -c:v libwebp -quality 72 -compression_level 5 "$SAIDA/f%03d.webp"

N=$(ls "$SAIDA"/f[0-9][0-9][0-9].webp | wc -l)
TAM=$(du -sh "$SAIDA" | cut -f1)
echo "• ${N} quadros em ${SAIDA} (${TAM})"
[ "$N" -ge 24 ] || { echo "✖ saíram só ${N} quadros — o vídeo é curto demais?"; exit 1; }

# folha de contato: primeiro, alguns do meio, último — para OLHAR antes de seguir
SEL=$(python3 -c "n=$N; print(' '.join(f'$SAIDA/f{i:03d}.webp' for i in sorted({1, n//4, n//2, 3*n//4, n})))")
montage $SEL -tile 5x -geometry 320x+4+4 "$SAIDA/_contato.jpg"
echo "• confira ${SAIDA}/_contato.jpg — nenhuma marca d'água no canto, começo e fim batem com o roteiro"
echo "  (o _contato.jpg não vai para o site: o montar.py só copia f###.webp)"
