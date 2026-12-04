/* =========================================================================
   JR ATHLETICS · main.js
   JavaScript puro, sin librerías ni scripts de terceros. Sin cookies.
   ========================================================================= */


/* =========================================================================
   BLOQUE DE DATOS — edita aquí y la web se actualiza sola.
   Solo datos confirmados por el fabricante. Lo que vale null NO se muestra.
   ========================================================================= */
var DATOS = {

  producto: {
    marca: 'JR ATHLETICS',
    modelo: 'TX-11',
    nombre: 'Banco de musculación regulable TX-11'
  },

  /* Cifras que aparecen en varios textos de la página (titulares, tarjetas,
     tabla). Cámbialas aquí y se actualizan en todos los sitios a la vez. */
  cifras: {
    respaldo: 7,      // posiciones del respaldo: 85°, 53°, 41°, 30°, 17°, 0° y −30° (declinado)
    predicador: 3,    // alturas del soporte predicador
    carga: 300,       // kg de CARGA ESTÁTICA (no es peso máximo de usuario)
    bandas: 4         // bandas de resistencia incluidas
  },

  /* Enlaces. La URL de Amazon está también escrita en cada botón del HTML, para
     que funcionen aunque falle el JavaScript. Si cambia, cámbiala en los dos sitios. */
  enlaces: {
    amazon: 'https://www.amazon.es/dp/B0HGLFN5TQ',   // ENLACE DE AMAZON (ficha del TX-11)
    instagram: 'https://www.instagram.com/jr.athleticsfit/',
    email: ''         // PENDIENTE: email de contacto (se muestra en Contacto al rellenarlo)
  },

  /* Tabla de especificaciones. {respaldo}, {predicador} y {carga} se sustituyen
     por las cifras de arriba. Las filas con valor null no se muestran.
     La carga estática no va en la tabla porque ya es el titular de la sección, y
     las bandas tampoco porque tienen su propia sección justo encima. */
  especificaciones: [
    { etiqueta: 'Respaldo', valor: 'Regulable en {respaldo} posiciones' },
    { etiqueta: 'Posiciones de uso', valor: 'Plano, inclinado y declinado (−30°)' },
    { etiqueta: 'Soporte predicador', valor: 'Regulable en {predicador} alturas' },
    { etiqueta: 'Extensión de piernas', valor: 'Accesorio frontal' },
    { etiqueta: 'Estructura', valor: 'Plegable' },
    { etiqueta: 'Acolchado', valor: 'Alta densidad' },
    { etiqueta: 'Rodillos y reposapiés', valor: 'Rodillos inferiores de sujeción y tubo reposapiés con empuñaduras' },
    { etiqueta: 'Soporte para mancuerna', valor: 'Con collarín de sujeción' },
    { etiqueta: 'Seguridad', valor: 'Pasadores de seguridad' },
    { etiqueta: 'Acabado', valor: 'Ribetes en cian y logo JR grabado en el respaldo' },
    // PENDIENTE: datos que aún no están confirmados (no se muestran mientras sean null)
    { etiqueta: 'Medidas', valor: null },
    { etiqueta: 'Peso del producto', valor: null },
    { etiqueta: 'Peso máximo de usuario', valor: null },
    { etiqueta: 'Garantía', valor: null }
  ],

  /* Contenido de la caja (EL PACK y la pregunta "¿Qué incluye la caja?") */
  pack: [
    'El banco TX-11 con todas sus piezas',
    '{bandas} bandas elásticas de resistencia, de la más suave a la más fuerte: amarilla (2 a 7 kg), roja (7 a 16 kg), negra (11 a 29 kg) y morada (16 a 39 kg)',
    'Bolsa de transporte de las bandas con el logo JR ATHLETICS',
    'Manual de usuario impreso en español',
    'Llave fija y toda la tornillería para el montaje'
  ],

  /* Bandas, de la más suave a la más fuerte. La resistencia está pasada a kilos
     desde las libras del fabricante (1 lb = 0,4536 kg) y redondeada al kilo:
     amarilla 5-15 lb, roja 15-35 lb, negra 25-65 lb, morada 35-85 lb.
     Si "dureza" o "resistencia" valen null, no se muestran. */
  bandas: [
    { color: 'Amarilla', muestra: '#e9b02c', dureza: 'Suave',      resistencia: '2–7 kg' },
    { color: 'Roja',     muestra: '#c8242c', dureza: 'Media',      resistencia: '7–16 kg' },
    { color: 'Negra',    muestra: '#0c0c0e', dureza: 'Fuerte',     resistencia: '11–29 kg' },
    { color: 'Morada',   muestra: '#6a3d9a', dureza: 'Muy fuerte', resistencia: '16–39 kg' }
  ],

  /* Datos aún sin confirmar. No se muestran en ninguna parte de la web.
     PENDIENTE: medidas, peso del producto, peso máximo de usuario,
     material de las bandas, precio y garantía. */
  pendientes: {
    medidas: null,
    pesoProducto: null,
    pesoMaximoUsuario: null,
    materialBandas: null,
    precio: null,
    garantia: null
  },

  /* VÍDEOS. Sube cada archivo a su carpeta con el nombre exacto y cambia aquí
     su false por true. Mientras esté en false, la web no lo pide (así no hay
     errores en la consola) y se ve la foto de portada de ese hueco. */
  videos: {
    'media/hero/hero-loop.mp4': true,                  // portada, horizontal (vídeo del banco, sin sonido)
    'media/hero/hero-loop-vertical.mp4': true,         // portada, vertical (móvil)
    'media/video/tx11-video.mp4': true,                // vídeo del banco con sonido (botón "Ver el vídeo")
    'media/video/montaje.mp4': true,                   // montaje con sonido (botón "Ver el montaje")
    'media/video/montaje-loop.mp4': true,              // montaje de fondo, sin sonido
    'media/entreno/curl-predicador.mp4': false,
    'media/entreno/press-hombros.mp4': false,
    'media/entreno/extension-piernas.mp4': false,
    'media/entreno/press-banca.mp4': false,
    'media/entreno/curl-banda.mp4': false,
    'media/entreno/remo.mp4': false
  },

  /* Vídeos que se abren en ventana, enteros y con sonido:
     - videoBanco: botón "Ver el vídeo" de la portada.
     - videoMontaje: botón "Ver el montaje" (sección Montaje, al final).
     videoYouTube (opcional): el ID de un vídeo de YouTube (lo que va tras "v=" en
     la URL) para usarlo en lugar de videoBanco. El reproductor (youtube-nocookie)
     se carga SOLO al pulsar play. Si lo usas, descomenta el párrafo de YouTube en
     privacidad.html. */
  multimedia: {
    videoBanco: 'media/video/tx11-video.mp4',
    posterBanco: 'media/video/tx11-video-poster.jpg',
    videoMontaje: 'media/video/montaje.mp4',
    posterMontaje: 'media/video/montaje-poster-1600.jpg',
    videoYouTube: ''
  },

  /* Textos que no están en el HTML porque los escribe este archivo
     (botón del menú, ventana de vídeo y carruseles del móvil). */
  interfaz: {
    abrirMenu: 'Abrir menú',
    cerrarMenu: 'Cerrar menú',
    videoBanco: 'Vídeo del TX-11',
    videoMontaje: 'Montaje del TX-11',
    carruselPosiciones: 'Posiciones del banco',
    carruselEjercicios: 'Ejercicios con el banco',
    desliza: ' (desliza para ver más)'
  }
};


