# Base de Conhecimento Pessoal

Segundo cérebro digital para profissionais de redes/NOC.
Registre tarefas, conhecimentos, procedimentos, comandos e soluções — consultáveis em linguagem natural via Google Gemini.

## Requisitos

- Python 3.10+
- Chave de API do Google Gemini

## Deploy no servidor Linux

```bash
cd /home/scripts
git clone <repo> base-conhecimento
cd base-conhecimento
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
nano .env  # preencher GEMINI_API_KEY e SECRET_KEY
```

### Serviço systemd

Crie `/etc/systemd/system/base-conhecimento.service`:

```ini
[Unit]
Description=Base de Conhecimento Pessoal
After=network.target

[Service]
User=root
WorkingDirectory=/home/scripts/base-conhecimento
EnvironmentFile=/home/scripts/base-conhecimento/.env
ExecStart=/home/scripts/base-conhecimento/venv/bin/gunicorn --workers 2 --bind 0.0.0.0:5003 app:app
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable base-conhecimento
systemctl start base-conhecimento
systemctl status base-conhecimento
```

Acesse em `http://<servidor>:5003`

## Desenvolvimento local

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # preencher as chaves
python app.py
```
