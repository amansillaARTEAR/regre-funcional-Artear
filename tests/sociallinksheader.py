import pytest
import allure
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

@allure.feature("Header")
@allure.story("Validación de Redes Sociales")
def test_social_links_header(driver):
    url_home = "https://tn.com.ar/"
    wait = WebDriverWait(driver, 25)
    
    # 1. NAVEGACIÓN Y LOCALIZACIÓN
    with allure.step("1. Navegar a la Home y localizar redes sociales del Header"):
        driver.get(url_home)
        
        # Cierre de popup inicial
        try:
            btn_aceptar = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'ACEPTAR')]")))
            driver.execute_script("arguments[0].click();", btn_aceptar)
        except:
            pass

        # CAMBIO: Selector dinámico para el contenedor de redes
        # Buscamos el div que contiene los links sociales sin depender del índice [8]
        xpath_contenedor = "//div[contains(@class, 'social') or .//a[contains(@href, 'facebook.com')]]"
        contenedor = wait.until(EC.presence_of_element_located((By.XPATH, xpath_contenedor)))
        
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", contenedor)
        time.sleep(2)

        allure.attach(
            driver.get_screenshot_as_png(), 
            name="Captura_Seccion_Header_Social", 
            attachment_type=allure.attachment_type.PNG
        )

    # 2. CONFIGURACIÓN DE REDES (Usando selectores de atributo parcial)
    ventana_principal = driver.current_window_handle
    # Estos selectores buscan el link por lo que contiene su URL, mucho más robusto
    redes_header = {
        "Google": "a[href*='google.com']",
        "Facebook": "a[href*='facebook.com']",
        "TikTok": "a[href*='tiktok.com']",
        "Instagram": "a[href*='instagram.com']",
        "X": "a[href*='twitter.com'], a[href*='x.com']",
        "YouTube": "a[href*='youtube.com']"
    }

    # 3. CICLO DE VALIDACIÓN
    for nombre, selector in redes_header.items():
        with allure.step(f"Validar red social header: {nombre}"):
            try:
                # Buscamos el elemento dentro del contenedor localizado
                link_elemento = contenedor.find_element(By.CSS_SELECTOR, selector)
                
                # Click con JS para evitar bloqueos por capas
                driver.execute_script("arguments[0].click();", link_elemento)
                
                # Esperar nueva ventana y validar
                wait.until(lambda d: len(d.window_handles) > 1)
                nueva_ventana = [w for w in driver.window_handles if w != ventana_principal][0]
                driver.switch_to.window(nueva_ventana)
                
                time.sleep(4) # Tiempo para carga de la red social
                
                allure.attach(
                    driver.get_screenshot_as_png(), 
                    name=f"Captura_Pestaña_{nombre}", 
                    attachment_type=allure.attachment_type.PNG
                )
                
                driver.close()
                driver.switch_to.window(ventana_principal)
            except NoSuchElementException:
                pytest.fail(f"No se pudo encontrar el link de {nombre} con el selector {selector}")
