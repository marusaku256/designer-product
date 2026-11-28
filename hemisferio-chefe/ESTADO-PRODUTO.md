# ESTADO DO PRODUTO

**Atualizado:** 2026-11-28 (contato direto)

## O que é
Cérebro + kit que leva o book (PDF) de um empreendimento a uma landing de corretor(a) com passeio em vídeo
guiado pela rolagem. Produto do Eduardo, para vender. Independente de qualquer outro repositório dele.

## Pronto e testado
| peça | estado | prova |
|---|---|---|
| `kit/extrair_pdf.py` | ✓ cor certa (via `-png`), separa imagens sem cor | book do Vila Boulevard: 44 págs, 35 imagens com cor + 19 sem cor |
| `kit/preparar_video.sh` | ✓ corte de marca d'água, N quadros exatos | MP4 do Kling da Rosalina → 121 quadros, 6,9 MB |
| `kit/preparar_imagens.py` | ✓ intro ampliada, foto 2:3 do topo | intro 843→1600 px; foto 400×600 |
| `kit/montar.py` | ✓ fail-closed, gênero, CRECI, WhatsApp | reproduz a Rosalina a partir do config |
| `kit/verificar.py` | ✓ desktop + celular, 16 capturas | passou na reprodução da Rosalina |
| template | ✓ = Rosalina publicada: contato direto no WhatsApp (sem formulário), favicon vazio | verificar.py confere todos os links `.wa` |

## Não existe ainda (ver `PENDENCIAS.md`)
- Teste de ponta a ponta com um book **novo** (só foi testado reproduzindo a Rosalina).
- Variação visual (cores/tipografia por cliente) — hoje um tema só.
- Landing de empresa (tipo MM Serralheria) não é coberta pelo kit; só o histórico em `MEMORIA-ENTREGAS`.
