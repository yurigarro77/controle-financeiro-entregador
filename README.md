💰 Controle Financeiro do Entregador

Aplicação web desenvolvida para ajudar entregadores a organizarem suas finanças, planejarem metas e acompanharem seus ganhos de forma clara e estruturada.

🚀 Visão Geral

Este sistema permite ao usuário:

Planejar metas mensais automaticamente
Registrar ganhos diários
Acompanhar desempenho financeiro
Controlar antecipações semanais
Visualizar gráficos de evolução

Tudo isso com uma interface moderna, simples e focada em usabilidade.

🧩 Funcionalidades

🔐 Autenticação
Cadastro de usuário com validação (CPF, email e telefone)
Login com email ou celular
Recuperação de senha via código enviado por email
Verificação de conta com código

📅 Planejamento
Definição de metas por dia da semana
Geração automática de todos os dias do mês
Flexibilidade para alterar metas ao longo do tempo

📊 Dashboard
Resumo financeiro mensal:
Total de metas
Total de ganhos
Sobra
Diferença
Gráficos interativos:
Meta vs Ganho
Evolução acumulada

📆 Controle diário
Registro de ganhos por dia
Marcação de dias como folga
Cálculo automático de:
Sobra
Diferença
Status visual:
Meta batida
Abaixo da meta
Folga

📦 Organização semanal
Agrupamento automático por semana
Visualização de totais semanais
Identificação clara por intervalo de datas

💸 Antecipações
Registro de valores antecipados
Controle por semana
Cálculo automático do valor a receber

🛠 Tecnologias Utilizadas
Backend: Python, Flask
Banco de dados: SQLite
Frontend: HTML, CSS, JavaScript
Gráficos: Chart.js
Autenticação: Sessões Flask + Hash de senha (Werkzeug)
Envio de email: SMTP

📂 Estrutura do Projeto
controle-financeiro-entregador/
│
├── app.py
├── database.db
├── requirements.txt
│
├── templates/
│   ├── login.html
│   ├── registro.html
│   ├── dashboard.html
│   ├── planejar_mes.html
│   ├── semana.html
│   ├── antecipacao.html
│   ├── editar_dia.html
│   ├── esqueci_senha.html
│   ├── confirmar_codigo.html
│   └── nova_senha.html
│
├── static/
│   └── style.css
│
└── README.md
▶️ Como executar o projeto
1. Clone o repositório
git clone https://github.com/seuusuario/controle-financeiro-entregador.git
cd controle-financeiro-entregador
2. Crie ambiente virtual (opcional)
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
3. Instale dependências
pip install -r requirements.txt
4. Execute o projeto
python app.py
5. Acesse no navegador
http://127.0.0.1:5000
⚠️ Configuração de Email

Para envio de código (registro e recuperação de senha):

No app.py, configure:

EMAIL_REMETENTE = "seuemail@gmail.com"
EMAIL_SENHA = "sua_senha_de_app"

👉 Use senha de aplicativo do Gmail (não a senha normal)

🔒 Segurança
Senhas armazenadas com hash (Werkzeug)
Sessões protegidas com secret_key
Validação de dados no backend
🎯 Objetivo do Projeto

Este projeto foi desenvolvido com foco em:

Prática de desenvolvimento full-stack
Organização de lógica de negócio real
Criação de um sistema útil e aplicável
Construção de portfólio profissional
💼 Autor

Desenvolvido por Eduardo Oliveira

🚀 Melhorias futuras
Deploy online (Render / Railway)
Login com Google
Dashboard mais avançado
Exportação de relatórios
API REST