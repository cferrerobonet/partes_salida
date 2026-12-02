---
name: Partes de salida
description: Herramienta de escritorio de Jefatura de Estudios para imprimir el pase de salida DIN-A6; tres zonas, tokens verde EPLA y dorado, claro y oscuro.
colors:
  accent: "#2c7a3a"
  accent_soft: "#e2f0e3"
  gold: "#b97a12"
  gold_soft: "#fbf0d9"
  bg: "#f3f5f1"
  surface: "#ffffff"
  surface2: "#eef2ec"
  line: "#d9e0d5"
  fg: "#1d2a20"
  muted: "#5d6b60"
  warn: "#9a5b00"
  danger: "#a32d2d"
  tinta_parte: "#1b1f1c"
typography:
  display: { fontFamily: "Barlow Condensed", weights: [600, 700, 800] }
  body: { fontFamily: "Barlow", weights: [400, 500, 600, 700] }
  mono: { fontFamily: "JetBrains Mono", use: "NIA y teléfonos" }
---

# Design System: Partes de salida

Fuente de verdad del código: `src/partes_salida/ui/estilo.py` (tokens `CLARO` y `OSCURO`, hoja de estilos) y `src/partes_salida/parte.py` (parte impreso). Maqueta aprobada por CarlosFB el 2026-10-08; capturas vigentes en `docs/capturas/` (`make capturas`).

## Overview

**Creative North Star: «La ventanilla de jefatura».** Una herramienta de mostrador: se usa decenas de veces al día, con un alumno delante y prisa. Todo lo necesario está a la vista y en el orden en que se hace: buscar → comprobar → imprimir.

### Named Rules

- **The Three Zones Rule.** Ventana principal en tres columnas fijas: buscar (300 px) · alumno y familia (flexible) · hora, vista previa e imprimir (340 px). El botón de imprimir está siempre en el mismo sitio, abajo a la derecha.
- **The Just Enough Fields Rule.** Solo los campos que pide el flujo. Un campo nuevo necesita un motivo de uso real (se quitó «motivo» de la maqueta por esta regla).
- **The Token Rule.** Todo color de la interfaz sale de `T[...]`; nada de hexadecimales sueltos en widgets.
- **The Paper Rule.** El parte impreso y el correo no siguen el tema: tinta oscura sobre blanco siempre.
- **The What-You-See Rule.** La vista previa es el mismo dibujo que va a la impresora (`parte.dibujar_parte`), también en blanco y negro. En papel, el parte se reduce en proporción al área imprimible de la impresora (`impresion.area_imprimible`), centrado, y el tamaño de Ajustes → Impresión lo amplía o reduce sobre eso (solo en papel; la vista previa no cambia).

## Colors

| Token | Claro | Oscuro | Uso |
| --- | --- | --- | --- |
| `accent` | `#2c7a3a` | `#5fbf6e` | Verde EPLA: acción principal, selección, cifrado activo |
| `accent_soft` | `#e2f0e3` | `#1f3524` | Fila elegida, fondo de iconos |
| `gold` / `gold_soft` | `#b97a12` / `#fbf0d9` | `#e3a94a` / `#3a2e17` | Etiqueta de etapa |
| `bg` · `surface` · `surface2` | `#f3f5f1` · `#ffffff` · `#eef2ec` | `#121713` · `#1a211c` · `#222b24` | Campos · lienzo · barra y menú lateral |
| `line` | `#d9e0d5` | `#323d35` | Bordes y separadores |
| `fg` · `muted` | `#1d2a20` · `#5d6b60` | `#e4ebe5` · `#9aa89d` | Texto · secundario |
| `warn` / `warn_soft` | `#9a5b00` / `#fff3dc` | `#f0b45a` / `#3a2c14` | Avisos (mayor de edad, pendiente) |
| `danger` | `#a32d2d` | `#f08a8a` | Acciones destructivas |

Los neutros tiran ligeramente al verde para casar con el acento. El tema se elige según el sistema.

## Typography

| Rol | Familia | Tamaño | Dónde |
| --- | --- | --- | --- |
| Nombre del alumno | Barlow Condensed Bold | 30 px | Ficha |
| Títulos | Barlow Condensed Bold | 19–26 px | «Contactos», apartados de Ajustes, estado vacío |
| Hora de salida | Barlow Condensed Bold | 40 px | Campo de hora |
| Fecha de salida | Barlow Condensed Bold | 26 px | Campo de fecha («mar 03/11/2026») |
| Cuerpo | Barlow | 14 px (13 secundario, 12 pequeño) | Todo lo demás |
| Etiquetas | Barlow Bold, mayúsculas, espaciado 0,9 px | 12 px | «FECHA Y HORA DE SALIDA», «VISTA PREVIA» |
| Datos | JetBrains Mono | 14 px | NIA y teléfonos |

