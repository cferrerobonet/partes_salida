# Arquitectura

## 1. Vista general

App de escritorio monolítica en **Python 3.11 + PyQt6**, sin servidor. Tres capas con dependencias hacia abajo:

```mermaid
flowchart TB
  subgraph UI["Interfaz (src/partes_salida/ui)"]
    V[ventana.py<br>buscar · ficha · emitir] --- AJ[ajustes.py<br>8 apartados]
    SG[seguimiento.py<br>historial · recurrentes] --- L[listado.py · envios.py]
    RG[registro.py<br>registro de partes]
    D[dialogos.py<br>fotos dudosas · actualización]
    C[componentes.py · estilo.py]
  end
  subgraph APP["Aplicación"]
    APPPY[app.py<br>arranque · instancia única · bandeja] --> CTX[contexto.py<br>estado compartido]
    IMP[impresion.py] --> P[parte.py<br>dibujo DIN-A6 en mm]
  end
  subgraph DOM["Dominio y servicios (sin Qt salvo parte.py)"]
    M[modelo.py] --- B[busqueda.py]
    IE[importar_excel.py] --- IF[importar_fotos.py]
    AL[almacen.py] --> CI[cifrado.py]
    SE[seguimiento.py] --> AL
    RE[registro.py] --> SE
    F[firma.py] --- CO[correo.py] --- AJS[ajustes.py] --- ACT[actualizaciones.py]
    VU[vuelta.py] --> CO
  end
  UI --> APP --> DOM
```

- **Dominio puro** (`modelo`, `busqueda`, `importar_*`, `cifrado`, `almacen`, `seguimiento`, `registro`, `firma`, `correo`, `vuelta`, `ajustes`, `fechas`): sin Qt, probado con pytest sin pantalla.
- **`parte.py`** usa QtGui (QPainter) porque el mismo dibujo sirve para pantalla e impresora.
- **`contexto.py`** reúne el estado compartido (ajustes, claves, padrón, buscador, historial y recurrentes, caché de miniaturas) y emite `padron_cambiado`, `ajustes_cambiados` y `seguimiento_cambiado`; la UI se suscribe.

## 2. Módulos

