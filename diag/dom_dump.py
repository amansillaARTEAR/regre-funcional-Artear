# Diagnóstico temporal (2): DOM del player de Shorts/Videolab tras abrirlo, y del player de Trinity
import time, json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

o = Options()
o.add_argument("--headless=new"); o.add_argument("--no-sandbox"); o.add_argument("--disable-dev-shm-usage")
o.add_argument("--window-size=1920,1080")
o.page_load_strategy = "eager"
d = webdriver.Chrome(options=o); d.set_page_load_timeout(60)
js = d.execute_script
CLEAN = r"""return (arguments[0]||document.body).outerHTML.replace(/<svg[\s\S]*?<\/svg>/g,'<svg/>').replace(/<img[^>]*>/g,'<img/>').replace(/<source[^>]*>/g,'').replace(/<path[^>]*>/g,'').slice(0, arguments[1]||8000)"""
CONTROLS = r"""const root=arguments[0]||document;return [...root.querySelectorAll('button, a[href], [role=button], video, iframe')].filter(e=>e.offsetParent!==null||e.tagName==='VIDEO').slice(0,60).map(e=>e.tagName+' class='+e.className.toString().slice(0,80)+' aria='+(e.getAttribute('aria-label')||'')+' testid='+(e.getAttribute('data-testid')||'')+' title='+(e.getAttribute('title')||'')+' text='+(e.innerText||'').trim().slice(0,40)+' href='+(e.getAttribute('href')||'').slice(0,80))"""

def snapshot_body():
    return js("return [...document.body.querySelectorAll('*')].length")

def open_card(container_css, label):
    print("########", label)
    d.get("https://tn.com.ar/"); time.sleep(8)
    for y in range(0, 15000, 800):
        js("window.scrollTo(0, arguments[0])", y); time.sleep(0.3)
        if js("return !!document.querySelector(arguments[0])", container_css): break
    card = d.find_element(By.CSS_SELECTOR, container_css + " a.shortsList__card")
    js("arguments[0].scrollIntoView({block:'center'})", card); time.sleep(2)
    before = set(js("return [...document.body.children].map((e,i)=>i+':'+e.tagName+'.'+e.className)"))
    url0 = d.current_url
    js("arguments[0].click()", card); time.sleep(6)
    print("URL antes/después:", url0, "->", d.current_url, "| ventanas:", len(d.window_handles))
    after = js("return [...document.body.children].map((e,i)=>i+':'+e.tagName+'.'+e.className)")
    print("BODY CHILDREN NUEVOS:", [a for a in after if a not in before])
    modal = js("""return document.querySelector('[class*="modal"][class*="open"], [class*="player"][class*="open"], [role=dialog], [class*="shorts-player"], [class*="shortsPlayer"], [class*="ShortsPlayer"], [class*="fullscreen"], [class*="overlay"]:not(.custom-overlay)')""")
    print("MODAL candidato:", js("return arguments[0]? arguments[0].tagName+'.'+arguments[0].className:null", modal))
    print("CONTROLES VISIBLES:"); print("\n".join(js(CONTROLS, modal)))
    print("HTML MODAL:"); print(js(CLEAN, modal, 10000) if modal else "(sin modal)")
    vids = js("return [...document.querySelectorAll('video')].map(v=>({cls:v.className,paused:v.paused,muted:v.muted,parent:v.parentElement.className.toString().slice(0,80)}))")
    print("VIDEOS:", json.dumps(vids))

try: open_card(".brick-shorts", "SHORTS")
except Exception as e: print("ERR SHORTS", str(e)[:300])
try: open_card(".videolab", "VIDEOLAB")
except Exception as e: print("ERR VIDEOLAB", str(e)[:300])

print("######## TRINITY")
d.get("https://tn.com.ar/"); time.sleep(6)
links = js("""return [...new Set([...document.querySelectorAll('#fusion-app main a[href*="/2026/"]')].map(a=>a.href))].slice(0,5)""")
for u in links[:3]:
    try:
        d.get(u); time.sleep(5)
        w = d.find_elements(By.CSS_SELECTOR, ".trinity__audio-wrapper")
        if not w: print("sin wrapper", u); continue
        js("arguments[0].scrollIntoView({block:'center'})", w[0]); time.sleep(15)
        print("URL", u)
        print("WRAPPER 15s:", js(CLEAN, w[0], 3000))
        print("IFRAMES:", js("return [...document.querySelectorAll('iframe')].map(f=>(f.id||'')+' '+(f.className||'')+' '+(f.src||'').slice(0,90)+' parent='+f.parentElement.tagName+'.'+f.parentElement.className.toString().slice(0,60))"))
        print("TAGS trinity:", js("return [...new Set([...document.querySelectorAll('*')].map(e=>e.tagName.toLowerCase()).filter(t=>t.includes('trinity')))]"))
        btn = d.find_elements(By.CSS_SELECTOR, ".trinity-tts-icon-player-button-wrapper, .trinity-container .custom-overlay")
        if btn:
            js("arguments[0].click()", btn[0]); time.sleep(8)
            print("WRAPPER tras click:", js(CLEAN, w[0], 3000))
            print("IFRAMES tras click:", js("return [...document.querySelectorAll('iframe')].map(f=>(f.id||'')+' '+(f.className||'')+' '+(f.src||'').slice(0,90))"))
        fr = [f for f in d.find_elements(By.TAG_NAME, "iframe") if "trinity" in (f.get_attribute("src") or "")]
        if fr:
            d.switch_to.frame(fr[0]); time.sleep(2)
            print("DENTRO IFRAME controles:"); print("\n".join(js(CONTROLS, None)))
            print("DENTRO IFRAME html:", js(CLEAN, None, 5000))
            d.switch_to.default_content()
        break
    except Exception as e:
        print("ERR TRINITY", u, str(e)[:300]); d.switch_to.default_content()
d.quit()