/* =========================================================================
   TRADUCCIONES — la web en inglés (en/) y en francés (fr/).
   Cada idioma repite los textos de DATOS en el MISMO ORDEN (especificaciones,
   pack y bandas). Las cifras, los enlaces, los colores, los kilos y los vídeos
   salen siempre de DATOS, así que no se repiten aquí.
   Si cambias un texto en español en DATOS, cambia también su traducción aquí.
   Las filas que en DATOS valen null no se muestran en ningún idioma.
   ========================================================================= */
var TRADUCCIONES = {

  en: {
    especificaciones: [
      { etiqueta: 'Backrest', valor: 'Adjustable to {respaldo} positions' },
      { etiqueta: 'Positions of use', valor: 'Flat, incline and decline (−30°)' },
      { etiqueta: 'Preacher curl pad', valor: 'Adjustable to {predicador} heights' },
      { etiqueta: 'Leg extension', valor: 'Front attachment' },
      { etiqueta: 'Frame', valor: 'Foldable' },
      { etiqueta: 'Padding', valor: 'High density' },
      { etiqueta: 'Rollers and footrest', valor: 'Lower hold-down rollers and footrest bar with grips' },
      { etiqueta: 'Dumbbell holder', valor: 'With locking collar' },
      { etiqueta: 'Safety', valor: 'Safety pins' },
      { etiqueta: 'Finish', valor: 'Cyan piping and JR logo stamped on the backrest' },
      { etiqueta: 'Dimensions', valor: null },
      { etiqueta: 'Product weight', valor: null },
      { etiqueta: 'Maximum user weight', valor: null },
      { etiqueta: 'Warranty', valor: null }
    ],
    pack: [
      'The TX-11 bench with all its parts',
      '{bandas} resistance bands, from lightest to strongest: yellow (2 to 7 kg), red (7 to 16 kg), black (11 to 29 kg) and purple (16 to 39 kg)',
      'Carry bag for the bands with the JR ATHLETICS logo',
      'Printed user manual in Spanish',
      'Wrench and all the hardware for assembly'
    ],
    bandas: [
      { color: 'Yellow', dureza: 'Light' },
      { color: 'Red',    dureza: 'Medium' },
      { color: 'Black',  dureza: 'Heavy' },
      { color: 'Purple', dureza: 'Extra heavy' }
    ],
    interfaz: {
      abrirMenu: 'Open menu',
      cerrarMenu: 'Close menu',
      videoBanco: 'TX-11 video',
      videoMontaje: 'TX-11 assembly',
      carruselPosiciones: 'Bench positions',
      carruselEjercicios: 'Exercises with the bench',
      desliza: ' (swipe to see more)'
    }
  },

  fr: {
    especificaciones: [
      { etiqueta: 'Dossier', valor: 'Réglable sur {respaldo} positions' },
      { etiqueta: 'Positions d’utilisation', valor: 'À plat, incliné et décliné (−30°)' },
      { etiqueta: 'Pupitre à biceps', valor: 'Réglable sur {predicador} hauteurs' },
      { etiqueta: 'Extension des jambes', valor: 'Accessoire frontal' },
      { etiqueta: 'Structure', valor: 'Pliable' },
      { etiqueta: 'Rembourrage', valor: 'Haute densité' },
      { etiqueta: 'Rouleaux et repose-pieds', valor: 'Rouleaux inférieurs de maintien et barre repose-pieds avec poignées' },
      { etiqueta: 'Support pour haltère', valor: 'Avec collier de serrage' },
      { etiqueta: 'Sécurité', valor: 'Goupilles de sécurité' },
      { etiqueta: 'Finition', valor: 'Passepoils cyan et logo JR marqué sur le dossier' },
      { etiqueta: 'Dimensions', valor: null },
      { etiqueta: 'Poids du produit', valor: null },
      { etiqueta: 'Poids maximal de l’utilisateur', valor: null },
      { etiqueta: 'Garantie', valor: null }
    ],
    pack: [
      'Le banc TX-11 avec toutes ses pièces',
      '{bandas} bandes élastiques de résistance, de la plus souple à la plus forte : jaune (2 à 7 kg), rouge (7 à 16 kg), noire (11 à 29 kg) et violette (16 à 39 kg)',
      'Sac de transport pour les bandes avec le logo JR ATHLETICS',
      'Manuel d’utilisation imprimé en espagnol',
      'Clé plate et toute la visserie pour le montage'
    ],
    bandas: [
      { color: 'Jaune',    dureza: 'Légère' },
      { color: 'Rouge',    dureza: 'Moyenne' },
      { color: 'Noire',    dureza: 'Forte' },
      { color: 'Violette', dureza: 'Très forte' }
    ],
    interfaz: {
      abrirMenu: 'Ouvrir le menu',
      cerrarMenu: 'Fermer le menu',
      videoBanco: 'Vidéo du TX-11',
      videoMontaje: 'Montage du TX-11',
      carruselPosiciones: 'Positions du banc',
      carruselEjercicios: 'Exercices avec le banc',
      desliza: ' (faites glisser pour voir la suite)'
    }
  }
};


