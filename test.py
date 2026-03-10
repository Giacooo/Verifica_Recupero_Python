import asyncio
import requests
from datetime import datetime, timezone

BASE_URL = "https://sososisi.isonlab.net"
NOME_BOT = "GiovanniTonzig"

ANTICIPO_PING = 1.0
ATTESA_PRIMO_PING = 4.0

codice = [None]


def get(url):
    risposta = requests.get(url, timeout=10)
    return risposta.json()


async def autenticazione():
    dati = await asyncio.to_thread(get, f"{BASE_URL}/api/auth?name={NOME_BOT}")
    codice[0] = dati["code"]
    print(f"[AUTH] Codice: {codice[0]}")


async def ciclo_ping():
    primo = True
    while True:
        try:
            if primo:
                print(f"[PING] Aspetto {ATTESA_PRIMO_PING}s prima del primo ping...")
                await asyncio.sleep(ATTESA_PRIMO_PING)
                primo = False

            dati = await asyncio.to_thread(get, f"{BASE_URL}/api/ping?code={codice[0]}&visible=visible")
            print(f"[PING] Risposta: {dati}")

            if not dati.get("ok", True) and "wrong_ping_timing" in dati.get("error", ""):
                raise Exception(f"wrong_ping_timing")

            prossimo = datetime.fromisoformat(dati["nextPingAt"].replace("Z", "+00:00"))
            attesa = (prossimo - datetime.now(timezone.utc)).total_seconds() - ANTICIPO_PING
            print(f"[PING] OK. Dormo {attesa:.2f}s")
            await asyncio.sleep(max(attesa, 0))

        except Exception as e:
            print(f"[PING] Errore: {e}. Ri-autenticazione...")
            await autenticazione()
            primo = True
            await asyncio.sleep(1)


async def ciclo_combattimento():
    while True:
        try:
            risposta = await asyncio.to_thread(get, f"{BASE_URL}/api/players?code={codice[0]}")

            if isinstance(risposta, list):
                giocatori = risposta
            else:
                giocatori = risposta.get("players", [])

            for p in giocatori:
                nome = p.get("name") if isinstance(p, dict) else str(p)
                if nome and nome != NOME_BOT:
                    print(f"[FIRE] Sparo a {nome}...")
                    risultato = await asyncio.to_thread(get, f"{BASE_URL}/api/fire?code={codice[0]}&target={nome}")
                    print(f"[FIRE] Risultato: {risultato}")

        except Exception as e:
            print(f"[PLAYERS/FIRE] Errore: {e}")

        await asyncio.sleep(1)


class Bot:
    async def avvia(self):
        await autenticazione()
        await asyncio.gather(
            ciclo_ping(),
            ciclo_combattimento()
        )


asyncio.run(Bot().avvia())