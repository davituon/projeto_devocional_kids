
# app.py — Devocional Eu & Deus Kids
import logging
import json
import os
import base64
import tempfile
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory, Response
from datetime import datetime
from config import BASE_DIR, ASSETS_DIR, PASTA_PDF, PASTA_IMG, DATA_FILE, HOST, PORT, DEBUG
from gerador import gerar_layout_4_modulos

# ── LOGGING ──
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ── VALIDAÇÃO DE ESTRUTURA ──
def validar_estrutura():
    necessarios = {
        'templates/index.html'  : 'HTML Principal',
        'templates/leitura.html': 'HTML Leitura',
        'config.py'             : 'Configurações',
        'gerador.py'            : 'Gerador',
    }
    logger.info("=" * 50)
    logger.info("VALIDANDO ESTRUTURA DO PROJETO")
    faltando = []
    for arq, desc in necessarios.items():
        p = Path(arq)
        if p.exists():
            logger.info(f"  OK  {arq} ({desc})")
        else:
            logger.error(f"  FALTA  {arq} ({desc})")
            faltando.append(arq)
    logger.info("=" * 50)
    if faltando:
        raise FileNotFoundError(f"Faltando: {faltando}")
    logger.info("ESTRUTURA OK!")

try:
    validar_estrutura()
except FileNotFoundError as e:
    logger.critical(f"ERRO CRÍTICO: {e}")
    exit(1)

# ── FLASK ──
app = Flask(__name__)

# ── AUXILIARES ──
def formatar_data_br(data_iso):
    if not data_iso:
        return ""
    try:
        dt = datetime.fromisoformat(str(data_iso))
        return dt.strftime('%d/%m/%Y')
    except Exception:
        return str(data_iso)[:10]

def processar_imagem_base64(b64):
    if not b64:
        return None
    try:
        if ',' in b64:
            b64 = b64.split(',')[1]
        dados = base64.b64decode(b64)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
        tmp.write(dados)
        tmp.close()
        return tmp.name
    except Exception as e:
        logger.error(f"Erro ao processar imagem base64: {e}")
        return None

def carregar_historico():
    if not DATA_FILE.exists():
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            dados = json.load(f)
        dados.sort(key=lambda x: x.get('data', ''), reverse=True)
        for d in dados:
            d['data_br'] = formatar_data_br(d.get('data'))
        return dados
    except Exception as e:
        logger.error(f"Erro ao carregar histórico: {e}")
        return []

# ── ROTAS PRINCIPAIS ──
@app.route('/')
def index():
    return render_template('index.html', historico=carregar_historico())

@app.route('/leitura')
def leitura():
    todos     = carregar_historico()
    hoje_str  = datetime.now().date().isoformat()
    destaque  = None
    historico = []
    for item in todos:
        data_item = item.get('data', '')[:10]
        if destaque is None and data_item == hoje_str:
            destaque = item
        else:
            historico.append(item)
    if destaque is None and todos:
        destaque  = todos[0]
        historico = todos[1:]
    return render_template('leitura.html', hoje=destaque, historico=historico)

@app.route('/gerar', methods=['POST'])
def gerar():
    try:
        dados    = request.json
        imgs_b64 = dados.pop('caminhos_imagens', [None]*4)
        caminhos = [processar_imagem_base64(b) for b in imgs_b64]

        resultado = gerar_layout_4_modulos(dados, caminhos)

        # Limpa temporários
        for c in caminhos:
            if c and os.path.exists(c):
                try: os.remove(c)
                except: pass

        # Salva no histórico
        historico = carregar_historico()
        id_atual  = dados.get('id') or datetime.now().strftime("%Y%m%d%H%M%S")
        dados.update({
            'id'  : id_atual,
            'data': datetime.now().isoformat(),
            **resultado
        })
        historico = [h for h in historico if h.get('id') != id_atual]
        historico.insert(0, dados)

        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(historico, f, ensure_ascii=False, indent=2)

        logger.info(f"Devocional gerado: {dados.get('tema')}")
        return jsonify({
            'sucesso': True,
            'pdf'    : resultado.get('pdf'),
            'jpg'    : resultado.get('jpg'),
        })
    except Exception as e:
        logger.error(f"Erro ao gerar: {e}", exc_info=True)
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

@app.route('/carregar/<id>')
def carregar(id):
    for item in carregar_historico():
        if item.get('id') == id:
            for k in ('pdf_path','jpg_path','data_br'):
                item.pop(k, None)
            return jsonify(item)
    return jsonify({})

@app.route('/excluir/<id>', methods=['DELETE'])
def excluir(id):
    try:
        historico = carregar_historico()
        novo = [h for h in historico if str(h.get('id')) != str(id)]
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(novo, f, ensure_ascii=False, indent=2)
        return jsonify({'sucesso': True})
    except Exception as e:
        logger.error(f"Erro ao excluir: {e}")
        return jsonify({'sucesso': False})

# ── DOWNLOAD ──
@app.route('/baixar/<path:filename>')
def baixar_pdf(filename):
    """PDF — sempre força download"""
    return send_from_directory(str(PASTA_PDF), filename, as_attachment=True)

@app.route('/baixar_imagem/<path:filename>')
def baixar_imagem(filename):
    """
    JPG — duplo comportamento:
    - Sem ?dl=1  → inline (preview na tela)
    - Com ?dl=1  → força download
    """
    forcar = request.args.get('dl', '0') == '1'
    return send_from_directory(str(PASTA_IMG), filename, as_attachment=forcar)

# ── ASSETS (logo e fundo) ──
@app.route('/assets/<path:filename>')
def assets(filename):
    """Serve logo, fundo e outros assets"""
    return send_from_directory(str(ASSETS_DIR), filename)

# ── THUMBNAIL ──
@app.route('/api/thumbnail/<id>')
def api_thumbnail(id):
    for item in carregar_historico():
        if item.get('id') == id:
            jpg_path = item.get('jpg_path')
            if jpg_path and os.path.exists(jpg_path):
                return send_from_directory(
                    os.path.dirname(jpg_path),
                    os.path.basename(jpg_path)
                )
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
        <defs>
          <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%"   style="stop-color:#FF6B35"/>
            <stop offset="100%" style="stop-color:#8B5CF6"/>
          </linearGradient>
        </defs>
        <rect width="200" height="200" fill="url(#g)"/>
        <text x="100" y="105" text-anchor="middle"
              fill="white" font-size="13" font-weight="bold">Devocional</text>
    </svg>'''
    return Response(svg, mimetype='image/svg+xml')

# ── LOGS ──
@app.before_request
def log_req():
    logger.debug(f">> {request.method} {request.path}")

@app.after_request
def log_resp(r):
    logger.debug(f"<< {r.status_code} {request.path}")
    return r

# ── START ──
if __name__ == '__main__':
    logger.info(f"Servidor em http://{HOST}:{PORT}")
    app.run(debug=DEBUG, host=HOST, port=PORT)