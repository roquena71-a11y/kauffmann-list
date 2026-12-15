"""WCAG 2.2 AA con axe-core en todas las páginas que se publican (escritorio y teléfono). Puerta estricta:
- cualquier violación falla;
- cualquier resultado «incompleto» (axe no puede decidir) falla, salvo los de la lista ALLOW de abajo, revisados a mano y
  justificados uno por uno (regla + selector exacto). Si aparece uno nuevo, hay que revisarlo y arreglarlo o justificarlo aquí.
Uso: python3 tests/axe-pages-check.py http://127.0.0.1:8899/   (necesita playwright, Chrome y axe-core; no publica nada)"""
import asyncio, os, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1]
PAGES = sys.argv[2:] or ['index.html', '2d/', 'impressum.html', 'datenschutz.html', 'correcciones.html', '404.html',
                         'proyecto/', 'proyecto/blatt-de.html', 'proyecto/blatt-en.html']
AXE_PATH = os.environ.get('KL_AXE', '/workspace/tools-ai/node_modules/axe-core/axe.min.js')
AXE = open(AXE_PATH).read()
TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice']
# (página, regla) -> (selectores exactos permitidos, motivo comprobado a mano)
ALLOW = {
    ('2d/', 'label-content-name-mismatch'): ({'.leaflet-control-zoom-in', '.leaflet-control-zoom-out'},
        'botones de Leaflet «+» y «−»: son símbolos, no texto (WCAG 2.5.3 no aplica); nombre accesible Zoom in/out.'),
    ('2d/', 'link-in-text-block'): ({'a[href$="leafletjs.com"]'},
        'enlace de la atribución de Leaflet: subrayado desde la v48 (2d/style.css, comprobado abajo con CHECK_UNDERLINE).'),
    ('index.html', 'label-content-name-mismatch'): ({'#rotNorth'},
        'botón de la brújula: muestra un símbolo de aguja (sin texto); nombre accesible «Mirar al norte (N°)».'),
    ('2d/', 'target-size'): (None,
        'racimos y marcadores del mapa 2D muy juntos: excepción «equivalente» de WCAG 2.5.8: cada placa se abre también desde la '
        'lista de resultados del buscador (#results, botones de ancho completo).'),
    ('404.html', 'color-contrast'): ({'.stone'},
        'el «404» de la placa dibujada es decoración (aria-hidden="true"; WCAG 1.4.3 exime el texto decorativo); la misma '
        'información está en el h1 «Esta página no existe». Medido con píxeles: p5 4,02:1. Solo se admite si sigue aria-hidden.'),
    ('proyecto/', 'video-caption'): ({'video'},
        'proyecto/media/recorrido.mp4 no tiene pista de audio (ffprobe: solo stream de vídeo; el pie dice «Kein Sendeton»): '
        'WCAG 1.2.2 solo exige subtítulos para audio.'),
}
# color-contrast «incompleto»: se mide aquí mismo. Color del texto contra el primer fondo opaco de sus antepasados (mezclando las
# transparencias por el camino). Pasa si ≥ 4,5:1 (≥ 3:1 si el texto es grande: ≥ 24 px, o ≥ 18,66 px en negrita). Si un antepasado
# tiene degradado de fondo, se toma el PEOR caso: el contraste contra cada color del degradado (sobre lo que haya debajo).
# Si hay una imagen (url(...)) antes de un fondo opaco, NO se puede medir y falla.
CONTRAST_JS = """(sel)=>{const el=document.querySelector(sel); if(!el) return {sel, err:'no existe'};
  const P=c=>{const m=c.match(/rgba?\\(([^)]+)\\)/); if(!m) return null; const v=m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number); return [v[0],v[1],v[2],v.length>3?v[3]:1]};
  const mix=(a,b)=>[a[0]*a[3]+b[0]*(1-a[3]),a[1]*a[3]+b[1]*(1-a[3]),a[2]*a[3]+b[2]*(1-a[3]),1];
  const lum=c=>{const f=x=>{x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)};return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])};
  // capas de fondo de dentro hacia fuera; cada capa = lista de colores posibles (1 si es color liso, n si es degradado)
  let layers=[], e=el;
  while(e && e.nodeType===1){const cs=getComputedStyle(e); const bi=cs.backgroundImage;
    if(bi && bi!=='none'){ if(/url\\(/.test(bi)) return {sel, err:'fondo con imagen en '+e.tagName+'.'+e.className};
      const stops=(bi.match(/rgba?\\([^)]+\\)/g)||[]).map(P); if(!stops.length) return {sel, err:'degradado sin colores legibles en '+e.tagName};
      const b=P(cs.backgroundColor); layers.push(stops); if(b && b[3]>0) layers.push([b]);
      if(stops.every(c=>c[3]>=1) || (b && b[3]>=1)) break; e=e.parentElement; continue}
    const b=P(cs.backgroundColor); if(b && b[3]>0){layers.push([b]); if(b[3]>=1) break} e=e.parentElement}
  let bgs=[[255,255,255,1]]; for(let i=layers.length-1;i>=0;i--){const nx=[]; for(const c of layers[i]) for(const u of bgs) nx.push(mix(c,u)); bgs=nx.slice(0,512)}
  const cs=getComputedStyle(el); const fg0=P(cs.color); let ratio=99;
  for(const bg of bgs){const fg=mix(fg0,bg); const L1=lum(fg),L2=lum(bg); ratio=Math.min(ratio,(Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05))}
  const px=parseFloat(cs.fontSize), bold=parseInt(cs.fontWeight)>=700, large=px>=24||(bold&&px>=18.66);
  const need=large?3:4.5; const txt=(el.innerText||el.textContent||'').trim().length;
  return {sel, ratio:Math.round(ratio*100)/100, need, ok: ratio>=need || txt===0}}"""
