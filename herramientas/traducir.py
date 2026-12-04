#!/usr/bin/env python3
"""
Genera la web en inglés (en/) y en francés (fr/) a partir de las páginas en español.

Uso (desde la carpeta del proyecto):
    python3 herramientas/traducir.py

Qué hace:
  1. Lee las páginas en español: index.html, aviso-legal.html y privacidad.html.
  2. Ajusta las rutas: las páginas traducidas están en una subcarpeta, así que
     "media/…", "styles.css" o "main.js" pasan a ser "../media/…", "../styles.css"…
     (las fotos, los vídeos, los estilos y el JavaScript son los mismos para los tres idiomas).
  3. Sustituye cada texto en español por su traducción (listas de abajo).
  4. Escribe en/index.html, en/legal-notice.html, en/privacy.html,
     fr/index.html, fr/mentions-legales.html y fr/confidentialite.html.
  5. Comprueba que no quede ningún texto en español sin traducir.

Si cambias un texto en español en el HTML, cambia aquí su traducción y vuelve a
ejecutar el script. Si un texto en español ya no está en la página, el script avisa
y se para sin escribir nada, para que ninguna traducción se quede atrás.

Los textos que escribe main.js (tabla de especificaciones, contenido de la caja,
nombres de las bandas y textos del menú) se traducen en main.js, en TRADUCCIONES.
"""

import json
import os
import re
import sys
from html.parser import HTMLParser

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = 'https://jrathleticsfit.com/'

NNBSP = ' '   # espacio fino que no se corta (francés: antes de ? ! ;)
NBSP = ' '    # espacio que no se corta (francés: antes de : y dentro de « »)

# Página en español → nombre de la página en cada idioma ('' = la portada de la carpeta)
PAGINAS = {
    'index.html':       {'es': '',                 'en': '',                  'fr': ''},
    'aviso-legal.html': {'es': 'aviso-legal.html', 'en': 'legal-notice.html', 'fr': 'mentions-legales.html'},
    'privacidad.html':  {'es': 'privacidad.html',  'en': 'privacy.html',      'fr': 'confidentialite.html'},
}
IDIOMAS = ('en', 'fr')
NOMBRE_IDIOMA = {'es': 'Español', 'en': 'English', 'fr': 'Français'}
ETIQUETA_SELECTOR = {'es': 'Idioma', 'en': 'Language', 'fr': 'Langue'}
NOMBRE_EN_ESPANOL = {'en': 'inglés', 'fr': 'francés'}


# ---------------------------------------------------------------------------
# TEXTOS COMUNES A LAS TRES PÁGINAS
# Cada línea: (español, inglés, francés[, veces que aparece en la página])
# Las rutas de las páginas legales ya llevan "../" porque se cambian después
# de ajustar las rutas.
# ---------------------------------------------------------------------------
COMUNES = [
    ('<a class="skip-link" href="#contenido">Saltar al contenido</a>',
     '<a class="skip-link" href="#contenido">Skip to content</a>',
     '<a class="skip-link" href="#contenido">Aller au contenu</a>'),
    ('· Marca registrada</p>',
     '· Registered trademark</p>',
     '· Marque déposée</p>'),
]

# Cabecera y pie de las páginas legales
LEGALES = [
    ('aria-label="JR ATHLETICS, ir a la página principal"',
     'aria-label="JR ATHLETICS, go to the home page"',
     'aria-label="JR ATHLETICS, aller à la page d’accueil"'),
    ('<a class="header-back" href="./">Volver a la web</a>',
     '<a class="header-back" href="./">Back to the website</a>',
     '<a class="header-back" href="./">Retour au site</a>'),
]


