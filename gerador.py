
# gerador.py — Devocional Eu & Deus Kids
import logging
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config import FONTES_DIR, PASTA_PDF, PASTA_IMG, LOGO_PATH, FUNDO_PATH

logger = logging.getLogger(__name__)

# ── PALETA ──
COR_LARANJA        = (255, 107,  53)
COR_ROXO           = (155,  89, 182)
COR_CORAL          = (231,  76,  60)
COR_DOURADO        = (243, 156,  18)
COR_AMARELO_PASTEL = (255, 253, 208)
COR_VERDE_MENTA    = (240, 255, 240)
COR_VERDE_BORDA    = ( 39, 174,  96)
COR_BRANCO         = (255, 255, 255)
COR_PRETO          = ( 30,  30,  30)
COR_CINZA_BOLINHA  = (220, 220, 220)
COR_CINZA_SOMBRA   = (180, 180, 180)
CORES_MODULOS      = [(52,152,219),(39,174,96),(142,68,173),(231,76,60)]
SIMBOLOS_MODULOS   = ['★','♦','●','♥']
TITULOS_MODULOS    = ['A HISTÓRIA','O ENSINO','O DESAFIO','A ORAÇÃO']

# ── FONTES ──
def _tentar_fonte(nome, tamanho):
    try:
        return ImageFont.truetype(str(FONTES_DIR / nome), tamanho)
    except (IOError, OSError):
        logger.warning(f"Fonte '{nome}' não encontrada. Usando default.")
        return ImageFont.load_default()

def carregar_fontes(s_tema=52, s_secao=36, s_corpo=28, s_frase=32):
    return {
        'brand'  : _tentar_fonte('comicbd.ttf',  58),
        'tema'   : _tentar_fonte('georgiab.ttf', s_tema),
        'secao'  : _tentar_fonte('arialbd.ttf',  s_secao),
        'corpo'  : _tentar_fonte('arial.ttf',    s_corpo),
        'frase'  : _tentar_fonte('georgiai.ttf', s_frase),
        'legenda': _tentar_fonte('arialbd.ttf',  20),
        'ref'    : _tentar_fonte('arialbd.ttf',  s_secao - 4),
    }

def calcular_tamanhos_fonte(dados):
    vol = sum(len(dados.get(k,'') or '')
              for k in ('tema','versiculo','mensagem','aplicacao','oracao','frase'))
    if vol > 1500: return 44, 32, 24, 28
    if vol > 1000: return 48, 34, 26, 30
    return 52, 36, 28, 32

# ── AUXILIARES ──
def limpar_nome_arquivo(nome):
    limpo = re.sub(r'[^a-zA-Z0-9 ]', '', str(nome))
    return (limpo.strip().replace(' ', '_')[:20] or 'Devocional')

def _interpolar_cor(c1, c2, t):
    return tuple(int(c1[i] + (c2[i]-c1[i])*t) for i in range(3))

def _altura_linha(fonte):
    try:
        bb = fonte.getbbox('Ag')
        return bb[3] - bb[1]
    except Exception:
        return getattr(fonte, 'size', 20)

def escrever_texto(draw, texto, x, y, largura_max, fonte,
                   cor=COR_PRETO, espaco=6):
    if not texto:
        return y
    alt      = _altura_linha(fonte)
    palavras = str(texto).split()
    linha    = ''
    y_cur    = y
    for p in palavras:
        teste = (linha + ' ' + p).strip()
        try:
            larg = draw.textlength(teste, font=fonte)
        except Exception:
            larg = len(teste) * getattr(fonte, 'size', 12) * 0.6
        if larg <= largura_max:
            linha = teste
        else:
            if linha:
                draw.text((x, y_cur), linha, fill=cor, font=fonte)
                y_cur += alt + espaco
            linha = p
    if linha:
        draw.text((x, y_cur), linha, fill=cor, font=fonte)
        y_cur += alt + espaco
    return y_cur

