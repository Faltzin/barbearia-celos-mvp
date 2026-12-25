import os
import secrets
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# Sem SECRET_KEY, usa uma chave temporária: as sessões caem quando o servidor reinicia
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# A senha da equipe vem do ambiente. Sem ADMIN_PASSWORD, ninguém entra no painel
USUARIOS = {}
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
if ADMIN_PASSWORD:
    USUARIOS["marcelo"] = {
        "nome": "Marcelo Silva",
        "senha_hash": generate_password_hash(ADMIN_PASSWORD, method="pbkdf2:sha256"),
    }

FORMAS_PAGAMENTO = ("PIX", "DINHEIRO", "CARTAO")

AGENDAMENTOS = [
    {"id": 1, "horario": "13:30", "cliente": "Rafael Souza", "whatsapp": "(41) 99999-0002", "servico": "Corte Masculino", "valor": 35.0, "pagamento": "PIX", "status": "CONCLUIDO"},
    {"id": 2, "horario": "14:00", "cliente": "Carlos Mendes", "whatsapp": "(41) 99999-0001", "servico": "Corte Masculino", "valor": 35.0, "pagamento": "PENDENTE", "status": "AGENDADO"},
]

HORARIOS_BASE = ["13:30", "14:00", "14:30", "15:00", "16:00", "16:30", "17:30"]

@app.route("/health")
def health():
    return {"status": "UP", "service": "barbearia-celos-mvp", "timestamp": datetime.utcnow().isoformat()}, 200

@app.route("/", methods=["GET", "POST"])
def index():
    ocupados = {a["horario"] for a in AGENDAMENTOS if a["status"] != "CANCELADO"}
    livres = [h for h in HORARIOS_BASE if h not in ocupados]

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        whatsapp = request.form.get("whatsapp", "").strip()
        horario = request.form.get("horario", "").strip()
        if not nome or not whatsapp or horario not in livres:
            flash("⚠ Horário indisponível ou dados incompletos. Escolha outro horário livre.", "warning")
            return redirect(url_for("index"))
        AGENDAMENTOS.append({
            "id": len(AGENDAMENTOS) + 1,
            "horario": horario,
            "cliente": nome,
            "whatsapp": whatsapp,
            "servico": "Corte Masculino",
            "valor": 35.0,
            "pagamento": "PENDENTE",
            "status": "AGENDADO",
        })
        flash(f"✓ Horário confirmado para {nome} às {horario} com Marcelo!", "success")
        return redirect(url_for("index"))

    return render_template("index.html", livres=livres)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("usuario", "").strip().lower()
        senha = request.form.get("senha", "")
        if user in USUARIOS and check_password_hash(USUARIOS[user]["senha_hash"], senha):
            session["usuario"] = user
            return redirect(url_for("painel"))
        flash("⚠ Credenciais inválidas.", "danger")
    return render_template("login.html")

@app.route("/painel")
def painel():
    if not session.get("usuario"):
        return redirect(url_for("login"))
    concluidos = [a for a in AGENDAMENTOS if a["status"] == "CONCLUIDO"]
    total = sum(a["valor"] for a in concluidos)
    comissao = total * 0.5
    fila = sorted(AGENDAMENTOS, key=lambda a: a["horario"])
    return render_template("painel.html", fila=fila, total=total, comissao=comissao)

@app.route("/concluir/<int:ag_id>", methods=["POST"])
def concluir(ag_id):
    if not session.get("usuario"):
        return redirect(url_for("login"))
    pgto = request.form.get("pagamento", "PIX")
    if pgto not in FORMAS_PAGAMENTO:
        flash("⚠ Forma de pagamento inválida.", "warning")
        return redirect(url_for("painel"))
    for a in AGENDAMENTOS:
        if a["id"] == ag_id:
            a["status"] = "CONCLUIDO"
            a["pagamento"] = pgto
            flash(f"✓ Atendimento de {a['cliente']} concluído ({pgto})!", "success")
            break
    return redirect(url_for("painel"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

# Endpoint de observabilidade (/health) e validação de sessão revisados para produção
