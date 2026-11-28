# skill — a prévia do Claude não rola

**Regra:** o passeio por rolagem só se testa num site de verdade (servidor local ou GitHub Pages). A
pré-visualização de artefato/design do Claude roda num iframe que **não rola por dentro**: sticky e
scroll-timeline ficam parados.

**Caso:** na MM Serralheria as animações de rolagem não andavam no canvas do Claude Design → troquei por
IntersectionObserver (funciona lá). Na Rosalina, como o passeio É o produto, a solução foi publicar um
site independente para aprovação.

**Também:** `window.open` falha no sandbox do artefato → o botão final do formulário é um `<a href="wa.me…">`
atualizado ao vivo, não um `window.open`. O template já é assim; não "simplifique" para `window.open`.