def calcular_altura_texto(draw, texto, largura_max, fonte, espaco=6):
    if not texto:
        return 0
    alt      = _altura_linha(fonte)
    palavras = str(texto).split()
    linha    = ''
    linhas   = 0
    for p in palavras:
        teste = (linha + ' ' + p).strip()
        try:
            larg = draw.textlength(teste, font=fonte)
        except Exception:
            larg = len(teste) * getattr(fonte, 'size', 12) * 0.6
        if larg <= largura_max:
            linha = teste
        else:
            linhas += 1
            linha   = p
    if linha:
        linhas += 1
    return linhas * (alt + espaco)

# ── COMPONENTES ──
def desenhar_fundo(draw, img_pag, width, height):
    """Fundo.jpg com 15% opacidade; fallback: bolinhas"""
    draw.rectangle([(0,0),(width,height)], fill=COR_BRANCO)
    try:
        fundo = Image.open(str(FUNDO_PATH)).convert('RGBA')
        fundo = fundo.resize((width, height), Image.Resampling.LANCZOS)
        r, g, b, a = fundo.split()
        a = a.point(lambda x: int(x * 0.15))
        fundo.putalpha(a)
        img_pag.paste(fundo, (0, 0), fundo)
        logger.info("Fundo carregado com sucesso.")
    except (IOError, OSError) as e:
        logger.warning(f"Fundo não carregado: {e}. Usando bolinhas.")
        r = 3
        for row, y in enumerate(range(0, height, 55)):
            off = 27 if row % 2 else 0
            for x in range(off, width, 55):
                draw.ellipse([(x-r,y-r),(x+r,y+r)], fill=COR_CINZA_BOLINHA)

def desenhar_cabecalho(draw, img_pag, width, fontes, altura=140):
    """Degradê laranja→roxo + logo 7.png + título + estrelas"""
    # Degradê
    for y in range(altura):
        t = y / altura
        draw.line([(0,y),(width,y)],
                  fill=_interpolar_cor(COR_LARANJA, COR_ROXO, t))

    # Logo
    x_titulo = 40
    try:
        logo   = Image.open(str(LOGO_PATH)).convert('RGBA')
        logo_h = altura - 20
        logo_w = int(logo.width * (logo_h / logo.height))
        logo   = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
        img_pag.paste(logo, (20, 10), logo)
        x_titulo = logo_w + 50
        logger.info("Logo carregado com sucesso.")
    except (IOError, OSError) as e:
        logger.warning(f"Logo não carregado: {e}")

    # Estrelas decorativas
    estrelas_pos = [(x_titulo+10,8),(x_titulo+80,70),
                    (900,15),(1050,22),(1190,80)]
    for px, py in estrelas_pos:
        try:
            draw.text((px,py), '★', fill=(255,255,255), font=fontes['legenda'])
        except Exception:
            pass

    # Título
    titulo = 'DEVOCIONAL EU & DEUS KIDS'
    try:
        tw = draw.textlength(titulo, font=fontes['brand'])
        tx = x_titulo + (width - x_titulo - tw) // 2
    except Exception:
        tx = width // 4
    draw.text((tx, 14), titulo, fill=COR_BRANCO, font=fontes['brand'])

    # Subtítulo
    sub = '♦  Crescendo com Deus todos os dias  ♦'
    try:
        sw = draw.textlength(sub, font=fontes['legenda'])
        sx = x_titulo + (width - x_titulo - sw) // 2
    except Exception:
        sx = width // 4
    draw.text((sx, 90), sub, fill=(255, 230, 200), font=fontes['legenda'])

def desenhar_badge(draw, x, y, largura, simbolo, titulo, cor, fontes):
    h = 48
    draw.rectangle([(x+3,y+3),(x+largura+3,y+h+3)], fill=COR_CINZA_SOMBRA)
    draw.rectangle([(x,y),(x+largura,y+h)], fill=cor)
    texto = f'  {simbolo}  {titulo}  '
    try:
        draw.text((x+14, y+10), texto, fill=COR_BRANCO, font=fontes['secao'])
    except Exception:
        draw.text((x+14, y+10), texto, fill=COR_BRANCO, font=fontes['legenda'])
    return y + h

