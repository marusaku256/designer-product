# skill — cards no tempo do vídeo

**Regra:** cada card (`perks[]`) e cada capítulo aparecem **enquanto aquilo está na tela** e somem ao sair.

**Caso:** na primeira versão os capítulos estavam desalinhados — o texto da piscina chegava com a portaria
na tela. Foi preciso re-cronometrar (`0.11 / 0.3 / 0.63 / 0.97`, vídeo começando em `0.19`). Depois o dono
pediu "mais cards": vieram 17 comodidades em janelas `at/to` por trecho. Card inativo ocupava espaço e
empurrava os outros → `.perk.off{display:none}`.

**Como cronometrar:**
1. Abra a folha de contato do vídeo e marque em que fração do vídeo cada cena aparece (0 a 1).
2. Converta para fração do passeio: `p = video_start + v × (1 − video_start)`.
3. Capítulo: `at` = meio da cena. Cards da cena: janela cobrindo a cena, entradas escalonadas de ~0.03.
4. No máximo 3–4 cards por cena no computador, 3 no celular (o resto cobre o vídeo).

**Como conferir:** `verificar.py` fotografa cada `at`; olhe se o texto e a imagem falam da mesma coisa.