# ---------------------------------------------------------------------------
# PÁGINA PRINCIPAL (index.html)
# ---------------------------------------------------------------------------
INDEX = [
    # --- Cabecera del documento (buscadores y redes sociales) ---
    ('<title>JR ATHLETICS · Banco de musculación regulable TX-11</title>',
     '<title>JR ATHLETICS · TX-11 Adjustable Weight Bench</title>',
     '<title>JR ATHLETICS · Banc de musculation réglable TX-11</title>'),
    ('content="Banco de musculación regulable TX-11 de JR ATHLETICS: respaldo en 7 posiciones, soporte predicador, extensión de piernas y estructura plegable. Cómpralo en Amazon España."',
     'content="JR ATHLETICS TX-11 adjustable weight bench: 7-position backrest, preacher curl pad, leg extension and foldable frame. Buy it on Amazon Spain."',
     f'content="Banc de musculation réglable TX-11 de JR ATHLETICS{NBSP}: dossier réglable sur 7 positions, pupitre à biceps, extension des jambes et structure pliable. Achetez-le sur Amazon Espagne."'),
    ('<meta property="og:locale" content="es_ES">\n<meta property="og:locale:alternate" content="en_GB">\n<meta property="og:locale:alternate" content="fr_FR">',
     '<meta property="og:locale" content="en_GB">\n<meta property="og:locale:alternate" content="es_ES">\n<meta property="og:locale:alternate" content="fr_FR">',
     '<meta property="og:locale" content="fr_FR">\n<meta property="og:locale:alternate" content="es_ES">\n<meta property="og:locale:alternate" content="en_GB">'),
    ('<meta property="og:url" content="https://jrathleticsfit.com/">',
     '<meta property="og:url" content="https://jrathleticsfit.com/en/">',
     '<meta property="og:url" content="https://jrathleticsfit.com/fr/">'),
    ('content="JR ATHLETICS · Banco de musculación regulable TX-11"',
     'content="JR ATHLETICS · TX-11 Adjustable Weight Bench"',
     'content="JR ATHLETICS · Banc de musculation réglable TX-11"', 2),
    ('content="CORAJE | DISCIPLINA | SUPERACIÓN. Equipamiento premium para tu entrenamiento."',
     'content="COURAGE | DISCIPLINE | SELF-IMPROVEMENT. Premium equipment for your training."',
     'content="COURAGE | DISCIPLINE | DÉPASSEMENT DE SOI. Équipement premium pour votre entraînement."', 2),
    ('content="Logo de JR ATHLETICS junto al banco de musculación regulable TX-11, con el logo JR en el respaldo"',
     'content="JR ATHLETICS logo next to the TX-11 adjustable weight bench, with the JR logo on the backrest"',
     'content="Logo JR ATHLETICS à côté du banc de musculation réglable TX-11, avec le logo JR sur le dossier"'),
    ('"name": "Banco de musculación regulable TX-11"',
     '"name": "TX-11 Adjustable Weight Bench"',
     '"name": "Banc de musculation réglable TX-11"'),
    ('"description": "Banco de musculación regulable TX-11. Respaldo regulable en 7 posiciones para uso en plano, inclinado y declinado (−30°), soporte predicador regulable en 3 alturas, accesorio frontal de extensión de piernas y estructura plegable. Soporta 300 kg de carga estática. Incluye 4 bandas elásticas de resistencia (de 2 a 39 kg), bolsa de transporte, manual en español, llave fija y tornillería."',
     '"description": "TX-11 adjustable weight bench. Backrest adjustable to 7 positions for flat, incline and decline (−30°) use, preacher curl pad adjustable to 3 heights, front leg extension attachment and foldable frame. Supports 300 kg of static load. Includes 4 resistance bands (from 2 to 39 kg), carry bag, user manual in Spanish, wrench and hardware."',
     '"description": "Banc de musculation réglable TX-11. Dossier réglable sur 7 positions pour une utilisation à plat, inclinée et déclinée (−30°), pupitre à biceps réglable sur 3 hauteurs, accessoire frontal d’extension des jambes et structure pliable. Supporte 300 kg de charge statique. Comprend 4 bandes élastiques de résistance (de 2 à 39 kg), un sac de transport, un manuel en espagnol, une clé plate et la visserie."'),

    # --- Cabecera y menú ---
    ('aria-label="JR ATHLETICS, volver al inicio"',
     'aria-label="JR ATHLETICS, back to top"',
     'aria-label="JR ATHLETICS, retour en haut de page"'),
    ('<span class="sr-only" data-menu-label>Abrir menú</span>',
     '<span class="sr-only" data-menu-label>Open menu</span>',
     '<span class="sr-only" data-menu-label>Ouvrir le menu</span>'),
    ('aria-label="Principal" data-menu',
     'aria-label="Main" data-menu',
     'aria-label="Menu principal" data-menu'),
    ('<li><a href="#tx11">El banco</a></li>', '<li><a href="#tx11">The bench</a></li>', '<li><a href="#tx11">Le banc</a></li>'),
    ('<li><a href="#pack">El pack</a></li>', '<li><a href="#pack">The kit</a></li>', '<li><a href="#pack">Le pack</a></li>'),
    ('<li><a href="#montaje">Montaje</a></li>', '<li><a href="#montaje">Assembly</a></li>', '<li><a href="#montaje">Montage</a></li>'),
    ('<li><a href="#entrena">Entrena</a></li>', '<li><a href="#entrena">Training</a></li>', '<li><a href="#entrena">Entraînement</a></li>'),
    ('<li><a href="#marca">La marca</a></li>', '<li><a href="#marca">The brand</a></li>', '<li><a href="#marca">La marque</a></li>'),
    ('<li><a href="#contacto">Contacto</a></li>', '<li><a href="#contacto">Contact</a></li>', '<li><a href="#contacto">Contact</a></li>'),
    ('Comprar en Amazon<span class="sr-only"> (se abre en una pestaña nueva)</span>',
     'Buy on Amazon<span class="sr-only"> (opens in a new tab)</span>',
     'Acheter sur Amazon<span class="sr-only"> (s’ouvre dans un nouvel onglet)</span>', 6),
    # En los lemas, el separador va pegado a la palabra anterior y la última palabra no se parte:
    # si no cabe en una línea, se corta después de un «|» y nunca dentro de «Self-improvement».
    ('Coraje <span aria-hidden="true">|</span> Disciplina <span aria-hidden="true">|</span> Superación',
     f'Courage{NBSP}<span aria-hidden="true">|</span> Discipline{NBSP}<span aria-hidden="true">|</span> <span class="nowrap">Self-improvement</span>',
     f'Courage{NBSP}<span aria-hidden="true">|</span> Discipline{NBSP}<span aria-hidden="true">|</span> <span class="nowrap">Dépassement de soi</span>', 2),

    # --- 1. Portada ---
    ('aria-label="Portada"', 'aria-label="Home"', 'aria-label="Accueil"'),
    ('<span class="sr-only">, banco de musculación regulable TX-11</span>',
     '<span class="sr-only">, TX-11 adjustable weight bench</span>',
     '<span class="sr-only">, banc de musculation réglable TX-11</span>'),
    ('<p class="motto">Coraje <span class="motto-sep" aria-hidden="true">|</span> Disciplina <span class="motto-sep" aria-hidden="true">|</span> Superación</p>',
     f'<p class="motto">Courage{NBSP}<span class="motto-sep" aria-hidden="true">|</span> Discipline{NBSP}<span class="motto-sep" aria-hidden="true">|</span> <span class="nowrap">Self-improvement</span></p>',
     f'<p class="motto">Courage{NBSP}<span class="motto-sep" aria-hidden="true">|</span> Discipline{NBSP}<span class="motto-sep" aria-hidden="true">|</span> <span class="nowrap">Dépassement de soi</span></p>'),
    ('<a class="btn btn--ghost" href="#tx11">Descubrir el TX-11</a>',
     '<a class="btn btn--ghost" href="#tx11">Discover the TX-11</a>',
     '<a class="btn btn--ghost" href="#tx11">Découvrir le TX-11</a>'),
    ('<span>Ver el vídeo</span>', '<span>Watch the video</span>', '<span>Voir la vidéo</span>'),

    # --- 2. Manifiesto ---
    ('<span class="reveal">Coraje</span>', '<span class="reveal">Courage</span>', '<span class="reveal">Courage</span>'),
    ('<span class="reveal hl" style="--d: 120ms">Disciplina</span>',
     '<span class="reveal hl" style="--d: 120ms">Discipline</span>',
     '<span class="reveal hl" style="--d: 120ms">Discipline</span>'),
    ('<span class="reveal" style="--d: 240ms">Superación</span>',
     '<span class="reveal mw-long" style="--d: 240ms">Self-improvement</span>',
     '<span class="reveal mw-long" style="--d: 240ms">Dépassement de\u00a0soi</span>'),  # «de soi» siempre junto
    ('<p class="descriptor reveal" style="--d: 360ms">Equipamiento premium para tu entrenamiento</p>',
     '<p class="descriptor reveal" style="--d: 360ms">Premium equipment for your training</p>',
     '<p class="descriptor reveal" style="--d: 360ms">Équipement premium pour votre entraînement</p>'),

    # --- 3. TX-11 ---
    ('alt="Banco de musculación regulable TX-11 de JR ATHLETICS con el respaldo inclinado, el soporte predicador y los rodillos de extensión de piernas"',
     'alt="JR ATHLETICS TX-11 adjustable weight bench with the backrest inclined, the preacher curl pad and the leg extension rollers"',
     'alt="Banc de musculation réglable TX-11 de JR ATHLETICS avec le dossier incliné, le pupitre à biceps et les rouleaux d’extension des jambes"'),
    ('alt="Curl de bíceps con mancuerna en el TX-11, con el brazo apoyado en el soporte predicador"',
     'alt="Dumbbell biceps curl on the TX-11, with the arm resting on the preacher curl pad"',
     'alt="Curl biceps avec haltère sur le TX-11, le bras appuyé sur le pupitre à biceps"'),
    ('<span class="tx11-name">Banco de musculación regulable</span>',
     '<span class="tx11-name">Adjustable weight bench</span>',
     '<span class="tx11-name">Banc de musculation réglable</span>'),
    ('<p class="lead">Respaldo regulable en <span data-cifra="respaldo">7</span>&nbsp;posiciones, soporte predicador, extensión de piernas y estructura plegable. En un solo banco.</p>',
     '<p class="lead">Backrest adjustable to <span data-cifra="respaldo">7</span>&nbsp;positions, preacher curl pad, leg extension and foldable frame. All in one bench.</p>',
     '<p class="lead">Dossier réglable sur <span data-cifra="respaldo">7</span>&nbsp;positions, pupitre à biceps, extension des jambes et structure pliable. Le tout en un seul banc.</p>'),

    # --- 4. Detalles ---
    ('<p class="eyebrow">Detalles</p>', '<p class="eyebrow">Details</p>', '<p class="eyebrow">Détails</p>'),
    ('id="detalles-titulo">Cada detalle, en su sitio.</h2>',
     'id="detalles-titulo">Every detail in its place.</h2>',
     'id="detalles-titulo">Chaque détail à sa place.</h2>'),
    ('alt="Primer plano del logo JR en la parte alta del respaldo, con el ribete cian"',
     'alt="Close-up of the JR logo at the top of the backrest, with the cyan piping"',
     'alt="Gros plan du logo JR en haut du dossier, avec le passepoil cyan"'),
    ('<span class="num">01</span> Logo JR grabado en el respaldo',
     '<span class="num">01</span> JR logo stamped on the backrest',
     '<span class="num">01</span> Logo JR marqué sur le dossier'),
    ('alt="Borde del acolchado con la tapicería texturizada y el ribete en cian"',
     'alt="Edge of the padding with the textured upholstery and the cyan piping"',
     'alt="Bord du rembourrage avec le revêtement texturé et le passepoil cyan"'),
    ('<span class="num">02</span> Ribetes en cian',
     '<span class="num">02</span> Cyan piping',
     '<span class="num">02</span> Passepoils cyan'),
    ('alt="Pasadores de seguridad con anilla en la columna del banco, junto al brazo azul"',
     'alt="Safety pins with pull rings on the bench column, next to the blue arm"',
     'alt="Goupilles de sécurité à anneau sur la colonne du banc, à côté du bras bleu"'),
    ('<span class="num">03</span> Pasadores de seguridad',
     '<span class="num">03</span> Safety pins',
     '<span class="num">03</span> Goupilles de sécurité'),
    ('alt="Almohadilla del soporte predicador: acolchado grueso de alta densidad con el ribete cian"',
     'alt="Preacher curl pad: thick high-density padding with the cyan piping"',
     f'alt="Coussin du pupitre à biceps{NBSP}: rembourrage épais haute densité avec le passepoil cyan"'),
    ('<span class="num">04</span> Acolchado de alta densidad',
     '<span class="num">04</span> High-density padding',
     '<span class="num">04</span> Mousse haute densité'),
    ('alt="Mano tirando del pomo de ajuste para cambiar la inclinación del respaldo, junto a la escalera de regulación"',
     'alt="Hand pulling the adjustment knob to change the backrest angle, next to the adjustment ladder"',
     'alt="Main tirant le bouton de réglage pour changer l’inclinaison du dossier, à côté de la crémaillère de réglage"'),
    ('<span class="num">05</span> Ajuste del respaldo',
     '<span class="num">05</span> Backrest adjustment',
     '<span class="num">05</span> Réglage du dossier'),

    # --- 5. Versatilidad ---
    ('<p class="eyebrow">Versatilidad</p>', '<p class="eyebrow">Versatility</p>', '<p class="eyebrow">Polyvalence</p>'),
    ('id="versa-titulo">Ajústalo. Entrena. Pliégalo.</h2>',
     'id="versa-titulo">Adjust it. Train. Fold it.</h2>',
     'id="versa-titulo">Réglez-le. Entraî\u00adnez-vous. Pliez-le.</h2>'),  # \u00ad: guion opcional (columna estrecha)
    ('aria-label="Elige una posición"', 'aria-label="Choose a position"', 'aria-label="Choisissez une position"'),
    ('<span class="num">01</span> Inclinado</button>', '<span class="num">01</span> Incline</button>', '<span class="num">01</span> Incliné</button>'),
    ('<span class="num">02</span> Plano</button>', '<span class="num">02</span> Flat</button>', '<span class="num">02</span> Plat</button>'),
    ('<span class="num">03</span> Predicador</button>', '<span class="num">03</span> Preacher curl</button>', '<span class="num">03</span> Pupitre à biceps</button>'),
    ('<span class="num">04</span> Extensión de piernas</button>', '<span class="num">04</span> Leg extension</button>', '<span class="num">04</span> Extension des jambes</button>'),
    ('<span class="num">05</span> Declinado</button>', '<span class="num">05</span> Decline</button>', '<span class="num">05</span> Décliné</button>'),
    ('<span class="num">06</span> Plegado</button>', '<span class="num">06</span> Folded</button>', '<span class="num">06</span> Plié</button>'),
    ('alt="TX-11 con el respaldo inclinado, el soporte predicador y los rodillos de extensión de piernas, junto a las mancuernas, las bandas y la bolsa"',
     'alt="TX-11 with the backrest inclined, the preacher curl pad and the leg extension rollers, next to the dumbbells, the bands and the bag"',
     'alt="TX-11 avec le dossier incliné, le pupitre à biceps et les rouleaux d’extension des jambes, à côté des haltères, des bandes et du sac"'),
    ('id="ajuste-inclinado-t">Inclinado</h3>', 'id="ajuste-inclinado-t">Incline</h3>', 'id="ajuste-inclinado-t">Incliné</h3>'),
    ('<p>Respaldo regulable en <span data-cifra="respaldo">7</span>&nbsp;posiciones.</p>',
     '<p>Backrest adjustable to <span data-cifra="respaldo">7</span>&nbsp;positions.</p>',
     '<p>Dossier réglable sur <span data-cifra="respaldo">7</span>&nbsp;positions.</p>'),
    ('alt="TX-11 con el respaldo y el asiento en plano"',
     'alt="TX-11 with the backrest and the seat flat"',
     'alt="TX-11 avec le dossier et l’assise à plat"'),
    ('id="ajuste-plano-t">Plano</h3>', 'id="ajuste-plano-t">Flat</h3>', 'id="ajuste-plano-t">Plat</h3>'),
    ('<p>Uso en plano. Acolchado de alta densidad.</p>',
     '<p>Flat use. High-density padding.</p>',
     '<p>Utilisation à plat. Mousse haute densité.</p>'),
    ('alt="TX-11 con el respaldo vertical y el soporte predicador para curl de bíceps en primer plano"',
     'alt="TX-11 with the backrest upright and the preacher curl pad in the foreground"',
     'alt="TX-11 avec le dossier à la verticale et le pupitre à biceps au premier plan"'),
    ('id="ajuste-predicador-t">Predicador</h3>', 'id="ajuste-predicador-t">Preacher curl</h3>', 'id="ajuste-predicador-t">Pupitre à biceps</h3>'),
    ('<p>Soporte predicador para curl de bíceps, regulable en <span data-cifra="predicador">3</span>&nbsp;alturas.</p>',
     '<p>Preacher pad for biceps curls, adjustable to <span data-cifra="predicador">3</span>&nbsp;heights.</p>',
     '<p>Pupitre pour curl biceps, réglable sur <span data-cifra="predicador">3</span>&nbsp;hauteurs.</p>'),
    ('alt="TX-11 con el accesorio de extensión de piernas y sus rodillos en primer plano, el respaldo inclinado y el soporte predicador"',
     'alt="TX-11 with the leg extension attachment and its rollers in the foreground, the backrest inclined and the preacher curl pad"',
     'alt="TX-11 avec l’accessoire d’extension des jambes et ses rouleaux au premier plan, le dossier incliné et le pupitre à biceps"'),
    ('id="ajuste-extension-t">Extensión de piernas</h3>', 'id="ajuste-extension-t">Leg extension</h3>', 'id="ajuste-extension-t">Extension des jambes</h3>'),
    ('<p>Accesorio frontal de extensión de piernas. Rodillos inferiores de sujeción.</p>',
     '<p>Front leg extension attachment. Lower hold-down rollers.</p>',
     '<p>Accessoire frontal d’extension des jambes. Rouleaux inférieurs de maintien.</p>'),
    ('alt="TX-11 en posición declinada, con el soporte predicador y los rodillos de extensión de piernas"',
     'alt="TX-11 in the decline position, with the preacher curl pad and the leg extension rollers"',
     'alt="TX-11 en position déclinée, avec le pupitre à biceps et les rouleaux d’extension des jambes"'),
    ('id="ajuste-declinado-t">Declinado</h3>', 'id="ajuste-declinado-t">Decline</h3>', 'id="ajuste-declinado-t">Décliné</h3>'),
    ('<p>Posición declinada.</p>', '<p>Decline position.</p>', '<p>Position déclinée.</p>'),
    ('alt="TX-11 plegado y de pie, sobre fondo blanco, listo para guardar"',
     'alt="TX-11 folded and standing upright on a white background, ready to be stored"',
     'alt="TX-11 plié et debout sur fond blanc, prêt à être rangé"'),
    ('id="ajuste-plegado-t">Plegado</h3>', 'id="ajuste-plegado-t">Folded</h3>', 'id="ajuste-plegado-t">Plié</h3>'),
    ('<p>Se pliega. Tú no. Estructura plegable para guardarlo.</p>',
     '<p>It folds. You don’t. Foldable frame for storage.</p>',
     '<p>Il se plie. Pas vous. Structure pliable pour le ranger.</p>'),

    # --- 7. Entrena ---
    ('<p class="eyebrow">Entrena</p>', '<p class="eyebrow">Training</p>', '<p class="eyebrow">Entraînement</p>'),
    ('id="entrena-titulo">Un banco. Todo tu <span class="h-long">entrenamiento.</span></h2>',
     'id="entrena-titulo">One bench. Your whole <span class="h-long">workout.</span></h2>',
     'id="entrena-titulo">Un banc. Tout votre <span class="h-long">entraînement.</span></h2>'),
    ('alt="Curl de bíceps con mancuerna, sentado en el TX-11 con el brazo apoyado en el soporte predicador"',
     'alt="Dumbbell biceps curl, seated on the TX-11 with the arm resting on the preacher curl pad"',
     'alt="Curl biceps avec haltère, assis sur le TX-11, le bras appuyé sur le pupitre à biceps"'),
    ('<figcaption>Curl en predicador</figcaption>', '<figcaption>Preacher curl</figcaption>', '<figcaption>Curl au pupitre</figcaption>'),
    ('alt="Press de hombros con dos mancuernas, sentado en el TX-11 con el respaldo en vertical"',
     'alt="Shoulder press with two dumbbells, seated on the TX-11 with the backrest upright"',
     'alt="Développé épaules avec deux haltères, assis sur le TX-11, le dossier à la verticale"'),
    ('<figcaption>Press de hombros</figcaption>', '<figcaption>Shoulder press</figcaption>', '<figcaption>Développé épaules</figcaption>'),
    ('alt="Extensión de piernas en el TX-11: las piernas estiradas bajo los rodillos del accesorio"',
     'alt="Leg extension on the TX-11: legs straightened under the rollers of the attachment"',
     f'alt="Extension des jambes sur le TX-11{NBSP}: les jambes tendues sous les rouleaux de l’accessoire"'),
    ('<figcaption>Extensión de piernas</figcaption>', '<figcaption>Leg extension</figcaption>', '<figcaption>Extension des jambes</figcaption>'),
    ('alt="Press de banca con mancuernas, tumbado en el TX-11 bajo las vigas de madera"',
     'alt="Dumbbell bench press, lying on the TX-11 under the wooden beams"',
     'alt="Développé couché avec haltères, allongé sur le TX-11 sous les poutres en bois"'),
    ('<figcaption>Press de banca</figcaption>', '<figcaption>Bench press</figcaption>', '<figcaption>Développé couché</figcaption>'),
    ('alt="Curl de bíceps con una banda elástica anclada a la base del TX-11, sentado"',
     'alt="Seated biceps curl with a resistance band anchored to the base of the TX-11"',
     'alt="Curl biceps en position assise avec une bande élastique fixée à la base du TX-11"'),
    ('<figcaption>Curl con banda</figcaption>', '<figcaption>Band curl</figcaption>', '<figcaption>Curl avec bande</figcaption>'),
    ('alt="Remo a una mano con mancuerna, con la mano apoyada en el TX-11"',
     'alt="One-arm dumbbell row, with the hand resting on the TX-11"',
     'alt="Rowing à un bras avec haltère, la main en appui sur le TX-11"'),
    ('<figcaption>Remo a una mano</figcaption>', '<figcaption>One-arm row</figcaption>', '<figcaption>Rowing à un bras</figcaption>'),

    # --- 8. El pack ---
    ('<p class="eyebrow">El pack</p>', '<p class="eyebrow">The kit</p>', '<p class="eyebrow">Le pack</p>'),
    ('id="pack-titulo">Esto viene en la caja.</h2>',
     'id="pack-titulo">What’s in the box.</h2>',
     'id="pack-titulo">Ce que contient la boîte.</h2>'),
    ('alt="Todo lo que viene en la caja del TX-11, visto desde arriba: el banco plegado, sus piezas, el manual, la bolsa TOOLKIT con la tornillería, las llaves, los pasadores, el accesorio de piernas, la bolsa JR ATHLETICS y los dos tubos elásticos con asas"',
     'alt="Everything that comes in the TX-11 box, seen from above: the folded bench, its parts, the manual, the TOOLKIT bag with the hardware, the wrenches, the pins, the leg attachment, the JR ATHLETICS bag and the two resistance tubes with handles"',
     f'alt="Tout ce que contient la boîte du TX-11, vu du dessus{NBSP}: le banc plié, ses pièces, le manuel, la pochette TOOLKIT avec la visserie, les clés, les goupilles, l’accessoire pour les jambes, le sac JR ATHLETICS et les deux tubes élastiques avec poignées"'),
    ('alt="Bolsa de transporte negra con el logo JR ATHLETICS"',
     'alt="Black carry bag with the JR ATHLETICS logo"',
     'alt="Sac de transport noir avec le logo JR ATHLETICS"'),
    ('<figcaption>Bolsa con logo</figcaption>', '<figcaption>Logo bag</figcaption>', '<figcaption>Sac avec logo</figcaption>'),
    ('alt="Las cuatro bandas elásticas de resistencia con el logo JR: morada, negra, roja y amarilla"',
     'alt="The four resistance bands with the JR logo: purple, black, red and yellow"',
     f'alt="Les quatre bandes élastiques de résistance avec le logo JR{NBSP}: violette, noire, rouge et jaune"'),
    ('<figcaption><span data-cifra="bandas">4</span>&nbsp;bandas</figcaption>',
     '<figcaption><span data-cifra="bandas">4</span>&nbsp;bands</figcaption>',
     '<figcaption><span data-cifra="bandas">4</span>&nbsp;bandes</figcaption>'),
    ('alt="Piezas de montaje: la bolsa TOOLKIT, los pasadores con anilla, el pomo de ajuste, las dos llaves fijas y el cierre de muelle"',
     'alt="Assembly parts: the TOOLKIT bag, the pins with pull rings, the adjustment knob, the two open-end wrenches and the spring clip"',
     f'alt="Pièces de montage{NBSP}: la pochette TOOLKIT, les goupilles à anneau, le bouton de réglage, les deux clés plates et le collier à ressort"'),
    ('<figcaption>Herramientas</figcaption>', '<figcaption>Tools</figcaption>', '<figcaption>Outils</figcaption>'),

    # --- 8b. Montaje ---
    ('<p class="eyebrow reveal">Montaje</p>', '<p class="eyebrow reveal">Assembly</p>', '<p class="eyebrow reveal">Montage</p>'),
    ('id="montaje-titulo">Así se monta.</h2>',
     'id="montaje-titulo">Here’s how to assemble it.</h2>',
     'id="montaje-titulo">Voici comment le monter.</h2>'),
    ('<p class="film-lead reveal" style="--d: 100ms">Manual impreso en español, llave fija y tornillería incluidos.</p>',
     '<p class="film-lead reveal" style="--d: 100ms">Printed manual in Spanish, wrench and hardware included.</p>',
     '<p class="film-lead reveal" style="--d: 100ms">Manuel imprimé en espagnol, clé plate et visserie inclus.</p>'),
    ('<span class="play-label">Ver el montaje</span>',
     '<span class="play-label">Watch the assembly</span>',
     '<span class="play-label">Voir le montage</span>'),
    ('<p class="film-note reveal" style="--d: 300ms">Vídeo acelerado</p>',
     '<p class="film-note reveal" style="--d: 300ms">Sped-up video</p>',
     '<p class="film-note reveal" style="--d: 300ms">Vidéo accélérée</p>'),

    # --- 9. Las bandas ---
    ('<p class="eyebrow">Las bandas</p>', '<p class="eyebrow">The bands</p>', '<p class="eyebrow">Les bandes</p>'),
    ('id="bandas-titulo">Calienta. Entrena. <span class="hl">Progresa.</span></h2>',
     'id="bandas-titulo">Warm up. Train. <span class="hl">Progress.</span></h2>',
     'id="bandas-titulo">Échauffez-vous. Entraînez-vous. <span class="hl">Progressez.</span></h2>'),
    ('<h3 class="h3"><span data-cifra="bandas">4</span>&nbsp;bandas. <span data-cifra="bandas">4</span>&nbsp;resistencias.</h3>',
     '<h3 class="h3"><span data-cifra="bandas">4</span>&nbsp;bands. <span data-cifra="bandas">4</span>&nbsp;resistance levels.</h3>',
     '<h3 class="h3"><span data-cifra="bandas">4</span>&nbsp;bandes. <span data-cifra="bandas">4</span>&nbsp;résistances.</h3>'),
    ('<p class="bands-note"><span data-cifra="bandas">4</span>&nbsp;bandas de resistencia incluidas, de 2 a 39&nbsp;kg.</p>',
     '<p class="bands-note"><span data-cifra="bandas">4</span>&nbsp;resistance bands included, from 2 to 39&nbsp;kg.</p>',
     '<p class="bands-note"><span data-cifra="bandas">4</span>&nbsp;bandes de résistance incluses, de 2 à 39&nbsp;kg.</p>'),
    ('alt="Manos estirando la banda morada de JR ATHLETICS con el logo JR, con el banco detrás"',
     'alt="Hands stretching the purple JR ATHLETICS band with the JR logo, with the bench behind"',
     'alt="Mains étirant la bande violette JR ATHLETICS avec le logo JR, le banc en arrière-plan"'),
    ('<h3 class="step-title">Calienta</h3>', '<h3 class="step-title">Warm up</h3>', '<h3 class="step-title">Échauffez-vous</h3>'),
    ('<p>Empieza con la banda más suave y prepara el cuerpo antes de cargar.</p>',
     '<p>Start with the lightest band and get your body ready before adding load.</p>',
     '<p>Commencez par la bande la plus souple et préparez votre corps avant d’ajouter de la charge.</p>'),
    ('<h3 class="step-title">Entrena</h3>', '<h3 class="step-title">Train</h3>', '<h3 class="step-title">Entraînez-vous</h3>'),
    ('<p>Combina las bandas con el banco para sumar resistencia a tus ejercicios.</p>',
     '<p>Combine the bands with the bench to add resistance to your exercises.</p>',
     '<p>Combinez les bandes avec le banc pour ajouter de la résistance à vos exercices.</p>'),
    ('<h3 class="step-title">Progresa</h3>', '<h3 class="step-title">Progress</h3>', '<h3 class="step-title">Progressez</h3>'),
    ('<p>Cambia de banda cuando quieras más resistencia.</p>',
     '<p>Switch bands whenever you want more resistance.</p>',
     '<p>Changez de bande quand vous voulez plus de résistance.</p>'),

    # --- 10. Especificaciones ---
    ('<p class="eyebrow">Especificaciones</p>', '<p class="eyebrow">Specifications</p>', '<p class="eyebrow">Caractéristiques</p>'),
    ('id="specs-titulo">Soporta <span class="hl"><span data-cifra="carga">300</span>&nbsp;kg</span> de carga estática.</h2>',
     'id="specs-titulo">Supports <span class="hl"><span data-cifra="carga">300</span>&nbsp;kg</span> of static load.</h2>',
     'id="specs-titulo">Supporte <span class="hl"><span data-cifra="carga">300</span>&nbsp;kg</span> de charge statique.</h2>'),
    ('<caption class="sr-only">Especificaciones del banco de musculación regulable TX-11</caption>',
     '<caption class="sr-only">Specifications of the TX-11 adjustable weight bench</caption>',
     '<caption class="sr-only">Caractéristiques du banc de musculation réglable TX-11</caption>'),

    # --- 11. La marca ---
    ('alt="Logo de JR ATHLETICS"', 'alt="JR ATHLETICS logo"', 'alt="Logo JR ATHLETICS"'),
    ('<p class="eyebrow">La marca</p>', '<p class="eyebrow">The brand</p>', '<p class="eyebrow">La marque</p>'),
    ('id="marca-titulo">Tres palabras. Una forma de entrenar.</h2>',
     'id="marca-titulo">Three words. One way to train.</h2>',
     'id="marca-titulo">Trois mots. Une façon de s’entraîner.</h2>'),
    ('<p>Coraje para empezar. Disciplina para volver cada día. Superación para ir un poco más allá que ayer. Son las tres palabras que acompañan a JR ATHLETICS y las que vas a encontrar dentro de cada caja.</p>',
     '<p>Courage to start. Discipline to come back every day. Self-improvement to go a little further than yesterday. These are the three words that go hand in hand with JR ATHLETICS, and the ones you will find inside every box.</p>',
     '<p>Du courage pour commencer. De la discipline pour revenir chaque jour. Le dépassement de soi pour aller un peu plus loin qu’hier. Ce sont les trois mots qui accompagnent JR ATHLETICS et que vous trouverez dans chaque boîte.</p>'),
    ('<p>Hacemos equipamiento para entrenar con lo esencial, sin rodeos y con cuidado en cada detalle.</p>',
     '<p>We make equipment for training with the essentials: straight to the point and with care in every detail.</p>',
     '<p>Nous créons de l’équipement pour s’entraîner avec l’essentiel, sans détour et avec soin dans chaque détail.</p>'),

    # --- 12. Preguntas frecuentes ---
    ('<p class="eyebrow">Preguntas</p>', '<p class="eyebrow">Questions</p>', '<p class="eyebrow">Questions</p>'),
    ('id="faq-titulo">Preguntas frecuentes</h2>',
     'id="faq-titulo">Frequently asked questions</h2>',
     'id="faq-titulo">Questions fréquentes</h2>'),
    ('<summary>¿Dónde lo compro?</summary>', '<summary>Where can I buy it?</summary>', f'<summary>Où l’acheter{NNBSP}?</summary>'),
    ('<p>En Amazon España.', '<p>On Amazon Spain.', '<p>Sur Amazon Espagne.'),
    ('Ir a la ficha en Amazon<span class="sr-only"> (se abre en una pestaña nueva)</span>',
     'Go to the product page on Amazon<span class="sr-only"> (opens in a new tab)</span>',
     'Voir la fiche produit sur Amazon<span class="sr-only"> (s’ouvre dans un nouvel onglet)</span>'),
    ('<summary>¿Quién gestiona mi pedido?</summary>', '<summary>Who handles my order?</summary>', f'<summary>Qui gère ma commande{NNBSP}?</summary>'),
    ('<p>Amazon. El envío, el seguimiento y las devoluciones se gestionan desde tu pedido en Amazon.</p>',
     '<p>Amazon. Shipping, tracking and returns are handled from your order on Amazon.</p>',
     '<p>Amazon. La livraison, le suivi et les retours se gèrent depuis votre commande sur Amazon.</p>'),
    ('<summary>¿Es difícil de montar?</summary>', '<summary>Is it difficult to assemble?</summary>', f'<summary>Est-il difficile à monter{NNBSP}?</summary>'),
    ('<p>En la caja tienes el manual de usuario impreso en español, la llave fija y toda la tornillería para el montaje.</p>',
     '<p>In the box you will find the printed user manual in Spanish, the wrench and all the hardware for assembly.</p>',
     '<p>Dans la boîte, vous trouverez le manuel d’utilisation imprimé en espagnol, la clé plate et toute la visserie pour le montage.</p>'),
    ('data-film-open="montaje" hidden>Ver el vídeo del montaje</button>',
     'data-film-open="montaje" hidden>Watch the assembly video</button>',
     'data-film-open="montaje" hidden>Voir la vidéo du montage</button>'),
    ('<summary>¿Qué incluye la caja?</summary>', '<summary>What’s in the box?</summary>', f'<summary>Que contient la boîte{NNBSP}?</summary>'),
    ('<summary>¿Se puede plegar?</summary>', '<summary>Can it be folded?</summary>', f'<summary>Peut-on le plier{NNBSP}?</summary>'),
    ('<p>Sí. La estructura es plegable.</p>', '<p>Yes. The frame is foldable.</p>', '<p>Oui. La structure est pliable.</p>'),

    # --- 13. Llamada final ---
    ('id="final-titulo">Tu esfuerzo hoy, tu mejor versión <span class="hl">mañana.</span></h2>',
     'id="final-titulo">Your effort today, your best self <span class="hl">tomorrow.</span></h2>',
     'id="final-titulo">Votre effort aujourd’hui, votre meilleure version <span class="hl">demain.</span></h2>'),

    # --- 14. Contacto ---
    ('id="contacto-titulo">Contacto</h2>', 'id="contacto-titulo">Contact</h2>', 'id="contacto-titulo">Contact</h2>'),
    ('<p class="contact-note reveal">La atención de pedidos se gestiona a través de Amazon.</p>',
     '<p class="contact-note reveal">Order support is handled through Amazon.</p>',
     '<p class="contact-note reveal">Le service client des commandes est assuré par Amazon.</p>'),

    # --- Ventana de vídeo ---
    ('aria-label="Vídeo" data-film-modal', 'aria-label="Video" data-film-modal', 'aria-label="Vidéo" data-film-modal'),
    ('aria-label="Cerrar vídeo"', 'aria-label="Close video"', 'aria-label="Fermer la vidéo"'),

    # --- 15. Pie ---
    ('<li><a href="../aviso-legal.html">Aviso legal</a></li>',
     '<li><a href="legal-notice.html">Legal notice</a></li>',
     '<li><a href="mentions-legales.html">Mentions légales</a></li>'),
    ('<li><a href="../privacidad.html">Privacidad</a></li>',
     '<li><a href="privacy.html">Privacy</a></li>',
     '<li><a href="confidentialite.html">Confidentialité</a></li>'),
]