CHECK_UNDERLINE = ('2d/', '.leaflet-control-attribution a')
# Cuando el fondo no se puede saber por CSS (degradados con transparencia encima del mapa), se mide con PÍXELES REALES: se oculta
# el texto del elemento (color transparente), se captura su caja y se compara el color del texto con cada píxel del fondo.
# Pasa si el percentil 5 (el 5 % de píxeles más desfavorable) cumple el mínimo; se informa también el mínimo absoluto.
PIXEL_JS = """async ([sel, b64])=>{const el=document.querySelector(sel); const cs=getComputedStyle(el);
  const P=c=>{const m=c.match(/rgba?\\(([^)]+)\\)/); const v=m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number); return [v[0],v[1],v[2],v.length>3?v[3]:1]};
  const lum=c=>{const f=x=>{x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)};return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])};
  const img=new Image(); img.src='data:image/png;base64,'+b64; await img.decode();
  const cv=document.createElement('canvas'); cv.width=img.width; cv.height=img.height; const cx=cv.getContext('2d'); cx.drawImage(img,0,0);
  const d=cx.getImageData(0,0,cv.width,cv.height).data; const fg0=P(el.dataset.klFg); const rs=[];
  for(let i=0;i<d.length;i+=4){const bg=[d[i],d[i+1],d[i+2]]; const a=fg0[3]; const fg=[fg0[0]*a+bg[0]*(1-a),fg0[1]*a+bg[1]*(1-a),fg0[2]*a+bg[2]*(1-a)];
    const L1=lum(fg),L2=lum(bg); rs.push((Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05))}
  rs.sort((a,b)=>a-b); const px=parseFloat(cs.fontSize), bold=parseInt(cs.fontWeight)>=700, large=px>=24||(bold&&px>=18.66);
  const need=large?3:4.5, p5=rs[Math.floor(rs.length*0.05)];
  return {sel, p5:Math.round(p5*100)/100, min:Math.round(rs[0]*100)/100, need, ok:p5>=need, n:rs.length}}"""

