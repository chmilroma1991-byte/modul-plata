# Збирає index.html: python3 .src/build.py
import json,html,os,re
R=os.path.dirname(os.path.abspath(__file__))
t=open(os.path.join(R,'site_tpl.html')).read()
d=json.load(open(os.path.join(R,'pub.json')))
# Без фото ціну не показуємо (ціна лишається в pub.json)
for r in d:
    if not r[8]:
        r[9]=0
        if len(r)>14: r[14]=0
raw=json.dumps(d,ensure_ascii=False,separators=(',',':'))
CAT={'wash':'Пральні машини','dry':'Сушильні машини','dish':'Посудомийні машини','motor':'Двигуни','tub':'Баки з барабанами','pump':'Насоси для посудомийних машин','auto':'Автозапчастини'}
LINKS={}

# --- Окрема сторінка на кожну плату: /p/<код>.html (щоб Google знаходив за кодом) ---
import shutil, datetime
SITE='https://modul-plata.com.ua'
KC={'wash':'пральної машини','dry':'сушильної машини','dish':'посудомийної машини','auto':'','tub':'','pump':''}
P=os.path.join(R,'..','p'); shutil.rmtree(P,ignore_errors=True); os.makedirs(P)
def fmt(n): return f'{n:,}'.replace(',',' ')
SYN={'inv':'інвертор, драйвер двигуна, плата керування мотором, модуль керування двигуном, inverter, motor control board',
 'main':'силовий модуль, головна плата, плата керування, блок керування, електронний модуль, мозги, контролер, control board',
 'ind':'панель управління, плата індикації, дисплей, кнопки, індикація, display board',
 'kit':'комплект: панель управління + плата керування, модуль у зборі, блок керування, мозги',
 'pump':'циркуляційний насос, насос рециркуляції, мотор мийки, насос з ТЕНом',
 'tub':'бак, барабан, бак у зборі'}
def styp(cat,kind,code,model):
    t=(kind+' '+model+' '+code).lower()
    if cat in ('pump','tub'): return cat
    if cat in ('motor','auto'): return ''
    if kind=='інверторні модулі' or 'управління двигун' in t: return 'inv'
    if '+' in code or ' + ' in model or 'комплект' in model.lower(): return 'kit'
    if re.search(r'панел\S* управл|індикац|дисплей',t): return 'ind'
    return 'main'
