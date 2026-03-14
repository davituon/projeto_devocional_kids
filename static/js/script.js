
// ============================================
// DEVOCIONAL KIDS - SCRIPT PRINCIPAL COMPLETO
// ============================================

// VARIÁVEIS GLOBAIS
const caminhos_imagens = [null, null, null, null];
const limites = {
    tema: 80,
    ref: 50,
    versiculo: 200,
    mensagem: 350,
    aplicacao: 250,
    oracao: 250,
    frase: 100
};

// ============================================
// INICIALIZAÇÃO
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    inicializarAbas();
    inicializarAbasInternas();
    inicializarUploadImagens();
    inicializarContadores();
    inicializarDragDrop();
    carregarGaleria();
    inicializarUploadArquivo();
});

// ============================================
// SISTEMA DE ABAS PRINCIPAIS
// ============================================

function inicializarAbas() {
    const tabBtns = document.querySelectorAll('.tabs .tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const tabName = this.getAttribute('data-tab');
            
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            this.classList.add('active');
            document.getElementById(tabName).classList.add('active');
            
            // Carrega galeria quando clica em Leitura
            if (tabName === 'leitura') {
                carregarGaleria();
            }
        });
    });
}

// ============================================
// SISTEMA DE ABAS INTERNAS
// ============================================

function inicializarAbasInternas() {
    const tabBtnsInternos = document.querySelectorAll('.tab-btn-interno');
    const tabContentsInternos = document.querySelectorAll('.tab-content-interno');

    tabBtnsInternos.forEach(btn => {
        btn.addEventListener('click', function() {
            const tabName = this.getAttribute('data-tab-interno');
            
            tabBtnsInternos.forEach(b => b.classList.remove('active'));
            tabContentsInternos.forEach(c => c.classList.remove('active'));
            
            this.classList.add('active');
            document.getElementById(tabName).classList.add('active');
            
            if (tabName === 'preview') {
                atualizarPreview();
            }
        });
    });
}

// ============================================
// UPLOAD DE IMAGENS
// ============================================

function inicializarUploadImagens() {
    for (let i = 1; i <= 4; i++) {
        const uploadArea = document.getElementById(`upload-${i}`);
        const fileInput = document.getElementById(`img-${i}`);

        if (!uploadArea || !fileInput) continue;

        uploadArea.addEventListener('click', () => fileInput.click());

        fileInput.addEventListener('change', (e) => {
            processarImagem(i, e.target.files[0]);
        });
    }
}

function inicializarDragDrop() {
    for (let i = 1; i <= 4; i++) {
        const uploadArea = document.getElementById(`upload-${i}`);

        if (!uploadArea) continue;

        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '#004E89';
            uploadArea.style.background = 'rgba(0, 78, 137, 0.1)';
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.style.borderColor = '#FF6B35';
            uploadArea.style.background = '';
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '#FF6B35';
            uploadArea.style.background = '';
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                processarImagem(i, files[0]);
            }
        });
    }
}

function processarImagem(indice, arquivo) {
    if (!arquivo || !arquivo.type.startsWith('image/')) {
        alert('❌ Por favor, selecione uma imagem válida!');
        return;
    }

    const reader = new FileReader();
    reader.onload = function(e) {
        const preview = document.getElementById(`preview-${indice}`);
        preview.innerHTML = `<img src="${e.target.result}" alt="Preview ${indice}">`;
        preview.classList.add('active');
        
        caminhos_imagens[indice - 1] = e.target.result;
    };
    reader.readAsDataURL(arquivo);
}

function removerImagem(indice) {
    document.getElementById(`img-${indice}`).value = '';
    document.getElementById(`preview-${indice}`).innerHTML = '';
    document.getElementById(`preview-${indice}`).classList.remove('active');
    caminhos_imagens[indice - 1] = null;
}

// ============================================
// CONTADORES DE CARACTERES
// ============================================

function inicializarContadores() {
    Object.keys(limites).forEach(campo => {
        const elemento = document.getElementById(campo);
        if (elemento) {
            elemento.addEventListener('input', () => atualizarContador(campo));
        }
    });
}

