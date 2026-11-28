# PROMPTS DO KLING — o passeio em vídeo

O vídeo é gerado pelo dono no Kling (image-to-video com **quadro inicial e quadro final**). Você entrega
os prompts prontos para colar. Os prompts vão em **inglês** (o modelo segue melhor).

## Configuração (a que funcionou na Rosalina)

- Modo **Professional**, proporção **16:9**, duração **5 s**.
- Quadro inicial e final = duas imagens do book escolhidas no roteiro (etapa 2), as maiores disponíveis.
- **Negative prompt (sempre):**
  `people, text, logos, watermark, distortion, warping buildings, flicker, shaky camera, fast cuts`

## Estrutura do prompt

```
[movimento de câmera], [do quê] [para o quê], [ritmo], [luz], [estilo], [o que deve ficar estável]
```

## Modelos por transição

**Rua → chegada/portaria**
```
Smooth cinematic dolly forward along the tree-lined sidewalk toward the residential entrance gate,
steady gimbal movement, slow and continuous, warm late-afternoon sunlight, photorealistic architectural
visualization, buildings stay perfectly straight and stable, no people.
```

**Chegada → lazer (piscina)**
```
Continuous forward camera glide through the entrance and landscaped garden, revealing the swimming pool
deck, slow steady motion, soft golden light, lush tropical landscaping, photorealistic architectural
rendering, straight vertical lines, no people.
```

**Lazer → o lar (interior)**
```
Slow cinematic push in from the pool area toward the apartment, seamless transition into the bright
living room and kitchen with balcony, smooth steady camera, natural daylight, photorealistic interior
visualization, stable geometry, no people.
```

## Regras

- **Um movimento por transição** (dolly forward / glide / push in). Órbita + zoom + pan juntos = prédio torto.
- Quadro final do trecho N = quadro inicial do trecho N+1, para o passeio ser contínuo.
- Se o dono gerar um vídeo único de 5 s (rua → lar, como na Rosalina), use rua como início e o interior
  como fim e descreva o percurso inteiro no prompt; o meio o modelo inventa — **confira se o que ele
  inventou não contradiz o book** (ex.: piscina onde não tem).
- O Kling põe marca d'água no **canto inferior direito**: o `preparar_video.sh` corta 10% (corte 0.9).
  Não componha nada importante nesse canto.
- Prédio deformado, gente aparecendo, texto ilegível surgindo: **gera de novo**. Não se esconde com card.
- Tudo o que o vídeo mostra é ilustrativo: a landing leva o aviso `nota_imagens` ("Imagens ilustrativas").