/* =========================================================================
   A partir de aquí, el funcionamiento de la web. No hace falta tocarlo.
   ========================================================================= */
(function () {
  'use strict';

  var root = document.documentElement;
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

  var reduceMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  var conn = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
  var saveData = !!(conn && (conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '')));
  // Bucles de vídeo automáticos: nunca con "reducir movimiento" ni con ahorro de datos.
  var autoplayAllowed = function () { return !reduceMotionQuery.matches && !saveData; };
  var hasIO = 'IntersectionObserver' in window;

  /* Idioma de la página (<html lang="…">): es, en o fr. En español se usan los
     textos de DATOS; en inglés y francés, los de TRADUCCIONES (con DATOS de respaldo). */
  var LANG = (root.getAttribute('lang') || 'es').slice(0, 2).toLowerCase();
  var T = (typeof TRADUCCIONES !== 'undefined' && TRADUCCIONES[LANG]) || null;
  function texto(clave) {
    return (T && T.interfaz && T.interfaz[clave]) || DATOS.interfaz[clave];
  }

  /* Carpeta raíz de la web (la de este archivo). Las páginas en inglés (en/) y en
     francés (fr/) usan los mismos vídeos y fotos de media/ que la española. */
  var RAIZ = (function () {
    var s = document.currentScript;
    return (s && s.src) ? s.src.replace(/[^\/?#]*([?#].*)?$/, '') : '';
  })();
  function ruta(path) {
    if (!path || /^([a-z]+:)?\/\//i.test(path)) return path;
    return RAIZ + String(path).replace(/^(\.\.\/)+/, '');
  }

  /* Sustituye {clave} por la cifra correspondiente de DATOS.cifras */
  function fill(text) {
    return String(text).replace(/\{(\w+)\}/g, function (m, key) {
      return Object.prototype.hasOwnProperty.call(DATOS.cifras, key) ? DATOS.cifras[key] : m;
    });
  }

  /* ---------------------------------------------------------------------
     1. Datos → página
     --------------------------------------------------------------------- */
  function applyData() {
    // Cifras dentro de los textos
    $$('[data-cifra]').forEach(function (el) {
      var v = DATOS.cifras[el.getAttribute('data-cifra')];
      if (v !== undefined && v !== null) el.textContent = v;
    });

    // Tabla de especificaciones (solo filas con dato)
    $$('[data-lista="especificaciones"]').forEach(function (tbody) {
      tbody.textContent = '';
      DATOS.especificaciones.forEach(function (row, i) {
        if (row.valor === null || row.valor === undefined || row.valor === '') return;
        var tr = document.createElement('tr');
        var th = document.createElement('th');
        var td = document.createElement('td');
        var trad = (T && T.especificaciones && T.especificaciones[i]) || {};
        th.scope = 'row';
        th.textContent = trad.etiqueta || row.etiqueta;
        td.textContent = fill(trad.valor || row.valor);
        tr.appendChild(th);
        tr.appendChild(td);
        tbody.appendChild(tr);
      });
    });

    // Contenido de la caja
    $$('[data-lista="pack"]').forEach(function (list) {
      list.textContent = '';
      DATOS.pack.forEach(function (item, i) {
        var li = document.createElement('li');
        li.textContent = fill((T && T.pack && T.pack[i]) || item);
        list.appendChild(li);
      });
    });

    // Muestras de color de las bandas
    $$('[data-lista="bandas"]').forEach(function (list) {
      list.textContent = '';
      DATOS.bandas.forEach(function (b, i) {
        var trad = (T && T.bandas && T.bandas[i]) || {};
        var li = document.createElement('li');
        li.className = 'swatch';
        var chip = document.createElement('span');
        chip.className = 'swatch-chip';
        chip.setAttribute('aria-hidden', 'true');
        chip.style.setProperty('--c', b.muestra);
        var name = document.createElement('span');
        name.className = 'swatch-name';
        name.textContent = trad.color || b.color;
        li.appendChild(chip);
        li.appendChild(name);
        if (b.resistencia) {
          var kg = document.createElement('span');
          kg.className = 'swatch-kg';
          kg.textContent = b.resistencia;
          li.appendChild(kg);
        }
        if (b.dureza) {
          var level = document.createElement('span');
          level.className = 'swatch-level';
          level.textContent = trad.dureza || b.dureza;
          li.appendChild(level);
        }
        list.appendChild(li);
      });
    });

    // Enlaces de compra: misma URL en todos, en pestaña nueva
    $$('[data-amazon]').forEach(function (a) {
      if (DATOS.enlaces.amazon) a.href = DATOS.enlaces.amazon;
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
    });

    $$('[data-instagram]').forEach(function (a) {
      if (DATOS.enlaces.instagram) a.href = DATOS.enlaces.instagram;
    });

    // Email de contacto (solo si existe)
    var email = (DATOS.enlaces.email || '').trim();
    if (email) {
      $$('[data-email-item]').forEach(function (li) { li.hidden = false; });
      $$('[data-email]').forEach(function (a) { a.href = 'mailto:' + email; });
      $$('[data-email-text]').forEach(function (s) { s.textContent = email; });
    }

    // Año del pie
    $$('[data-year]').forEach(function (s) { s.textContent = String(new Date().getFullYear()); });
  }

  /* ---------------------------------------------------------------------
     2. Cabecera: transparente sobre la portada, sólida al hacer scroll
     --------------------------------------------------------------------- */
  function header() {
    var el = $('[data-header]');
    if (!el || document.body.classList.contains('page-simple')) return;
    var ticking = false;
    var update = function () {
      el.classList.toggle('is-solid', window.scrollY > 24);
      ticking = false;
    };
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }

  /* ---------------------------------------------------------------------
     3. Menú móvil a pantalla completa (accesible)
     --------------------------------------------------------------------- */
  function menu() {
    var toggle = $('[data-menu-toggle]');
    var nav = $('[data-menu]');
    if (!toggle || !nav) return;
    var label = $('[data-menu-label]', toggle);
    var desktop = window.matchMedia('(min-width: 1200px)');   // menú en línea (styles.css)

    function setOpen(open, returnFocus) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (label) label.textContent = open ? texto('cerrarMenu') : texto('abrirMenu');
      root.classList.toggle('menu-open', open);
      if (open) {
        var first = $('a', nav);
        if (first) window.setTimeout(function () { first.focus(); }, 50);
      } else if (returnFocus) {
        toggle.focus();
      }
    }

    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true', false);
    });

    nav.addEventListener('click', function (e) {
      if (e.target.closest('a') && root.classList.contains('menu-open')) setOpen(false, false);
    });

    document.addEventListener('keydown', function (e) {
      if (!root.classList.contains('menu-open')) return;
      if (e.key === 'Escape') { setOpen(false, true); return; }
      if (e.key === 'Tab') {
        // Mantiene el foco dentro del menú abierto
        var items = [toggle].concat($$('a, button', nav));
        var firstEl = items[0];
        var lastEl = items[items.length - 1];
        if (e.shiftKey && document.activeElement === firstEl) { e.preventDefault(); lastEl.focus(); }
        else if (!e.shiftKey && document.activeElement === lastEl) { e.preventDefault(); firstEl.focus(); }
      }
    });

    var onChange = function () { if (desktop.matches) setOpen(false, false); };
    if (desktop.addEventListener) desktop.addEventListener('change', onChange);
  }

  /* ---------------------------------------------------------------------
     4. Aparición al hacer scroll
     --------------------------------------------------------------------- */
  function reveal() {
    var items = $$('.reveal');
    if (!hasIO || reduceMotionQuery.matches) {
      items.forEach(function (el) { el.classList.add('is-in'); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-in');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
    items.forEach(function (el) { io.observe(el); });
  }

  /* ---------------------------------------------------------------------
     5. Vídeos
     - Solo se cargan los marcados como disponibles en DATOS.videos; si no, se
       queda la imagen de portada (y no se pide ningún archivo que no exista).
     - Se pausan fuera de pantalla y cuando la pestaña no está visible.
     --------------------------------------------------------------------- */
  var activeVideos = [];
  var filmOpen = false;   // mientras se ve un vídeo en la ventana, los de fondo esperan

  function videoReady(path) {
    // En en/ y fr/ las rutas del HTML empiezan por "../": se comparan sin ese prefijo
    var clave = String(path || '').replace(/^(\.\.\/)+/, '');
    return !!(clave && DATOS.videos && DATOS.videos[clave] === true);
  }

  function playSafe(video) {
    var p = video.play();
    if (p && typeof p.catch === 'function') p.catch(function () {});
  }

  function watchVisibility(video, onEnter) {
    if (!hasIO) { onEnter(); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        video._inView = entry.isIntersecting;
        if (entry.isIntersecting) onEnter();
        else if (!video.paused) video.pause();
      });
    }, { threshold: 0.25 });
    io.observe(video.parentNode);
  }

  function heroVideo() {
    var video = $('[data-hero-video]');
    if (!video) return;
    if (!autoplayAllowed()) { video.remove(); return; }

    var vertical = video.getAttribute('data-src-vertical');
    var horizontal = video.getAttribute('data-src');
    var portrait = window.matchMedia('(max-aspect-ratio: 4/5)').matches;
    var queue = ((portrait && vertical) ? [vertical, horizontal] : [horizontal]).filter(videoReady);
    if (!queue.length) { video.remove(); return; }

    function tryNext() {
      var src = queue.shift();
      if (!src) { video.remove(); return; }
      video.src = src;
      video.load();
    }

    var hero = video.closest('.hero');
    video.addEventListener('error', tryNext);
    video.addEventListener('canplay', function () { if (video._inView !== false && !filmOpen) playSafe(video); });
    video.addEventListener('playing', function () {
      video.classList.add('is-playing');
      // En pantallas apaisadas el vídeo ocupa toda la portada: se oscurece el lado del texto
      if (hero) hero.classList.add('has-video');
    });
    activeVideos.push(video);
    watchVisibility(video, function () { if (video.src && video.paused) playSafe(video); });

    // Se empieza a cargar después de la imagen de portada, para no retrasarla.
    var start = function () { window.setTimeout(tryNext, 300); };
    if (document.readyState === 'complete') start();
    else window.addEventListener('load', start, { once: true });
  }

  function loops() {
    $$('video[data-loop]').forEach(function (video) {
      if (!autoplayAllowed() || !videoReady(video.getAttribute('data-loop'))) { video.remove(); return; }
      video.addEventListener('error', function () { video.remove(); });
      video.addEventListener('playing', function () { video.classList.add('is-playing'); });
      activeVideos.push(video);
      watchVisibility(video, function () {
        if (!video.getAttribute('src')) {
          video.src = video.getAttribute('data-loop');
          video.load();
        }
        if (!filmOpen) playSafe(video);
      });
    });
  }

  document.addEventListener('visibilitychange', function () {
    activeVideos.forEach(function (v) {
      if (!v.isConnected) return;
      if (document.hidden) v.pause();
      else if (v._inView && v.getAttribute('src') && !filmOpen) playSafe(v);
    });
  });

  /* Vídeos enteros y con sonido en una ventana (se cierra con Escape, con la X o
     con un clic fuera). Cada botón [data-film-open] dice qué vídeo abre:
     "banco" (portada) o "montaje" (sección Montaje). */
  function film() {
    var modal = $('[data-film-modal]');
    var player = $('[data-film-player]');
    var closeBtn = $('[data-film-close]');
    var buttons = $$('[data-film-open]');
    if (!modal || !player || !buttons.length) return;

    var m = DATOS.multimedia;
    var sources = {
      banco: { file: m.videoBanco, poster: m.posterBanco, title: texto('videoBanco'), youtube: (m.videoYouTube || '').trim() },
      montaje: { file: m.videoMontaje, poster: m.posterMontaje, title: texto('videoMontaje') }
    };
    var lastBtn = null;
    var pausedBg = [];

    // Cada botón solo aparece si su vídeo existe (YouTube o archivo marcado como disponible).
    buttons.forEach(function (btn) {
      var src = sources[btn.getAttribute('data-film-open')];
      if (!src || !(src.youtube || videoReady(src.file))) return;
      btn.hidden = false;
      btn.addEventListener('click', function () { open(src, btn); });
    });

    function open(src, btn) {
      lastBtn = btn;
      player.textContent = '';
      modal.setAttribute('aria-label', src.title);
      // Los vídeos de fondo se pausan mientras se ve este
      filmOpen = true;
      pausedBg = activeVideos.filter(function (v) { return v.isConnected && !v.paused; });
      pausedBg.forEach(function (v) { v.pause(); });

      if (src.youtube) {
        var iframe = document.createElement('iframe');
        iframe.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(src.youtube) + '?autoplay=1&rel=0&modestbranding=1&playsinline=1';
        iframe.title = src.title;
        iframe.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
        iframe.allowFullscreen = true;
        player.appendChild(iframe);
      } else {
        var v = document.createElement('video');
        v.src = ruta(src.file);
        v.controls = true;
        v.playsInline = true;
        v.preload = 'auto';
        if (src.poster) v.poster = ruta(src.poster);
        v.setAttribute('aria-label', src.title);
        player.appendChild(v);
        playSafe(v);
      }
      if (typeof modal.showModal === 'function') modal.showModal();
      else modal.setAttribute('open', '');
      if (closeBtn) closeBtn.focus();
    }

    function close() {
      if (modal.open && typeof modal.close === 'function') modal.close();
      else modal.removeAttribute('open');
    }

    modal.addEventListener('close', function () {
      player.textContent = '';   // detiene y descarga el vídeo
      filmOpen = false;
      pausedBg.forEach(function (v) { if (v._inView !== false && !document.hidden) playSafe(v); });
      pausedBg = [];
      if (lastBtn) lastBtn.focus();
    });
    if (closeBtn) closeBtn.addEventListener('click', close);
    // Clic fuera del vídeo (en el fondo oscuro)
    modal.addEventListener('click', function (e) {
      if (e.target === modal) close();
    });
  }

  /* Carruseles deslizables (móvil y tableta): se pueden recorrer con el teclado
     y tienen nombre para lectores de pantalla. En escritorio no se desplazan. */
  function scrollers() {
    var narrow = window.matchMedia('(max-width: 1023px)');
    var tracks = [
      [$('[data-versa-track]'), texto('carruselPosiciones')],
      [$('.train-track'), texto('carruselEjercicios')]
    ].filter(function (t) { return t[0]; });
    function update() {
      tracks.forEach(function (t) {
        var el = t[0];
        // Las listas (<ul>) conservan su papel de lista; el resto pasa a ser una región con nombre
        var isList = el.tagName === 'UL' || el.tagName === 'OL';
        if (narrow.matches) {
          el.setAttribute('tabindex', '0');
          if (!isList) el.setAttribute('role', 'region');
          el.setAttribute('aria-label', t[1] + texto('desliza'));
        } else {
          el.removeAttribute('tabindex');
          if (!isList) el.removeAttribute('role');
          el.removeAttribute('aria-label');
        }
      });
    }
    update();
    if (narrow.addEventListener) narrow.addEventListener('change', update);
  }

  /* ---------------------------------------------------------------------
     6. Versatilidad: selector con fundido (escritorio) / tarjetas (móvil)
     --------------------------------------------------------------------- */
  function versatility() {
    var wrap = $('[data-versa]');
    if (!wrap) return;
    var tabs = $$('[data-versa-tab]', wrap);
    var cards = $$('[data-versa-card]', wrap);
    var track = $('[data-versa-track]', wrap);
    var desktop = window.matchMedia('(min-width: 1024px)');

    function select(key) {
      tabs.forEach(function (t) {
        t.setAttribute('aria-pressed', t.getAttribute('data-versa-tab') === key ? 'true' : 'false');
      });
      cards.forEach(function (c) {
        c.classList.toggle('is-active', c.getAttribute('data-versa-card') === key);
      });
    }

    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(t.getAttribute('data-versa-tab')); });
      t.addEventListener('keydown', function (e) {
        var next = null;
        if (e.key === 'ArrowDown' || e.key === 'ArrowRight') next = tabs[(i + 1) % tabs.length];
        if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') next = tabs[(i - 1 + tabs.length) % tabs.length];
        if (next) { e.preventDefault(); next.focus(); next.click(); }
      });
    });

    // En móvil, la tarjeta visible pasa a ser la activa (por si se gira a escritorio)
    if (hasIO && track) {
      var io = new IntersectionObserver(function (entries) {
        if (desktop.matches) return;
        entries.forEach(function (entry) {
          if (entry.isIntersecting && entry.intersectionRatio > 0.6) select(entry.target.getAttribute('data-versa-card'));
        });
      }, { root: track, threshold: [0.6] });
      cards.forEach(function (c) { io.observe(c); });
    }
  }

  /* ---------------------------------------------------------------------
     7. Barra de compra en móvil: aparece tras la portada, se oculta mientras
        hay otro botón de compra en pantalla (para no duplicarlo) y en el pie.
     --------------------------------------------------------------------- */
  function buybar() {
    var bar = $('[data-buybar]');
    var hero = $('#portada');
    var footer = $('[data-footer]');
    if (!bar || !hero || !hasIO) return;
    var pastHero = false;
    var atFooter = false;
    var otherCtas = new Set();

    function update() {
      var show = pastHero && !atFooter && otherCtas.size === 0;
      bar.classList.toggle('is-visible', show);
      bar.setAttribute('aria-hidden', show ? 'false' : 'true');
      if (show) bar.removeAttribute('inert');
      else bar.setAttribute('inert', '');
    }

    new IntersectionObserver(function (entries) {
      var e = entries[0];
      pastHero = !e.isIntersecting && e.boundingClientRect.top < 0;
      update();
    }).observe(hero);

    if (footer) {
      new IntersectionObserver(function (entries) {
        atFooter = entries[0].isIntersecting;
        update();
      }).observe(footer);
    }

    // Botones de compra de la propia página (portada, TX-11 y llamada final)
    // (el margen superior descuenta la cabecera fija: un botón tapado por ella no cuenta)
    var ctaIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) otherCtas.add(e.target); else otherCtas.delete(e.target);
      });
      update();
    }, { rootMargin: '-64px 0px 0px 0px' });
    $$('main .btn[data-amazon]').forEach(function (a) { ctaIO.observe(a); });
  }

  /* ---------------------------------------------------------------------
     8. Selector de idioma (ES · EN · FR): en la página principal se mantiene la
        sección en la que estabas (#pack, #montaje…), que es la misma en los tres.
     --------------------------------------------------------------------- */
  function languages() {
    $$('a[data-mantener-seccion]').forEach(function (a) {
      a.addEventListener('click', function () {
        if (location.hash.length > 1) a.href = a.getAttribute('href').split('#')[0] + location.hash;
      });
    });
  }

  /* --------------------------------------------------------------------- */
  function init() {
    applyData();
    languages();
    header();
    menu();
    reveal();
    heroVideo();
    loops();
    film();
    scrollers();
    versatility();
    buybar();
    window.JR_LISTO = true;
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
