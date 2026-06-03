import os
from datetime import datetime, timedelta

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for

from models import CATEGORIAS_PADRAO, Categoria, Registro, db

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///conhecimento.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')


def init_db():
    db.create_all()
    if Categoria.query.count() == 0:
        for cat in CATEGORIAS_PADRAO:
            db.session.add(Categoria(**cat))
        db.session.commit()


# ─── helpers ──────────────────────────────────────────────────────────────────

def montar_contexto():
    registros = Registro.query.filter_by(privado=False).order_by(Registro.created_at.desc()).all()
    linhas = []
    for r in registros:
        linha = (
            f"CATEGORIA: {r.categoria.nome} | "
            f"TIPO: {r.tipo} | "
            f"TÍTULO: {r.titulo} | "
            f"TAGS: {r.tags or ''} |\n"
            f"CONTEÚDO: {r.conteudo or ''} |\n"
            f"SOLUÇÃO: {r.solucao or ''} |\n"
            f"DATA: {r.created_at.strftime('%d/%m/%Y')}"
        )
        linhas.append(linha)
    return '\n---\n'.join(linhas)


# ─── index ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    total = Registro.query.count()
    semana = Registro.query.filter(
        Registro.created_at >= datetime.utcnow() - timedelta(days=7)
    ).count()
    cats_ativas = db.session.query(Registro.categoria_id).distinct().count()
    recentes = Registro.query.order_by(Registro.created_at.desc()).limit(10).all()
    return render_template('index.html',
                           total=total,
                           semana=semana,
                           cats_ativas=cats_ativas,
                           recentes=recentes)


# ─── registros ────────────────────────────────────────────────────────────────

