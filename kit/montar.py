#!/usr/bin/env python3
"""
montar.py — gera a landing a partir de um config.json + os assets preparados.

Uso:
    python3 kit/montar.py projetos/<cliente>/config.json            # monta em projetos/<cliente>/dist/
    python3 kit/montar.py projetos/<cliente>/config.json --checar   # só valida, não escreve nada

Fail-closed: se qualquer dado obrigatório faltar ou estiver fora do formato, NÃO monta e lista
todos os problemas de uma vez. Uma landing com CRECI vazio ou WhatsApp errado não sai daqui.
"""
import html
import json
import os
import re
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(AQUI, 'template', 'index.template.html')

ICONES = {'walk', 'tower', 'gate', 'car', 'bike', 'paw', 'play', 'fit', 'pool', 'sun', 'fire',
          'grill', 'work', 'party', 'drop', 'leaf', 'floor'}

SHIELD = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l7 3v5c0 5-3 8.5-7 10-4-1.5-7-5-7-10V6z"/>'
          '<path d="M9 12l2 2 4-4"/></svg>')

e = lambda t: html.escape(str(t), quote=True)


def pega(cfg, caminho, erros, tipo=str, obrigatorio=True):
    atual = cfg
    for parte in caminho.split('.'):
        if not isinstance(atual, dict) or parte not in atual:
            if obrigatorio:
                erros.append(f'falta: {caminho}')
            return None
        atual = atual[parte]
    if atual is None and not obrigatorio:
        return None
    if tipo and not isinstance(atual, tipo):
        erros.append(f'tipo errado em {caminho}: esperado {tipo.__name__}')
        return None
    if tipo is str and obrigatorio and not atual.strip():
        erros.append(f'vazio: {caminho}')
    return atual


