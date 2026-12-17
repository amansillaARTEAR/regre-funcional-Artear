# Diagnóstico temporal: imprime la estructura del DOM de tn.com.ar para actualizar selectores
import time, json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

o = Options()
o.add_argument("--headless=new"); o.add_argument("--no-sandbox"); o.add_argument("--disable-dev-shm-usage")
o.add_argument("--window-size=1920,1080")
o.page_load_strategy = "eager"
d = webdriver.Chrome(options=o); d.set_page_load_timeout(60)
js = d.execute_script

def scroll_all():
    y, h = 0, js("return document.body.scrollHeight")
    while y < h:
        y += 700; js("window.scrollTo(0, arguments[0])", y); time.sleep(0.6)
        h = js("return document.body.scrollHeight")
    js("window.scrollTo(0,0)"); time.sleep(1)

print("#### HOME")
d.get("https://tn.com.ar/"); time.sleep(8); scroll_all()
print(json.dumps(js("""
const out={};
const app=document.querySelector('#fusion-app'); const main=document.querySelector('#fusion-app main');
out.fusionChildren=[...app.children].map((e,i)=>(i+1)+':'+e.tagName+'.'+e.className.toString().slice(0,80));
out.mainChildren = main ? [...main.children].map((e,i)=>(i+1)+':'+e.tagName+'.'+e.className.toString().slice(0,120)) : [];
out.classHits={};
for (const k of ['videolab','short','aspect_ratio__container','trinity']) {
  out.classHits[k]=[...document.querySelectorAll('[class*="'+k+'"]')].slice(0,12).map(e=>e.tagName+'.'+e.className.toString().slice(0,150));
}
return out;
"""), indent=1, ensure_ascii=False))
for k in ["videolab", "short"]:
    html = js("""const e=[...document.querySelectorAll('#fusion-app main > *')].find(x=>x.className.toString().toLowerCase().includes(arguments[0])||x.querySelector('[class*="'+arguments[0]+'"]'));
    return e? e.outerHTML.replace(/<svg[\\s\\S]*?<\\/svg>/g,'<svg/>').replace(/<img[^>]*>/g,'<img/>').slice(0,6000):null""", k)
    print("#### BRICK", k); print(html)

links = js("""return [...new Set([...document.querySelectorAll('#fusion-app main a[href*="/20"]')].map(a=>a.href))].slice(0,15)""")
print("#### LINKS"); print("\n".join(links))
for u in ["https://tn.com.ar/politica/2026/01/26/milei-viaja-a-mar-del-plata-para-reactivar-su-agenda-partidaria-y-busca-retener-el-apoyo-en-distritos-clave/"] + links[:6]:
    try:
        d.get(u); time.sleep(10); js("window.scrollTo(0,900)"); time.sleep(4)
        info = js("""return {title:document.title.slice(0,80),
          trinityTags:[...new Set([...document.querySelectorAll('*')].map(e=>e.tagName.toLowerCase()).filter(t=>t.includes('trinity')))],
          iframes:[...document.querySelectorAll('iframe')].map(f=>(f.src||'').slice(0,100)).filter(s=>s.includes('trinity')),
          wrapper:(document.querySelector('[class*="trinity"], trinity-player-icon-player-layout-wrapper')||{}).outerHTML?.slice(0,800)}""")
        print("#### ARTICLE", u); print(json.dumps(info, ensure_ascii=False))
    except Exception as e:
        print("#### ARTICLE ERR", u, str(e)[:200])
d.quit()
