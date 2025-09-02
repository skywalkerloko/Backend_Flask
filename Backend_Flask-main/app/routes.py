import secrets
import string

from flask import render_template, request, jsonify, redirect, url_for, flash, current_app, Blueprint
from flask_login import login_user, logout_user, login_required, current_user, login_manager
from app import db
from app.models import PasswordEntry, User
from werkzeug.security import generate_password_hash
from app.forms import LoginForm, RegisterForm

main_bp = Blueprint('main', __name__)

# Aula 1 — Introdução e primeira rota
@main_bp.route("/")
def index():
    entries = PasswordEntry.query.all()
    return render_template("index.html", title="Página Inicial", entries=entries)

@main_bp.route('/senhas')
@login_required
def list_entry():
    """Página inicial listando todas as entradas"""
    entries = PasswordEntry.query.all()
    return render_template('list_entry.html', entries=entries)


@main_bp.route('/senhas/add', methods=['GET', 'POST'])
@login_required
def add_entry():
    """Adiciona uma nova entrada de login/senha"""
    if request.method == 'POST':
        login = request.form['login']
        service = request.form.get('service', '')
        plain_password = request.form['password']

        # Verifica se o login já existe
        if PasswordEntry.query.filter_by(login=login).first():
            flash('Login já existe!', 'error')
            return redirect(url_for('main.add_entry'))

        # Criptografa a senha
        encrypted_password = generate_password_hash(plain_password)

        # Cria nova entrada
        new_entry = PasswordEntry(
            login=login,
            encrypted_password=encrypted_password,
            service=service
        )

        db.session.add(new_entry)
        db.session.commit()

        flash('Senha salva com sucesso!', 'sucesso')
        return redirect(url_for('main.list_entry'))

    return render_template('add_entry.html')


@main_bp.route('/senhas/view/<int:id>')
@login_required
def view_password(id):
    """Visualiza a senha descriptografada (Tem que ser melhor implementado)"""
    entry = PasswordEntry.query.get_or_404(id)
    return render_template('view_password.html', entry=entry)

@main_bp.route('/senhas/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_password(id):
    """Edita uma entrada de senha"""
    entry = PasswordEntry.query.get_or_404(id)

    if request.method == 'POST':
        login = request.form['login']
        service = request.form.get('service', '')

        # Verifica se o login já existe em outro registro
        existing = PasswordEntry.query.filter_by(login=login).first()
        if existing and existing.id != entry.id:
            flash('Login já existe!', 'error')
            return redirect(url_for('main.edit_password', id=id))

        # Atualiza os dados
        entry.login = login
        entry.service = service

        # Se quiser gerar uma nova senha:
        if request.form.get('gerar_senha'):
            plain_password = generate_secure_password()
            entry.encrypted_password = generate_password_hash(plain_password)
            flash(f'Nova senha gerada: {plain_password}', 'success')

        db.session.commit()
        flash('Entrada de senha atualizada com sucesso!', 'success')
        return redirect(url_for('main.list_entry'))

    return render_template('edit_password.html', entry=entry)


@main_bp.route('/senhas/delete/<int:id>')
@login_required
def delete_entry(id):
    """Deleta um cadastro"""
    entry = PasswordEntry.query.get_or_404(id)
    db.session.delete(entry)
    db.session.commit()
    flash('Senha deletada com sucesso!', 'success')
    return redirect(url_for('main.list_entry'))
def generate_secure_password(length=12):
    """Gera uma senha segura com letras, números e caracteres especiais"""
    characters = string.ascii_letters + string.digits + string.punctuation
    return ''.join(secrets.choice(characters) for _ in range(length))

# ---------------- REGISTRO ----------------
@main_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Esse e-mail já está cadastrado.')
        else:
            new_user = User(email=form.email.data)
            new_user.set_password(form.password.data)
            db.session.add(new_user)
            db.session.commit()
            flash('Conta criada com sucesso! Faça login.')
            return redirect(url_for('main.login'))

    return render_template('register.html', form=form)


# ---------------- LOGIN ----------------
@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Login realizado com sucesso!')
            return redirect(url_for('main.index'))
        else:
            flash('E-mail ou senha inválidos.')

    return render_template('login.html', form=form)

@main_bp.route('/passwords')
@login_required
def passwords():
    # aqui você pode acessar o usuário logado com current_user
    return render_template('passwords.html', user=current_user)

# ---------------- LOGOUT ----------------
@main_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você saiu da conta.')
    return redirect(url_for('main.login'))