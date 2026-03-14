
# database.py — Gerenciador de Banco de Dados SQLite
import sqlite3
import json
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class Database:
    """Gerenciador de banco de dados SQLite para Devocionais"""
    
    def __init__(self, db_path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()
    
    def get_connection(self):
        """Retorna conexão com o banco"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row  # Retorna dicts em vez de tuples
        return conn
    
    def init_db(self):
        """Cria a tabela se não existir"""
        with self.get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS devocionais (
                    id TEXT PRIMARY KEY,
                    tema TEXT NOT NULL,
                    versiculo TEXT,
                    ref TEXT,
                    mensagem TEXT,
                    aplicacao TEXT,
                    oracao TEXT,
                    frase TEXT,
                    jpg TEXT,
                    pdf TEXT,
                    data TEXT NOT NULL,
                    criado_em TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            logger.info("Banco de dados inicializado com sucesso")
    
    def inserir_devocional(self, dados):
        """Insere um novo devocional"""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    INSERT INTO devocionais 
                    (id, tema, versiculo, ref, mensagem, aplicacao, oracao, frase, jpg, pdf, data)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    dados['id'],
                    dados['tema'],
                    dados.get('versiculo', ''),
                    dados.get('ref', ''),
                    dados.get('mensagem', ''),
                    dados.get('aplicacao', ''),
                    dados.get('oracao', ''),
                    dados.get('frase', ''),
                    dados.get('jpg', ''),
                    dados.get('pdf', ''),
                    dados['data']
                ))
                conn.commit()
            logger.info(f"Devocional '{dados['tema']}' inserido com sucesso")
            return True
        except sqlite3.IntegrityError:
            logger.warning(f"Devocional com ID {dados['id']} já existe")
            return False
        except Exception as e:
            logger.error(f"Erro ao inserir devocional: {e}")
            return False
    
    def obter_todos(self):
        """Retorna todos os devocionais ordenados por data (mais recentes primeiro)"""
        try:
            with self.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT * FROM devocionais 
                    ORDER BY data DESC
                """)
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Erro ao obter devocionais: {e}")
            return []
    
    def obter_por_id(self, id):
        """Retorna um devocional específico"""
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM devocionais WHERE id = ?",
                    (id,)
                )
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Erro ao obter devocional {id}: {e}")
            return None
    
    def atualizar_devocional(self, id, dados):
        """Atualiza um devocional existente"""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    UPDATE devocionais 
                    SET tema=?, versiculo=?, ref=?, mensagem=?, 
                        aplicacao=?, oracao=?, frase=?, jpg=?, pdf=?, data=?
                    WHERE id=?
                """, (
                    dados['tema'],
                    dados.get('versiculo', ''),
                    dados.get('ref', ''),
                    dados.get('mensagem', ''),
                    dados.get('aplicacao', ''),
                    dados.get('oracao', ''),
                    dados.get('frase', ''),
                    dados.get('jpg', ''),
                    dados.get('pdf', ''),
                    dados['data'],
                    id
                ))
                conn.commit()
            logger.info(f"Devocional {id} atualizado com sucesso")
            return True
        except Exception as e:
            logger.error(f"Erro ao atualizar devocional {id}: {e}")
            return False
    
    def deletar_devocional(self, id):
        """Deleta um devocional"""
        try:
            with self.get_connection() as conn:
                conn.execute("DELETE FROM devocionais WHERE id=?", (id,))
                conn.commit()
            logger.info(f"Devocional {id} deletado com sucesso")
            return True
        except Exception as e:
            logger.error(f"Erro ao deletar devocional {id}: {e}")
            return False
    
    def contar_devocionais(self):
        """Retorna o total de devocionais"""
        try:
            with self.get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM devocionais")
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Erro ao contar devocionais: {e}")
            return 0
    
    def migrar_do_json(self, json_path):
        """Migra dados do JSON antigo para o banco SQLite"""
        try:
            json_file = Path(json_path)
            if not json_file.exists():
                logger.info("Arquivo JSON não encontrado. Nada para migrar.")
                return 0
            
            with open(json_file, 'r', encoding='utf-8') as f:
                dados_json = json.load(f)
            
            migrados = 0
            for item in dados_json:
                if self.inserir_devocional(item):
                    migrados += 1
            
            logger.info(f"{migrados} devocionais migrados do JSON para SQLite")
            return migrados
        except Exception as e:
            logger.error(f"Erro ao migrar JSON: {e}")
            return 0