| Módulo | Responsabilidad | Notas |
| --- | --- | --- |
| `app.py` | `main()`: registro, `QApplication`, instancia única (`QLocalServer`), icono de bandeja, prueba de arranque de la CI, aviso de actualización | Entrada: `src/main.py` |
| `rutas.py` | Carpeta de datos por sistema; recursos dentro del paquete o de la app congelada | `PARTES_SALIDA_DATOS` la cambia (tests) |
| `modelo.py` | `Alumno`, `Tutor`, etapa y curso desde CLASE, claves de nombre sin tildes | Dataclasses serializables |
| `importar_excel.py` | `.xls` (xlrd) y `.xlsx` (openpyxl) → `ResultadoExcel`; solo `COLUMNAS` | Cabeceras normalizadas sin tildes |
| `importar_fotos.py` | ZIP en memoria → JPEG 360×480 → `Almacen`; emparejado exacto y parecido (RapidFuzz) | Progreso por callback |
| `cifrado.py` | AES-256-GCM con clave en el llavero (`keyring`); secretos | Sin llavero: archivo local con aviso |
| `almacen.py` | `alumnado.bin`, `seguimiento.bin` y `fotos/<hmac>.bin` cifrados; escritura atómica | `DatosIlegibles` si la clave cambió |
| `seguimiento.py` | Historial de salidas (`Salida`, con el nombre y el grupo del alumno al emitirla) y partes recurrentes (`Recurrencia`) por alumno; partes del día por etapas visibles; bajas: se quedan sus partes hasta el fin de curso (`conservar_solo`, `caducar_bajas`); informe A4 en HTML | Sin Qt |
| `registro.py` | Registro de partes: vista sobre el historial de todos los alumnos por día, semana, mes o entre fechas (`Periodo`), filtros (`Filtro`), resumen (`resumir`) e informe A4 en HTML | Sin Qt; no guarda nada |
| `busqueda.py` | Prefijos sin tildes en cualquier orden; si no hay, tolerancia a erratas | Filtros de etapa, clase y etapas visibles |
| `firma.py` | Contenido del QR firmado Ed25519 y verificación; `URL_VIGILANTE` | Contrato con la app del vigilante |
| `parte.py` | `dibujar_parte(painter, px_por_mm, …)`; `imagen_parte()` para la vista previa | Textos que se ajustan solos |
| `impresion.py` | `QPrinter` A6, directa o con diálogo; varios partes en un trabajo (uno por hoja); el parte en PNG y PDF para el correo; documento A4 (historial); parte de prueba | |
| `correo.py` | Mensajes a la familia y al alumno (HTML + texto, logos y parte `cid:`, PDF adjunto, «Responder a» y Message-ID propio); jefatura de cada alumno; envío SMTP (STARTTLS o SSL) | Siempre en un hilo |
| `vuelta.py` | Lo que vuelve al buzón por IMAP: rebotes (informes de entrega) y mensajes de las familias; reenvío a jefatura; marca lo tratado en el servidor | Sin Qt; en un hilo |
| `ajustes.py` | `Ajustes` (JSON), imágenes propias, exportar e importar | Sin datos ni contraseñas |
| `actualizaciones.py` | Última versión en GitHub (API y plan B por la web), descarga solo desde GitHub, con timeout y sha256 contra el `digest` del asset | Igual que Guardias |
| `actualizar_mac.py` | macOS: monta el DMG y lanza un script que, cerrada la app, la sustituye en su carpeta (con `ditto`, sin dejar dos copias y restaurando la vieja si falla); si no se puede, abre el DMG | Mismo archivo en Guardias y el Asistente |
| `sistema.py` | Registro rotatorio + faulthandler; arranque con la sesión (LaunchAgent / clave Run) | |
| `ui/estilo.py` | Tokens claro y oscuro, hoja de estilos, tipografías, iconos dibujados | Fuente de verdad visual |
| `ui/ventana.py` | Ventana principal: lista con delegado, ficha con seguimiento, vista previa, entrega y `emitir_partes()` (uno o un lote) | |
| `ui/seguimiento.py` | Diálogos de historial, parte recurrente (rejilla semanal) y partes recurrentes del día | |
| `ui/registro.py` | Ventana «Registro de partes»: chips de periodo y flechas, tarjetas de resumen, filtros, `TablaPaginada`, A4 e historial del alumno | |
| `ui/listado.py` | `TablaPaginada`: buscador, páginas, orden y fila resaltada (patrón de Web Pedidos); filtros propios de la ventana que «Limpiar filtros» también quita | |
| `ui/envios.py` | Envío de los correos de uno o varios partes en un hilo y su estado (con los Message-ID) en el historial | |
| `ui/vuelta.py` | Revisión del buzón cada 5 minutos en una `Tarea`: rebotes al historial con aviso, recuento de reenvíos | Solo con servidor IMAP |
| `ui/ajustes.py` | Ventana de Ajustes; importaciones en `Tarea` (QThread) | |
| `ui/ayuda.py` | Textos y diálogo de ayuda de la importación (Excel de Educamos y ZIP de fotos) | Cambiar aquí los pasos si Educamos cambia de menú |
| `ui/presentacion.py` | Presentación al abrir con el progreso real (`Contexto(avance=…)`) y «Acerca de» | Dibujada a mano (QPainter) |
| `ui/dialogos.py` | Fotos por confirmar; diálogo de actualización y descarga | El aviso se ancla en la barra de la ventana |

## 3. Flujos

### Emitir un parte

```mermaid
sequenceDiagram
  actor J as Jefatura
  participant V as VentanaPrincipal
  participant F as Firmante
  participant I as impresion
  participant T as Tarea (hilo)
  participant S as SMTP
  J->>V: escribe «belt» · Intro
  V->>V: Buscador.buscar() → ficha y vista previa
  J->>V: ⌘P
  V->>F: contenido_qr(id, salida, expedido)
  V->>I: imprimir(DatosParte)
  I-->>V: True (o False si cancela)
  alt hay familiares marcados
    V->>T: enviar(construir_mensaje())
    T->>S: STARTTLS + login + envío
    T-->>V: terminado / fallo (aviso con teléfonos)
  end
```

### Emitir partes recurrentes

`DialogoRecurrentes` → `Seguimiento.partes_del_dia(hoy, padrón, etapas visibles)` → `VentanaPrincipal.emitir_partes([...])`: los de papel van juntos a `imprimir_varios` (un trabajo, `newPage()` entre partes); si se cancela, nada más. Después, cada parte se apunta (`Seguimiento.registrar`), se dibuja en PNG y PDF (`parte_adjunto`, en el hilo de la interfaz) y sus correos van en un `Envios` (hilo), que marca «enviado» o «no enviado» en el historial.

### Importar

`ZonaSoltar` → `Tarea(importar_excel | importar_fotos)` → `Contexto.nuevo_padron()` / `fotos_cambiadas()` → señales → la ventana recarga etapas, cursos, lista y recuento. `nuevo_padron` pasa a `Seguimiento.conservar_solo` el padrón que se va, para sellar el nombre y el grupo en los partes de las bajas; al abrir la app, `Contexto` llama a `caducar_bajas` (ADR-024).

