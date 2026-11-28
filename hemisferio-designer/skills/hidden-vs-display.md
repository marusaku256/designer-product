# skill — `hidden` perde para `display`

**Regra:** o template tem `[hidden]{display:none!important}`. Não remova.

**Caso:** no formulário de 2 etapas, o botão da etapa 2 aparecia já na etapa 1 apesar do atributo
`hidden`, porque `.btn{display:inline-flex}` vence o `display:none` padrão do navegador. Mesma família:
o card de comodidade inativo ocupando espaço até ganhar `.perk.off{display:none}`.

**Como conferir:** `verificar.py` fotografa a etapa 2 do formulário; olhe a etapa 1 na captura `-visita`.
