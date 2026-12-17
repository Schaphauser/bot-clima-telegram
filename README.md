# Bot de Clima para Telegram

Bot do Telegram que mostra a previsão de temperatura das próximas horas em Cuiabá (MT), usando a API gratuita [Open-Meteo](https://open-meteo.com/).

## Comandos

| Comando  | O que faz                                      |
|----------|------------------------------------------------|
| `/start` | Mensagem de boas-vindas                        |
| `/clima` | Temperatura das próximas 6 horas em Cuiabá     |

## Tecnologias

- Python 3.10 ou superior
- [python-telegram-bot](https://python-telegram-bot.org/)
- [openmeteo-requests](https://github.com/open-meteo/python-requests) com cache e novas tentativas automáticas
- pandas

## Como rodar

### 1. Crie o bot e pegue o token

No Telegram, converse com o [@BotFather](https://t.me/BotFather), envie `/newbot` e siga as instruções. Ele entrega um token. **Não compartilhe esse token com ninguém.**

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Configure o token

O token não fica no código. Ele é lido da variável de ambiente `TELEGRAM_TOKEN`.

**Opção A: no terminal (PowerShell)**

```powershell
$env:TELEGRAM_TOKEN = "seu_token_aqui"
```

**Opção B: arquivo `.env`**

Copie o arquivo de exemplo e preencha com o seu token:

```bash
cp .env.example .env
```

Para o `.env` ser lido, adicione estas duas linhas no começo do `tutorialbot_openmeteo.py`:

```python
from dotenv import load_dotenv
load_dotenv()
```

### 4. Inicie o bot

```bash
python tutorialbot_openmeteo.py
```

Abra o seu bot no Telegram e envie `/clima`. O bot só responde enquanto o programa estiver rodando.

## Como mudar a cidade

No topo do arquivo `tutorialbot_openmeteo.py`, altere as constantes:

```python
FUSO = "America/Cuiaba"
LATITUDE = -15.6014
LONGITUDE = -56.0979
```

## Segurança

- Nunca coloque o token no código nem envie o arquivo `.env` ao GitHub (ele já está no `.gitignore`).
- Se o token for exposto, revogue-o com `/revoke` no @BotFather e use o novo.
