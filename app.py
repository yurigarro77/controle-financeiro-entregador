from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import calendar
import os
import json
import random
import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timedelta
from urllib.parse import unquote, quote

app = Flask(__name__)
app.secret_key = "troque_esta_chave_por_uma_chave_segura"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

EMAIL_REMETENTE = "seuemail@gmail.com"
EMAIL_SENHA = "sua_senha_de_app"


def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def exigir_login():
    return "usuario_id" in session


def gerar_codigo_verificacao():
    return str(random.randint(100000, 999999))


def enviar_email(destinatario, assunto, mensagem):
    msg = MIMEText(mensagem)
    msg["Subject"] = assunto
    msg["From"] = EMAIL_REMETENTE
    msg["To"] = destinatario

    servidor = smtplib.SMTP("smtp.gmail.com", 587)
    servidor.starttls()
    servidor.login(EMAIL_REMETENTE, EMAIL_SENHA)
    servidor.send_message(msg)
    servidor.quit()


def formatar_data_br(data_str):
    data_obj = datetime.strptime(data_str, "%Y-%m-%d")
    return data_obj.strftime("%d/%m/%Y")


def traduzir_dia_semana(data_obj):
    dias = {
        "Monday": "Segunda-feira",
        "Tuesday": "Terça-feira",
        "Wednesday": "Quarta-feira",
        "Thursday": "Quinta-feira",
        "Friday": "Sexta-feira",
        "Saturday": "Sábado",
        "Sunday": "Domingo"
    }
    return dias[data_obj.strftime("%A")]


def obter_semana_referencia(data_str):
    data_obj = datetime.strptime(data_str, "%Y-%m-%d")
    inicio = data_obj - timedelta(days=data_obj.weekday())
    fim = inicio + timedelta(days=6)

    meses = {
        1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr",
        5: "Mai", 6: "Jun", 7: "Jul", 8: "Ago",
        9: "Set", 10: "Out", 11: "Nov", 12: "Dez"
    }

    return f"{inicio.day} {meses[inicio.month]} a {fim.day} {meses[fim.month]}"


def calcular_sobra(meta, ganho, folga):
    if folga == 1:
        return 0
    return ganho - meta if ganho > meta else 0


def calcular_diferenca(meta, ganho, folga):
    if folga == 1:
        return 0
    return ganho - meta


def calcular_status(meta, ganho, folga):
    if folga == 1:
        return "folga"
    if ganho >= meta:
        return "positivo"
    return "negativo"


def montar_dados(item):
    meta = float(item["meta"])
    ganho = float(item["ganho"])
    folga = int(item["folga"])

    status = calcular_status(meta, ganho, folga)

    if folga == 1:
        meta = 0
        ganho = 0

    return {
        "id": item["id"],
        "data": item["data"],
        "data_br": formatar_data_br(item["data"]),
        "dia_semana": item["dia_semana"],
        "meta": meta,
        "ganho": ganho,
        "sobra": calcular_sobra(meta, ganho, folga),
        "diferenca": calcular_diferenca(meta, ganho, folga),
        "status": status,
        "observacao": item["observacao"],
        "semana_referencia": obter_semana_referencia(item["data"])
    }


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nome = request.form["nome"].strip()
        sobrenome = request.form["sobrenome"].strip()
        data_nascimento = request.form["data_nascimento"].strip()
        cpf = request.form["cpf"].strip()
        telefone = request.form["telefone"].strip()
        email = request.form["email"].strip().lower()
        senha = request.form["senha"]
        confirmar_senha = request.form["confirmar_senha"]
        metodo_verificacao = request.form["metodo_verificacao"]

        if senha != confirmar_senha:
            return render_template("registro.html", erro="As senhas não conferem.")

        senha_hash = generate_password_hash(senha)
        codigo = gerar_codigo_verificacao()

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM usuarios WHERE email = ? OR telefone = ? OR cpf = ?",
            (email, telefone, cpf)
        )
        existente = cursor.fetchone()

        if existente:
            conn.close()
            return render_template("registro.html", erro="Email, telefone ou CPF já cadastrado.")

        cursor.execute("""
            INSERT INTO usuarios (
                nome, sobrenome, data_nascimento, cpf, telefone, email,
                senha, verificado, codigo_verificacao, metodo_verificacao
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
        """, (
            nome, sobrenome, data_nascimento, cpf, telefone, email,
            senha_hash, codigo, metodo_verificacao
        ))

        usuario_id = cursor.lastrowid
        conn.commit()
        conn.close()

        try:
            assunto = "Código de verificação da sua conta"
            mensagem = f"Seu código de verificação é: {codigo}"
            if metodo_verificacao == "email":
                enviar_email(email, assunto, mensagem)
            else:
                print("=" * 50)
                print("CODIGO DE VERIFICACAO")
                print("Usuario:", email)
                print("Metodo:", metodo_verificacao)
                print("Codigo:", codigo)
                print("=" * 50)
        except Exception:
            print("=" * 50)
            print("CODIGO DE VERIFICACAO")
            print("Usuario:", email)
            print("Metodo:", metodo_verificacao)
            print("Codigo:", codigo)
            print("=" * 50)

        session["usuario_verificacao_id"] = usuario_id
        return redirect("/verificar-conta")

    return render_template("registro.html")