function atualizarContador(campo) {
    const elemento = document.getElementById(campo);
    const contador = document.getElementById(`${campo}-count`);
    const texto = elemento.value;
    const limite = limites[campo];
    
    contador.textContent = texto.length;
    
    if (texto.length > limite) {
        contador.parentElement.style.color = '#E74C3C';
    } else if (texto.length > limite * 0.8) {
        contador.parentElement.style.color = '#F39C12';
    } else {
        contador.parentElement.style.color = '#BDC3C7';
    }
}

// ============================================
// PREVIEW
// ============================================

function atualizarPreview() {
    const dados = coletarDados();
    const previewContent = document.getElementById('previewContent');
    
    if (!dados.tema) {
        previewContent.innerHTML = '<p class="preview-empty">Preencha pelo menos o tema para ver o preview</p>';
        return;
    }

    let html = `
        <div class="preview-section">
            <h3>📌 Tema do Dia</h3>
            <p><strong>${dados.tema}</strong></p>
        </div>
        
        <div class="preview-section">
            <h3>📖 Referência Bíblica</h3>
            <p>${dados.ref || 'Não informada'}</p>
        </div>
        
        <div class="preview-section">
            <h3>✨ Versículo Chave</h3>
            <p><em>"${dados.versiculo || 'Não informado'}"</em></p>
        </div>
        
        <div class="preview-section">
            <h3>💡 O que aprendemos?</h3>
            <p>${dados.mensagem || 'Não informado'}</p>
        </div>
        
        <div class="preview-section">
            <h3>🚀 Desafio Prático</h3>
            <p>${dados.aplicacao || 'Não informado'}</p>
        </div>
        
        <div class="preview-section">
            <h3>🙏 Oração</h3>
            <p>${dados.oracao || 'Não informada'}</p>
        </div>
        
        <div class="preview-section">
            <h3>⭐ Frase para Gravar</h3>
            <p><strong>"${dados.frase || 'Não informada'}"</strong></p>
        </div>
    `;
    
    previewContent.innerHTML = html;
}

// ============================================
// COLETA DE DADOS
// ============================================

function coletarDados() {
    return {
        tema: document.getElementById('tema').value,
        ref: document.getElementById('ref').value,
        versiculo: document.getElementById('versiculo').value,
        mensagem: document.getElementById('mensagem').value,
        aplicacao: document.getElementById('aplicacao').value,
        oracao: document.getElementById('oracao').value,
        frase: document.getElementById('frase').value,
        caminhos_imagens: caminhos_imagens
    };
}

// ============================================
// GERAÇÃO DO DEVOCIONAL
// ============================================

async function gerarDevocional() {
    const dados = coletarDados();

    if (!dados.tema.trim()) {
        mostrarErro('❌ Por favor, preencha o tema do dia!');
        return;
    }

    mostrarModal('loadingModal');

    try {
        const response = await fetch('/gerar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(dados)
        });

        const resultado = await response.json();

        if (resultado.sucesso) {
            fecharModal('loadingModal');
            mostrarSucesso('✅ Devocional gerado com sucesso!\n\nVerifique o histórico para baixar.');
            
            setTimeout(() => {
                location.reload();
            }, 2000);
        } else {
            fecharModal('loadingModal');
            mostrarErro(`❌ Erro: ${resultado.erro}`);
        }
    } catch (erro) {
        fecharModal('loadingModal');
        mostrarErro(`❌ Erro ao conectar com o servidor: ${erro.message}`);
    }
}

// ============================================
// HISTÓRICO
// ============================================

async function carregarDevocional(id) {
    try {
        const response = await fetch(`/carregar/${id}`);
        const dados = await response.json();

        if (dados.id) {
            document.getElementById('tema').value = dados.tema || '';
            document.getElementById('ref').value = dados.ref || '';
            document.getElementById('versiculo').value = dados.versiculo || '';
            document.getElementById('mensagem').value = dados.mensagem || '';
            document.getElementById('aplicacao').value = dados.aplicacao || '';
            document.getElementById('oracao').value = dados.oracao || '';
            document.getElementById('frase').value = dados.frase || '';

            Object.keys(limites).forEach(campo => atualizarContador(campo));

            document.querySelector('[data-tab="criar"]').click();
            document.querySelector('[data-tab-interno="texto"]').click();

            window.scrollTo({ top: 0, behavior: 'smooth' });
            mostrarSucesso('✅ Devocional carregado com sucesso!');
        }
    } catch (erro) {
        mostrarErro(`❌ Erro ao carregar devocional: ${erro.message}`);
    }
}

