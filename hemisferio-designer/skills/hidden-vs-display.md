# skill — `hidden` perde para `display`

**Regra:** o template tem `[hidden]{display:none!important}`. Não remova.

**Caso:** no antigo formulário de 2 etapas (removido em 2026-11-28), o botão da etapa 2 aparecia já na etapa 1 apesar do atributo
`hidden`, porque `.btn{display:inline-flex}` vence o `display:none` padrão do navegador. Mesma família:
o card de comodidade inativo ocupando espaço até ganhar `.perk.off{display:none}`.

**Como conferir:** qualquer elemento com `hidden`: abra a captura e confira que ele não aparece.