@app.route("/verificar-conta", methods=["GET", "POST"])
def verificar_conta():
    usuario_id = session.get("usuario_verificacao_id")

    if not usuario_id:
        return redirect("/login")

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
    usuario = cursor.fetchone()

    if not usuario:
        conn.close()
        session.pop("usuario_verificacao_id", None)
        return redirect("/login")

    if request.method == "POST":
        codigo = request.form["codigo"].strip()

        if codigo == usuario["codigo_verificacao"]:
            cursor.execute("""
                UPDATE usuarios
                SET verificado = 1, codigo_verificacao = NULL
                WHERE id = ?
            """, (usuario_id,))
            conn.commit()
            conn.close()

            session.pop("usuario_verificacao_id", None)
            return redirect("/login")

        conn.close()
        return render_template("verificar_conta.html", usuario=usuario, erro="Código inválido.")

    conn.close()
    return render_template("verificar_conta.html", usuario=usuario)


@app.route("/reenviar-codigo")
def reenviar_codigo():
    usuario_id = session.get("usuario_verificacao_id")

    if not usuario_id:
        return redirect("/login")

    codigo = gerar_codigo_verificacao()

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE usuarios
        SET codigo_verificacao = ?
        WHERE id = ?
    """, (codigo, usuario_id))

    cursor.execute("SELECT email, metodo_verificacao FROM usuarios WHERE id = ?", (usuario_id,))
    usuario = cursor.fetchone()

    conn.commit()
    conn.close()

    try:
        assunto = "Novo código de verificação"
        mensagem = f"Seu novo código de verificação é: {codigo}"
        if usuario["metodo_verificacao"] == "email":
            enviar_email(usuario["email"], assunto, mensagem)
        else:
            print("=" * 50)
            print("NOVO CODIGO DE VERIFICACAO")
            print("Usuario:", usuario["email"])
            print("Metodo:", usuario["metodo_verificacao"])
            print("Codigo:", codigo)
            print("=" * 50)
    except Exception:
        print("=" * 50)
        print("NOVO CODIGO DE VERIFICACAO")
        print("Usuario:", usuario["email"])
        print("Metodo:", usuario["metodo_verificacao"])
        print("Codigo:", codigo)
        print("=" * 50)

    return redirect("/verificar-conta")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_valor = request.form["login"].strip()
        senha = request.form["senha"]

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM usuarios WHERE email = ? OR telefone = ?",
            (login_valor.lower(), login_valor)
        )
        usuario = cursor.fetchone()

        conn.close()

        if not usuario:
            return render_template(
                "login.html",
                erro_login="O email ou número de celular que você inseriu não está conectado a uma conta.",
                campo_login_erro=True,
                login_valor=login_valor
            )

        if not check_password_hash(usuario["senha"], senha):
            return render_template(
                "login.html",
                erro_senha="A senha inserida está incorreta.",
                campo_senha_erro=True,
                login_valor=login_valor
            )

        if int(usuario["verificado"]) != 1:
            session["usuario_verificacao_id"] = usuario["id"]
            return redirect("/verificar-conta")

        session["usuario_id"] = usuario["id"]
        session["usuario_nome"] = usuario["nome"]

        return redirect("/")

    return render_template("login.html")


@app.route("/esqueci-senha", methods=["GET", "POST"])
def esqueci_senha():
    if request.method == "POST":
        email = request.form["email"].strip().lower()

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
        usuario = cursor.fetchone()

        if not usuario:
            conn.close()
            return render_template("esqueci_senha.html", erro="Email não encontrado.")

        codigo = gerar_codigo_verificacao()
        expiracao = (datetime.now() + timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
            UPDATE usuarios
            SET codigo_recuperacao = ?, expira_codigo_recuperacao = ?
            WHERE email = ?
        """, (codigo, expiracao, email))

        conn.commit()
        conn.close()

        try:
            assunto = "Recuperação de senha"
            mensagem = f"Seu código de recuperação é: {codigo}"
            enviar_email(email, assunto, mensagem)
        except Exception:
            print("\n===== CODIGO DE RECUPERACAO =====")
            print("Email:", email)
            print("Codigo:", codigo)
            print("=================================\n")

        session["email_recuperacao"] = email

        return redirect("/confirmar-codigo")

    return render_template("esqueci_senha.html")


