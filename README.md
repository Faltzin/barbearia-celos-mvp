# ✂️ Barbearia Celos: agendamento e controle de caixa

Sistema web, pensado para o celular, em que o cliente marca horário e a equipe acompanha a fila e o caixa do dia.

Projeto de extensão do curso de Análise e Desenvolvimento de Sistemas (Cruzeiro do Sul Virtual), em parceria com a Barbearia Celos, no Tatuquara, Curitiba (PR). Ligado à meta 8.3 do ODS 8.

**Demonstração:** https://barbearia-celos-mvp.onrender.com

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

## Próximos passos

- Salvar os dados em PostgreSQL com SQLAlchemy (hoje ficam na memória e somem ao reiniciar)
- Separar as telas em `templates/`
