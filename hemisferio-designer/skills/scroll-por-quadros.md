# skill — passeio por quadros (o motor)

**Regra:** o passeio é uma sequência de WebP desenhada num `<canvas>` dentro de um palco `position:sticky`.
Não é `<video>`.

**Por quê:** `video.currentTime` para trás engasga (seek esbarra em keyframe) e no iOS nem sempre pinta.
Quadros soltos andam para a frente e para trás iguais. A Rosalina pediu "rolar para cima volta o vídeo" —
só o motor de quadros entrega isso liso.

**Anatomia (template):**
- `.tour{height:900vh}` → `.stage{position:sticky;top:0;height:100svh}` com o canvas.
- `progress = -tour.top / (tour.altura - innerHeight)`, 0 a 1.
- Mostrado = alvo amortecido: `shown += (target - shown) * 0.09` a cada quadro de animação.
- Intro (rua) com zoom e dissolução em `intro_fade`; vídeo anda de `video_start` até 1.
- Desenho "cover": escala = max(W/w, H/h); centraliza. `devicePixelRatio` limitado a 2.
- Pré-carga grosso→fino (passo 32, 16, 8…1) em 6 filas: o passeio inteiro fica navegável cedo, com
  quadros vizinhos (`nearest`) tapando buraco até o exato chegar.

**Números:** 121 quadros a 1280 px, WebP q72 ≈ 7 MB. Mais que ~180 quadros pesa no celular 4G.

**Não mexa sem rodar `verificar.py`:** altura do `.tour`, o fator 0.09, a ordem de pré-carga.