# ---------------------------------------------------------------------------
# AVISO LEGAL (aviso-legal.html → en/legal-notice.html, fr/mentions-legales.html)
# ---------------------------------------------------------------------------
def aviso_original(lang):
    # Nota que solo llevan las páginas traducidas, debajo de la fecha.
    if lang == 'en':
        return ('<p class="updated">This is a translation of the original Spanish text '
                '(<a href="../aviso-legal.html" hreflang="es" lang="es">Aviso legal</a>). '
                'In case of discrepancy, the Spanish version prevails.</p>')
    return ('<p class="updated">Ceci est une traduction du texte original en espagnol '
            '(<a href="../aviso-legal.html" hreflang="es" lang="es">Aviso legal</a>). '
            'En cas de divergence, la version espagnole prévaut.</p>')


def aviso_original_privacidad(lang):
    if lang == 'en':
        return ('<p class="updated">This is a translation of the original Spanish text '
                '(<a href="../privacidad.html" hreflang="es" lang="es">Política de privacidad</a>). '
                'In case of discrepancy, the Spanish version prevails.</p>')
    return ('<p class="updated">Ceci est une traduction du texte original en espagnol '
            '(<a href="../privacidad.html" hreflang="es" lang="es">Política de privacidad</a>). '
            'En cas de divergence, la version espagnole prévaut.</p>')