async def pixel_contrast(pg, sel):
    box = await pg.evaluate("""(sel)=>{const el=document.querySelector(sel); el.dataset.klFg=getComputedStyle(el).color;
      const st=document.createElement('style'); st.id='kl-axe-hide'; el.dataset.klAxe='1';
      st.textContent='[data-kl-axe] , [data-kl-axe] *{color:transparent!important;text-shadow:none!important;-webkit-text-stroke:0!important}';
      document.head.appendChild(st); const r=el.getBoundingClientRect(); return {x:r.x,y:r.y,width:r.width,height:r.height}}""", sel)
    import base64
    png = None
    if box['width'] > 0 and box['height'] > 0:
        # captura por CDP (Page.screenshot de playwright espera a las fuentes y el mapa WebGL no para de pintar)
        cdp = await pg.context.new_cdp_session(pg)
        await pg.wait_for_timeout(150)
        shot = await cdp.send('Page.captureScreenshot', {'format': 'png', 'clip': {**box, 'scale': 1}})
        await cdp.detach()
        png = base64.b64decode(shot['data'])
    await pg.evaluate("(sel)=>{const el=document.querySelector(sel); delete el.dataset.klAxe; const s=document.getElementById('kl-axe-hide'); if(s) s.remove()}", sel)
    if png is None:
        return {'sel': sel, 'ok': True, 'note': 'sin caja visible'}
    return await pg.evaluate(PIXEL_JS, [sel, base64.b64encode(png).decode()])

async def main():
    bad = []
    async with async_playwright() as p:
        for name, vp, mobile in (('desktop', {'width': 1366, 'height': 800}, False), ('mobile', {'width': 390, 'height': 844}, True)):
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
            ctx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile, service_workers='block', locale='es-ES')
            for pgname in PAGES:
                pg = await ctx.new_page()
                await pg.goto(BASE + pgname, wait_until='load'); await pg.wait_for_timeout(3000)
                await pg.add_script_tag(content=AXE)
                r = await pg.evaluate("(tags)=>axe.run(document,{runOnly:{type:'tag',values:tags}})", TAGS)
                print(name, pgname, 'violaciones:', len(r['violations']), 'incompletos:', len(r['incomplete']))
                for v in r['violations']:
                    if (pgname, v['id']) in ALLOW and ALLOW[(pgname, v['id'])][0] is None and all(
                            'leaflet-marker-icon' in str(n['target']) for n in v['nodes']):
                        continue
                    bad.append((name, pgname, 'VIOLACIÓN', v['id'], [n['target'] for n in v['nodes']][:5]))
                for v in r['incomplete']:
                    if v['id'] == 'color-contrast':
                        for n in v['nodes']:
                            sel = n['target'][-1] if isinstance(n['target'][-1], str) else str(n['target'][-1])
                            if len(n['target']) > 1:   # dentro de un iframe/shadow: no se puede medir aquí
                                bad.append((name, pgname, 'CONTRASTE sin medir', sel)); continue
                            allowed_cc = ALLOW.get((pgname, 'color-contrast'), (set(), ''))[0]
                            if sel in allowed_cc and await pg.evaluate("(s)=>!!document.querySelector(s)?.closest('[aria-hidden=true]')", sel):
                                print('    decorativo (aria-hidden, en ALLOW)', pgname, sel); continue
                            m = await pg.evaluate(CONTRAST_JS, sel)
                            if not m.get('ok') and 'err' not in m or (m.get('err') or '').startswith('fondo con imagen'):
                                m = await pixel_contrast(pg, sel)   # el fondo real puede ser el mapa: se mide con píxeles
                            if not m.get('ok'):
                                bad.append((name, pgname, 'CONTRASTE', m))
                            else:
                                print('    contraste medido', pgname, m['sel'], m.get('ratio'), '≥', m.get('need'))
                        continue
                    targets = {' '.join(t if isinstance(t, str) else str(t) for t in n['target']) for n in v['nodes']}
                    allowed, _why = ALLOW.get((pgname, v['id']), (set(), ''))
                    allowed = allowed or set()
                    extra = sorted(targets - allowed)
                    if extra:
                        bad.append((name, pgname, 'INCOMPLETO sin revisar', v['id'], extra[:5]))
                if pgname == CHECK_UNDERLINE[0]:
                    deco = await pg.evaluate("(s)=>[...document.querySelectorAll(s)].map(a=>getComputedStyle(a).textDecorationLine)", CHECK_UNDERLINE[1])
                    if not deco or any('underline' not in d for d in deco):
                        bad.append((name, pgname, 'atribución sin subrayar', deco))
                await pg.close()
            await b.close()
    for x in bad:
        print('   ', *x)
    assert not bad, f'axe: {len(bad)} problemas'
    print('axe-pages-check: OK')
asyncio.run(main())
