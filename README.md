# jr-athletics-web

Web oficial de JR ATHLETICS · [jrathleticsfit.com](https://jrathleticsfit.com/)

HTML, CSS y JavaScript puros, sin frameworks ni paso de compilación. Pensada para GitHub Pages (todas las rutas son relativas). Sin cookies, sin analítica y sin scripts de terceros.

## Archivos

| Archivo | Qué es |
| --- | --- |
| `index.html` | La página principal (una sola página, de la portada al pie) |
| `styles.css` | Todos los estilos |
| `main.js` | **Bloque de datos del producto** (arriba del todo) y el funcionamiento de la web |
| `aviso-legal.html`, `privacidad.html` | Páginas legales |
| `404.html` | Página de error con la estética de la marca |
| `CNAME` | Dominio propio para GitHub Pages (jrathleticsfit.com). No lo borres |
| `fonts/` | Inter en woff2 (400, 500, 600, 700, 800) y su licencia OFL |
| `media/` | Fotos, vídeos y logos. Lee `media/LEEME.txt` |
| `herramientas/preparar-imagenes.py` | Genera las versiones de 800, 1600 y 2400 px de cada foto |
| `en/`, `fr/` | La web en inglés y en francés (se generan con `herramientas/traducir.py`) |
| `herramientas/traducir.py` | Genera las páginas en inglés y francés a partir de las españolas |

## Idiomas: español, inglés y francés

La web está en tres idiomas, con la misma estructura, las mismas fotos y los mismos vídeos:

| Idioma | Página principal | Aviso legal | Privacidad |
| --- | --- | --- | --- |
| Español (el original) | `index.html` → jrathleticsfit.com | `aviso-legal.html` | `privacidad.html` |
| Inglés | `en/index.html` → jrathleticsfit.com/en/ | `en/legal-notice.html` | `en/privacy.html` |
| Francés | `fr/index.html` → jrathleticsfit.com/fr/ | `fr/mentions-legales.html` | `fr/confidentialite.html` |

- **Las páginas de `en/` y `fr/` no se editan a mano.** Se generan a partir de las españolas con `python3 herramientas/traducir.py`. Si cambias un texto en español, cambia también su traducción en `herramientas/traducir.py` y vuelve a ejecutarlo. Si falta alguna traducción, el script avisa y no escribe nada.
- **Los textos que escribe `main.js`** (tabla de especificaciones, contenido de la caja, nombres de las bandas y textos del menú) se traducen en `main.js`, en `TRADUCCIONES`, en el mismo orden que en `DATOS`.
- El selector **ES · EN · FR** de la cabecera lleva a la misma página en otro idioma (en la principal, a la misma sección).
- `404.html` sale en el idioma de la carpeta: `/en/…` en inglés y `/fr/…` en francés.

## Cambios habituales

- **Enlace de Amazon:** está escrito en cada botón de `index.html` (busca `ENLACE DE AMAZON`) y en `main.js`, `DATOS.enlaces.amazon`. Si cambia, cámbialo en los dos sitios y ejecuta `python3 herramientas/traducir.py` para que cambie también en inglés y francés. Cada botón lleva `data-cta` con su sitio (header, hero, tx11, faq, final, barra-movil) para poder medir clics en el futuro.
- **Datos del producto, tabla de especificaciones, contenido de la caja y bandas:** en `main.js`, bloque `DATOS`. Lo que vale `null` no se muestra.
- **Email de contacto:** `DATOS.enlaces.email` en `main.js` y los datos del titular en `aviso-legal.html`.
- **Fotos:** todas están en `media/` con su nombre fijo (la lista completa está en `media/LEEME.txt`). Para cambiar una, sustitúyela por otra con el mismo nombre y medidas.
- **Vídeos:** súbelos a `media/` con el nombre exacto y cambia su `false` por `true` en `main.js` (`DATOS.videos`).
- **Logo:** `media/logo/` (SVG y PNG sacados del PDF vectorial).

Para ver todo lo pendiente: busca `PENDIENTE` y `BORRADOR` en el proyecto.