Las tres familias (OFL) van dentro de la app: `src/partes_salida/recursos/fuentes/`.

## Layout

- Pantalla completa al mostrarse (como Programaciones; mínimo 980 × 620). Barra superior: título, nombre del equipo, «Datos cifrados» y recuento, botón Ajustes, «Ventana» / «Pantalla completa» (⌃⌘F en macOS, F11 en Windows: sale a una ventana que cambia de tamaño y vuelve) y «Cerrar» en rojo (`salir`), que oculta la ventana.
- Columnas laterales de 300 y 340 px; con pantalla de sobra crecen a partes iguales hasta 360 y 400 sin dejar la ficha por debajo de 1040.
- Columna izquierda: buscador con lupa · botones de etapa (se parten en filas) · curso + Limpiar · recuento · lista (filas de 58 px con miniatura 36×46).
- Centro: foto 104×132 · nombre en dos líneas · etiquetas etapa y curso · NIA y edad · caja «Contactos» (familiar, teléfono, Copiar y casilla de aviso, y, con dos familiares, debajo del aviso, la casilla «Patria potestad exclusiva»: el otro sale en gris y con su aviso bloqueado; el alumno siempre, con su móvil si lo tiene y su correo debajo; teléfono de emergencia). Tras cada correo, «Ha rebotado» (ámbar) si un parte a esa dirección ha vuelto, «Corregido aquí» (etiqueta gris) si se cambió en este equipo, y a la derecha el botón pequeño «Corregir» o «Añadir».
- Derecha: «FECHA Y HORA DE SALIDA» · fecha con calendario desplegable + «Hoy» · hora + «Ahora» · aviso de hora pasada o de parte para otro día (en ámbar) · ESO y Grado Básico: «SALE DEL CENTRO» con dos chips «Acompañado» / «Solo» (en femenino si es alumna; Grado Básico, «Solo» de serie) y, en ESO, si «Solo» no tiene autorización, el aviso en ámbar con «Autorizar» · vista previa con sombra (máx. 320 px de alto) · hueco flexible · «ENTREGA DEL PARTE» con dos chips «En papel» / «Por correo al alumno» y el correo del alumno debajo · «Imprimir parte ⌘P» o «Enviar parte ⌘P» (verde, 18 px) · resumen.
- Centro, bajo «Contactos»: caja de seguimiento con las filas «Historial» (n salidas · última), «Parte recurrente» (días y horas · entrega) y, en ESO, «Salir solo» («Autorizado por la familia hasta el 31/08/aaaa» o «Sin autorización de la familia»), cada una con su botón pequeño.
- Barra superior: «Partes recurrentes · N hoy» a la izquierda del aviso de actualización; verde (`primario`) mientras quede alguno por emitir hoy, blanco si no; oculto si no hay recurrentes. A su derecha, «Registro» (pequeño, blanco), visible con datos importados.
- Ajustes: 980 × 640, menú lateral de 220 px, filas «etiqueta (190 px) | control» con ayuda en gris debajo.

## Ventanas de seguimiento

- **Historial** (900 × 580): nombre en Barlow Condensed 22 px, curso y recuento, `TablaPaginada` y abajo «Vaciar historial…» (peligro) a la izquierda, «Imprimir…» y «Cerrar» (verde) a la derecha.
- **Parte recurrente**: rejilla de la semana en una caja: cinco chips de día (marcado = verde) y debajo la hora de cada uno en Barlow Condensed 22 px (desactivada si el día no está marcado); «Misma hora para todos los días marcados»; motivo; entrega con los mismos chips que la ventana; casilla de aviso a la familia; «Quitar parte recurrente» (peligro) · «Cancelar» · «Guardar» (verde).
- **Partes recurrentes** (940 × 600): pestañas «Hoy · N pendientes» (fecha en etiqueta, tabla con casilla, hora en negrita, alumno, curso, entrega, familia y estado; botón grande verde «Imprimir N (uno por hoja) y enviar M por correo») y «Todos · N» (`TablaPaginada` con editar y quitar).
- **Registro de partes** (1120 × 760, mínimo 980 × 620): título «Registro de partes» en Barlow Condensed 22 px y, a la derecha, los chips de periodo «Hoy» · «Esta semana» · «Este mes» · «Entre fechas» (el elegido, verde). Debajo, ◀ ▶ (40 px) y el título del periodo en Barlow Condensed 19 px; con «Entre fechas», «Desde» y «Hasta» a la derecha, sin cambiar la altura de la fila. Cuatro tarjetas de resumen (`rol="dato"`, 128 px de alto): «Total del periodo» (o «Total con los filtros») con la cifra en Barlow Condensed 40 px, el detalle en pequeño y los rebotados en ámbar (`warn`); «Por día» (o «Por semana») con barras verdes (`accent`), la cifra encima (en todas si son 7 o menos; si no, en la mayor) y el día debajo en `muted`, y la descripción de cada barra al pasar el ratón; «Por grupo» y «Alumnos con más salidas», cuatro filas con la cifra en negrita a la derecha y «y N más». Fila de desplegables (etapa, grupo, entrega, recurrente, correo), `TablaPaginada` y abajo una nota en pequeño, «Imprimir…» y «Cerrar» (verde).
- **Listados que crecen** (`ui/listado.py`): buscador con lupa, «Por página» 5/10/15/20/50 (10), «Limpiar filtros»; cabeceras ordenables con indicador; filas de 30 px; fila nueva con fondo `accent_soft` y negrita; pie «Mostrando 1–10 de N» y chips «« ‹ 1 2 3 4 5 › »» (los extremos se desactivan, no desaparecen; con una sola página no hay pie de páginas).