AVISO = [
    ('<title>Aviso legal · JR ATHLETICS</title>',
     '<title>Legal notice · JR ATHLETICS</title>',
     '<title>Mentions légales · JR ATHLETICS</title>'),
    ('content="Aviso legal del sitio web de JR ATHLETICS (jrathleticsfit.com)."',
     'content="Legal notice for the JR ATHLETICS website (jrathleticsfit.com)."',
     'content="Mentions légales du site web de JR ATHLETICS (jrathleticsfit.com)."'),
    ('<h1>Aviso legal</h1>', '<h1>Legal notice</h1>', '<h1>Mentions légales</h1>'),
    ('<p class="updated">Última actualización: octubre de 2026</p>',
     '<p class="updated">Last updated: October 2026</p>\n    ' + aviso_original('en'),
     f'<p class="updated">Dernière mise à jour{NBSP}: octobre 2026</p>\n    ' + aviso_original('fr')),
    ('<h2>1. Titular del sitio web</h2>', '<h2>1. Website owner</h2>', '<h2>1. Éditeur du site web</h2>'),
    ('<p>En cumplimiento del artículo 10 de la Ley 34/2002, de 11 de julio, de servicios de la sociedad de la información y de comercio electrónico (LSSI-CE), estos son los datos del titular de este sitio web:</p>',
     '<p>In accordance with article 10 of Spanish Law 34/2002, of 11 July, on information society services and electronic commerce (LSSI-CE), these are the details of the owner of this website:</p>',
     f'<p>Conformément à l’article 10 de la loi espagnole 34/2002 du 11 juillet sur les services de la société de l’information et le commerce électronique (LSSI-CE), voici les informations relatives à l’éditeur de ce site web{NBSP}:</p>'),
    ('<dt>Titular</dt>', '<dt>Owner</dt>', '<dt>Éditeur</dt>'),
    ('<dt>NIF / NIE</dt>', '<dt>Tax ID (NIF / NIE)</dt>', '<dt>Numéro fiscal (NIF / NIE)</dt>'),
    ('<dt>Domicilio</dt>', '<dt>Address</dt>', '<dt>Adresse</dt>'),
    ('<dt>Email</dt>', '<dt>Email</dt>', '<dt>E-mail</dt>'),
    ('<dt>Sitio web</dt>', '<dt>Website</dt>', '<dt>Site web</dt>'),
    ('<h2>2. Objeto</h2>', '<h2>2. Purpose</h2>', '<h2>2. Objet</h2>'),
    ('<p>Este sitio web presenta la marca JR ATHLETICS y su banco de musculación regulable TX-11. Es un sitio informativo: desde aquí no se venden productos ni se recogen pedidos.</p>',
     '<p>This website presents the JR ATHLETICS brand and its TX-11 adjustable weight bench. It is an informational website: no products are sold and no orders are taken here.</p>',
     f'<p>Ce site web présente la marque JR ATHLETICS et son banc de musculation réglable TX-11. Il s’agit d’un site d’information{NBSP}: aucun produit n’y est vendu et aucune commande n’y est prise.</p>'),
    ('<h2>3. Compras y atención de pedidos</h2>',
     '<h2>3. Purchases and order support</h2>',
     '<h2>3. Achats et service client des commandes</h2>'),
    ('<p>Los productos de JR ATHLETICS se venden a través de Amazon. Los botones «Comprar en Amazon» llevan a la ficha del producto en Amazon España. La compra, el pago, el envío, las devoluciones y la atención de pedidos se gestionan a través de Amazon y se rigen por sus condiciones.</p>',
     '<p>JR ATHLETICS products are sold through Amazon. The “Buy on Amazon” buttons lead to the product page on Amazon Spain. Purchase, payment, shipping, returns and order support are handled through Amazon and are governed by its terms and conditions.</p>',
     f'<p>Les produits JR ATHLETICS sont vendus via Amazon. Les boutons «{NBSP}Acheter sur Amazon{NBSP}» renvoient à la fiche du produit sur Amazon Espagne. L’achat, le paiement, la livraison, les retours et le service client des commandes sont gérés par Amazon et régis par ses conditions.</p>'),
    ('<h2>4. Condiciones de uso</h2>', '<h2>4. Terms of use</h2>', '<h2>4. Conditions d’utilisation</h2>'),
    ('<p>El acceso a este sitio web es gratuito y no requiere registro. Al navegar por él te comprometes a usarlo de forma lícita y conforme a este aviso legal.</p>',
     '<p>Access to this website is free and does not require registration. By browsing it, you agree to use it lawfully and in accordance with this legal notice.</p>',
     '<p>L’accès à ce site web est gratuit et ne nécessite aucune inscription. En le parcourant, vous vous engagez à l’utiliser de manière licite et conformément aux présentes mentions légales.</p>'),
    ('<h2>5. Propiedad intelectual e industrial</h2>',
     '<h2>5. Intellectual and industrial property</h2>',
     '<h2>5. Propriété intellectuelle et industrielle</h2>'),
    ('<p>La marca JR ATHLETICS, su logotipo, los textos, las fotografías, los vídeos y el diseño de este sitio web pertenecen a su titular o se usan con autorización. No se permite su reproducción, distribución, comunicación pública o transformación sin autorización expresa.</p>',
     '<p>The JR ATHLETICS trademark, its logo, and the texts, photographs, videos and design of this website belong to its owner or are used with permission. Their reproduction, distribution, public communication or transformation without express permission is not allowed.</p>',
     '<p>La marque JR ATHLETICS, son logo, ainsi que les textes, les photographies, les vidéos et le design de ce site web appartiennent à son éditeur ou sont utilisés avec autorisation. Leur reproduction, distribution, communication au public ou transformation sans autorisation expresse est interdite.</p>'),
    ('<p>La tipografía Inter se usa bajo la licencia SIL Open Font License 1.1.</p>',
     '<p>The Inter typeface is used under the SIL Open Font License 1.1.</p>',
     '<p>La police de caractères Inter est utilisée sous la licence SIL Open Font License 1.1.</p>'),
    ('<h2>6. Enlaces a otros sitios</h2>', '<h2>6. Links to other websites</h2>', '<h2>6. Liens vers d’autres sites</h2>'),
    ('<p>Este sitio web contiene enlaces a Amazon e Instagram. Al seguirlos sales de jrathleticsfit.com y pasan a aplicarse las condiciones y la política de privacidad de esos sitios. El titular no se hace responsable de su contenido.</p>',
     '<p>This website contains links to Amazon and Instagram. When you follow them, you leave jrathleticsfit.com and the terms and privacy policy of those websites apply. The owner is not responsible for their content.</p>',
     '<p>Ce site web contient des liens vers Amazon et Instagram. En les suivant, vous quittez jrathleticsfit.com et ce sont les conditions et la politique de confidentialité de ces sites qui s’appliquent. L’éditeur n’est pas responsable de leur contenu.</p>'),
    ('<h2>7. Responsabilidad</h2>', '<h2>7. Liability</h2>', '<h2>7. Responsabilité</h2>'),
    ('<p>El titular procura que la información de este sitio web sea correcta y esté actualizada, pero no garantiza la ausencia de errores ni la disponibilidad permanente del sitio.</p>',
     '<p>The owner makes every effort to keep the information on this website accurate and up to date, but does not guarantee that it is free of errors or that the website will always be available.</p>',
     '<p>L’éditeur veille à ce que les informations de ce site web soient exactes et à jour, mais ne garantit ni l’absence d’erreurs ni la disponibilité permanente du site.</p>'),
    ('<h2>8. Legislación aplicable</h2>', '<h2>8. Applicable law</h2>', '<h2>8. Droit applicable</h2>'),
    ('<p>Este aviso legal se rige por la legislación española.</p>',
     '<p>This legal notice is governed by Spanish law.</p>',
     '<p>Les présentes mentions légales sont régies par le droit espagnol.</p>'),
    ('<p><a href="../privacidad.html">Política de privacidad</a></p>',
     '<p><a href="privacy.html">Privacy policy</a></p>',
     '<p><a href="confidentialite.html">Politique de confidentialité</a></p>'),
    ('<li><a href="../aviso-legal.html" aria-current="page">Aviso legal</a></li>',
     '<li><a href="legal-notice.html" aria-current="page">Legal notice</a></li>',
     '<li><a href="mentions-legales.html" aria-current="page">Mentions légales</a></li>'),
    ('<li><a href="../privacidad.html">Privacidad</a></li>',
     '<li><a href="privacy.html">Privacy</a></li>',
     '<li><a href="confidentialite.html">Confidentialité</a></li>'),
]