used=set(); urls=[]
E=html.escape
for r in d:
    cat,brand,kind,code,model,qty,note,fits,ph,pr,kit,seen,exact,fw=r[:14]; kp=r[14] if len(r)>14 else 0
    if cat not in KC or not code: continue
    if not re.search(r'[A-Za-z0-9]',code):  # плата без коду: називаємо за машиною
        code=re.sub(r'^з (машини )?','',model).strip(); model=''
        if not re.search(r'[A-Za-z0-9]',code): continue
    slug=re.sub(r'[^a-z0-9]+','-',(code).lower()).strip('-')
    if slug in used: slug=re.sub(r'[^a-z0-9]+','-',(brand+'-'+code).lower()).strip('-')
    n=2;base=slug
    while slug in used: slug=f'{base}-{n}';n+=1
    used.add(slug)
    mdl=model if model and model!='двигун' else ''
    name=f'Модуль {code}' + (f' ({mdl})' if mdl else '')
    what=f'плата для {KC[cat]} {brand}' + (f', {kind}' if kind else '') if cat not in ('auto','tub','pump') else (f'{kind} {brand}, {fits}' if cat=='auto' else (f'циркуляційний насос для посудомийної машини, {model}' if cat=='pump' else f'бак з барабаном для пральної машини {brand}'))
    if cat=='tub': name=f'Бак з барабаном {brand}'
    if cat=='pump': name=f'Циркуляційний насос {code}' if code!='—' else 'Циркуляційний насос посудомийки'
    if cat=='auto': name=f'{kind.capitalize()} {brand} {code}'
    price=(('' if exact else 'від ')+fmt(pr)+' грн') if pr else 'ціна за запитом'
    title=f'{code}{" "+mdl if mdl else ""} — б/в {what} | Модуль, Ківерці'
    desc=f'{name}: б/в {what}. {price.capitalize()}, в наявності {qty} шт.{" Перевірена майстром," if cat not in ("auto","tub","pump") else ""} відправка Новою Поштою по Україні.'
    rows=[f'<li>Ціна: <b>{E(price)}</b></li>']
    if kit: rows.append(f'<li>{E(kit)}'+(f': <b>{fmt(kp)} грн</b>' if kp else '')+'</li>')
    if fw: rows.append(f'<li>З прошивкою під вашу машину: <b>{fmt(fw)} грн</b>. Плату підбираю за кодом з наклейки, а фото таблички з машини (E-Nr і FD) потрібне, щоб прошити плату саме під вашу машину.</li>')
    rows.append(f'<li>В наявності: {qty} шт</li>')
    if mdl: rows.append(f'<li>Маркування: {E(mdl)}</li>')
    if fits: rows.append(f'<li>Ставилась у: {E(fits)}</li>')
    sy=SYN.get(styp(cat,kind,code,model),'')
    if sy: rows.append(f'<li>Інші назви: {E(sy)}</li>')
    if note: rows.append(f'<li>{E(note)}</li>')
    if 'платформ' in (model+' '+note).lower() and 'не перепрошив' not in note: rows.append('<li>Платформа — це розводка плати й набір електронних компонентів на ній. Якщо платформа збігається з вашою, модуль можна прошити під вашу модель.</li>')
    img=f'<a href="/{E(ph)}" target="_blank" title="Відкрити фото в повному розмірі"><img src="/{E(ph)}" alt="{E(code)}" style="width:100%;max-width:640px;border-radius:12px;display:block;margin:16px 0 4px"></a><div style="font-size:13px;color:#888;margin-bottom:12px">Натисніть на фото, щоб відкрити його в повному розмірі (можна збільшити й зберегти)</div>' if ph else ''
    q=E(re.sub(r'\s+',' ',code))
    prod={"@context":"https://schema.org","@type":"Product","name":f"{code} — б/в {what}","sku":code,"mpn":code,"brand":{"@type":"Brand","name":brand.split(' / ')[0]},"description":desc,**({"alternateName":sy} if sy else {}),"url":f"{SITE}/p/{slug}.html"}
    if ph: prod["image"]=f"{SITE}/{ph}"
    if pr:
        prod["offers"]={"@type":"Offer","price":str(pr),"priceCurrency":"UAH","availability":"https://schema.org/InStock" if qty else "https://schema.org/OutOfStock","itemCondition":"https://schema.org/UsedCondition","url":f"{SITE}/p/{slug}.html","seller":{"@type":"Organization","name":"Модуль, Ківерці"},
          "shippingDetails":{"@type":"OfferShippingDetails","shippingDestination":{"@type":"DefinedRegion","addressCountry":"UA"},"deliveryTime":{"@type":"ShippingDeliveryTime","handlingTime":{"@type":"QuantitativeValue","minValue":0,"maxValue":1,"unitCode":"DAY"},"transitTime":{"@type":"QuantitativeValue","minValue":1,"maxValue":3,"unitCode":"DAY"}}}}
    jld='<script type="application/ld+json">'+json.dumps(prod,ensure_ascii=False).replace('</','<\\/')+'</script>'
    page=f'''<!DOCTYPE html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}/p/{slug}.html">
{f'<meta property="og:image" content="{SITE}/{E(ph)}">' if ph else ''}
{jld}
<style>body{{font:17px/1.5 system-ui,sans-serif;margin:0;background:#f6f5f1;color:#14231b}}header{{background:#0f3d2a;padding:14px 20px}}header a{{color:#fff;font-weight:700;text-decoration:none}}main{{max-width:720px;margin:0 auto;padding:20px}}h1{{font-size:28px;line-height:1.2;margin:8px 0}}.c{{font-family:monospace;font-size:20px;color:#0f3d2a}}.btn{{display:inline-block;background:#0f3d2a;color:#fff;padding:12px 18px;border-radius:10px;text-decoration:none;font-weight:600;margin:8px 8px 0 0}}.g{{background:#fff;color:#0f3d2a;border:1px solid #0f3d2a}}</style></head><body>
<header><a href="/">← Модуль — каталог плат</a></header><main>
<div class="c">{E(code)}</div><h1>{E(name)} — б/в {E(what)}</h1>{img}
<ul>{"".join(rows)}</ul>
<p>{"Б/в плата, перевірена майстром з досвідом понад 15 років. " if cat not in ("auto","tub") else ("Оригінал, б/в. " if cat=="auto" else "Б/в. ")+"Самовивіз з Ківерців. "}Відправка Новою Поштою по всій Україні, оплата на рахунок ФОП або накладеним платежем.</p>
<a class="btn" href="/?q={q}#catalog">Замовити на сайті</a><a class="btn g" href="tel:+380663775346">066 377 53 46</a>
</main></body></html>'''
    open(os.path.join(P,slug+'.html'),'w').write(page)
    urls.append(f'{SITE}/p/{slug}.html')
    LINKS.setdefault((cat,brand),[]).append(f'<a href="/p/{slug}.html">{E(code)}</a>'+(f' — {fmt(pr)} грн' if pr else ''))
today=datetime.date.today().isoformat()
sm=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',f'<url><loc>{SITE}/</loc><lastmod>{today}</lastmod></url>']
sm+=[f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>' for u in urls]+['</urlset>']
open(os.path.join(R,'..','sitemap.xml'),'w').write('\n'.join(sm)+'\n')
print('pages',len(urls))
out=[]
for c in ['wash','dry','dish','pump','tub','auto','motor']:
    for b in sorted(k[1] for k in LINKS if k[0]==c):
        out.append('<p><b>%s %s:</b> %s</p>'%(CAT[c],E(b),', '.join(LINKS[(c,b)])))
for c in ['motor']:
    by={}
    for r in d:
        if r[0]==c: by.setdefault(r[1],[]).append(r[3])
    for b in sorted(by): out.append('<p><b>%s %s:</b> %s</p>'%(CAT[c],E(b),E(', '.join(x for x in by[b] if x))))
t=t.replace('__ALLCODES__','\n'.join(out)).replace('__DATA__',raw.replace('</','<\\/'))
open(os.path.join(R,'..','index.html'),'w').write(t)
print('ok',len(d))
