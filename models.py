from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Categoria(db.Model):
    __tablename__ = 'categoria'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False, unique=True)
    cor = db.Column(db.String(7), nullable=False, default='#556070')
    icone = db.Column(db.String(50), nullable=False, default='bi-journal')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    registros = db.relationship('Registro', backref='categoria', lazy=True)

    def __repr__(self):
        return f'<Categoria {self.nome}>'


class Registro(db.Model):
    __tablename__ = 'registro'

    TIPOS = ['tarefa', 'aprendizado', 'procedimento', 'comando', 'solucao', 'anotacao']

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categoria.id'), nullable=False)
    tipo = db.Column(db.String(20), nullable=False, default='anotacao')
    conteudo = db.Column(db.Text, nullable=True)
    solucao = db.Column(db.Text, nullable=True)
    tags = db.Column(db.String(500), nullable=True)
    privado = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def tags_list(self):
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    def __repr__(self):
        return f'<Registro {self.titulo}>'


CATEGORIAS_PADRAO = [
    {'nome': 'Redes',   'cor': '#00c8ff', 'icone': 'bi-diagram-3'},
    {'nome': 'Linux',   'cor': '#00ff9d', 'icone': 'bi-terminal'},
    {'nome': 'Python',  'cor': '#ffd166', 'icone': 'bi-code-slash'},
    {'nome': 'Zabbix',  'cor': '#ff6b35', 'icone': 'bi-activity'},
    {'nome': 'BGP',     'cor': '#c77dff', 'icone': 'bi-shuffle'},
    {'nome': 'Clientes','cor': '#4cc9f0', 'icone': 'bi-people'},
    {'nome': 'Geral',   'cor': '#556070', 'icone': 'bi-journal'},
]
