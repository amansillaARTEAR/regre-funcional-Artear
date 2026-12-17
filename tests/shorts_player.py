"""Flujo compartido para el player vertical de TN (lo usan los bricks de Shorts y de Videolab).

Desde diciembre 2026 los dos bricks muestran tarjetas `a.shortsList__card` y al hacer click
abren el mismo player (`.shorts-player`). Los selectores usan clases y data-testid en vez de
rutas absolutas, para que no se rompan cuando cambia el orden de los bloques de la home.
"""
import time
import allure
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

AD_URLS = ["*googleads*", "*doubleclick*", "*adnxs*", "*titago*", "*amazon-adsystem*",
           "*taboola*", "*interstitial*", "*norton*", "*2mdn*"]

PLAYER = ".shorts-player"
SEL = {
    "cerrar": f"{PLAYER} .shorts-player__close",
    "controles": f"{PLAYER} .show-controls--button",
    "anterior": f"{PLAYER} .previous--button",
    "siguiente": f"{PLAYER} .next--button",
    "sonido": f"{PLAYER} .mute--button",
    "fullscreen": f"{PLAYER} .fullscreen--button",
    "compartir": f"{PLAYER} .share-wrapper .share-button",
    "titulo_nota": f"{PLAYER} .shorts-player__description.active a",
}
REDES = [
    ("Facebook", "facebook-icon", True),
    ("X", "twitter-icon", True),
    ("Copiar", "link-icon", False),
    ("WhatsApp", "whatsapp-icon", True),
    ("Telegram", "telegram-icon", True),
]


def _captura(driver, nombre):
    allure.attach(driver.get_screenshot_as_png(), name=nombre, attachment_type=allure.attachment_type.PNG)


def _limpiar_ui(driver):
    driver.execute_script("""
        document.querySelectorAll('.ad-unit, [id*="google_ads"], .interstitial, #onesignal-slidedown-container, [class*="AppBanner"]')
            .forEach(el => el.remove());
    """)


def _visible(wait, css):
    """Espera un elemento visible (el player tiene copias ocultas de algunos botones)."""
    def buscar(d):
        for el in d.find_elements(By.CSS_SELECTOR, css):
            if el.is_displayed():
                return el
        return False
    return wait.until(buscar, message=f"No apareció un elemento visible para '{css}'")


def _click(driver, wait, css):
    el = _visible(wait, css)
    driver.execute_script("arguments[0].click();", el)
    return el


def _scroll_hasta(driver, css, max_px=20000):
    """La home carga los bricks a medida que se scrollea."""
    for y in range(0, max_px, 700):
        if driver.find_elements(By.CSS_SELECTOR, css):
            return driver.find_element(By.CSS_SELECTOR, css)
        driver.execute_script("window.scrollTo(0, arguments[0]);", y)
        time.sleep(0.4)
    pytest.fail(f"No se encontró el brick '{css}' en la home")


def recorrer_player(driver, brick_css, prefijo):
    driver.execute_cdp_cmd("Network.setBlockedURLs", {"urls": AD_URLS})
    driver.execute_cdp_cmd("Network.enable", {})
    wait = WebDriverWait(driver, 15)
    ventana_principal = driver.current_window_handle

    with allure.step("0. Cargar la home y limpiar popups"):
        driver.get("https://tn.com.ar/")
        try:
            WebDriverWait(driver, 8).until(
                EC.element_to_be_clickable((By.ID, "onesignal-slidedown-cancel-button"))).click()
        except Exception:
            pass
        _limpiar_ui(driver)

    with allure.step(f"1. Buscar brick {prefijo}"):
        tarjeta = _scroll_hasta(driver, f"{brick_css} a.shortsList__card")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tarjeta)
        time.sleep(2)
        _captura(driver, "1_Brick_Encontrado")

    with allure.step("2. Abrir el primer video"):
        driver.execute_script("arguments[0].click();", tarjeta)
        _visible(wait, SEL["cerrar"])
        time.sleep(3)
        _captura(driver, "2_Player_Abierto")

    with allure.step("3. Ocultar y mostrar controles"):
        _click(driver, wait, SEL["controles"])
        time.sleep(1)
        _captura(driver, "3_Controles_Ocultos")
        _click(driver, wait, SEL["controles"])
        time.sleep(1)

    with allure.step("4. Video siguiente"):
        _click(driver, wait, SEL["siguiente"])
        time.sleep(2)
        _captura(driver, "4_Siguiente")

    with allure.step("5. Video anterior"):
        _click(driver, wait, SEL["anterior"])
        time.sleep(2)
        _captura(driver, "5_Anterior")

    with allure.step("6. Sonido"):
        _click(driver, wait, SEL["sonido"])
        time.sleep(1)
        _captura(driver, "6_Sonido_Activado")
        _click(driver, wait, SEL["sonido"])

    with allure.step("7. Pantalla completa"):
        _click(driver, wait, SEL["fullscreen"])
        time.sleep(2)
        _captura(driver, "7_Pantalla_Completa")
        _click(driver, wait, SEL["fullscreen"])
        time.sleep(2)

    with allure.step("8. Menú compartir"):
        _click(driver, wait, SEL["compartir"])
        time.sleep(1)
        _captura(driver, "8_Menu_Compartir")

        for nombre, testid, abre_ventana in REDES:
            with allure.step(f"   > {nombre}"):
                _click(driver, wait, f'{PLAYER} button[data-testid="{testid}"]')
                if not abre_ventana:
                    _captura(driver, f"8_{nombre}_Tooltip")
                    continue
                try:
                    WebDriverWait(driver, 8).until(lambda d: len(d.window_handles) > 1)
                except Exception:
                    pytest.fail(f"Compartir en {nombre} no abrió una ventana nueva")
                nueva = [h for h in driver.window_handles if h != ventana_principal][0]
                driver.switch_to.window(nueva)
                time.sleep(3)
                _captura(driver, f"8_Ventana_{nombre}")
                driver.close()
                driver.switch_to.window(ventana_principal)

        _click(driver, wait, SEL["compartir"])  # el mismo botón cierra el menú

    with allure.step("9. Ir a la nota del video"):
        link = _visible(wait, SEL["titulo_nota"])
        destino = link.get_attribute("href")
        driver.execute_script("arguments[0].click();", link)
        WebDriverWait(driver, 20).until(lambda d: d.current_url.rstrip("/") != "https://tn.com.ar")
        time.sleep(3)
        _limpiar_ui(driver)
        _captura(driver, "9_Pagina_Nota")
        assert "/videos/" in driver.current_url, f"Se esperaba una nota de video ({destino}) y se abrió {driver.current_url}"

    with allure.step("10. Volver a la home y cerrar el player"):
        driver.back()
        time.sleep(4)
        _limpiar_ui(driver)
        cerrar = [b for b in driver.find_elements(By.CSS_SELECTOR, SEL["cerrar"]) if b.is_displayed()]
        if cerrar:
            driver.execute_script("arguments[0].click();", cerrar[0])
            time.sleep(1)
            nombre = "10_Player_Cerrado"
        else:
            nombre = "10_Home_Sin_Player"
        _captura(driver, nombre)
