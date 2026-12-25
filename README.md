# ✂️ Barbearia Celos: agendamento e controle de caixa

[![Testes](https://github.com/Faltzin/barbearia-celos-mvp/actions/workflows/testes.yml/badge.svg?branch=main)](https://github.com/Faltzin/barbearia-celos-mvp/actions/workflows/testes.yml)

Sistema web, pensado para o celular, em que o cliente marca horário e a equipe acompanha a fila e o caixa do dia.

Projeto de extensão do curso de Análise e Desenvolvimento de Sistemas (Cruzeiro do Sul Virtual), em parceria com a Barbearia Celos, no Tatuquara, Curitiba (PR). Ligado à meta 8.3 do ODS 8.

**Demonstração:** https://barbearia-celos-mvp.onrender.com

<p>
  <img src="docs/agendamento.png" alt="Tela em que o cliente escolhe o horário" width="260">
  <img src="docs/painel.png" alt="Painel da equipe com o caixa do dia e a fila, com dados fictícios" width="260">
</p>

Os nomes nas imagens são fictícios.

## O que já funciona

- Agendamento pelo cliente, só com horários livres
- Login da equipe
- Fila de atendimentos, com conclusão e forma de pagamento
- Total do dia e comissão do barbeiro (50%)
- Rota `/health` para monitoramento

## Tecnologias

Python, Flask, Jinja2, Bootstrap 5.3 e Gunicorn.

## Como rodar

```bash
git clone https://github.com/Faltzin/barbearia-celos-mvp.git
cd barbearia-celos-mvp
pip install -r requirements.txt
python app.py
```

Abra http://localhost:5000 no navegador.

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Cobrem agendamento, horário ocupado, login, painel, conclusão e segurança.

## Variáveis de ambiente

| Variável | Para que serve | Sem ela |
|---|---|---|
| `ADMIN_PASSWORD` | Senha da equipe para entrar no painel | O login da equipe fica desativado |
| `SECRET_KEY` | Assina as sessões de quem entrou | O app gera uma chave temporária, e as sessões caem quando ele reinicia |

O arquivo [`.env.example`](.env.example) mostra os nomes e como gerar a chave. O app lê as variáveis do sistema, não do arquivo. Para testar no computador:

```powershell
# PowerShell
$env:ADMIN_PASSWORD = "uma-senha-de-teste"
python app.py
```

```bash
# Linux ou macOS
ADMIN_PASSWORD="uma-senha-de-teste" python app.py
```

No Render, crie as duas em **Environment**, no painel do serviço.

## Próximos passos

- Salvar os dados em PostgreSQL com SQLAlchemy (hoje ficam na memória e somem ao reiniciar)
