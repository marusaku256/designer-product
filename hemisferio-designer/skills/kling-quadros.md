# skill — vídeo do Kling para quadros

**Regra:** o MP4 do Kling passa pelo `preparar_video.sh`: corte de 10% à direita e embaixo (marca d'água no
canto inferior direito), quadros a 1280 px, WebP q72, quantidade fixa (121).

**Caso:** o primeiro vídeo da Rosalina veio com a marca do Kling. O corte `crop=iw*0.9:ih*0.9:0:0` resolveu
sem perder a cena. Ao virar script, o fps arredondado gerou 120 quadros em vez de 121 — corrigido pedindo
fps = quadros/duração e cortando com `-frames:v`.

**Como conferir:** `_contato.jpg` (primeiro, ¼, ½, ¾, último): sem marca, sem prédio torto, começo = imagem
da intro, fim = cena do lar. Prompts: `../PROMPTS-KLING.md`.
