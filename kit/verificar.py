#!/usr/bin/env python3
"""
verificar.py — o portão antes de dizer "pronto". Abre a landing montada num Chrome de verdade,
em computador e em celular, passeia pela rolagem e confere o que já quebrou antes.

Uso:
    python3 kit/verificar.py projetos/<cliente>/config.json

Gera projetos/<cliente>/verificacao/:
    desktop-00.png … (pontos do passeio, confiança, visita)  ·  mobile-*.png  ·  RELATORIO.md

Sai com código 1 se QUALQUER conferência falhar. As capturas não substituem olhar: o relatório lista
o que a máquina mede; o que ela não mede (texto que soa falso, foto cortada, imagem feia) é você
quem confere ABRINDO as capturas. Ver hemisferio-designer/skills/verificar-antes-de-dizer-pronto.md.

Depende de playwright (Python) e de um Chrome/Chromium. Use CHROME=/caminho se não achar sozinho.
"""
import asyncio
import functools
import http.server
import json
import os
import re
import shutil
import socket
import sys
import threading

from playwright.async_api import async_playwright

TELAS = {'desktop': {'width': 1366, 'height': 800}, 'mobile': {'width': 390, 'height': 844}}


def achar_chrome():
    if os.environ.get('CHROME'):
        return os.environ['CHROME']
    for c in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'):
        if os.path.exists(c):
            return c
    return None  # usa o Chromium do próprio playwright (playwright install chromium)


