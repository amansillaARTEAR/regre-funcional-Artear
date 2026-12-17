import pytest
import allure
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

@allure.feature("Reproductor de Audio")
@allure.story("Validación de Controles Trinity")
def test_trinity_audio_player_full_suite(driver):
    driver.set_page_load_timeout(60)
    wait = WebDriverWait(driver, 40)

    # 1. NAVEGACIÓN: tomamos una nota del día desde la home (las notas viejas pierden el player)
    with allure.step("1. Navegación y limpieza"):
        driver.get("https://tn.com.ar/")
        notas = driver.execute_script("""
            return [...new Set([...document.querySelectorAll('#fusion-app main a[href*="/20"]')]
                .map(a => a.href).filter(h => !h.includes('/videos/')))].slice(0, 5);
        """)
        assert notas, "No se encontraron notas en la home"
        for url_nota in notas:
            driver.get(url_nota)
            if driver.find_elements(By.CSS_SELECTOR, ".trinity__audio-wrapper .trinity-container"):
                break
        else:
            pytest.fail("Ninguna de las primeras notas de la home tiene el player de Trinity")
        allure.attach(url_nota, name="Nota_usada", attachment_type=allure.attachment_type.TEXT)
        try:
            btn_aceptar = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'ACEPTAR')]")))
            driver.execute_script("arguments[0].click();", btn_aceptar)
        except:
            pass

    # 2. ENTRADA AL IFRAME: el botón de Trinity queda con la clase "disabled" hasta que el player carga
    with allure.step("2. Entrada al Iframe"):
        wrapper = driver.find_element(By.CSS_SELECTOR, ".trinity__audio-wrapper")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", wrapper)
        try:
            boton = wait.until(lambda d: (d.find_elements(
                By.CSS_SELECTOR, ".trinity-tts-icon-player-button-wrapper:not(.disabled)") or [False])[0])
        except Exception:
            allure.attach(driver.get_screenshot_as_png(), name="Trinity_Deshabilitado",
                          attachment_type=allure.attachment_type.PNG)
            pytest.fail("El player de Trinity no se habilitó en 40 s (el botón sigue con la clase 'disabled')")
        driver.execute_script("arguments[0].click();", boton)
        trinity_frame = wait.until(lambda d: ([f for f in d.find_elements(By.TAG_NAME, "iframe")
                                               if "trinity" in ((f.get_attribute("src") or "") + (f.get_attribute("id") or "")).lower()]
                                              or [False])[0])
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", trinity_frame)
        driver.switch_to.frame(trinity_frame)

    # 3. INICIO DE REPRODUCCIÓN (Con captura tras 20s)
    with allure.step("3. Inicio de Reproducción"):
        xpath_play_btn = '//*[@id="app"]/div/div/div/div[1]/button'
        play_btn = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_play_btn)))
        driver.execute_script("arguments[0].click();", play_btn)
        time.sleep(20)
        allure.attach(driver.get_screenshot_as_png(), 
                      name="Evidencia_Reproduccion_20s", 
                      attachment_type=allure.attachment_type.PNG)

    # 4. ADELANTAR 10 SEGUNDOS (Con captura)
    with allure.step("4. Validación: Adelantar 10 segundos"):
        xpath_adelantar = '//*[@id="app"]/div/div/div/div[2]/div[2]/div[1]/div[2]/button'
        driver.execute_script("arguments[0].click();", driver.find_element(By.XPATH, xpath_adelantar))
        time.sleep(2)
        allure.attach(driver.get_screenshot_as_png(), 
                      name="Evidencia_Adelantar_10s", 
                      attachment_type=allure.attachment_type.PNG)

    # 5. ATRASAR 10 SEGUNDOS (Con captura)
    with allure.step("5. Validación: Atrasar 10 segundos"):
        xpath_atrasar = '//*[@id="app"]/div/div/div/div[2]/div[2]/div[1]/div[1]/button'
        driver.execute_script("arguments[0].click();", driver.find_element(By.XPATH, xpath_atrasar))
        time.sleep(2)
        allure.attach(driver.get_screenshot_as_png(), 
                      name="Evidencia_Atrasar_10s", 
                      attachment_type=allure.attachment_type.PNG)

    # 6. MENÚ DE VELOCIDAD (Con captura)
    with allure.step("6. Validación: Menú de Velocidad"):
        xpath_abrir_vel = '//*[@id="app"]/div/div/div/div[2]/div[2]/div[2]/button'
        xpath_cerrar_vel = '//*[@id="app"]/div/div/div/div[2]/div[2]/div[2]/div/div/div[2]/button'
        
        # Abrir menú
        driver.execute_script("arguments[0].click();", wait.until(EC.element_to_be_clickable((By.XPATH, xpath_abrir_vel))))
        time.sleep(2)
        
        # Captura con el menú desplegado
        allure.attach(driver.get_screenshot_as_png(), 
                      name="Evidencia_Menu_Velocidad", 
                      attachment_type=allure.attachment_type.PNG)
        
        # Cerrar menú
        driver.execute_script("arguments[0].click();", wait.until(EC.element_to_be_clickable((By.XPATH, xpath_cerrar_vel))))

    driver.switch_to.default_content()