@app.route('/registros')
def registros_lista():
    q = request.args.get('q', '').strip()
    cat_id = request.args.get('categoria', '').strip()
    tipo = request.args.get('tipo', '').strip()
    page = request.args.get('page', 1, type=int)

    query = Registro.query

    if q:
        like = f'%{q}%'
        query = query.filter(
            db.or_(
                Registro.titulo.ilike(like),
                Registro.conteudo.ilike(like),
                Registro.solucao.ilike(like),
                Registro.tags.ilike(like),
            )
        )
    if cat_id:
        query = query.filter(Registro.categoria_id == cat_id)
    if tipo:
        query = query.filter(Registro.tipo == tipo)

    paginacao = query.order_by(Registro.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    categorias = Categoria.query.order_by(Categoria.nome).all()

    return render_template('registro/lista.html',
                           paginacao=paginacao,
                           categorias=categorias,
                           tipos=Registro.TIPOS,
                           q=q,
                           cat_id=cat_id,
                           tipo=tipo)


@app.route('/registros/novo', methods=['GET', 'POST'])
def registro_novo():
    categorias = Categoria.query.order_by(Categoria.nome).all()
    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        if not titulo:
            flash('Título é obrigatório.', 'danger')
            return render_template('registro/novo.html', categorias=categorias, tipos=Registro.TIPOS)

        r = Registro(
            titulo=titulo,
            categoria_id=request.form.get('categoria_id', type=int),
            tipo=request.form.get('tipo', 'anotacao'),
            conteudo=request.form.get('conteudo', '').strip() or None,
            solucao=request.form.get('solucao', '').strip() or None,
            tags=request.form.get('tags', '').strip() or None,
            privado='privado' in request.form,
        )
        db.session.add(r)
        db.session.commit()
        flash('Registro criado com sucesso!', 'success')
        return redirect(url_for('registro_detalhe', id=r.id))

    return render_template('registro/novo.html', categorias=categorias, tipos=Registro.TIPOS)


@app.route('/registros/<int:id>')
def registro_detalhe(id):
    r = Registro.query.get_or_404(id)
    return render_template('registro/detalhe.html', r=r)


@app.route('/registros/<int:id>/editar', methods=['GET', 'POST'])
def registro_editar(id):
    r = Registro.query.get_or_404(id)
    categorias = Categoria.query.order_by(Categoria.nome).all()

    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        if not titulo:
            flash('Título é obrigatório.', 'danger')
            return render_template('registro/editar.html', r=r, categorias=categorias, tipos=Registro.TIPOS)

        r.titulo = titulo
        r.categoria_id = request.form.get('categoria_id', type=int)
        r.tipo = request.form.get('tipo', 'anotacao')
        r.conteudo = request.form.get('conteudo', '').strip() or None
        r.solucao = request.form.get('solucao', '').strip() or None
        r.tags = request.form.get('tags', '').strip() or None
        r.privado = 'privado' in request.form
        r.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Registro atualizado com sucesso!', 'success')
        return redirect(url_for('registro_detalhe', id=r.id))

    return render_template('registro/editar.html', r=r, categorias=categorias, tipos=Registro.TIPOS)


@app.route('/registros/<int:id>/delete', methods=['POST'])
def registro_delete(id):
    r = Registro.query.get_or_404(id)
    db.session.delete(r)
    db.session.commit()
    flash('Registro excluído.', 'info')
    return redirect(url_for('registros_lista'))


# ─── categorias ───────────────────────────────────────────────────────────────

@app.route('/categorias', methods=['GET', 'POST'])
def categorias():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        cor = request.form.get('cor', '#556070').strip()
        icone = request.form.get('icone', 'bi-journal').strip()
        if not nome:
            flash('Nome da categoria é obrigatório.', 'danger')
        elif Categoria.query.filter_by(nome=nome).first():
            flash('Já existe uma categoria com esse nome.', 'danger')
        else:
            db.session.add(Categoria(nome=nome, cor=cor, icone=icone))
            db.session.commit()
            flash('Categoria criada com sucesso!', 'success')
        return redirect(url_for('categorias'))

    cats = Categoria.query.order_by(Categoria.nome).all()
    return render_template('categorias.html', categorias=cats)


@app.route('/categorias/<int:id>/delete', methods=['POST'])
def categoria_delete(id):
    cat = Categoria.query.get_or_404(id)
    if cat.registros:
        flash('Não é possível excluir uma categoria com registros associados.', 'danger')
    else:
        db.session.delete(cat)
        db.session.commit()
        flash('Categoria excluída.', 'info')
    return redirect(url_for('categorias'))


# ─── consulta IA ──────────────────────────────────────────────────────────────

@app.route('/consultar', methods=['GET', 'POST'])
def consultar():
    resposta = None
    pergunta = ''

    if request.method == 'POST':
        pergunta = request.form.get('pergunta', '').strip()
        if not pergunta:
            flash('Digite uma pergunta.', 'warning')
        elif not GEMINI_API_KEY:
            flash('GEMINI_API_KEY não configurada.', 'danger')
        else:
            try:
                import google.generativeai as genai
                genai.configure(api_key=GEMINI_API_KEY)
                model = genai.GenerativeModel('gemini-2.5-flash')

                contexto = montar_contexto()
                prompt = f"""Você é um assistente técnico pessoal.
Responda SEMPRE em português do Brasil.
Baseie-se EXCLUSIVAMENTE nos registros abaixo para responder.
Ao encontrar informações relevantes, cite o título e a data do registro.
Se não houver informação suficiente nos registros, diga claramente que não encontrou.

REGISTROS:
{contexto}

PERGUNTA: {pergunta}"""

                response = model.generate_content(prompt)
                resposta = response.text
            except Exception as e:
                flash(f'Erro ao consultar Gemini: {e}', 'danger')

    return render_template('consultar.html', resposta=resposta, pergunta=pergunta)


# ─── context processors ───────────────────────────────────────────────────────

@app.context_processor
def inject_globals():
    return {'total_registros': Registro.query.count()}


# ─── main ─────────────────────────────────────────────────────────────────────

with app.app_context():
    init_db()

if __name__ == '__main__':
    app.run(debug=True, port=5003)
