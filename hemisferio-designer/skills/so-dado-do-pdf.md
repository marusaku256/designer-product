# skill — só dado do PDF (ou do cliente)

**Regra:** todo fato do site tem origem: página do book (anotada no `FATOS.md`) ou frase do cliente.
Não tem origem → não entra, ou vira pergunta.

**Não se inventa:** depoimento, nota/estrelas, número de clientes atendidos, anos de experiência, prêmio,
"últimas unidades", preço, entrega, distância, metragem, comodidade, nome de paisagista/arquiteto.

**Caso:** na primeira proposta de landing da corretora (inspirada numa sugestão de outro modelo), havia
seções de depoimentos e números de "famílias atendidas". Eram fictícios. Numa landing de corretor isso é
propaganda enganosa e põe o CRECI do cliente em risco. Saiu tudo; ficaram só fatos do book.

**Como fazer:**
- Distância: só a que o book dá ("800 m da Estação…"). Não calcule no mapa.
- Comodidade: com o nome que o book usa ("Lounge lareira", não "espaço gourmet com lareira").
- Texto de apoio (sub dos cards) pode ser voz do corretor ("Para desacelerar"), desde que não afirme fato novo.
- Renderização é ilustrativa: o aviso `nota_imagens` é obrigatório.

**Como conferir:** pegue cada número e substantivo próprio do `config.json` e ache no `pdf/texto/livro.txt`
(`grep -n`). Não achou → é do cliente (está numa mensagem dele?) ou sai.