## Elevation & Shapes

Radios: 7–8 px campos y botones, 10 px cajas, 13 px chips, 12 px lienzos. Única sombra: la vista previa del parte (papel sobre la mesa). Bordes de 1 px `line`; zonas de soltar con borde discontinuo.

## Components

- **Botones**: principal verde (`primario`), secundario blanco con borde, pequeño (`pequeno`), peligro en rojo. Chips de etapa redondeados; el elegido, verde.
- **Estados vacíos**: «Empieza importando los datos» (con botón) y «Busca un alumno».
- **Avisos**: banda flotante oscura abajo para confirmaciones (se va sola); diálogo solo para errores que exigen hacer algo (llamar a la familia).
- **Zona de soltar**: icono, título, explicación y botón; acepta arrastrar archivos.
- **Cifras**: tarjetas con número en Barlow Condensed (alumnos, con foto, por confirmar, sobrantes; en el registro, las tarjetas de resumen).
- **Chips de periodo**: los mismos chips de etapa, en grupo exclusivo (uno elegido siempre), para escoger un periodo.

## Presentación y «Acerca de»

Tarjeta de 588 × 348 px con esquinas de 18 px y sombra suave, igual en claro y oscuro. Banda superior (200 px) en degradado verde EPLA (`#1c5226` → `#2c7a3a`) con el engranaje del escudo en filigrana y filete dorado; escudo en medallón blanco; «JEFATURA DE ESTUDIOS · EPLA» (13 px, espaciado), título en Barlow Condensed ExtraBold 46 px, lema y pastilla de versión. Debajo, el paso de carga (15 px semibold) y la barra dorada de 6 px; pie con el centro, la autoría y el logo de Colegios Amigó. Código: `ui/presentacion.py`; captura: `docs/capturas/0-presentacion.png`.

## Aviso de actualización

Botón dorado (`gold`, texto blanco) «↑ Actualizar a X.Y.Z» en la barra superior, a la izquierda de Ajustes; diálogo con círculo dorado, título condensado, novedades en Markdown y «Actualizar ahora» como botón principal.

## Parte impreso (DIN-A6 horizontal, 148 × 105 mm, por defecto)

| Elemento | Posición (mm) | Estilo |
| --- | --- | --- |
| Marco | 4 de margen, radio 1,5 | 0,35 mm |
| Logo izquierdo / derecho | (7, 6.5) 19×19 · (111, 7.5) 30×16 | proporción respetada |
| Título | centrado 29–109, y 8.5 | Barlow Condensed ExtraBold 7,4 mm, encoge si no cabe |
| Foto | (7, 29) 25×32 | recorte centrado, borde 0,3 |
| Etapa · curso | fila (36, 29) a (141, 37) | etiquetas 2,3 mm; valores 3,8 mm |
| Alumno/a · NIA | x 36, y 38.6–60.5, 44 de ancho | nombre condensado 5,6 mm, dos líneas (encoge si no cabe) |
| Fecha y hora de salida | caja (82, 38.5) 59×22.5 | rótulo «FECHA Y HORA DE SALIDA»; fecha (dd/mm/aaaa) a la izquierda y hora a la derecha, las dos en 8 mm ExtraBold, con una raya fina en medio |
| Texto | (7, 64.5) 134 de ancho | 3,15 mm, dos líneas, hora en negrita, género según SEXO |
| QR | (7, 77) 20×20 | Ed25519, corrección M |
| Sale solo / sola | (30, 77.6) 30×5; vertical (30, 117.4) 30×4.4 | solo ESO y Grado Básico si sale solo: rectángulo de tinta, radio 1, texto blanco Barlow Condensed ExtraBold; acompañado no imprime nada |
| Lugar y fecha · expedición | (30, 83.5) | 3,1 mm negrita · 2,7 mm |
| Sello / firma | (117, 70) 25×25 · (110, 78) 27×15 | sin fondo blanco, superpuestos |
| Cargo | alineado a la derecha, y 95.8 | 2,4 mm cursiva |