async function excluirDevocional(id) {
    if (!confirm('⚠️ Tem certeza que deseja excluir este devocional?')) {
        return;
    }

    try {
        const response = await fetch(`/excluir/${id}`, {
            method: 'DELETE'
        });

        const resultado = await response.json();

        if (resultado.sucesso) {
            mostrarSucesso('✅ Devocional excluído com sucesso!');
            setTimeout(() => {
                location.reload();
            }, 1500);
        } else {
            mostrarErro('❌ Erro ao excluir devocional');
        }
    } catch (erro) {
        mostrarErro(`❌ Erro: ${erro.message}`);
    }
}

// ============================================
// LIMPEZA DO FORMULÁRIO
// ============================================

function limparFormulario() {
    if (!confirm('⚠️ Tem certeza que deseja limpar todos os dados?')) {
        return;
    }

    document.getElementById('formDevocional').reset();
    
    for (let i = 1; i <= 4; i++) {
        removerImagem(i);
    }

    Object.keys(limites).forEach(campo => atualizarContador(campo));

    document.querySelector('[data-tab-interno="texto"]').click();

    mostrarSucesso('✅ Formulário limpo!');
}

// ============================================
// ABA LEITURA (GALERIA) - VERSÃO CORRIGIDA
// ============================================

async function carregarGaleria() {
    try {
        const response = await fetch('/api/galeria');
        const dados = await response.json();
        
        const galeria = document.getElementById('galeria');
        
        if (!galeria) {
            console.error('Elemento galeria não encontrado');
            return;
        }
        
        if (dados.length === 0) {
            galeria.innerHTML = '<p class="empty-message">Nenhum devocional criado ainda</p>';
            return;
        }
        
        // Armazena dados globais para filtros
        window.dadosGaleria = dados;
        
        // Renderiza galeria
        renderizarGaleria(dados);
        
    } catch (erro) {
        console.error('Erro ao carregar galeria:', erro);
        const galeria = document.getElementById('galeria');
        if (galeria) {
            galeria.innerHTML = '<p class="empty-message">Erro ao carregar devocionais</p>';
        }
    }
}

function renderizarGaleria(dados) {
    const galeria = document.getElementById('galeria');
    
    if (dados.length === 0) {
        galeria.innerHTML = '<p class="empty-message">Nenhum devocional encontrado</p>';
        return;
    }
    
    galeria.innerHTML = dados.map(item => `
        <div class="galeria-item" data-id="${item.id}">
            <div class="galeria-imagem-container">
                <img src="/api/thumbnail/${item.id}" alt="${item.tema}" class="galeria-imagem" loading="lazy">
                <div class="galeria-overlay">
                    <button class="btn-overlay" onclick="visualizarDevocional('${item.id}')">👁️ Visualizar</button>
                </div>
            </div>
            <div class="galeria-info">
                <h4 title="${item.tema}">${item.tema.substring(0, 40)}${item.tema.length > 40 ? '...' : ''}</h4>
                <p class="galeria-ref">${item.ref || 'Sem referência'}</p>
                <p class="galeria-data">📅 ${item.data_br}</p>
                <div class="galeria-actions">
                    <a href="/baixar/${item.pdf_name}" class="btn-small btn-success" title="Baixar PDF">📥 PDF</a>
                    <button class="btn-small" onclick="carregarDevocional('${item.id}')" title="Editar">✏️ Editar</button>
                    <button class="btn-small btn-danger" onclick="excluirDevocional('${item.id}')" title="Excluir">🗑️ Excluir</button>
                </div>
            </div>
        </div>
    `).join('');
}


