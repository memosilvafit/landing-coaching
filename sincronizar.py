"""Copia a la landing el diseño y los testimonios de memosilva.fit.

Uso:  python3 sincronizar.py

- assets/sitio.css           <- ../sitio-memosilva/assets/sitio.css
- assets/testimonios/*.jpg   <- ../sitio-memosilva/assets/testimonios/
- Los testimonios de index.html (entre las marcas TESTIMONIOS) <- paginas/resultados.html del sitio
- Sube la versión del CSS para que nadie se quede con el viejo en caché.

Después: revisar, hacer commit y git push.
"""
import os, re, shutil, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
SITIO = os.path.join(os.path.dirname(AQUI), 'sitio-memosilva')
INDEX = os.path.join(AQUI, 'index.html')

def main():
    if not os.path.isdir(SITIO):
        sys.exit('No encuentro el sitio en ' + SITIO)

    # 1. Hoja de estilos
    shutil.copy(os.path.join(SITIO, 'assets', 'sitio.css'), os.path.join(AQUI, 'assets', 'sitio.css'))

    # 2. Testimonios de la página de Resultados
    res = open(os.path.join(SITIO, 'paginas', 'resultados.html'), encoding='utf-8').read()
    ini = res.index('<div class="testimonios">')
    fin = res.index('</section>', ini)
    bloque = res[ini:fin].rstrip()
    assert bloque.endswith('</div>\n  </div>') or bloque.endswith('</div>'), 'cambió la estructura de Resultados'
    bloque = bloque[:bloque.rstrip().rfind('</div>')].rstrip()   # quita el cierre del .wrap
    bloque = bloque.replace('src="/assets/testimonios/', 'src="assets/testimonios/')
    n = bloque.count('<article class="testimonio')

    # 3. Fotos que usan los testimonios
    destino = os.path.join(AQUI, 'assets', 'testimonios')
    os.makedirs(destino, exist_ok=True)
    fotos = sorted(set(re.findall(r'src="assets/testimonios/([^"]+)"', bloque)))
    for f in fotos:
        shutil.copy(os.path.join(SITIO, 'assets', 'testimonios', f), os.path.join(destino, f))

    # 4. Insertar en la landing
    html = open(INDEX, encoding='utf-8').read()
    a, b = '<!-- TESTIMONIOS:INICIO -->', '<!-- TESTIMONIOS:FIN -->'
    i, j = html.index(a) + len(a), html.index(b)
    html = html[:i] + '\n      ' + bloque.strip() + '\n      ' + html[j:]
    html = re.sub(r'<span class="js-n-testimonios">\d+</span>', '<span class="js-n-testimonios">%d</span>' % n, html)
    html = re.sub(r'assets/sitio\.css\?v=[\w]+', 'assets/sitio.css?v=' + time.strftime('%Y%m%d%H%M%S'), html)
    open(INDEX, 'w', encoding='utf-8').write(html)
    print('Listo: %d testimonios, %d fotos y sitio.css copiados a la landing' % (n, len(fotos)))

if __name__ == '__main__':
    main()