def servir(pasta):
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    porta = s.getsockname()[1]
    s.close()
    class Quieto(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = functools.partial(Quieto, directory=pasta)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', porta), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, porta


async def rodar(cfg, dist, saida):
    c, p = cfg['corretor'], cfg['passeio']
    cr = c['creci']
    creci = f"CRECI-{cr['uf']} {cr['numero']}-{cr['tipo']}"
    pontos = [0.0] + [cp['at'] for cp in p['capitulos']]
    falhas, notas = [], []
    srv, porta = servir(dist)
    url = f'http://127.0.0.1:{porta}/'

    async with async_playwright() as pw:
        exe = achar_chrome()
        nav = await pw.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe \
            else await pw.chromium.launch(args=['--no-sandbox'])
        for tela, vp in TELAS.items():
            ctx = await nav.new_context(viewport=vp, is_mobile=(tela == 'mobile'), has_touch=(tela == 'mobile'))
            pg = await ctx.new_page()
            erros_js, falhou_rede = [], []
            pg.on('pageerror', lambda ex: erros_js.append(str(ex)))
            pg.on('console', lambda m: erros_js.append(m.text) if m.type == 'error' else None)
            pg.on('response', lambda r: falhou_rede.append(f'{r.status} {r.url}') if r.status >= 400 else None)
            await pg.goto(url, wait_until='networkidle')
            await pg.wait_for_timeout(1500)

            html = await pg.content()
            if re.search(r'\{\{[A-Z_]+\}\}', html):
                falhas.append(f'[{tela}] sobrou marcador {{{{...}}}} no HTML')

            # quadros: todos carregam? (o motor pré-carrega em ordem grosso→fino)
            carregados = await pg.evaluate('''async () => {
                const n = %d; let ok = 0;
                await Promise.all(Array.from({length: n}, (_, i) => new Promise(r => {
                    const im = new Image(); im.onload = () => { ok++; r(); }; im.onerror = r;
                    im.src = 'frames/f' + String(i + 1).padStart(3, '0') + '.webp';
                })));
                return ok; }''' % len([x for x in os.listdir(os.path.join(dist, 'frames')) if x.endswith('.webp')]))
            total = len([x for x in os.listdir(os.path.join(dist, 'frames')) if x.endswith('.webp')])
            if carregados != total:
                falhas.append(f'[{tela}] só {carregados}/{total} quadros carregaram')

            # passeio: posiciona a rolagem em cada capítulo e espera o amortecimento assentar
            for i, alvo in enumerate(pontos):
                await pg.evaluate('''(a) => { const t = document.getElementById('tour');
                    const y = t.offsetTop + a * (t.offsetHeight - innerHeight);
                    document.documentElement.style.scrollBehavior = 'auto'; window.scrollTo(0, y); }''', alvo)
                await pg.wait_for_timeout(2200)
                larg = await pg.evaluate('document.documentElement.scrollWidth - innerWidth')
                if larg > 1:
                    falhas.append(f'[{tela}] rolagem lateral de {larg}px no ponto {alvo}')
                if alvo > 0:
                    vis = await pg.evaluate('''(a) => { const el = [...document.querySelectorAll('.chap')]
                        .find(x => Math.abs(parseFloat(x.dataset.at) - a) < 1e-6);
                        return el ? parseFloat(getComputedStyle(el).opacity) : -1; }''', alvo)
                    if vis < 0.6:
                        falhas.append(f'[{tela}] capítulo em {alvo} não aparece no seu ponto (opacidade {vis:.2f})')
                await pg.screenshot(path=os.path.join(saida, f'{tela}-{i:02d}-passeio-{alvo:.2f}.png'))

            # cards de comodidade: pelo menos um aparece no meio do passeio
            await pg.evaluate('''() => { const t = document.getElementById('tour');
                window.scrollTo(0, t.offsetTop + 0.6 * (t.offsetHeight - innerHeight)); }''')
            await pg.wait_for_timeout(2200)
            perks = await pg.evaluate("document.querySelectorAll('.perk:not(.off)').length")
            if perks == 0 and p['perks']:
                falhas.append(f'[{tela}] nenhum card de comodidade visível a 60% do passeio')

            for sec in ('seguranca', 'visita'):
                await pg.evaluate(f"document.getElementById('{sec}').scrollIntoView()")
                await pg.wait_for_timeout(800)
                await pg.screenshot(path=os.path.join(saida, f'{tela}-{sec}.png'))

            # CRECI: no topo, na seção de confiança e no cartão da visita (COFECI 1.065/2007)
            for onde in ('header .who', '#seguranca', '#visita .host'):
                txt = await pg.evaluate(f"(document.querySelector('{onde}')||{{}}).innerText||''")
                if creci not in txt.replace('\n', ' '):
                    falhas.append(f'[{tela}] {creci} ausente em {onde}')
            if c['nome'] and c['nome'] not in await pg.evaluate("document.querySelector('header .who').innerText"):
                falhas.append(f'[{tela}] nome do corretor ausente no topo')

            # contato direto: TODO link .wa abre wa.me/<número do config>; número visível; 1 atalho por tipologia
            links = await pg.evaluate("[...document.querySelectorAll('.wa')].map(a => a.href)")
            ruins = [h for h in links if f"wa.me/{c['whatsapp']}?" not in h]
            if not links or ruins:
                falhas.append(f'[{tela}] link de WhatsApp errado ou ausente: {ruins or "nenhum .wa"}')
            atalhos = await pg.evaluate("document.querySelectorAll('.chips-wa .wa').length")
            if atalhos != len(cfg['empreendimento']['interesse']):
                falhas.append(f'[{tela}] {atalhos} atalhos de interesse; esperado {len(cfg["empreendimento"]["interesse"])}')
            d = c['whatsapp'][2:]
            exib = f'({d[:2]}) {d[2:-4]}-{d[-4:]}'
            if exib not in await pg.evaluate("document.getElementById('contato').innerText"):
                falhas.append(f'[{tela}] número {exib} não aparece no bloco de contato')
            await pg.screenshot(path=os.path.join(saida, f'{tela}-contato.png'))

            nota = cfg['empreendimento']['nota_imagens']
            if nota not in html:
                falhas.append(f'[{tela}] falta o aviso "{nota}"')
            for x in erros_js:
                falhas.append(f'[{tela}] erro de JavaScript: {x}')
            for x in falhou_rede:
                falhas.append(f'[{tela}] arquivo não carregou: {x}')
            notas.append(f'{tela}: {carregados}/{total} quadros · {perks} cards visíveis a 60%')
            await ctx.close()
        await nav.close()
    srv.shutdown()
    return falhas, notas


def main(cfg_path):
    base = os.path.dirname(os.path.abspath(cfg_path))
    dist = os.path.join(base, 'dist')
    if not os.path.isfile(os.path.join(dist, 'index.html')):
        print('✖ não há dist/index.html — rode antes: python3 kit/montar.py', cfg_path)
        return 1
    with open(cfg_path, encoding='utf-8') as fh:
        cfg = json.load(fh)
    saida = os.path.join(base, 'verificacao')
    shutil.rmtree(saida, ignore_errors=True)
    os.makedirs(saida)
    falhas, notas = asyncio.run(rodar(cfg, dist, saida))
    caps = sorted(x for x in os.listdir(saida) if x.endswith('.png'))
    with open(os.path.join(saida, 'RELATORIO.md'), 'w', encoding='utf-8') as fh:
        fh.write('# Verificação da landing\n\n')
        fh.write('## Resultado da máquina\n\n')
        fh.write(('✖ **FALHOU**\n\n' + ''.join(f'- {x}\n' for x in falhas)) if falhas else '✓ todas as conferências passaram\n')
        fh.write('\n' + ''.join(f'- {x}\n' for x in notas))
        fh.write('\n## O que a máquina NÃO confere — abra cada captura\n\n'
                 '- [ ] cada texto está no PDF ou foi dito pelo cliente (nada inventado)\n'
                 '- [ ] nenhum endereço/rua/número que o cliente pediu para tirar\n'
                 '- [ ] foto do corretor: cabeça inteira, ombros visíveis\n'
                 '- [ ] capítulo certo sobre a cena certa do vídeo\n'
                 '- [ ] nenhuma marca d\'água do Kling em nenhum quadro\n'
                 '- [ ] texto legível sobre o vídeo (vidro escurece o bastante)\n\n')
        fh.write('## Capturas\n\n' + ''.join(f'- `{x}`\n' for x in caps))
    if falhas:
        print(f'✖ {len(falhas)} falha(s) — ver {saida}/RELATORIO.md')
        for x in falhas:
            print('  -', x)
        return 1
    print(f'✓ conferências passaram · {len(caps)} capturas em {saida}/ — ABRA as capturas e marque o checklist do RELATORIO.md')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
