
import os
import re
import sqlite3
from functools import wraps
from flask import (
    Flask, request, redirect, session,
    render_template_string, send_from_directory
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clex-secret-change-me")

DOMAIN = os.environ.get("BASE_DOMAIN", "clx.cloud")
ADMIN_PASSWORD = os.environ.get("CLEX_ADMIN_PASSWORD", "")
DB = os.environ.get("DATABASE_PATH", "clex_cloud.db")

SITE_URL = "https://clexcloud-production.up.railway.app"


# =========================
# GOOGLE SEARCH CONSOLE
# =========================

@app.route("/robots.txt")
def robots_txt():
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )

    return content, 200, {
        "Content-Type": "text/plain; charset=utf-8"
    }


@app.route("/sitemap.xml")
def sitemap():
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>{SITE_URL}/</loc>
    </url>
    <url>
        <loc>{SITE_URL}/admin</loc>
    </url>
</urlset>"""

    return xml, 200, {
        "Content-Type": "application/xml; charset=utf-8"
    }


@app.route("/<filename>")
def google_verification(filename):
    if not re.fullmatch(r"google[a-zA-Z0-9_-]+\.html", filename):
        return "Página não encontrada", 404

    return send_from_directory(
        os.path.dirname(os.path.abspath(__file__)),
        filename
    )


# =========================
# BANCO DE DADOS
# =========================

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS tenants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subdomain TEXT UNIQUE,
            title TEXT,
            description TEXT
        )
        """)

        con.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            contact TEXT,
            message TEXT
        )
        """)


init_db()


# =========================
# PRODUTOS
# =========================

PRODUCTS = [
    ("Hospedagem de sites", "5 horas", "R$ 10,00"),
    ("Hospedagem de sites", "10 horas", "R$ 17,00"),
    ("Hospedagem de sites", "24 horas", "R$ 38,99"),
    ("Hospedagem de sites", "Vitalício", "R$ 119,90"),
    ("Hospedagem de sites", "Personalizado", "Sob orçamento"),

    ("Hospedagem de bots", "5 horas", "R$ 5,00"),
    ("Hospedagem de bots", "10 horas", "R$ 8,00"),
    ("Hospedagem de bots", "24 horas", "R$ 25,00"),
    ("Hospedagem de bots", "Vitalício", "R$ 79,90"),

    ("Criação de bots", "Bot Telegram", "R$ 15,90"),
    ("Criação de bots", "Bot Discord", "R$ 9,90"),
    ("Criação de bots", "Pack 150 códigos", "R$ 49,90"),

    ("Domínios", "72 horas", "R$ 49,90"),
    ("Domínios", "Vitalício", "R$ 179,90"),
]


# =========================
# DESIGN
# =========================

STYLE = """
*{box-sizing:border-box}
body{
    margin:0;
    background:#080910;
    color:#f8f8ff;
    font-family:Arial,sans-serif;
}
.wrap{max-width:1100px;margin:auto;padding:22px}
nav{
    display:flex;
    justify-content:space-between;
    align-items:center;
    padding:15px 0 30px;
}
.logo{font-size:24px;font-weight:900}
.logo span{color:#a78bfa}
a{color:inherit;text-decoration:none}
.links{display:flex;gap:18px;color:#aaa}
.hero{padding:60px 0;max-width:750px}
.tag{color:#c4b5fd;font-size:13px}
h1{font-size:clamp(38px,8vw,68px);margin:15px 0}
p{color:#aaa;line-height:1.7}
.btn{
    display:inline-block;
    padding:13px 18px;
    border:0;border-radius:12px;
    background:#7c3aed;color:white;
    font-weight:bold;cursor:pointer;
}
.card{
    background:#121421;
    border:1px solid #292b40;
    border-radius:18px;
    padding:20px;
}
.grid{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(230px,1fr));
    gap:15px;
}
.price{font-size:25px;font-weight:bold;margin:18px 0}
section{padding:25px 0}
input,textarea{
    width:100%;padding:13px;
    margin:8px 0 15px;
    background:#090b14;color:white;
    border:1px solid #303247;
    border-radius:10px;
}
textarea{min-height:120px}
.notice{
    background:#241b3d;
    padding:15px;border-radius:12px;
    color:#ddd6fe;margin:18px 0;
}
footer{padding:30px 0;color:#777}
@media(max-width:600px){
    .wrap{padding:18px}
    .links{gap:10px;font-size:12px}
}
"""


def page(title, content):
    return render_template_string("""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport"
              content="width=device-width, initial-scale=1">

        <meta name="google-site-verification"
              content="EKE7OLwwIUsd83UlcyyFWPk3YYeIxzJ2ODxiBSIyRo0" />

        <title>{{ title }}</title>
        <meta name="description"
              content="CLEX CLOUD: hospedagem de sites, bots e soluções digitais.">
        <style>{{ style }}</style>
    </head>
    <body>
        <div class="wrap">
            <nav>
                <a class="logo" href="/">
                    CLEX <span>CLOUD</span>
                </a>
                <div class="links">
                    <a href="/#planos">Planos</a>
                    <a href="/#suporte">Suporte</a>
                    <a href="/admin">Painel</a>
                </div>
            </nav>

            {{ content|safe }}

            <footer>
                CLEX CLOUD — Sua presença na nuvem, sem limites.
            </footer>
        </div>
    </body>
    </html>
    """, title=title, content=content, style=STYLE)


# =========================
# SUBDOMÍNIOS
# =========================

def get_tenant():
    host = request.host.split(":")[0].lower()

    if not host.endswith("." + DOMAIN):
        return None

    sub = host[:-len("." + DOMAIN)]

    if "." in sub:
        return None

    with connect() as con:
        return con.execute(
            "SELECT * FROM tenants WHERE subdomain=?",
            (sub,)
        ).fetchone()


# =========================
# SITE PRINCIPAL
# =========================

@app.route("/")
def home():
    tenant = get_tenant()

    if tenant:
        content = """
        <section class="hero">
            <span class="tag">SITE HOSPEDADO NA CLEX CLOUD</span>
            <h1>{{ title }}</h1>
            <p>{{ description }}</p>
        </section>
        """

        return page(
            tenant["title"],
            render_template_string(
                content,
                title=tenant["title"],
                description=tenant["description"]
            )
        )

    cards = ""

    for category, name, price in PRODUCTS:
        cards += f"""
        <article class="card">
            <span class="tag">{category}</span>
            <h3>{name}</h3>
            <div class="price">{price}</div>
            <p>Serviço CLEX CLOUD</p>
            <a class="btn" href="/#suporte">Solicitar</a>
        </article>
        """

    content = f"""
    <section class="hero">
        <span class="tag">INFRAESTRUTURA DIGITAL</span>
        <h1>Sua presença na nuvem,
        <span style="color:#a78bfa">sem limites.</span></h1>
        <p>
            Hospedagem de sites e bots, criação de projetos
            e soluções digitais.
        </p>
        <a class="btn" href="#planos">Conhecer planos</a>
    </section>

    <section id="planos">
        <h2>Nossos serviços</h2>
        <div class="grid">{cards}</div>
    </section>

    <section id="suporte">
        <h2>Central de suporte</h2>
        <p>Envie sua solicitação para nossa equipe.</p>

        <form method="post" action="/suporte">
            <input name="name" placeholder="Seu nome" required>
            <input name="contact"
                   placeholder="Discord ou e-mail" required>
            <textarea name="message"
                      placeholder="Como podemos ajudar?"
                      required></textarea>
            <button class="btn">Enviar mensagem</button>
        </form>

        <div class="notice">
            Pagamentos Pix ainda em configuração.
            Aguarde as instruções oficiais antes de pagar.
        </div>
    </section>
    """

    return page("CLEX CLOUD", content)


# =========================
# SUPORTE
# =========================

@app.post("/suporte")
def support():
    name = request.form.get("name", "")[:100]
    contact = request.form.get("contact", "")[:150]
    message = request.form.get("message", "")[:3000]

    if name and contact and message:
        with connect() as con:
            con.execute(
                "INSERT INTO tickets(name,contact,message)"
                " VALUES(?,?,?)",
                (name, contact, message)
            )

    return redirect("/#suporte")


# =========================
# LOGIN ADMIN
# =========================

def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect("/admin")
        return func(*args, **kwargs)
    return wrapper


@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")

        if ADMIN_PASSWORD and password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect("/admin/painel")

    content = """
    <section class="hero">
        <h1>Painel administrativo</h1>
        <form method="post">
            <input type="password" name="password"
                   placeholder="Senha administrativa" required>
            <button class="btn">Entrar</button>
        </form>
    </section>
    """

    return page("Login CLEX CLOUD", content)


# =========================
# PAINEL
# =========================

@app.route("/admin/painel", methods=["GET", "POST"])
@admin_required
def admin_panel():
    if request.method == "POST":
        sub = request.form.get("subdomain", "").lower().strip()
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()

        valid = re.fullmatch(r"[a-z0-9-]{1,50}", sub)

        if (
            valid and title
            and not sub.startswith("-")
            and not sub.endswith("-")
            and sub not in ["www", "admin", "painel"]
        ):
            try:
                with connect() as con:
                    con.execute(
                        "INSERT INTO tenants"
                        "(subdomain,title,description)"
                        " VALUES(?,?,?)",
                        (sub, title[:100], description[:2000])
                    )
            except sqlite3.IntegrityError:
                pass

        return redirect("/admin/painel")

    with connect() as con:
        tenants = con.execute(
            "SELECT * FROM tenants ORDER BY id DESC"
        ).fetchall()

        tickets = con.execute(
            "SELECT * FROM tickets ORDER BY id DESC"
        ).fetchall()

    sites = ""

    for t in tenants:
        sites += f"""
        <article class="card">
            <h3>{t["title"]}</h3>
            <p>{t["subdomain"]}.{DOMAIN}</p>
            <p>{t["description"]}</p>
            <form method="post"
                  action="/admin/remover/{t["id"]}">
                <button class="btn">Remover site</button>
            </form>
        </article>
        """

    messages = ""

    for ticket in tickets:
        messages += f"""
        <article class="card">
            <h3>Ticket #{ticket["id"]}</h3>
            <p>{ticket["name"]}</p>
            <p>{ticket["contact"]}</p>
            <p>{ticket["message"]}</p>
        </article>
        """

    content = f"""
    <section class="hero">
        <span class="tag">ADMINISTRAÇÃO</span>
        <h1>Painel CLEX CLOUD</h1>
        <a class="btn" href="/admin/sair">Sair</a>
    </section>

    <section>
        <h2>Cadastrar subdomínio</h2>
        <form method="post">
            <input name="subdomain"
                   placeholder="exemplo: minha-loja" required>
            <input name="title"
                   placeholder="Nome do site" required>
            <textarea name="description"
                      placeholder="Descrição do site"></textarea>
            <button class="btn">Criar site</button>
        </form>
        <p>Endereço: nome.{DOMAIN}</p>
    </section>

    <section>
        <h2>Sites cadastrados</h2>
        <div class="grid">{sites}</div>
    </section>

    <section>
        <h2>Mensagens de suporte</h2>
        <div class="grid">{messages}</div>
    </section>
    """

    return page("Painel CLEX CLOUD", content)


@app.post("/admin/remover/<int:tenant_id>")
@admin_required
def remove_tenant(tenant_id):
    with connect() as con:
        con.execute("DELETE FROM tenants WHERE id=?", (tenant_id,))
    return redirect("/admin/painel")


@app.route("/admin/sair")
def logout():
    session.clear()
    return redirect("/admin")


# =========================
# STATUS
# =========================

@app.route("/status")
def status():
    return {
        "service": "CLEX CLOUD",
        "status": "online"
    }


# =========================
# INICIAR SERVIDOR
# =========================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8000))
    )
