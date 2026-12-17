# Diagnóstico temporal (4): menú compartir del player y Trinity con la misma config que conftest.py
import time, json, sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

def test_diag(driver):
    d = driver
    js = d.execute_script
    CLEAN = r"""return arguments[0].outerHTML.replace(/<path[^>]*>/g,'').replace(/ style="[^"]*"/g,'').slice(0, arguments[1])"""

    print("######## SHARE")
    d.get("https://tn.com.ar/"); time.sleep(8)
    for y in range(0, 15000, 800):
        js("window.scrollTo(0, arguments[0])", y); time.sleep(0.3)
        if js("return !!document.querySelector('.brick-shorts')"): break
    card = d.find_element(By.CSS_SELECTOR, ".brick-shorts a.shortsList__card")
    js("arguments[0].scrollIntoView({block:'center'})", card); time.sleep(2)
    js("arguments[0].click()", card); time.sleep(6)
    sb = [b for b in d.find_elements(By.CSS_SELECTOR, ".shorts-player .share-button") if b.is_displayed()][0]
    js("arguments[0].click()", sb); time.sleep(2)
    menu = js("const b=[...document.querySelectorAll('.shorts-player .collapsable-button')].find(x=>x.offsetParent); return b? b.parentElement.parentElement : null")
    print(js(CLEAN, menu, 6000) if menu else "sin menu")
    print("CONTROLS PARENT:", js(CLEAN, js("return arguments[0].parentElement", sb), 3000))

    print("######## TRINITY")
    d.get("https://tn.com.ar/"); time.sleep(6)
    links = js("""return [...new Set([...document.querySelectorAll('#fusion-app main a[href*="/2026/"]')].map(a=>a.href))].filter(h=>!h.includes('/videos/')).slice(0,3)""")
    d.get(links[0]); time.sleep(5)
    print("UA:", js("return navigator.userAgent"), "webdriver:", js("return navigator.webdriver"))
    w = d.find_element(By.CSS_SELECTOR, ".trinity__audio-wrapper")
    js("arguments[0].scrollIntoView({block:'center'})", w)
    for t in (10, 20, 30):
        time.sleep(10)
        print(f"{t}s disabled?", js("return !!document.querySelector('.trinity-tts-icon-player-button-wrapper.disabled')"),
              "| iframes:", js("return [...document.querySelectorAll('iframe')].filter(f=>/trinity/i.test((f.src||'')+(f.id||'')+(f.className||'')+(f.name||''))).map(f=>f.outerHTML.slice(0,200))"))
    print("WRAPPER:", js(CLEAN, w, 3000))
    print("console:", [l["message"][:800] for l in d.get_log("browser")][:15])
    pass