@app.route("/confirmar-codigo", methods=["GET", "POST"])
def confirmar_codigo():
    email = session.get("email_recuperacao")

    if not email:
        return redirect("/esqueci-senha")

    if request.method == "POST":
        codigo = request.form["codigo"].strip()

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
        usuario = cursor.fetchone()

        if not usuario:
            conn.close()
            return redirect("/esqueci-senha")

        if usuario["codigo_recuperacao"] != codigo:
            conn.close()
            return render_template("confirmar_codigo.html", erro="Código inválido.")

        expira = datetime.strptime(usuario["expira_codigo_recuperacao"], "%Y-%m-%d %H:%M:%S")

        if datetime.now() > expira:
            conn.close()
            return render_template("confirmar_codigo.html", erro="Código expirado.")

        conn.close()

        session["codigo_confirmado"] = True
        return redirect("/nova-senha")

    return render_template("confirmar_codigo.html")


@app.route("/nova-senha", methods=["GET", "POST"])
def nova_senha():
    email = session.get("email_recuperacao")
    codigo_confirmado = session.get("codigo_confirmado")

    if not email or not codigo_confirmado:
        return redirect("/esqueci-senha")

    if request.method == "POST":
        nova_senha_valor = request.form["nova_senha"]
        confirmar_senha = request.form["confirmar_senha"]

        if nova_senha_valor != confirmar_senha:
            return render_template("nova_senha.html", erro="As senhas não conferem.")

        senha_hash = generate_password_hash(nova_senha_valor)

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE usuarios
            SET senha = ?, codigo_recuperacao = NULL, expira_codigo_recuperacao = NULL
            WHERE email = ?
        """, (senha_hash, email))

        conn.commit()
        conn.close()

        session.pop("email_recuperacao", None)
        session.pop("codigo_confirmado", None)

        return redirect("/login")

    return render_template("nova_senha.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/")
def dashboard():
    if not exigir_login():
        return redirect("/login")

    usuario_id = session["usuario_id"]
    mes_filtro = request.args.get("mes", "").strip()

    if not mes_filtro:
        hoje = datetime.now()
        mes_filtro = hoje.strftime("%Y-%m")

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM registros
        WHERE usuario_id = ? AND substr(data, 1, 7) = ?
        ORDER BY data ASC
    """, (usuario_id, mes_filtro))

    registros = cursor.fetchall()

    lista = []
    total_meta = 0
    total_ganho = 0
    total_sobra = 0
    total_diferenca = 0

    chart_labels = []
    chart_metas = []
    chart_ganhos = []
    chart_ganhos_acumulados = []

    acumulado = 0

    for item in registros:
        dados = montar_dados(item)
        lista.append(dados)

        total_meta += dados["meta"]
        total_ganho += dados["ganho"]
        total_sobra += dados["sobra"]
        total_diferenca += dados["diferenca"]

        chart_labels.append(dados["data_br"][:5])
        chart_metas.append(dados["meta"])
        chart_ganhos.append(dados["ganho"])

        acumulado += dados["ganho"]
        chart_ganhos_acumulados.append(acumulado)

    conn.close()

    return render_template(
        "dashboard.html",
        registros=lista,
        total_meta=total_meta,
        total_ganho=total_ganho,
        total_sobra=total_sobra,
        total_diferenca=total_diferenca,
        mes_filtro=mes_filtro,
        chart_labels=json.dumps(chart_labels),
        chart_metas=json.dumps(chart_metas),
        chart_ganhos=json.dumps(chart_ganhos),
        chart_ganhos_acumulados=json.dumps(chart_ganhos_acumulados)
    )


@app.route("/planejar-mes", methods=["GET", "POST"])
def planejar_mes():
    if not exigir_login():
        return redirect("/login")

    usuario_id = session["usuario_id"]

    if request.method == "POST":
        ano = int(request.form["ano"])
        mes = int(request.form["mes"])

        metas = {
            "Segunda-feira": float(request.form["meta_segunda"]),
            "Terça-feira": float(request.form["meta_terca"]),
            "Quarta-feira": float(request.form["meta_quarta"]),
            "Quinta-feira": float(request.form["meta_quinta"]),
            "Sexta-feira": float(request.form["meta_sexta"]),
            "Sábado": float(request.form["meta_sabado"]),
            "Domingo": float(request.form["meta_domingo"])
        }

        total_dias = calendar.monthrange(ano, mes)[1]

        conn = conectar()
        cursor = conn.cursor()

        for dia in range(1, total_dias + 1):
            data_obj = datetime(ano, mes, dia)
            data_str = data_obj.strftime("%Y-%m-%d")
            dia_semana = traduzir_dia_semana(data_obj)

            cursor.execute(
                "SELECT id FROM registros WHERE usuario_id = ? AND data = ?",
                (usuario_id, data_str)
            )

            if not cursor.fetchone():
                cursor.execute("""
                    INSERT INTO registros (usuario_id, data, dia_semana, meta, ganho, observacao, folga)
                    VALUES (?, ?, ?, ?, 0, '', 0)
                """, (usuario_id, data_str, dia_semana, metas[dia_semana]))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("planejar_mes.html")


