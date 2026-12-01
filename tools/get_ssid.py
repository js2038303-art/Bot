import json
import logging
import os
import time
from typing import Any, Dict, List, Optional, cast

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from driver import get_driver

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

DEMO_ENV_KEY = "POCKET_OPTION_SSID_DEMO"


def save_to_env(key: str, value: str) -> None:
    """Save/update a secret value in the local .env file."""
    env_path = os.path.join(os.getcwd(), ".env")
    lines: List[str] = []
    found = False

    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as env_file:
            for line in env_file:
                name, separator, _ = line.partition("=")
                if separator and name.strip() == key:
                    lines.append(f"{key}={json.dumps(value)}\n")
                    found = True
                else:
                    lines.append(line)

    if not found:
        lines.append(f"{key}={json.dumps(value)}\n")

    with open(env_path, "w", encoding="utf-8") as env_file:
        env_file.writelines(lines)

    try:
        os.chmod(env_path, 0o600)
    except OSError:
        logger.warning("Não foi possível restringir as permissões do arquivo .env.")


def extract_demo_auth_ssid(payload: str) -> Optional[str]:
    """Return a complete auth packet only when Pocket Option marks it as DEMO."""
    marker = '42["auth",'
    pos = payload.find(marker)
    if pos < 0:
        return None

    try:
        auth_data, _ = json.JSONDecoder().raw_decode(
            payload[pos + len(marker):]
        )
    except json.JSONDecodeError:
        return None

    if not isinstance(auth_data, dict):
        return None
    if not auth_data.get("session") or auth_data.get("uid") is None:
        return None

    # Never save a REAL account session as the DEMO credential.
    if auth_data.get("isDemo") != 1:
        return None

    return marker + json.dumps(auth_data, separators=(",", ":")) + "]"


def get_pocketoption_ssid() -> None:
    """Open Pocket Option, let the user sign in, then capture the DEMO SSID."""
    driver = None
    try:
        logger.info("Extrator automático de SSID — somente conta DEMO")
        logger.info("O navegador será aberto; entre manualmente na Pocket Option.")
        driver = get_driver("chrome")

        login_url = "https://pocketoption.com/en/login"
        cabinet_base_url = "https://pocketoption.com/en/cabinet"
        target_cabinet_url = (
            "https://pocketoption.com/en/cabinet/demo-quick-high-low/"
        )

        driver.get(login_url)
        logger.info("Aguardando o login e a abertura do painel DEMO...")
        WebDriverWait(driver, 9999).until(
            EC.url_contains(cabinet_base_url)
        )

        driver.get(target_cabinet_url)
        WebDriverWait(driver, 60).until(
            EC.url_contains(target_cabinet_url)
        )
        logger.info("Aguardando a autenticação WebSocket da conta DEMO...")
        time.sleep(10)

        get_log = getattr(driver, "get_log", None)
        if not callable(get_log):
            raise RuntimeError(
                "Este navegador não disponibiliza logs de desempenho do Chrome. "
                "Verifique se o driver foi iniciado com performance logging."
            )

        performance_logs = cast(List[Dict[str, Any]], get_log("performance"))
        found_ssid = None

        for entry in performance_logs:
            try:
                message = json.loads(entry["message"])
                method = message["message"]["method"]
                if method not in (
                    "Network.webSocketFrameReceived",
                    "Network.webSocketFrameSent",
                ):
                    continue

                frame = message["message"]["params"].get("response") or {}
                if frame.get("opcode") != 1:
                    continue

                payload = frame.get("payloadData", "")
                if not isinstance(payload, str):
                    continue

                found_ssid = extract_demo_auth_ssid(payload)
                if found_ssid:
                    break
            except (KeyError, TypeError, ValueError):
                continue

        if not found_ssid:
            raise RuntimeError(
                "Nenhum SSID DEMO válido foi encontrado. "
                "Confirme que entrou na conta DEMO e tente novamente. "
                "A sessão REAL, se encontrada, foi descartada."
            )

        save_to_env(DEMO_ENV_KEY, found_ssid)
        logger.info("SSID DEMO capturado e salvo localmente em .env.")
        logger.info("O valor da sessão foi ocultado e não será exibido.")
        logger.info("Agora o teste DEMO pode usar POCKET_OPTION_SSID_DEMO.")

    except Exception as exc:
        logger.error("Falha ao capturar SSID DEMO: %s", exc)
    finally:
        if driver:
            driver.quit()
            logger.info("Navegador fechado.")


if __name__ == "__main__":
    get_pocketoption_ssid()