def validar(cfg, base):
    erros = []
    c = 'corretor'
    pega(cfg, f'{c}.nome', erros)
    pega(cfg, f'{c}.expressao', erros)
    uf = pega(cfg, f'{c}.creci.uf', erros)
    num = pega(cfg, f'{c}.creci.numero', erros)
    tipo = pega(cfg, f'{c}.creci.tipo', erros)
    if uf and not re.fullmatch(r'[A-Z]{2}', uf):
        erros.append('corretor.creci.uf deve ser a sigla do estado em maiúsculas (ex.: SP)')
    if num and not re.fullmatch(r'\d{3,7}', num):
        erros.append('corretor.creci.numero deve ter só dígitos (ex.: 123456)')
    if tipo and tipo not in ('F', 'J'):
        erros.append('corretor.creci.tipo deve ser F (pessoa física) ou J (pessoa jurídica)')
    gen = pega(cfg, f'{c}.genero', erros)
    if gen and gen not in ('F', 'M'):
        erros.append('corretor.genero deve ser F ou M (decide "registrada"/"registrado" no texto)')
    pega(cfg, f'{c}.conselho_nome', erros)
    url = pega(cfg, f'{c}.creci_url', erros)
    if url and not url.startswith('https://'):
        erros.append('corretor.creci_url deve começar com https://')
    wa = pega(cfg, f'{c}.whatsapp', erros)
    if wa and not re.fullmatch(r'55\d{10,11}', wa):
        erros.append('corretor.whatsapp: só dígitos, com 55 + DDD + número (ex.: 5511999998888)')
    foto = pega(cfg, f'{c}.foto', erros, obrigatorio=False)
    if foto and not os.path.isfile(os.path.join(base, foto)):
        erros.append(f'corretor.foto não encontrada: {foto}')

    m = 'empreendimento'
    for k in ('nome', 'titulo_pagina', 'meta_descricao', 'hero.kicker', 'hero.h1', 'hero.p', 'nota_imagens'):
        pega(cfg, f'{m}.{k}', erros)
    pega(cfg, f'{m}.nota_programa', erros, obrigatorio=False)
    fatos = pega(cfg, f'{m}.fatos', erros, tipo=list) or []
    if fatos and len(fatos) % 2:
        erros.append('empreendimento.fatos: use um número PAR de fatos (a grade é de 2 colunas)')
    for i, f in enumerate(fatos):
        if not (isinstance(f, dict) and f.get('titulo') and f.get('sub')):
            erros.append(f'empreendimento.fatos[{i}] precisa de titulo e sub')
    interesse = pega(cfg, f'{m}.interesse', erros, tipo=list) or []
    if not interesse:
        erros.append('empreendimento.interesse: liste as tipologias — viram atalhos de 1 toque para o WhatsApp (ex.: "1 dormitório")')

    p = 'passeio'
    intro = pega(cfg, f'{p}.intro_image', erros)
    if intro and not os.path.isfile(os.path.join(base, intro)):
        erros.append(f'passeio.intro_image não encontrada: {intro}')
    fdir = pega(cfg, f'{p}.frames_dir', erros)
    n = 0
    if fdir:
        d = os.path.join(base, fdir)
        if not os.path.isdir(d):
            erros.append(f'passeio.frames_dir não encontrada: {fdir}')
        else:
            quadros = sorted(x for x in os.listdir(d) if re.fullmatch(r'f\d{3}\.webp', x))
            n = len(quadros)
            if n < 24:
                erros.append(f'passeio.frames_dir tem {n} quadros f###.webp; esperado pelo menos 24 (rode preparar_video.sh)')
            elif quadros[0] != 'f001.webp' or quadros[-1] != f'f{n:03d}.webp':
                erros.append('passeio.frames_dir: quadros devem ser contínuos f001.webp … fNNN.webp')
    fade = pega(cfg, f'{p}.intro_fade', erros, tipo=list)
    if fade and not (len(fade) == 2 and 0 <= fade[0] < fade[1] <= 0.5):
        erros.append('passeio.intro_fade deve ser [inicio, fim] com 0 <= inicio < fim <= 0.5')
    vs = pega(cfg, f'{p}.video_start', erros, tipo=(int, float))
    if vs is not None and not 0 <= vs < 0.5:
        erros.append('passeio.video_start deve ficar entre 0 e 0.5')
    caps = pega(cfg, f'{p}.capitulos', erros, tipo=list) or []
    if not 2 <= len(caps) <= 6:
        erros.append('passeio.capitulos: entre 2 e 6 capítulos')
    ultimo = 0
    for i, cp in enumerate(caps):
        for k in ('at', 'rotulo', 'titulo', 'texto'):
            if k not in cp:
                erros.append(f'passeio.capitulos[{i}] sem {k}')
        at = cp.get('at', 0)
        if not (isinstance(at, (int, float)) and ultimo < at <= 1):
            erros.append(f'passeio.capitulos[{i}].at deve crescer e ficar em (0, 1]')
        ultimo = at if isinstance(at, (int, float)) else ultimo
    perks = pega(cfg, f'{p}.perks', erros, tipo=list) or []
    for i, k in enumerate(perks):
        if not all(x in k for x in ('at', 'to', 'i', 't', 's')):
            erros.append(f'passeio.perks[{i}] precisa de at, to, i, t, s')
            continue
        if not k['at'] < k['to']:
            erros.append(f'passeio.perks[{i}]: at deve ser menor que to')
        if k['i'] not in ICONES:
            erros.append(f'passeio.perks[{i}].i desconhecido: {k["i"]} (use: {", ".join(sorted(ICONES))})')
    pega(cfg, 'mensagens.visita', erros)
    return erros, n


