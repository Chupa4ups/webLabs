from flask import Blueprint, render_template, request, session, redirect
lab5 = Blueprint('lab5', __name__)
import psycopg2
from psycopg2.extras import RealDictCursor
from werkzeug.security import check_password_hash, generate_password_hash



@lab5.route('/lab5/')
def lab():
    return render_template('lab5/lab5.html', login=session.get('login'))

def db_connect():
    conn = psycopg2.connect(
        host='localhost',
        database='vasiliy_kryukov_knowledge_base',
        user='vasiliy_kryukov_knowledge_base',
        password='123'
    )
    cur = conn.cursor(cursor_factory=RealDictCursor)

    return conn, cur


def db_close(conn, cur):
    conn.commit()
    cur.close()
    conn.close()


@lab5.route('/lab5/register', methods = ['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('lab5/register.html')

    login = request.form.get('login')
    password = request.form.get('password')

    if not (login or password):
        return render_template('lab5/register.html', error='Заполните все поля')

    conn, cur = db_connect()

    cur.execute(f"SELECT login FROM users WHERE login=%s;", (login))
    if cur.fetchone():
        db_close(conn, cur)
        return render_template('lab5/register.html',
                               error="Такой пользователь уже существует")

    password_hash = generate_password_hash(password)
    cur.execute(f"INSERT INTO users (login, password) VALUES (%s, %s);",
                (login, password_hash))
    
    db_close(conn, cur)
    return render_template('lab5/success.html', login = login)


@lab5.route('/lab5/login', methods = ['GET', 'POST'])
def login(): 
    if request.method == 'GET':
        return render_template('lab5/login.html')

    login = request.form.get('login')
    password = request.form.get('password')


    if not (login and password):
        return render_template('lab5/login.html', error='Заполните поля')

    conn, cur = db_connect()

    cur.execute(f"SELECT * FROM users WHERE login=%s;", (login,))
    user = cur.fetchone()

    if not user:
        db_close(conn, cur)
        return render_template('lab5/login.html',
                               error='Логин и/или пароль неверны')

    if user['password'] != password:
        db_close(conn, cur)
        return render_template('lab5/login.html',
                               error='Логин и/или пароль неверны')

    session['login'] = login
    db_close(conn, cur)
    return render_template('lab5/success_login.html', login=login)


@lab5.route('/lab5/create', methods = ['GET', 'POST'])
def create():
    login = session.get('login')
    if not login:
        return redirect('/lab5/login')

    if request.method == 'GET':
        return render_template('lab5/create_article.html')

    title = request.form.get('title')
    article_text = request.form.get('article_text')

    if not title or not article_text:
            return render_template('lab5/create_article.html',
                                error='Заполните название и текст статьи',
                                title=title, article_text=article_text)

    conn, cur = db_connect()

    cur.execute("SELECT * FROM users WHERE login=%s;", (login, ))
    user_id = cur.fetchone()["id"]

    cur.execute(f"INSERT INTO articles(user_id, title, article_text) \
        VALUES (%s, %s, %s);", (user_id, title, article_text))

    db_close(conn, cur)
    return redirect('/lab5')


@lab5.route('/lab5/list')
def list():
    login = session.get('login')
    if not login:
        return redirect('/lab5/login')

    conn, cur = db_connect()

    cur.execute(f"SELECT id FROM users WHERE login=%s;", (login,))
    user_id = cur.fetchone()["id"]

    cur.execute(f"SELECT * FROM articles WHERE user_id=%s;", (user_id,))
    articles = cur.fetchall()

    db_close(conn, cur)
    return render_template('lab5/articles.html', articles=articles)


@lab5.route('/lab5/logout')
def logout():
    session.pop('login', None)
    return redirect('/lab5/login')


@lab5.route('/lab5/edit/<int:article_id>', methods=['GET', 'POST'])
def edit(article_id):
    login = session.get('login')
    if not login:
        return redirect('/lab5/login')

    conn, cur = db_connect()

    cur.execute("SELECT id FROM users WHERE login=%s;", (login,))
    user_id = cur.fetchone()['id']

    cur.execute("SELECT * FROM articles WHERE id=%s AND user_id=%s;",
                (article_id, user_id))
    article = cur.fetchone()

    if not article:
        db_close(conn, cur)
        return redirect('/lab5/list')

    if request.method == 'GET':
        db_close(conn, cur)
        return render_template('lab5/edit_article.html', article=article)

    title = (request.form.get('title') or '').strip()
    article_text = (request.form.get('article_text') or '').strip()

    if not title or not article_text:
        db_close(conn, cur)
        article['title'] = title
        article['article_text'] = article_text
        return render_template('lab5/edit_article.html', article=article,
                               error='Заполните название и текст статьи')

    cur.execute(
        "UPDATE articles SET title=%s, article_text=%s WHERE id=%s AND user_id=%s;",
        (title, article_text, article_id, user_id)
    )
    db_close(conn, cur)
    return redirect('/lab5/list')


@lab5.route('/lab5/delete/<int:article_id>', methods=['POST'])
def delete(article_id):
    login = session.get('login')
    if not login:
        return redirect('/lab5/login')

    conn, cur = db_connect()

    cur.execute("SELECT id FROM users WHERE login=%s;", (login,))
    user_id = cur.fetchone()['id']

    cur.execute("DELETE FROM articles WHERE id=%s AND user_id=%s;",
                (article_id, user_id))

    db_close(conn, cur)
    return redirect('/lab5/list')