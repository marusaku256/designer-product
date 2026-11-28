# skill — contato direto, sem formulário

**Regra:** a ação da landing é **abrir o WhatsApp do corretor com a mensagem pronta**. Nada para preencher.
O número aparece escrito, grande, no bloco de contato, no topo (computador) e no rodapé.

**Caso (Rosalina, 2026-11-28):** o site tinha um formulário de 2 etapas (nome, WhatsApp, consentimento,
interesse, renda, dia) que terminava num link do WhatsApp. O dono, rolando o site: "o número da Rosalina
não está em lugar nenhum e o botão agendar visita precisa mandar direto para o WhatsApp dela, o formulário
é quase burocrático, hoje em dia ninguém preenche". O "Agendar visita" do topo só rolava até o formulário;
o número só aparecia pequeno, no meio de um parágrafo da seção de confiança.

**Como é agora (template):**
- todo link com classe `.wa` ganha `href = wa.me/<whatsapp>?text=<mensagens.visita>` no carregamento;
- atalhos por tipologia (`empreendimento.interesse`) acrescentam `Interesse: …` à mensagem — o lead se
  qualifica com 1 toque, sem digitar;
- no celular o bloco de contato sobe para logo depois do título, antes dos cards de fatos;
- a mensagem leva `(Origem: …)` com o `utm_campaign/source/medium` da URL, para o corretor saber de onde veio.

**Como conferir:** `verificar.py` confere que TODO `.wa` aponta para o número do config, que há um atalho por
tipologia e que o número aparece no bloco `#contato`. Toque num atalho de verdade, no celular, uma vez.
