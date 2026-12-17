# Diagnóstico temporal (3): player de shorts/videolab y Trinity
import time, json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

o = Options()
o.add_argument("--headless=new"); o.add_argument("--no-sandbox"); o.add_argument("--disable-dev-shm-usage")
o.add_argument("--window-size=1920,1080")
o.page_load_strategy = "eager"
o.set_capability("goog:loggingPrefs", {"performance": "ALL"})
d = webdriver.Chrome(options=o); d.set_page_load_timeout(60)
js = d.execute_script
CLEAN = r"""return arguments[0].outerHTML.replace(/<svg[\s\S]*?<\/svg>/g,'<svg/>').replace(/<img[^>]*>/g,'<img/>').replace(/<source[^>]*>/g,'').replace(/ style="[^"]*"/g,'').slice(0, arguments[1])"""
BTNS = r"""return [...arguments[0].querySelectorAll('button, a[href]')].map(e=>e.tagName+' vis='+(e.offsetParent!==null)+' class='+e.className.toString()+' aria='+(e.getAttribute('aria-label')||'')+' text='+(e.innerText||'').trim().slice(0,40)+' href='+(e.getAttribute('href')||'').slice(0,80))"""

def open_card(container_css, label):
    print("########", label)
    d.get("https://tn.com.ar/"); time.sleep(8)
    for y in range(0, 15000, 800):
        js("window.scrollTo(0, arguments[0])", y); time.sleep(0.3)
        if js("return !!document.querySelector(arguments[0])", container_css): break
    card = d.find_element(By.CSS_SELECTOR, container_css + " a.shortsList__card")
    js("arguments[0].scrollIntoView({block:'center'})", card); time.sleep(2)
    js("arguments[0].click()", card); time.sleep(6)
    print("body class:", js("return document.body.className"))
    pl = js("return [...document.querySelectorAll('[class*=\"shorts-player\"], [class*=\"videolab-overlay\"], [class*=\"overlay\"]')].filter(e=>e!==document.body).map(e=>e.tagName+'.'+e.className.toString().slice(0,120)).slice(0,20)")
    print("CANDIDATOS:", json.dumps(pl, ensure_ascii=False))
    root = js("const c=document.querySelector('.shorts-player__close'); if(!c) return null; let e=c; for(let i=0;i<8&&e.parentElement;i++){ if(e.parentElement.querySelector('.next--button')&&e.parentElement.querySelector('.share-button')&&e.parentElement.querySelector('.shorts-player__close')) {e=e.parentElement; } else { e=e.parentElement; } if(/overlay|modal|player/.test(e.className)) return e;} return e;")
    if not root:
        print("NO SE ABRIÓ EL PLAYER"); return
    print("ROOT:", js("return arguments[0].tagName+'.'+arguments[0].className", root))
    print("BOTONES:"); print("\n".join(js(BTNS, root)))
    print("HTML:"); print(js(CLEAN, root, 7000))
    sb = root.find_elements(By.CSS_SELECTOR, ".share-button")
    vis = [b for b in sb if b.is_displayed()]
    if vis:
        js("arguments[0].click()", vis[0]); time.sleep(2)
        print("BOTONES TRAS SHARE:"); print("\n".join([b for b in js(BTNS, root) if 'vis=true' in b]))

for css, lab in [(".brick-shorts", "SHORTS"), (".videolab", "VIDEOLAB")]:
    try: open_card(css, lab)
    except Exception as e: print("ERR", lab, str(e)[:300])

print("######## TRINITY")
d.get("https://tn.com.ar/"); time.sleep(6)
links = js("""return [...new Set([...document.querySelectorAll('#fusion-app main a[href*="/2026/"]')].map(a=>a.href))].filter(h=>!h.includes('/videos/')).slice(0,3)""")
u = links[0]
d.get_log("performance")
d.get(u); time.sleep(5)
w = d.find_element(By.CSS_SELECTOR, ".trinity__audio-wrapper")
js("arguments[0].scrollIntoView({block:'center'})", w)
for t in (10, 20, 30):
    time.sleep(10)
    print(f"WRAPPER {t}s:", js(CLEAN, w, 600)[-400:])
    print("  disabled?", js("return !!document.querySelector('.trinity-tts-icon-player-button-wrapper.disabled')"),
          "| iframes trinity:", js("return [...document.querySelectorAll('iframe')].filter(f=>/trinity/i.test(f.src+f.id+f.className+f.name)).length"),
          "| shadow hosts:", js("return [...document.querySelectorAll('*')].filter(e=>e.shadowRoot).map(e=>e.tagName).slice(0,10)"))
reqs = []
for l in d.get_log("performance"):
    m = json.loads(l["message"])["message"]
    if m["method"] in ("Network.responseReceived",):
        r = m["params"]["response"]
        if "trinity" in r["url"]: reqs.append(f'{r["status"]} {r["url"][:120]}')
    if m["method"] == "Network.loadingFailed" and "trinity" in json.dumps(m["params"]):
        reqs.append("FAILED " + json.dumps(m["params"])[:200])
print("REQUESTS trinity:"); print("\n".join(reqs[:30]))
print("console:", [l["message"][:200] for l in d.get_log("browser") if "rinity" in l["message"]][:10])
d.quit()