function visualizarDevocional(id) {
    try {
        const devocional = window.dadosGaleria.find(d => d.id === id);
        
        if (!devocional) {
            mostrarErro('❌ Devocional não encontrado');
            return;
        }
        
        // Cria modal de visualização
        const modal = document.createElement('div');
        modal.className = 'modal-visualizacao active';
        modal.innerHTML = `
            <div class="modal-visualizacao-content">
                <button class="btn-fechar-modal" onclick="this.closest('.modal-visualizacao').remove()">✕</button>
                
                <div class="visualizacao-header">
                    <h2>${devocional.tema}</h2>
                    <p class="visualizacao-ref">${devocional.ref}</p>
                </div>
                
                <div class="visualizacao-body">
                    <div class="visualizacao-imagem">
                        <img src="/api/thumbnail/${id}" alt="${devocional.tema}" class="imagem-grande">
                    </div>
                    
                    <div class="visualizacao-info">
                        <div class="info-section">
                            <h3>✨ Versículo</h3>
                            <p>"${devocional.versiculo || 'Não informado'}"</p>
                        </div>
                        
                        <div class="info-section">
                            <h3>💡 Mensagem</h3>
                            <p>${devocional.mensagem || 'Não informada'}</p>
                        </div>
                        
                        <div class="info-section">
                            <h3>🚀 Desafio</h3>
                            <p>${devocional.aplicacao || 'Não informado'}</p>
                        </div>
                        
                        <div class="info-section">
                            <h3>🙏 Oração</h3>
                            <p>${devocional.oracao || 'Não informada'}</p>
                        </div>
                        
                        <div class="info-section destaque">
                            <h3>⭐ Frase para Guardar</h3>
                            <p><strong>"${devocional.frase || 'Não informada'}"</strong></p>
                        </div>
                    </div>
                </div>
                
                <div class="visualizacao-footer">
                    <a href="/baixar/${devocional.pdf_name}" class="btn btn-primary">📥 Baixar PDF</a>
                    <button class="btn btn-secondary" onclick="this.closest('.modal-visualizacao').remove()">Fechar</button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // Fecha ao clicar fora
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.remove();
            }
        });
        
    } catch (erro) {
        mostrarErro(`❌ Erro ao visualizar: ${erro.message}`);
    }
}

// ============================================
// FILTROS DA GALERIA
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    const filtroBusca = document.getElementById('filtro-busca');
    const filtroOrdem = document.getElementById('filtro-ordem');

    if (filtroBusca) {
        filtroBusca.addEventListener('input', filtrarGaleria);
    }

    if (filtroOrdem) {
        filtroOrdem.addEventListener('change', filtrarGaleria);
    }
});

function filtrarGaleria() {
    if (!window.dadosGaleria) return;
    
    const busca = document.getElementById('filtro-busca')?.value.toLowerCase() || '';
    const ordem = document.getElementById('filtro-ordem')?.value || 'recente';
    
    let dadosFiltrados = window.dadosGaleria.filter(item => {
        const tema = item.tema.toLowerCase();
        const ref = (item.ref || '').toLowerCase();
        return tema.includes(busca) || ref.includes(busca);
    });
    
    // Ordena
    if (ordem === 'recente') {
        dadosFiltrados.sort((a, b) => new Date(b.data) - new Date(a.data));
    } else if (ordem === 'antigo') {
        dadosFiltrados.sort((a, b) => new Date(a.data) - new Date(b.data));
    } else if (ordem === 'alfabetico') {
        dadosFiltrados.sort((a, b) => a.tema.localeCompare(b.tema));
    }
    
    renderizarGaleria(dadosFiltrados);
}

// ============================================
// ABA UPLOAD (IMPORTAR ARQUIVOS)
// ============================================

function inicializarUploadArquivo() {
    const uploadArea = document.getElementById('upload-arquivo');
    const fileInput = document.getElementById('arquivo-import');

    if (!uploadArea || !fileInput) return;

    uploadArea.addEventListener('click', () => fileInput.click());

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#004E89';
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = '#FF6B35';
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#FF6B35';
        
        if (e.dataTransfer.files.length > 0) {
            processarArquivoImportacao(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            processarArquivoImportacao(e.target.files[0]);
        }
    });
}

function processarArquivoImportacao(arquivo) {
    const extensao = arquivo.name.split('.').pop().toLowerCase();
    const reader = new FileReader();

    reader.onload = function(e) {
        const conteudo = e.target.result;
        
        if (extensao === 'json') {
            processarJSON(conteudo);
        } else if (extensao === 'csv') {
            processarCSV(conteudo);
        } else if (['xlsx', 'xls'].includes(extensao)) {
            processarExcel(conteudo);
        } else {
            mostrarErro('❌ Formato de arquivo não suportado');
        }
    };

    reader.readAsText(arquivo);
}

function processarJSON(conteudo) {
    try {
        const dados = JSON.parse(conteudo);
        const preview = document.getElementById('importPreview');
        
        if (Array.isArray(dados)) {
            preview.innerHTML = `
                <table class="preview-table">
                    <thead>
                        <tr>
                            <th>Tema</th>
                            <th>Referência</th>
                            <th>Data</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${dados.slice(0, 5).map(item => `
                            <tr>
                                <td>${item.tema || 'N/A'}</td>
                                <td>${item.ref || 'N/A'}</td>
                                <td>${item.data_br || 'N/A'}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
                <p style="margin-top: 10px; color: #666;">Total de registros: ${dados.length}</p>
            `;
        }
    } catch (erro) {
        mostrarErro('❌ Erro ao processar JSON: ' + erro.message);
    }
}

function processarCSV(conteudo) {
    const linhas = conteudo.split('\n');
    const headers = linhas[0].split(',');
    const preview = document.getElementById('importPreview');
    
    preview.innerHTML = `
        <table class="preview-table">
            <thead>
                <tr>
                    ${headers.map(h => `<th>${h.trim()}</th>`).join('')}
                </tr>
            </thead>
            <tbody>
                ${linhas.slice(1, 6).map(linha => `
                    <tr>
                        ${linha.split(',').map(cell => `<td>${cell.trim()}</td>`).join('')}
                    </tr>
                `).join('')}
            </tbody>
        </table>
        <p style="margin-top: 10px; color: #666;">Total de registros: ${linhas.length - 1}</p>
    `;
}

function processarExcel(conteudo) {
    mostrarErro('⚠️ Suporte a Excel em desenvolvimento. Use CSV ou JSON por enquanto.');
}

async function importarArquivo() {
    const fileInput = document.getElementById('arquivo-import');
    
    if (!fileInput.files.length) {
        mostrarErro('❌ Selecione um arquivo para importar');
        return;
    }

    const formData = new FormData();
    formData.append('arquivo', fileInput.files[0]);

    mostrarModal('loadingModal');

    try {
        const response = await fetch('/api/importar', {
            method: 'POST',
            body: formData
        });

        const resultado = await response.json();

        if (resultado.sucesso) {
            fecharModal('loadingModal');
            mostrarSucesso(`✅ ${resultado.quantidade} devocional(is) importado(s) com sucesso!`);
            
            fileInput.value = '';
            document.getElementById('importPreview').innerHTML = '<p class="empty-message">Selecione um arquivo para ver o preview</p>';
            
            setTimeout(() => {
                carregarGaleria();
                location.reload();
            }, 2000);
        } else {
            fecharModal('loadingModal');
            mostrarErro(`❌ Erro: ${resultado.erro}`);
        }
    } catch (erro) {
        fecharModal('loadingModal');
        mostrarErro(`❌ Erro ao importar: ${erro.message}`);
    }
}

// ============================================
// MODAIS
// ============================================

function mostrarModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

function fecharModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function mostrarSucesso(mensagem) {
    document.getElementById('successMessage').textContent = mensagem;
    mostrarModal('successModal');
}

function mostrarErro(mensagem) {
    document.getElementById('errorMessage').textContent = mensagem;
    mostrarModal('errorModal');
}

// Fecha modal ao clicar fora
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('modal')) {
        e.target.classList.remove('active');
    }
});

// ============================================
// ATALHOS DE TECLADO
// ============================================

document.addEventListener('keydown', function(e) {
    if (e.ctrlKey && e.key === 'Enter') {
        gerarDevocional();
    }
    
    if (e.ctrlKey && e.key === 'l') {
        e.preventDefault();
        limparFormulario();
    }
});