# ---------------------------------------------------------------------------
# PRIVACIDAD (privacidad.html → en/privacy.html, fr/confidentialite.html)
# ---------------------------------------------------------------------------
PRIVACIDAD = [
    ('<title>Privacidad · JR ATHLETICS</title>',
     '<title>Privacy · JR ATHLETICS</title>',
     '<title>Confidentialité · JR ATHLETICS</title>'),
    ('content="Política de privacidad de jrathleticsfit.com: la web no recoge datos personales ni usa cookies."',
     'content="Privacy policy of jrathleticsfit.com: the website does not collect personal data or use cookies."',
     f'content="Politique de confidentialité de jrathleticsfit.com{NBSP}: le site ne collecte aucune donnée personnelle et n’utilise pas de cookies."'),
    ('<h1>Política de privacidad</h1>', '<h1>Privacy policy</h1>', '<h1>Politique de confiden\u00adtialité</h1>'),  # guion opcional en móvil
    ('<p class="updated">Última actualización: octubre de 2026</p>',
     '<p class="updated">Last updated: October 2026</p>\n    ' + aviso_original_privacidad('en'),
     f'<p class="updated">Dernière mise à jour{NBSP}: octobre 2026</p>\n    ' + aviso_original_privacidad('fr')),
    ('<h2>En resumen</h2>', '<h2>In short</h2>', '<h2>En bref</h2>'),
    ('<p>Esta web no recoge datos personales, no usa cookies, no tiene formularios ni analítica y no carga scripts de terceros. Las compras y los pedidos los gestiona Amazon.</p>',
     '<p>This website does not collect personal data, does not use cookies, has no forms or analytics and does not load third-party scripts. Purchases and orders are handled by Amazon.</p>',
     '<p>Ce site ne collecte aucune donnée personnelle, n’utilise pas de cookies, ne comporte ni formulaires ni outils d’analyse et ne charge aucun script tiers. Les achats et les commandes sont gérés par Amazon.</p>'),
    ('<h2>1. Responsable</h2>', '<h2>1. Data controller</h2>', '<h2>1. Responsable du traitement</h2>'),
    ('<p>El responsable de este sitio web es el titular indicado en el <a href="../aviso-legal.html">aviso legal</a>.</p>',
     '<p>The controller of this website is the owner named in the <a href="legal-notice.html">legal notice</a>.</p>',
     '<p>Le responsable de ce site web est l’éditeur indiqué dans les <a href="mentions-legales.html">mentions légales</a>.</p>'),
    ('<h2>2. Datos que recoge esta web</h2>', '<h2>2. Data collected by this website</h2>', '<h2>2. Données collectées par ce site</h2>'),
    ('<p>Ninguno. No hay formularios, registro de usuarios, boletín ni herramientas de analítica o publicidad. Tampoco se instalan cookies ni se guarda información en tu navegador. Por eso esta web no muestra un aviso de cookies.</p>',
     '<p>None. There are no forms, no user registration, no newsletter and no analytics or advertising tools. No cookies are installed and no information is stored in your browser. That is why this website does not show a cookie notice.</p>',
     '<p>Aucune. Il n’y a ni formulaires, ni inscription d’utilisateurs, ni newsletter, ni outils d’analyse ou de publicité. Aucun cookie n’est installé et aucune information n’est enregistrée dans votre navigateur. C’est pourquoi ce site n’affiche pas de bandeau de cookies.</p>'),
    ('<h2>3. Alojamiento</h2>', '<h2>3. Hosting</h2>', '<h2>3. Hébergement</h2>'),
    ('<p>La web está alojada en GitHub Pages, un servicio de GitHub, Inc. Como cualquier servidor, el proveedor de alojamiento puede registrar datos técnicos de la conexión, como la dirección IP, por motivos de seguridad y funcionamiento del servicio. Tienes más información en la <a href="https://docs.github.com/es/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">declaración de privacidad de GitHub</a>.</p>',
     '<p>The website is hosted on GitHub Pages, a service of GitHub, Inc. Like any server, the hosting provider may log technical connection data, such as the IP address, for security reasons and to run the service. You can find more information in the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub privacy statement</a>.</p>',
     '<p>Le site est hébergé sur GitHub Pages, un service de GitHub, Inc. Comme tout serveur, l’hébergeur peut enregistrer des données techniques de connexion, comme l’adresse IP, pour des raisons de sécurité et de fonctionnement du service. Vous trouverez plus d’informations dans la <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">déclaration de confidentialité de GitHub</a> (en anglais).</p>'),
    ('<h2>4. Tipografías, imágenes y vídeos</h2>', '<h2>4. Fonts, images and videos</h2>', '<h2>4. Polices, images et vidéos</h2>'),
    ('<p>La tipografía, las imágenes y los vídeos se sirven desde este mismo dominio. Al navegar por la web no se hacen peticiones a Google Fonts ni a otros servicios externos.</p>',
     '<p>The font, images and videos are served from this same domain. Browsing the website makes no requests to Google Fonts or to other external services.</p>',
     '<p>La police, les images et les vidéos sont servies depuis ce même domaine. La navigation sur le site n’entraîne aucune requête vers Google Fonts ni vers d’autres services externes.</p>'),
    ('<h2>5. Compras en Amazon</h2>', '<h2>5. Purchases on Amazon</h2>', '<h2>5. Achats sur Amazon</h2>'),
    ('<p>Al pulsar «Comprar en Amazon» sales de esta web. La compra, el pago, el envío y las devoluciones los gestiona Amazon, que trata tus datos según su propia política de privacidad. Esta web no recibe tus datos de pago ni de envío.</p>',
     '<p>When you click “Buy on Amazon”, you leave this website. Purchase, payment, shipping and returns are handled by Amazon, which processes your data according to its own privacy policy. This website does not receive your payment or shipping details.</p>',
     f'<p>Lorsque vous cliquez sur «{NBSP}Acheter sur Amazon{NBSP}», vous quittez ce site. L’achat, le paiement, la livraison et les retours sont gérés par Amazon, qui traite vos données selon sa propre politique de confidentialité. Ce site ne reçoit ni vos données de paiement ni vos données de livraison.</p>'),
    ('<p>El enlace a Instagram te lleva a la cuenta @jr.athleticsfit. Una vez allí se aplica la política de privacidad de Instagram (Meta).</p>',
     '<p>The Instagram link takes you to the @jr.athleticsfit account. Once there, the privacy policy of Instagram (Meta) applies.</p>',
     '<p>Le lien vers Instagram vous mène au compte @jr.athleticsfit. Une fois sur place, c’est la politique de confidentialité d’Instagram (Meta) qui s’applique.</p>'),
    ('<h2>7. Tus derechos</h2>', '<h2>7. Your rights</h2>', '<h2>7. Vos droits</h2>'),
    ('<p>Como esta web no recoge datos personales, no hay datos tuyos que consultar, rectificar o suprimir. Si tienes cualquier duda, puedes escribir al email que figura en el aviso legal. También puedes presentar una reclamación ante la Agencia Española de Protección de Datos (<a href="https://www.aepd.es" rel="noopener">aepd.es</a>).</p>',
     '<p>As this website does not collect personal data, there is no data about you to access, rectify or erase. If you have any questions, you can write to the email address given in the legal notice. You can also lodge a complaint with the Spanish Data Protection Agency (<a href="https://www.aepd.es" rel="noopener">aepd.es</a>).</p>',
     '<p>Comme ce site ne collecte aucune donnée personnelle, il n’y a aucune donnée vous concernant à consulter, rectifier ou supprimer. Pour toute question, vous pouvez écrire à l’adresse e-mail indiquée dans les mentions légales. Vous pouvez également déposer une réclamation auprès de l’Agence espagnole de protection des données (<a href="https://www.aepd.es" rel="noopener">aepd.es</a>).</p>'),
    ('<h2>8. Cambios en esta política</h2>', '<h2>8. Changes to this policy</h2>', '<h2>8. Modifications de cette politique</h2>'),
    ('<p>Si en el futuro la web empezara a recoger datos o a usar cookies, esta política se actualizará antes de hacerlo.</p>',
     '<p>If the website ever starts collecting data or using cookies, this policy will be updated before it does so.</p>',
     '<p>Si, à l’avenir, le site devait commencer à collecter des données ou à utiliser des cookies, cette politique serait mise à jour au préalable.</p>'),
    ('<li><a href="../aviso-legal.html">Aviso legal</a></li>',
     '<li><a href="legal-notice.html">Legal notice</a></li>',
     '<li><a href="mentions-legales.html">Mentions légales</a></li>'),
    ('<li><a href="../privacidad.html" aria-current="page">Privacidad</a></li>',
     '<li><a href="privacy.html" aria-current="page">Privacy</a></li>',
     '<li><a href="confidentialite.html" aria-current="page">Confidentialité</a></li>'),
]

