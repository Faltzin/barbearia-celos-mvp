import copy
import os
import sys
from pathlib import Path

import pytest

# Valores só dos testes, definidos antes de importar o app
os.environ["ADMIN_PASSWORD"] = "senha-de-teste"
os.environ["SECRET_KEY"] = "chave-de-teste"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app as barbearia  # noqa: E402


@pytest.fixture(autouse=True)
def agenda_limpa():
    """Devolve a agenda ao estado inicial depois de cada teste."""
    original = copy.deepcopy(barbearia.AGENDAMENTOS)
    yield
    barbearia.AGENDAMENTOS[:] = original


@pytest.fixture
def cliente():
    barbearia.app.config["TESTING"] = True
    return barbearia.app.test_client()


@pytest.fixture
def equipe(cliente):
    cliente.post("/login", data={"usuario": "marcelo", "senha": "senha-de-teste"})
    return cliente