@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar_dia(id):
    if not exigir_login():
        return redirect("/login")

    usuario_id = session["usuario_id"]

    conn = conectar()
    cursor = conn.cursor()

    if request.method == "POST":
        meta = float(request.form["meta"])
        ganho = float(request.form["ganho"])
        observacao = request.form["observacao"]
        folga = 1 if request.form.get("folga") else 0

        if folga:
            ganho = 0

        cursor.execute("""
            UPDATE registros
            SET meta = ?, ganho = ?, observacao = ?, folga = ?
            WHERE id = ? AND usuario_id = ?
        """, (meta, ganho, observacao, folga, id, usuario_id))

        conn.commit()
        conn.close()

        return redirect("/")

    cursor.execute(
        "SELECT * FROM registros WHERE id = ? AND usuario_id = ?",
        (id, usuario_id)
    )
    registro = cursor.fetchone()

    conn.close()

    if not registro:
        return redirect("/")

    return render_template("editar_dia.html", registro=registro)


@app.route("/excluir-registro/<int:id>")
def excluir_registro(id):
    if not exigir_login():
        return redirect("/login")

    usuario_id = session["usuario_id"]

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM registros WHERE id = ? AND usuario_id = ?",
        (id, usuario_id)
    )
    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/semana/<path:semana_ref>")
def ver_semana(semana_ref):
    if not exigir_login():
        return redirect("/login")

    usuario_id = session["usuario_id"]
    semana_ref = unquote(semana_ref)

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM registros WHERE usuario_id = ? ORDER BY data ASC",
        (usuario_id,)
    )
    registros = cursor.fetchall()

    lista = []
    total_meta = 0
    total_ganho = 0
    total_sobra = 0
    total_diferenca = 0

    for item in registros:
        if obter_semana_referencia(item["data"]) == semana_ref:
            dados = montar_dados(item)
            lista.append(dados)

            total_meta += dados["meta"]
            total_ganho += dados["ganho"]
            total_sobra += dados["sobra"]
            total_diferenca += dados["diferenca"]

    cursor.execute("""
        SELECT * FROM antecipacoes
        WHERE usuario_id = ? AND semana_referencia = ?
        ORDER BY id DESC
    """, (usuario_id, semana_ref))
    antecipacoes = cursor.fetchall()

    lista_antecipacoes = []
    total_antecipado = 0

    for item in antecipacoes:
        valor = float(item["valor"])
        total_antecipado += valor

        lista_antecipacoes.append({
            "id": item["id"],
            "valor": valor,
            "data_antecipacao": item["data_antecipacao"],
            "observacao": item["observacao"]
        })

    conn.close()

    valor_receber = total_ganho - total_antecipado

    return render_template(
        "semana.html",
        semana_ref=semana_ref,
        registros=lista,
        total_meta=total_meta,
        total_ganho=total_ganho,
        total_sobra=total_sobra,
        total_diferenca=total_diferenca,
        total_antecipado=total_antecipado,
        valor_receber=valor_receber,
        antecipacoes=lista_antecipacoes
    )


@app.route("/antecipacao/<path:semana_ref>", methods=["GET", "POST"])
def tela_antecipacao(semana_ref):
    if not exigir_login():
        return redirect("/login")

    usuario_id = session["usuario_id"]
    semana_ref = unquote(semana_ref)

    if request.method == "POST":
        valor = float(request.form["valor"])
        data_antecipacao = request.form["data_antecipacao"]
        observacao = request.form["observacao"]

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO antecipacoes (usuario_id, valor, data_antecipacao, semana_referencia, observacao)
            VALUES (?, ?, ?, ?, ?)
        """, (usuario_id, valor, data_antecipacao, semana_ref, observacao))

        conn.commit()
        conn.close()

        return redirect(f"/semana/{quote(semana_ref)}")

    return render_template("antecipacao.html", semana_ref=semana_ref)


@app.route("/excluir-antecipacao/<int:id>/<path:semana_ref>")
def excluir_antecipacao(id, semana_ref):
    if not exigir_login():
        return redirect("/login")

    usuario_id = session["usuario_id"]
    semana_ref = unquote(semana_ref)

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM antecipacoes WHERE id = ? AND usuario_id = ?",
        (id, usuario_id)
    )
    conn.commit()
    conn.close()

    return redirect(f"/semana/{quote(semana_ref)}")


if __name__ == "__main__":
    app.run(debug=True)