def montar(cfg_path, so_checar=False):
    base = os.path.dirname(os.path.abspath(cfg_path))
    with open(cfg_path, encoding='utf-8') as fh:
        cfg = json.load(fh)
    erros, n = validar(cfg, base)
    if erros:
        print('✖ NÃO MONTEI — corrija o config.json:')
        for x in erros:
            print('  -', x)
        return 1
    if so_checar:
        print(f'✓ config válido · {n} quadros')
        return 0

    c, m, p = cfg['corretor'], cfg['empreendimento'], cfg['passeio']
    cr = c['creci']
    creci = f"CRECI-{cr['uf']} {cr['numero']}-{cr['tipo']}"
    sigla = f"CRECI-{cr['uf']}"
    nome = c['nome']
    expressao = c['expressao']
    dist = os.path.join(base, 'dist')
    if os.path.isdir(dist):
        shutil.rmtree(dist)
    os.makedirs(os.path.join(dist, 'frames'))

    for x in sorted(os.listdir(os.path.join(base, p['frames_dir']))):
        if re.fullmatch(r'f\d{3}\.webp', x):
            shutil.copy2(os.path.join(base, p['frames_dir'], x), os.path.join(dist, 'frames', x))
    ext = os.path.splitext(p['intro_image'])[1].lower() or '.jpg'
    shutil.copy2(os.path.join(base, p['intro_image']), os.path.join(dist, 'intro' + ext))

    iniciais = ''.join(w[0] for w in nome.split()[:2]).upper()
    if c.get('foto'):
        fext = os.path.splitext(c['foto'])[1].lower() or '.jpg'
        shutil.copy2(os.path.join(base, c['foto']), os.path.join(dist, 'corretor' + fext))
        face = (f'<span class="face"><img src="corretor{fext}" alt="{e(nome)}, {e(expressao.lower())}" '
                f'width="112" height="168">{SHIELD}</span>')
        host = f'<img src="corretor{fext}" alt="" width="56" height="84">'
    else:
        face = (f'<span class="face"><span style="display:grid;place-items:center;width:112px;height:168px;'
                f'border-radius:18px;border:2px solid var(--accent);font:600 34px Outfit,sans-serif">{e(iniciais)}</span>{SHIELD}</span>')
        host = (f'<span style="display:grid;place-items:center;width:56px;height:84px;border-radius:12px;'
                f'border:2px solid var(--accent);font:600 18px Outfit,sans-serif;flex:none">{e(iniciais)}</span>')

    chapters, rail = [], []
    for cp in p['capitulos']:
        chips = ''
        if cp.get('chips'):
            chips = '\n        <div class="chips">' + ''.join(f'<span>{e(x)}</span>' for x in cp['chips']) + '</div>'
        chapters.append(f'      <article class="chap glass" data-at="{cp["at"]}">\n        <small>{e(cp["rotulo"])}</small>\n'
                        f'        <h2>{e(cp["titulo"])}</h2>\n        <p>{e(cp["texto"])}</p>{chips}\n      </article>')
        rail.append(f'        <button type="button" data-go="{cp["at"]}" aria-label="{e(cp["rotulo"])}"></button>')

    facts = '\n'.join(f'          <li><b>{e(f["titulo"])}</b><span>{e(f["sub"])}</span></li>' for f in m['fatos'])
    nota_prog = f'<p class="mcmv">{e(m["nota_programa"])}</p>' if m.get('nota_programa') else ''
    interesse = ''.join(f'<a class="wa" data-int="{e(x)}" href="#" target="_blank" rel="noopener">{e(x)}</a>' for x in m['interesse'])
    wa = c['whatsapp']
    local = wa[2:]
    wa_display = f'({local[:2]}) {local[2:-4]}-{local[-4:]}'

    perks = [{'at': k['at'], 'to': k['to'], 'i': k['i'], 't': e(k['t']), 's': e(k['s'])} for k in p['perks']]
    cfg_js = {
        'whatsapp': wa, 'frames': n, 'intro_fade': p['intro_fade'], 'video_start': p['video_start'],
        'intro_image': 'intro' + ext, 'perks': perks, 'msg_visita': cfg['mensagens']['visita'],
    }
    cfg_json = json.dumps(cfg_js, ensure_ascii=False).replace('</', '<\\/')

    valores = {
        'TITLE': e(m['titulo_pagina']), 'META_DESC': e(m['meta_descricao']), 'NOME': e(nome),
        'EXPRESSAO': e(expressao), 'EXPRESSAO_MIN': e(expressao.lower()), 'CRECI': e(creci),
        'CRECI_NUM': e(cr['numero']), 'CRECI_SIGLA': e(sigla), 'CRECI_URL': e(c['creci_url']),
        'CONSELHO_NOME': e(c['conselho_nome']), 'REGISTRADO': 'registrada' if c['genero'] == 'F' else 'registrado', 'EMP_NOME': e(m['nome']), 'HERO_KICK': e(m['hero']['kicker']),
        'HERO_H1': e(m['hero']['h1']), 'HERO_P': e(m['hero']['p']), 'CHAPTERS': '\n'.join(chapters),
        'RAIL': '\n'.join(rail), 'NOTA_IMAGENS': e(m['nota_imagens']), 'FACE': face, 'HOST_IMG': host,
        'WA_DISPLAY': e(wa_display), 'FACTS': facts, 'NOTA_PROGRAMA': nota_prog,
        'INTERESSE_CHIPS': interesse, 'LAST_FRAME': f'f{n:03d}.webp', 'CFG_JSON': cfg_json,
    }
    with open(TEMPLATE, encoding='utf-8') as fh:
        out = fh.read()
    for k, v in valores.items():
        out = out.replace('{{' + k + '}}', v)
    sobra = re.findall(r'\{\{[A-Z_0-9]+\}\}', out)
    if sobra:
        print('✖ NÃO MONTEI — o template tem marcadores sem valor:', ', '.join(sorted(set(sobra))))
        return 1
    with open(os.path.join(dist, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(out)
    open(os.path.join(dist, '.nojekyll'), 'w').close()
    tam = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(dist) for f in fs)
    print(f'✓ montado em {dist} · {n} quadros · {tam / 1e6:.1f} MB')
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(montar(sys.argv[1], '--checar' in sys.argv))
