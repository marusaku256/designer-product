# CONFIG — o contrato entre o texto e o site

`projetos/<cliente>/config.json` é a **única** entrada do `montar.py`. Caminhos são relativos à pasta do
config. Exemplo completo: `kit/config.example.json`. A validação é **fail-closed**: qualquer erro, nada é
montado, e todos os erros saem listados de uma vez. A verdade do schema é o `validar()` do `kit/montar.py`;
este arquivo explica o porquê de cada campo.

## corretor

| campo | regra | por quê |
|---|---|---|
| `nome` | como aparece no site | o CRECI-SP não registra apelido: use o nome do registro ou combine com o cliente |
| `expressao` | "Corretora de imóveis" / "Corretor de imóveis" | exigência do COFECI 1.065/2007 — ver `skills/creci-conforme.md` |
| `genero` | `F` ou `M` | concorda "registrada/registrado" no texto de confiança |
| `creci.uf` · `numero` · `tipo` | `SP` · só dígitos · `F`/`J` | vira `CRECI-SP 123456-F` em três lugares do site |
| `conselho_nome` | nome por extenso do conselho regional | aparece no parágrafo de confiança |
| `creci_url` | `https://` do conselho | botão "Conferir meu registro" |
| `whatsapp` | `55` + DDD + número, só dígitos | link `wa.me`; a exibição `(11) 9XXXX-XXXX` é derivada |
| `foto` | opcional, `assets/corretor.jpg` (400×600 do `preparar_imagens.py foto`) | sem foto, o site usa as iniciais |

## empreendimento

| campo | regra |
|---|---|
| `nome` | nome comercial do book |
| `titulo_pagina` · `meta_descricao` | aba do navegador e prévia de compartilhamento — **sem endereço** se o cliente não quiser |
| `hero.kicker` · `hero.h1` · `hero.p` | rótulo · frase forte (convite a rolar) · uma frase de apoio com tipologia e bairro |
| `nota_imagens` | sempre algo como "Imagens ilustrativas" |
| `nota_programa` | opcional (`null` se não houver) — ex.: MCMV, só se o cliente autorizar citar |
| `fatos` | número **par** de `{titulo, sub}` — grade de 2 colunas no cartão da visita |
| `interesse` | tipologias — cada uma vira um atalho de 1 toque que abre o WhatsApp com "Interesse: …" na mensagem |

## passeio

| campo | regra |
|---|---|
| `intro_image` | a imagem da rua que abre e dissolve no vídeo (mesma cena do quadro 1) |
| `frames_dir` | saída do `preparar_video.sh`: `f001.webp…fNNN.webp` contínuos, ≥ 24 |
| `intro_fade` | `[início, fim]` da dissolução da intro no vídeo, em fração do passeio (Rosalina: `[0.15, 0.24]`) |
| `video_start` | fração do passeio em que o vídeo começa a andar (Rosalina: `0.19`) |
| `capitulos` | 2 a 6, `at` crescente em (0, 1]; `{at, rotulo, titulo, texto, chips?}` |
| `perks` | `{at, to, i, t, s}` — janela em que o card aparece; `i` ∈ walk, tower, gate, car, bike, paw, play, fit, pool, sun, fire, grill, work, party, drop, leaf, floor |

## mensagens

| campo | regra |
|---|---|
| `visita` | a mensagem pronta que todo botão de contato abre no WhatsApp do corretor (os atalhos acrescentam a linha "Interesse: …") |

## Faltou um ícone?

Ícone novo é mudança no template (`ICON` no JS) **e** em `ICONES` do `montar.py`. Desenhe no mesmo
estilo (traço 1.8, 24×24, sem preenchimento) e registre em `ESTADO-PRODUTO.md`.