TEXTOS = {
    'index.html': COMUNES + INDEX,
    'aviso-legal.html': COMUNES + LEGALES + AVISO,
    'privacidad.html': COMUNES + LEGALES + PRIVACIDAD,
}

# Textos que son iguales en los tres idiomas (marcas, nombres propios, enlaces al
# original en español…). Todo lo demás tiene que estar traducido.
IGUALES = {
    'JR ATHLETICS', 'JR', 'Athletics', 'TX-11', '@JR.ATHLETICSFIT', '404', 'kg',
    'ES', 'EN', 'FR', 'Español', 'English', 'Français',
    'Email', 'Instagram', '6. Instagram', 'jrathleticsfit.com', 'aepd.es',
    'Aviso legal', 'Política de privacidad',
}

# Palabras que delatan un texto en español olvidado (no existen en inglés ni en francés)
DELATORAS = re.compile(r'[ñ¿¡]|\b(el|los|las|del|con|para|una|tu|tus|banco|respaldo|piernas|bandas|caja|pedido|montaje|vídeo|aquí|también|más)\b|ción\b', re.I)


# ---------------------------------------------------------------------------
# Funciones
# ---------------------------------------------------------------------------
def url_pagina(lang, pagina):
    nombre = PAGINAS[pagina][lang]
    return WEB + ('' if lang == 'es' else lang + '/') + nombre


