import asyncio
import logging
import httpx
import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv
load_dotenv()
import os
from dotenv import find_dotenv
print("Arquivo .env encontrado em:", repr(find_dotenv()))
print("Token carregado?", "TELEGRAM_TOKEN" in os.environ)

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

FUSO = "America/Cuiaba"
LATITUDE = -15.6014
LONGITUDE = -56.0979

cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)


def _buscar_dados_openmeteo(latitude: float, longitude: float) -> pd.DataFrame:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m",
        "timezone": FUSO,
        "forecast_days": 2,
    }
    response = openmeteo.weather_api(url, params=params)[0]

    hourly = response.Hourly()
    temperaturas = hourly.Variables(0).ValuesAsNumpy()

    datas = pd.date_range(
        start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
        end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
        freq=pd.Timedelta(seconds=hourly.Interval()),
        inclusive="left",
    ).tz_convert(FUSO) 

    return pd.DataFrame({"date": datas, "temperature_2m": temperaturas})


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Olá! Envie /clima para ver a previsão.")


async def montar_previsao(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Consultando previsão...")

    try:
        df = await asyncio.to_thread(_buscar_dados_openmeteo, LATITUDE, LONGITUDE)

       
        agora = pd.Timestamp.now(tz=FUSO).floor("h")
        df = df[df["date"] >= agora]

        if df.empty:
            resposta = "Não recebi dados horários para essa localização."
        else:
            trecho = df.head(24)
            linhas = [
                f"{linha.date.strftime('%d/%m %H:%M')} - {linha.temperature_2m:.1f}°C"
                for linha in trecho.itertuples()
            ]
            resposta = "Próximas horas em Cuiabá:\n" + "\n".join(linhas)

    except Exception:
        logger.exception("Erro ao buscar previsão via openmeteo_requests")
        resposta = "Não consegui consultar a previsão agora. Tente novamente mais tarde."
    except httpx.TimeoutException:
            resposta = "A API do INMET demorou muito para responder. Tente novamente em instantes."
    except httpx.HTTPStatusError as erro:
            resposta = f"Não consegui obter a previsão agora (erro HTTP {erro.response.status_code})."
    except httpx.RequestError as erro:
            logging.error("Falha de conexão: %r", erro)
            resposta = "Ocorreu um problema de conexão ao consultar o INMET."
    except (KeyError, TypeError, ValueError, StopIteration):
            logging.exception("Formato inesperado na resposta do INMET")
            resposta = "O INMET devolveu a previsão em um formato inesperado."
    
    await update.message.reply_text(resposta)


if __name__ == "__main__":
   
    # TELEGRAM_TOKEN = "TELEGRAM TOKEN"

    token = os.environ["TELEGRAM_TOKEN"]

    # application = ApplicationBuilder().token(token).build()
    # application.add_handler(CommandHandler("start", start))
    # application.add_handler(CommandHandler("clima", montar_previsao))
    # application.run_polling()
