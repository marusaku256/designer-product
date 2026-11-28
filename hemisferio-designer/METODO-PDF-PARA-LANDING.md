# MÉTODO — do PDF à landing publicada

Dez etapas. Cada uma tem **entrada**, **o que fazer**, **skills a ler na hora** e **PRONTO quando** —
não avance sem o "pronto". As etapas marcadas ⏸ terminam numa pergunta ao dono/cliente: pare e espere.

Tempo de referência (Rosalina): ~1 dia de trabalho, a maior parte esperando o vídeo e as respostas.

---

## 0. Abertura do projeto ⏸

**Entrada:** o book em PDF + o que o dono contou do cliente.
**Fazer:** criar `projetos/<cliente>/`, copiar o book para `book.pdf`. Pedir, de uma vez, numa mensagem só:

- nome como o corretor quer aparecer (e se é nome civil ou nome de uso — o CRECI-SP não registra apelido)
- CRECI: estado, número, F ou J — e conferir no site do conselho antes de usar
- WhatsApp (só o número que o corretor atende)
- foto (busto, fundo neutro, cabeça com folga em cima) e autorização de uso
- autorização da incorporadora/imobiliária para usar as imagens do book
- o que **não** pode aparecer (a Rosalina não quis endereço nem nome de rua)
- se o empreendimento está em algum programa (MCMV etc.) e se pode citar

**Skills:** `creci-conforme`, `endereco-e-privacidade`, `foto-do-corretor`.
**PRONTO quando:** todos os itens respondidos OU marcados como pendência explícita em `PENDENCIAS.md`
(dá para avançar com pendência de foto — o kit usa iniciais —, **não** dá para publicar com CRECI pendente).

## 1. Leitura do book

**Fazer:** `python3 kit/extrair_pdf.py projetos/<c>/book.pdf projetos/<c>/pdf`. Abrir **todas** as folhas
de contato (`pdf/paginas/`). Ler `pdf/texto/livro.txt` inteiro. Montar `projetos/<c>/FATOS.md`: cada fato
útil com a página de origem (tipologias, metragens, torres/pavimentos, elevadores, distâncias,
comodidades, itens de sustentabilidade, entrega, programa).
**Skills:** `pdf-cmyk-invertido`, `so-dado-do-pdf`.
**PRONTO quando:** `FATOS.md` existe, todo fato tem página, e você olhou cada imagem escolhida aberta
(cor certa — nada roxo/negativo).

## 2. Roteiro do passeio ⏸

**Fazer:** escolher 4 cenas que contam a chegada: **rua → chegada/portaria → lazer → o lar** (o padrão
que funcionou). Uma imagem do book por cena (`pdf/imagens/`), sempre as maiores. Escrever o roteiro: qual
imagem, que movimento de câmera entre elas, qual capítulo de texto aparece em cada trecho.
**Skills:** `kling-quadros`.
**PRONTO quando:** o dono aprovou as 4 cenas (mostre a montagem das 4 imagens lado a lado).

## 3. Vídeo no Kling ⏸

**Fazer:** gerar os prompts com `PROMPTS-KLING.md` — 3 transições (rua→portaria, portaria→lazer,
lazer→lar), cada uma com quadro inicial e final. O dono gera no Kling (você não tem acesso) e devolve o
MP4 (um único vídeo de ~5 s, ou as transições emendadas).
**PRONTO quando:** o MP4 está em `projetos/<c>/video/` e você assistiu a folha de contato.

## 4. Quadros

**Fazer:** `bash kit/preparar_video.sh projetos/<c>/video/<arquivo>.mp4 projetos/<c>/assets/frames`.
Abrir `_contato.jpg`.
**Skills:** `scroll-por-quadros`, `kling-quadros`.
**PRONTO quando:** 121 quadros (ou o número escolhido), sem marca d'água em nenhum canto, sem deformação
de prédio visível (se houver, volta à etapa 3 — não se esconde com texto em cima).

## 5. Imagens de apoio

**Fazer:** `preparar_imagens.py intro` com a imagem da rua/fachada (a que abre e dissolve no vídeo — deve
ser a mesma cena do quadro 1). `preparar_imagens.py foto` com a foto do corretor.
**Skills:** `foto-do-corretor`.
**PRONTO quando:** abriu as duas: intro nítida em tela cheia; foto com cabeça inteira e ombros.

## 6. Texto

**Fazer:** preencher o `config.json` a partir do `kit/config.example.json` e do `FATOS.md`:
hero (1 frase forte + 1 de apoio), 4 capítulos (título curto + 1 frase com fato do PDF), fatos da visita
(número par), perks (comodidades do PDF, ícone da lista fechada), tipologias dos atalhos e a mensagem pronta do WhatsApp.
Voz: **primeira pessoa do corretor** ("Eu te mostro…", "Eu te acompanho…"), calorosa, sem superlativo vazio.
**Skills:** `so-dado-do-pdf`, `endereco-e-privacidade`, `CONFIG.md`.
**PRONTO quando:** `montar.py --checar` passa e cada frase do config tem fato no `FATOS.md` ou veio do cliente.

## 7. Sincronia vídeo × texto

**Fazer:** montar (`montar.py`), abrir o `dist/` servido localmente e rolar. Ajustar `capitulos[].at` para
cair sobre a cena certa e as janelas `perks[].at/to` para cada card aparecer quando a coisa aparece no vídeo.
**Skills:** `cards-no-tempo-do-video`, `rolagem-amortecida`.
**PRONTO quando:** cada capítulo aparece sobre a sua cena; nenhum card fala de piscina com a portaria na tela.

## 8. Verificação

**Fazer:** `python3 kit/verificar.py projetos/<c>/config.json`. Abrir **todas** as capturas. Marcar o
checklist do `RELATORIO.md` e o `CHECKLIST-ENTREGA.md`.
**Skills:** `verificar-antes-de-dizer-pronto`, `hidden-vs-display`.
**PRONTO quando:** a máquina passou E o checklist humano está marcado. Só então se diz "pronto".

## 9. Aprovação ⏸

**Fazer:** publicar uma prévia (ver etapa 10) e mandar o link ao dono para ele mostrar ao cliente.
Ajustes voltam para a etapa que os origina (texto → 6; tempo → 7; foto → 5) e repassam pela 8.
**Skills:** `previa-nao-rola` (artefato do Claude não rola — a prévia tem de ser um site de verdade).
**PRONTO quando:** o dono disser que o cliente aprovou.

## 10. Publicação

**Fazer:** repositório próprio do cliente com o conteúdo de `dist/` (inclui `.nojekyll`), GitHub Pages
pela branch main/raiz. Conferir o site no ar, rolando, no celular e no computador.
**Skills:** `publicacao`.
**PRONTO quando:** o link público abre, o passeio roda, o botão do WhatsApp abre a conversa certa. Registrar
o link em `MEMORIA-ENTREGAS.md`.