## 4. Almacenamiento en el equipo

```
<carpeta de datos>/                 macOS: ~/Library/Application Support/PartesSalida
├── alumnado.bin                    Windows: %APPDATA%\PartesSalida
├── seguimiento.bin                 historial, recurrentes y marcas y correos puestos en este equipo
├── fotos/<hmac del id>.bin
├── ajustes.json                    sin datos personales ni contraseñas
├── imagenes/{logo_izquierdo,logo_derecho,sello,firma}.png
└── logs/app_AAAAMMDD.log · faulthandler.log
Llavero del sistema (servicio «PartesSalida»): clave-datos · clave-firma · smtp:<usuario>
```

Formato de cada `.bin`: `PS1` + nonce (12 bytes) + AES-GCM(datos) con datos asociados (`alumnado`, `seguimiento` o `foto:<id>`), que impiden intercambiar archivos.

## 5. Hilos

La interfaz nunca espera a la red ni al disco largo: importar, enviar correo y revisar el buzón van en `componentes.Tarea` (`QThread`) con señales `progreso`, `terminado` y `fallo`; la ventana guarda la referencia hasta que termina. La comprobación de actualizaciones usa un hilo de Python y vuelve a la interfaz por una señal (`dialogos._Puente`).

## 6. Cómo extender

| Quiero… | Dónde |
| --- | --- |
| Leer otra columna del Excel | `importar_excel.COLUMNAS` + campo en `Alumno` + ADR + [SEGURIDAD_Y_DATOS.md](SEGURIDAD_Y_DATOS.md) |
| Cambiar la maquetación del parte | Las maquetas `HORIZONTAL` y `VERTICAL` de `parte.py` (posiciones en mm; `dibujar_parte` no tiene coordenadas) + `make capturas` + parte de prueba impreso |
| Un ajuste nuevo | campo en `ajustes.Ajustes` (con valor por defecto: los JSON antiguos siguen valiendo) + control en `ui/ajustes.py` |
| Otra etapa | `modelo.ETAPAS`, `ORDEN_ETAPAS`, `ETAPA_CORTA` |
| Cambiar el QR | `firma.py` + `vigilante/verificador.js` + `vigilante/ESPECIFICACION_QR.md` + `make vectores` + versión mayor |
| Guardar otro dato de cada salida | campo en `seguimiento.Salida` (con valor por defecto: los archivos antiguos siguen valiendo; una versión anterior ya no abre los nuevos) + `informe_html` + columna en `DialogoHistorial` y, si va al registro, `registro.Fila`, `informe_registro_html` y columna en `DialogoRegistro` |

## 7. Pruebas

`tests/` con pytest: dominio sin pantalla, interfaz con pytest-qt (`QT_QPA_PLATFORM=offscreen`), correo y app del vigilante en Chromium con Playwright y datos reales solo en local (`-m datos_reales`). Datos ficticios en `tests/ficticios.py`. La CI (`comprobar.yml`) pasa todo en cada push; `compilar.yml` además arranca la app compilada en Windows y macOS, y `vigilante.yml` vuelve a probar la web del vigilante antes de publicarla.

## 8. App del vigilante (`vigilante/`)

Web estática instalable (PWA), sin servidor propio: GitHub Pages la sirve por HTTPS y el móvil la guarda entera (`sw.js`) para funcionar sin conexión. Sin dependencias de compilación: HTML, CSS y módulos JavaScript tal cual, más dos librerías de terceros en `vendor/`.

| Pieza | Responsabilidad |
| --- | --- |
| `verificador.js` | `claveDeQr` (alta `PSK1`), `verificar` (formato, equipo, firma), `veredicto` con `ahoraEnMadrid`. Firma con el Ed25519 de WebCrypto y, si el navegador no lo tiene, `vendor/noble-ed25519.js` |
| `app.js` | Pantalla, equipos de confianza en `localStorage` (solo los QR `PSK1`: claves públicas y nombres), escáner (`BarcodeDetector` o `vendor/jsQR.js`), pantalla encendida (Wake Lock) y recarga al actualizarse |
| `sw.js` | Guarda todo al instalarse; primero la copia guardada; cada versión, una caché nueva |
| `scripts/web_vigilante.py` | Monta lo que se publica: la app, las fuentes de `recursos/fuentes`, los iconos de `imagenes/vigilante-*.png` y la versión en `app.js` y `sw.js` |

El contrato con `firma.py` son `ESPECIFICACION_QR.md` y `vectores_qr.json`; `tests/test_vigilante.py` los pasa en Chromium con los dos motores de firma.
