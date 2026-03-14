
# setup.py
import os
from pathlib import Path

def criar_estrutura():
    """Cria a estrutura de pastas e arquivos necessários"""
    
    base_dir = Path(__file__).parent
    
    # Pastas a criar
    pastas = [
        'static/css',
        'static/js',
        'templates',
        'assets',
        'data',
        'output/pdf',
        'output/imagens'
    ]
    
    print("🔨 Criando estrutura de pastas...")
    for pasta in pastas:
        caminho = base_dir / pasta
        caminho.mkdir(parents=True, exist_ok=True)
        print(f"✅ {pasta}")
    
    # Verifica se os arquivos principais existem
    arquivos_necessarios = {
        'static/css/style.css': 'CSS não encontrado',
        'static/js/script.js': 'JavaScript não encontrado',
        'templates/index.html': 'HTML não encontrado'
    }
    
    print("\n📋 Verificando arquivos...")
    arquivos_faltando = []
    
    for arquivo, mensagem in arquivos_necessarios.items():
        caminho = base_dir / arquivo
        if caminho.exists():
            print(f"✅ {arquivo}")
        else:
            print(f"❌ {arquivo} - {mensagem}")
            arquivos_faltando.append(arquivo)
    
    if arquivos_faltando:
        print(f"\n⚠️  Arquivos faltando: {', '.join(arquivos_faltando)}")
        print("📝 Você precisa criar esses arquivos com o conteúdo fornecido.")
    else:
        print("\n✅ Todos os arquivos estão no lugar!")
    
    return len(arquivos_faltando) == 0

if __name__ == '__main__':
    sucesso = criar_estrutura()
    if sucesso:
        print("\n🎉 Estrutura pronta! Execute: python app.py")
    else:
        print("\n⚠️  Crie os arquivos faltando e execute novamente.")