def href_desde(lang_actual, lang_destino, pagina):
    """Ruta relativa desde la carpeta del idioma actual hasta la página en otro idioma."""
    nombre = PAGINAS[pagina][lang_destino]
    if lang_destino == lang_actual:
        return nombre or './'
    if lang_destino == 'es':
        return '../' + nombre if nombre else '../'
    return '../' + lang_destino + '/' + nombre


def selector(lang, pagina):
    portada = pagina == 'index.html'
    extra = ' data-mantener-seccion' if portada else ''
    comentario = ('la misma web en español (raíz), inglés (en/) y francés (fr/)' if portada
                  else 'esta misma página en español, inglés (en/) y francés (fr/)')
    lineas = [f'    <!-- Selector de idioma: {comentario} -->',
              f'    <nav class="lang-switch" aria-label="{ETIQUETA_SELECTOR[lang]}">']
    for destino in ('es', 'en', 'fr'):
        actual = ' aria-current="true"' if destino == lang else ''
        lineas.append(f'      <a href="{href_desde(lang, destino, pagina)}" hreflang="{destino}" lang="{destino}"{actual}{extra}>'
                      f'<span aria-hidden="true">{destino.upper()}</span><span class="sr-only">{NOMBRE_IDIOMA[destino]}</span></a>')
    lineas.append('    </nav>')
    return '\n'.join(lineas) + '\n'