### Parte vertical (105 × 148 mm)

Mismo contenido y tipografía; el recuadro de fecha y hora es el mismo que en horizontal, más grande (CarlosFB, 2026-10-23). Logos arriba (escudo 17 × 17 a la izquierda, Colegios Amigó 28 × 13 a la derecha), título a todo el ancho (6,6 mm) en y 27, foto 26 × 33 a la izquierda con etapa, curso, alumno/a y NIA apilados a su derecha, **franja de la fecha y la hora** a todo el ancho (91 × 22: fecha a la izquierda y hora a la derecha, las dos de 11,5 mm), texto de 2,8 mm, y pie con QR, lugar y fecha (en dos líneas) y sello y firma a la derecha. Las dos maquetas están en `parte.py` (`HORIZONTAL`, `VERTICAL`) y un test comprueba que todo cabe dentro del marco. Capturas: `docs/capturas/parte-horizontal.png` y `parte-vertical.png`.

## Correo a la familia y al alumno

Al alumno: «Hola, Nombre:», el texto en segunda persona y el parte como imagen a todo el ancho (borde `line`, radio 6) antes de la caja de contactos; el parte va también en PDF adjunto. A la familia, lo mismo con su texto. Probado en Chromium a 380 px con el parte real (`test_correo_del_alumno_con_su_parte_se_ve_en_el_movil`).

600 px de ancho, cabecera blanca con los dos logos y filete verde de 4 px, cuerpo en Arial 15 px, tabla curso/hora, caja verde claro con los contactos de jefatura y pie gris con el aviso de buzón sin respuesta y RGPD. Probado en Chromium a 700 y 380 px (`tests/test_correo_navegador.py`).

## App del vigilante (web, móvil en vertical)

Mismo patrón que tenía la app Android, con los tokens y las letras de la app de escritorio (`vigilante/estilos.css`; oscuro según el sistema, salvo la tarjeta). Una columna de 20 px de margen, máx. 560 px:

- Cabecera: «Vigilante EPLA» (Barlow Condensed Bold 28 px) y, a la derecha, «N equipos» o «sin equipos» en `muted`. Sin equipos, debajo, el aviso en `warn` de cómo dar de alta el primero.
- **Tarjeta del resultado** (ocupa el resto, radio 16, texto blanco siempre): símbolo de 72 px, título condensado de 34 px y líneas de 18 px. Verde `accent` ✓ «PUEDE SALIR»; ámbar `warn` ⏱ «TODAVÍA NO»; rojo `danger` ✕ «OTRO DÍA» y «NO VALE»; gris `muted` ⌁ «Listo» al abrir. El móvil vibra corto si vale y doble si no.
- ESO y Grado Básico, bajo «PUEDE SALIR» o «TODAVÍA NO»: banda **«SALE SOLO / SALE SOLA»** blanca y maciza con texto morado `#5b2a9e` (color que no usa ningún veredicto), Barlow Condensed 46 px e icono de una persona, y dos toques cortos de vibración; **«ACOMPAÑADO / ACOMPAÑADA»** con borde blanco de 2 px, 26 px e icono de dos personas.
- «Escanear parte» (verde, 72 px de alto, 22 px negrita) y debajo «Equipos de confianza» (secundario, borde `line`).
- Equipos de confianza: diálogo con la ayuda, la lista (nombre en negrita, «Clave XXXXXXXX» en JetBrains Mono, «Quitar» en rojo), la versión y «Cerrar» · «Dar de alta».
- Escáner a pantalla completa: vídeo de la cámara, marco blanco cuadrado con el resto oscurecido, instrucción arriba («Apunta al QR del parte» o «… de Ajustes → QR y verificación») y abajo «Linterna» (si el móvil la tiene) y «Cancelar».
- Icono: QR blanco con un sello dorado ✓ sobre el verde EPLA (`vigilante/icono.svg`; PNG en `imagenes/vigilante-*.png`). Capturas: `test-results/vigilante-*.png` (`tests/test_vigilante.py`).

## Do's and Don'ts

**Do:** leer este documento antes de tocar una pantalla · regenerar `docs/capturas/` tras un cambio visible · imprimir un parte de prueba tras tocar `parte.py` · mantener el flujo con teclado.

**Don't:** añadir campos «por si acaso» · usar colores fuera de los tokens · mostrar teléfonos en el parte · poner diálogos de confirmación en el camino de imprimir.
