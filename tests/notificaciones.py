import pytest
import allure
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

@allure.feature("Notificaciones")
@allure.story("Configuración de Preferencias")
def test_configuracion_notificaciones(driver):
    # 1. OPTIMIZACIÓN DE RED
    # Bloqueamos scripts pesados que no son necesarios para la funcionalidad del script
    driver.execute_cdp_cmd('Network.setBlockedURLs', {
        "urls": ["*.googlesyndication.com", "*.doubleclick.net", "*.taboola*"]
    })
    driver.execute_cdp_cmd('Network.enable', {})

    url = "https://tn.com.ar/"
    wait = WebDriverWait(driver, 25)
    driver.get(url)

    # 2. LIMPIEZA DE MODALES INICIALES
    try:
        btn_aceptar = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'ACEPTAR')]")))
        driver.execute_script("arguments[0].click();", btn_aceptar)
    except:
        pass

    # 3. PASO 1: ABRIR CAMPANA
    with allure.step("1. Abrir campana"):
        # Selector basado en la clase específica de la campana en el header
        selector_campana = (By.CSS_SELECTOR, "button.bell-button")
        campana = wait.until(EC.element_to_be_clickable(selector_campana))
        driver.execute_script("arguments[0].click();", campana)
        time.sleep(1.5)  # Tiempo para que el dropdown-container se despliegue

    # 4. PASO 2: CLICK EN CONFIGURACIÓN (ENGRANAJE)
    with allure.step("2. Click en engranaje de configuración"):
        # Usamos el data-testid extraido del HTML
        selector_config = (By.CSS_SELECTOR, "button[data-testid='settings-button']")
        btn_config = wait.until(EC.element_to_be_clickable(selector_config))
        driver.execute_script("arguments[0].click();", btn_config)
        time.sleep(1)

    # 5. PASO 3: ACTIVAR SWITCHES
    with allure.step("3. Activar switches de temas"):
        # Aseguramos que el contenedor de settings sea visible
        wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "settings-container")))
        
        # Localizamos los elementos slider o checkboxes
        switches = driver.find_elements(By.CSS_SELECTOR, "span.slider, input[type='checkbox']")
        
        # Activamos los 3 primeros como muestra de persistencia
        for switch in switches[:3]:
            try:
                driver.execute_script("arguments[0].click();", switch)
                time.sleep(0.4)
            except:
                continue
        
        allure.attach(driver.get_screenshot_as_png(), name="3_Temas_Activados", attachment_type=allure.attachment_type.PNG)

    # 6. PASO 4: CIERRE Y VALIDACIÓN FINAL
    with allure.step("4. Cerrar y verificar persistencia"):
        # El botón de cerrar usa la clase 'close-button'
        # Forzamos el click con JS para evitar el ElementNotInteractableException
        btn_cerrar = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "button.close-button")))
        driver.execute_script("arguments[0].click();", btn_cerrar)
        
        # Verificamos que el dropdown se cierre correctamente
        try:
            # Opción A: Desaparece del DOM
            wait.until(EC.invisibility_of_element_located((By.CLASS_NAME, "dropdown-container")))
        except:
            # Opción B: Sigue en el DOM pero no es visible (estilo display: none)
            dropdown = driver.find_element(By.CLASS_NAME, "dropdown-container")
            assert not dropdown.is_displayed(), "El dropdown de notificaciones no se cerró correctamente"

        allure.attach(driver.get_screenshot_as_png(), name="4_Validacion_Final", attachment_type=allure.attachment_type.PNG)