def ajustar_rutas(html):
    """Añade "../" a las rutas relativas: las páginas traducidas están en una subcarpeta."""
    def rel(valor):
        if not valor or valor.startswith(('#', 'http:', 'https:', 'mailto:', '/', '.', 'data:', 'javascript:')):
            return valor
        return '../' + valor

    def atributo(m):
        return f'{m.group(1)}="{rel(m.group(2))}"'

    def srcset(m):
        partes = []
        for parte in m.group(2).split(','):
            trozos = parte.strip().split(' ', 1)
            trozos[0] = rel(trozos[0])
            partes.append(' '.join(trozos))
        return f'{m.group(1)}="{", ".join(partes)}"'

    html = re.sub(r'\b(src|href|data-src|data-src-vertical|data-loop|poster)="([^"]*)"', atributo, html)
    html = re.sub(r'\b(srcset)="([^"]*)"', srcset, html)
    return html


class Textos(HTMLParser):
    """Recoge los textos visibles y los de accesibilidad (alt, aria-label…) de una página."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.textos = []
        self.dentro = []
        self.jsonld = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        self.dentro.append((tag, d.get('type', '')))
        for clave in ('alt', 'aria-label', 'title', 'placeholder'):
            if d.get(clave):
                self.textos.append(' '.join(d[clave].split()))
        if tag == 'meta' and d.get('content'):
            nombre = d.get('name') or d.get('property') or ''
            if nombre in ('description', 'twitter:title', 'twitter:description', 'og:title', 'og:description', 'og:image:alt'):
                self.textos.append(' '.join(d['content'].split()))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.dentro.pop()

    def handle_endtag(self, tag):
        while self.dentro:
            if self.dentro.pop()[0] == tag:
                break

    def handle_data(self, data):
        etiqueta = self.dentro[-1] if self.dentro else ('', '')
        if etiqueta[0] == 'script':
            if etiqueta[1] == 'application/ld+json':
                self.jsonld.append(data)
            return
        if etiqueta[0] == 'style':
            return
        texto = ' '.join(data.split())
        if texto:
            self.textos.append(texto)


def textos_de(html):
    p = Textos()
    p.feed(html)
    textos = list(p.textos)
    for bloque in p.jsonld:
        datos = json.loads(bloque)
        for nodo in datos.get('@graph', [datos]):
            for clave in ('name', 'description'):
                if isinstance(nodo.get(clave), str):
                    textos.append(nodo[clave])
    return textos


def traducir(pagina, lang):
    origen = open(os.path.join(RAIZ, pagina), encoding='utf-8').read()
    html = ajustar_rutas(origen)
    errores = []
    columna = 1 if lang == 'en' else 2

    for fila in TEXTOS[pagina]:
        es, nuevo = fila[0], fila[columna]
        veces = fila[3] if len(fila) > 3 else 1
        encontradas = html.count(es)
        if encontradas != veces:
            errores.append(f'{pagina}: el texto aparece {encontradas} veces (se esperaban {veces}):\n      {es[:140]}')
            continue
        html = html.replace(es, nuevo)

    # Idioma del documento
    if html.count('<html lang="es">') != 1:
        errores.append(f'{pagina}: falta <html lang="es">')
    html = html.replace('<html lang="es">', f'<html lang="{lang}">', 1)

    # Dirección canónica de esta versión
    canon_es = f'<link rel="canonical" href="{url_pagina("es", pagina)}">'
    if html.count(canon_es) != 1:
        errores.append(f'{pagina}: falta la etiqueta canonical')
    html = html.replace(canon_es, f'<link rel="canonical" href="{url_pagina(lang, pagina)}">')

    # Selector de idioma
    patron = re.compile(r'    <!-- Selector de idioma:[^\n]*-->\n    <nav class="lang-switch".*?</nav>\n', re.S)
    if len(patron.findall(html)) != 1:
        errores.append(f'{pagina}: no se encuentra el selector de idioma')
    html = patron.sub(lambda m: selector(lang, pagina), html, count=1)

    # Aviso de que es un archivo generado (justo después de <!doctype html>)
    aviso = (f'<!-- Versión en {NOMBRE_EN_ESPANOL[lang]} de {pagina}, generada con herramientas/traducir.py.\n'
             f'     No la edites a mano: cambia {pagina} (español) y su traducción en el script, y vuelve a ejecutarlo. -->\n')
    html = html.replace('<!doctype html>\n', '<!doctype html>\n' + aviso, 1)

    # Comprobación: ningún texto en español sin traducir
    textos_es = set(textos_de(origen))
    for t in textos_de(html):
        if t in IGUALES or re.fullmatch(r'[\d\s·|©–\-.,:;/%&()]+', t):
            continue
        if t in textos_es:
            errores.append(f'{pagina} ({lang}): texto sin traducir: «{t[:100]}»')
        elif DELATORAS.search(t) and not any(x in t for x in ('Aviso legal', 'Política de privacidad')):
            errores.append(f'{pagina} ({lang}): parece español: «{t[:100]}»')
    return html, errores


def main():
    salida = {}
    errores = []
    for pagina in PAGINAS:
        for lang in IDIOMAS:
            html, err = traducir(pagina, lang)
            errores += err
            salida[os.path.join(lang, PAGINAS[pagina][lang] or 'index.html')] = html
    if errores:
        print('No se ha escrito nada. Revisa estos textos:\n')
        for e in errores:
            print('  -', e)
        sys.exit(1)
    for ruta, html in salida.items():
        destino = os.path.join(RAIZ, ruta)
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        with open(destino, 'w', encoding='utf-8') as f:
            f.write(html)
        print('escrito', ruta)


if __name__ == '__main__':
    main()