def desenhar_box(draw, x, y, largura, altura, cor_borda, cor_fundo=COR_BRANCO):
    draw.rectangle([(x+4,y+4),(x+largura+4,y+altura+4)], fill=COR_CINZA_SOMBRA)
    draw.rectangle([(x,y),(x+largura,y+altura)],
                   fill=cor_fundo, outline=cor_borda, width=3)

def desenhar_separador(draw, x, y, largura):
    cores = [COR_LARANJA, COR_DOURADO, COR_VERDE_BORDA,
             (52,152,219), COR_ROXO, COR_CORAL]
    r, esp = 5, 18
    for i, cx in enumerate(range(x, x+largura, esp)):
        draw.ellipse([(cx,y-r),(cx+r*2,y+r)], fill=cores[i % len(cores)])

def colocar_imagem(img_pag, caminho, x, y, w, h, cor, numero, fontes):
    draw = ImageDraw.Draw(img_pag)
    draw.rectangle([(x,y),(x+w,y+h)], fill=(248,248,248),
                   outline=cor, width=4)
    draw.ellipse([(x+8,y+8),(x+36,y+36)], fill=cor)
    try:
        draw.text((x+22,y+22), str(numero), fill=COR_BRANCO,
                  font=fontes['legenda'], anchor='mm')
    except Exception:
        draw.text((x+14,y+12), str(numero), fill=COR_BRANCO,
                  font=fontes['legenda'])
    if not caminho or not Path(caminho).exists():
        try:
            draw.text((x+w//2,y+h//2), 'Sem imagem',
                      fill=COR_CINZA_SOMBRA, font=fontes['legenda'], anchor='mm')
        except Exception:
            pass
        return
    try:
        im = Image.open(caminho).convert('RGBA')
        im.thumbnail((w-12, h-12), Image.Resampling.LANCZOS)
        wi, hi = im.size
        img_pag.paste(im, (x+(w-wi)//2, y+(h-hi)//2), im)
    except (IOError, OSError) as e:
        logger.error(f"Erro I/O imagem '{caminho}': {e}")
    except Exception as e:
        logger.error(f"Erro imagem '{caminho}': {e}")

def desenhar_rodape(draw, width, height, fontes):
    alt = 50
    y0  = height - alt
    for y in range(y0, height):
        t = (y-y0) / alt
        draw.line([(0,y),(width,y)],
                  fill=_interpolar_cor(COR_CORAL, COR_ROXO, t))
    msg = '♦  Continue crescendo com Deus todos os dias!  ♦'
    try:
        mw = draw.textlength(msg, font=fontes['legenda'])
    except Exception:
        mw = width // 2
    draw.text(((width-mw)//2, y0+16), msg,
              fill=COR_BRANCO, font=fontes['legenda'])

# ── FUNÇÃO PRINCIPAL ──
def gerar_layout_4_modulos(dados, caminhos_imagens=None):
    if caminhos_imagens is None:
        caminhos_imagens = [None, None, None, None]

    WIDTH, HEIGHT = 1240, 1754
    PAD = 14

    s_tema, s_secao, s_corpo, s_frase = calcular_tamanhos_fonte(dados)
    fontes = carregar_fontes(s_tema, s_secao, s_corpo, s_frase)

    img  = Image.new('RGB', (WIDTH, HEIGHT), COR_BRANCO)
    draw = ImageDraw.Draw(img)

    desenhar_fundo(draw, img, WIDTH, HEIGHT)
    desenhar_cabecalho(draw, img, WIDTH, fontes, altura=140)

    X_DIV  = int(WIDTH * 0.60)
    MARG   = 30
    LARG_T = X_DIV - MARG - 20
    X_IMG  = X_DIV + 20
    LARG_I = WIDTH - X_IMG - 20
    ALT_I  = 320

    draw.line([(X_DIV,150),(X_DIV,HEIGHT-60)],
              fill=COR_CINZA_BOLINHA, width=2)

    y = 158

    for i in range(4):
        cor   = CORES_MODULOS[i]
        simb  = SIMBOLOS_MODULOS[i]
        tit   = TITULOS_MODULOS[i]
        y_ini = y

        y_badge = desenhar_badge(draw, MARG, y, LARG_T, simb, tit, cor, fontes)
        y_cont  = y_badge + 10

        if i == 0:
            # Tema
            tema = (dados.get('tema','') or 'TEMA NÃO INFORMADO').upper()
            y_cont = escrever_texto(draw, tema,
                                    MARG+PAD, y_cont,
                                    LARG_T-PAD*2,
                                    fontes['tema'], cor)
            y_cont += 10

            # Versículo
            vers = f'"{dados.get("versiculo","Versículo não informado.")}"'
            ref  = dados.get('ref','')
            h_v  = calcular_altura_texto(draw, vers,
                                         LARG_T-PAD*2, fontes['corpo']) + 60
            desenhar_box(draw, MARG, y_cont, LARG_T, h_v,
                         COR_DOURADO, COR_AMARELO_PASTEL)
            escrever_texto(draw, vers,
                           MARG+PAD, y_cont+PAD,
                           LARG_T-PAD*2, fontes['corpo'])
            if ref:
                try:
                    draw.text((MARG+LARG_T-PAD, y_cont+h_v-26),
                              ref, fill=(0,0,128),
                              font=fontes['ref'], anchor='rm')
                except Exception:
                    draw.text((MARG+PAD, y_cont+h_v-26),
                              ref, fill=(0,0,128), font=fontes['ref'])
            y_cont = y_cont + h_v + 10

        else:
            campo_map = {1:'mensagem', 2:'aplicacao', 3:'oracao'}
            txt = dados.get(campo_map[i],'') or ''
            cf  = COR_VERDE_MENTA if i == 3 else COR_BRANCO
            hb  = max(calcular_altura_texto(draw, txt,
                                            LARG_T-PAD*2, fontes['corpo'])
                      + PAD*2 + 20, 80)
            desenhar_box(draw, MARG, y_cont, LARG_T, hb, cor, cf)
            y_cont = escrever_texto(draw, txt,
                                    MARG+PAD, y_cont+PAD,
                                    LARG_T-PAD*2, fontes['corpo']) + 10

            if i == 3:
                frase = dados.get('frase','') or ''
                if frase:
                    hf = max(calcular_altura_texto(draw, frase,
                                                   LARG_T-PAD*2,
                                                   fontes['frase'])
                             + PAD*2 + 40, 80)
                    desenhar_box(draw, MARG, y_cont, LARG_T, hf,
                                 COR_VERDE_BORDA, COR_VERDE_MENTA)
                    label = '❤  GUARDAR NO CORAÇÃO  ❤'
                    try:
                        lw = draw.textlength(label, font=fontes['legenda'])
                    except Exception:
                        lw = LARG_T // 2
                    draw.text((MARG+(LARG_T-lw)//2, y_cont+8),
                              label, fill=COR_VERDE_BORDA,
                              font=fontes['legenda'])
                    y_cont = escrever_texto(draw, frase,
                                            MARG+PAD, y_cont+36,
                                            LARG_T-PAD*2,
                                            fontes['frase']) + 10

        # Imagem coluna direita
        colocar_imagem(img, caminhos_imagens[i],
                       X_IMG, y_ini, LARG_I, ALT_I,
                       cor, i+1, fontes)

        # Y dinâmico
        y = max(y_ini + ALT_I + 10, y_cont + 10)

        # Separador
        if i < 3:
            desenhar_separador(draw, MARG, y+8,
                               LARG_T + LARG_I + 20)
            y += 28

    desenhar_rodape(draw, WIDTH, HEIGHT, fontes)

    # Salvar
    nome     = limpar_nome_arquivo(dados.get('tema','Devocional'))
    path_pdf = PASTA_PDF / f'{nome}.pdf'
    path_jpg = PASTA_IMG / f'{nome}.jpg'
    rgb      = img.convert('RGB')
    rgb.save(str(path_pdf), 'PDF', resolution=100.0)
    rgb.save(str(path_jpg), 'JPEG', quality=95)

    logger.info(f'Layout gerado: {nome}')
    return {
        'pdf'     : path_pdf.name,
        'jpg'     : path_jpg.name,
        'pdf_path': str(path_pdf),
        'jpg_path': str(path_jpg),
    }