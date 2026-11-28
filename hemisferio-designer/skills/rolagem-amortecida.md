# skill — rolagem amortecida (rodinha do mouse)

**Regra:** só em `pointer:fine` e sem `prefers-reduced-motion`. Toque (celular) nunca é interceptado.

**Caso:** a Rosalina rolava rápido com o mouse e o passeio "pulava" cenas. Pedido: "compensar rolagem
rápida". Solução no template: o `wheel` é interceptado (`preventDefault`), cada evento vira um passo
`deltaY × unidade × 0.55` limitado a ±140 px, e a página desliza até o destino com
`cur += (goal - cur) * 0.08`.

**Cuidados:**
- `deltaMode` 1 (linhas) × 32 px; 2 (páginas) × altura da janela.
- `ctrlKey` passa direto (zoom do navegador).
- Ouvir `scroll` para ressincronizar quando o usuário arrasta a barra ou usa teclado.
- Se o dono achar lento/rápido: mexa no 0.55 (distância por "clique") ou no 0.08 (inércia), um de cada vez.
