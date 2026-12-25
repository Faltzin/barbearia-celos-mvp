import os
import subprocess
import sys
from pathlib import Path

import app as barbearia

RAIZ = Path(__file__).resolve().parent.parent


def agendar(cliente, nome="Ana Teste", horario="15:00", whatsapp="(41) 99999-0003"):
    return cliente.post(
        "/",
        data={"nome": nome, "whatsapp": whatsapp, "horario": horario},
        follow_redirects=True,
    ).get_data(as_text=True)


def test_health(cliente):
    resposta = cliente.get("/health")
    assert resposta.status_code == 200
    assert resposta.json["status"] == "UP"


# Agendamento


def test_pagina_inicial_mostra_so_horarios_livres(cliente):
    html = cliente.get("/").get_data(as_text=True)
    assert '<option value="15:00">' in html
    assert '<option value="14:00">' not in html


def test_agendamento_confirma_e_ocupa_o_horario(cliente):
    html = agendar(cliente)
    assert "Horário confirmado para Ana Teste às 15:00" in html
    assert '<option value="15:00">' not in html
    assert barbearia.AGENDAMENTOS[-1]["cliente"] == "Ana Teste"


def test_horario_ocupado_e_recusado(cliente):
    antes = len(barbearia.AGENDAMENTOS)
    assert "Horário indisponível" in agendar(cliente, horario="14:00")
    assert len(barbearia.AGENDAMENTOS) == antes


def test_agendamento_sem_nome_e_recusado(cliente):
    antes = len(barbearia.AGENDAMENTOS)
    assert "dados incompletos" in agendar(cliente, nome="  ")
    assert len(barbearia.AGENDAMENTOS) == antes


def test_agenda_cheia_avisa_o_cliente(cliente):
    for horario in barbearia.HORARIOS_BASE:
        agendar(cliente, horario=horario)
    assert "Sem horários livres hoje" in cliente.get("/").get_data(as_text=True)


# Login


def test_login_certo_abre_o_painel(cliente):
    resposta = cliente.post("/login", data={"usuario": "marcelo", "senha": "senha-de-teste"})
    assert resposta.status_code == 302
    assert resposta.location.endswith("/painel")


def test_login_errado_e_recusado(cliente):
    html = cliente.post("/login", data={"usuario": "marcelo", "senha": "errada"}).get_data(as_text=True)
    assert "Credenciais inválidas" in html
    assert cliente.get("/painel").location.endswith("/login")


def test_tela_de_login_nao_mostra_o_usuario(cliente):
    assert "marcelo" not in cliente.get("/login").get_data(as_text=True).lower()


def test_sem_admin_password_o_login_fica_desativado():
    ambiente = {k: v for k, v in os.environ.items() if k not in ("ADMIN_PASSWORD", "SECRET_KEY")}
    codigo = (
        "import app; assert app.USUARIOS == {}; assert len(app.app.secret_key) == 64; "
        "r = app.app.test_client().post('/login', data={'usuario': 'marcelo', 'senha': ''}); "
        "assert r.status_code == 200"
    )
    subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, env=ambiente, check=True)


def test_logout_encerra_a_sessao(equipe):
    assert equipe.get("/painel").status_code == 200
    equipe.get("/logout")
    assert equipe.get("/painel").location.endswith("/login")


# Painel e conclusão


def test_painel_exige_login(cliente):
    assert cliente.get("/painel").location.endswith("/login")


def test_painel_mostra_fila_total_e_comissao(equipe):
    html = equipe.get("/painel").get_data(as_text=True)
    assert "14:00 — Carlos Mendes" in html
    assert "R$ 35.00" in html
    assert "R$ 17.50" in html


def test_concluir_atualiza_pagamento_e_caixa(equipe):
    html = equipe.post("/concluir/2", data={"pagamento": "DINHEIRO"}, follow_redirects=True).get_data(as_text=True)
    assert "Atendimento de Carlos Mendes concluído (DINHEIRO)" in html
    assert "R$ 70.00" in html
    assert barbearia.AGENDAMENTOS[1]["status"] == "CONCLUIDO"


def test_concluir_exige_login(cliente):
    assert cliente.post("/concluir/2").location.endswith("/login")
    assert barbearia.AGENDAMENTOS[1]["status"] == "AGENDADO"


# Segurança


def test_nome_do_cliente_nao_injeta_html(equipe):
    agendar(equipe, nome="<script>alert(1)</script>")
    html = equipe.get("/painel").get_data(as_text=True)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_pagamento_desconhecido_e_recusado(equipe):
    html = equipe.post(
        "/concluir/2", data={"pagamento": "<b>x</b>"}, follow_redirects=True
    ).get_data(as_text=True)
    assert "Forma de pagamento inválida" in html
    assert barbearia.AGENDAMENTOS[1]["status"] == "AGENDADO"


def test_pagamento_gravado_nao_injeta_html(equipe):
    barbearia.AGENDAMENTOS[0]["pagamento"] = "<b>x</b>"
    assert "<b>x</b>" not in equipe.get("/painel").get_data(as_text=True)
