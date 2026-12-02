# Historial de versiones

Formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [SemVer](https://semver.org/lang/es/). La entrada de cada versión es también la nota de su release en GitHub. Lo más reciente arriba.

## [2.4.0] - 2026-12-02

### Añadido

- **Registro de partes.** Botón «Registro» en la barra: los partes emitidos en este equipo por día, semana, mes o entre fechas, con flechas para ir al periodo anterior o siguiente. Arriba, el total (con los alumnos, cuántos en papel y por correo, y los correos rebotados), las barras por día, los grupos y los alumnos con más salidas. Debajo, filtros de etapa, grupo, entrega, recurrente y estado del correo, y la tabla con buscador. Con filtros o búsqueda, el resumen pasa a «Total con los filtros». «Imprimir…» saca lo que se ve en A4, por la impresora o a PDF. Doble clic en un parte abre el historial de su alumno.
- Cada parte guarda el nombre y el grupo del alumno al emitirlo.

### Cambiado

- **Los partes de las bajas se conservan hasta el fin de curso.** Al importar un Excel nuevo, de quien ya no está se borran al momento el parte recurrente, la patria potestad exclusiva, la autorización para salir solo y los correos corregidos, pero sus partes siguen en el registro, con su nombre y su grupo, hasta el 31 de agosto del curso de cada salida; después se borran solos. «Vaciar el historial» y «Vaciar todos los datos del alumnado» los borran también.
- **No se puede volver a una versión anterior.** Una vez instalada esta versión, la 2.3.1 y anteriores no abren el historial que guarda.

## [2.3.1] - 2026-11-20

### Seguridad

- Dependencias actualizadas por avisos de seguridad: `certifi` 2026.10.23 y `pillow` 13.0.0.

## [2.3.0] - 2026-11-16

### Añadido

- **Corregir o poner el correo del alumno y de la familia.** En «Contactos», junto a cada correo, «Corregir»; si Educamos no trae ninguno, «Añadir». Vale en este equipo y aguanta las importaciones del Excel mientras Educamos siga con la dirección de antes; cuando Educamos traiga otra, manda Educamos. Lo cambiado lleva la etiqueta «Corregido aquí», con el de Educamos en la ayuda. Para volver al de Educamos, se deja vacío.
- **«Ha rebotado»** junto a la dirección que ha devuelto un parte, para corregirla ahí mismo. El aviso de correos devueltos lo recuerda.

### Cambiado

- El alumno sale siempre en «Contactos», aunque no tenga móvil, con su correo debajo.

## [2.2.0] - 2026-11-11

### Añadido

- **Botón «Ventana»**, entre «Ajustes» y «Cerrar»: saca la app de la pantalla completa a una ventana normal, que se puede mover y cambiar de tamaño. En la ventana, el mismo botón dice «Pantalla completa» y vuelve. Atajo: ⌃⌘F en Mac, F11 en Windows. Mientras la app siga abierta, al volver desde la barra se muestra como se dejó; al arrancar, a pantalla completa.

## [2.1.0] - 2026-11-11

### Cambiado

- **Grado Básico sale solo de serie.** En «Sale del centro», el alumnado de Grado Básico empieza en «Solo», también en los partes recurrentes; «Acompañado» queda a un clic para el día que vengan a buscarlo. No hace falta marcar ninguna autorización: la fila «Salir solo» de la ficha y su aviso quedan para la ESO.

## [2.0.0] - 2026-11-11

### Añadido

- **ESO y Grado Básico: sale solo o acompañado.** En la columna del parte, «Sale del centro» con dos opciones, «Acompañado» y «Solo» (en femenino si es alumna). Lo normal es acompañado; un clic lo cambia para ese parte.
  - **Autorización de la familia.** En la ficha, la fila «Salir solo» → «Autorizar» la marca una vez y la app se acuerda: sus partes, también los recurrentes, salen con «Solo» sin tocar nada. Vale hasta el 31 de agosto. Si se elige «Solo» sin la autorización marcada, se avisa, con un botón para marcarla, y el parte se puede emitir igual.
  - **En el parte impreso**, «SALE SOLO» o «SALE SOLA» en negativo junto al QR. Si sale acompañado, no se imprime nada.
  - **En la app del vigilante**, bajo el veredicto, una banda blanca y maciza con «SALE SOLO» o «SALE SOLA» y dos toques de vibración, o una banda discreta con «ACOMPAÑADO» o «ACOMPAÑADA».
  - **En el correo**, la fila «Sale: Sola» o «Sale: Acompañado». En el historial se anota «sale solo».
- **Botón «Cerrar»** en rojo, a la derecha de «Ajustes»: oculta la ventana y la app sigue en la barra, como su X.

### Cambiado

- **La ventana se abre a pantalla completa**, como Programaciones. Las columnas de los lados crecen hasta 360 y 400 px cuando la pantalla tiene sitio de sobra; la ficha del centro no pierde espacio.
- **Formato del QR `PS2`.** Lleva, firmado, si sale solo o acompañado, así que no se puede cambiar a mano. La app del vigilante sigue leyendo los partes `PS1` durante este curso. **Hay que abrir la app del vigilante con conexión** para que se actualice **antes** de instalar esta versión en los equipos de jefatura: la versión anterior no reconoce los partes nuevos.

## [1.8.0] - 2026-11-06

### Añadido

- **Lo que vuelve al buzón de envío ya no se pierde.** Con el nuevo campo «Servidor IMAP» de Ajustes → Correo, la app revisa el buzón cada 5 minutos mientras está abierta:
  - Si un aviso rebota (la dirección ya no existe o está mal escrita), el parte queda **«Rebotado»** en el historial y sale un aviso con el alumno, la dirección y los teléfonos para llamar a la familia.
  - Si una familia o un alumno escribe al buzón de envío, el mensaje se **reenvía a su jefatura**. Al pulsar «Responder», la respuesta va a quien lo escribió, y el original va adjunto. Las respuestas automáticas y los correos de direcciones que no están en el padrón no se reenvían. Si un reenvío falla tres veces, se avisa de que el mensaje sigue en el buzón.

### Cambiado

- **Las respuestas de las familias llegan a su jefatura.** El aviso lleva «Responder a» la jefatura del alumno: ESO, la suya; Bachillerato, Grado Superior y 2º de Carrocería, la de mañana; Grado Básico y el resto de Grado Medio, la de tarde. El pie del correo muestra solo esa jefatura y dice que las respuestas le llegan. Las respuestas automáticas de vacaciones ya no deberían llegar a jefatura.

## [1.7.1] - 2026-11-06

### Corregido

- **«Patria potestad exclusiva» se lee entera con la ventana estrecha.** La casilla va ahora en su propia línea, debajo de «Avisar por correo», en lugar de a su lado; así tampoco se corta el correo del familiar.

## [1.7.0] - 2026-11-06

### Añadido

- **Patria potestad exclusiva.** Cuando el alumno tiene dos familiares, cada uno lleva en «Contactos» la casilla «Patria potestad exclusiva». Al marcar uno (pide confirmación), el otro queda en gris y deja de recibir los avisos por correo, también en los partes recurrentes. Solo debe marcarse con una resolución judicial que prive al otro de la patria potestad o le prohíba comunicarse con el alumno: la guarda y custodia por sí sola no quita el derecho a la información. La marca se guarda cifrada en el equipo y se mantiene al reimportar el Excel; si los familiares de Educamos cambian y ya no coincide, no se avisa a nadie hasta revisarla.

## [1.6.1] - 2026-10-30

### Cambiado

- **Correos de aviso más claros.** Antes de los contactos de Jefatura de Estudios, el correo a la familia y el del alumno dicen ahora que es un envío automático y que no hace falta responderlo; para cualquier duda, se escribe o se llama a las jefaturas que siguen.

## [1.6.0] - 2026-10-30

### Añadido

- **Partes preparados para otro día.** Encima de la hora hay ahora un campo de fecha: se escribe a mano o se elige en el calendario de la flecha (desde hoy en adelante). «Hoy» vuelve a la fecha de hoy y «Ahora» pone hoy y la hora actual. Si el parte no es para hoy, se avisa en ámbar debajo de la hora, y el texto del parte y los correos dicen la fecha en lugar de «hoy». El QR lleva la fecha elegida, así que el vigilante solo lo da por bueno ese día.

## [1.5.0] - 2026-10-23

### Cambiado

- **Fecha y hora de salida, igual de grandes en el parte.** El recuadro dice «FECHA Y HORA DE SALIDA» y lleva la fecha a la izquierda y la hora a la derecha, al mismo tamaño; desaparece la línea pequeña «hoy, dd/mm/aaaa». En el parte vertical es la franja a todo el ancho; en el horizontal, etapa y curso pasan a una fila arriba y el recuadro, más ancho, queda junto al nombre.

## [1.4.3] - 2026-10-23

### Corregido

- **Rótulos del parte en papel y en PDF.** Al imprimir o guardar como PDF, el título «AUTORIZACIÓN DE SALIDA» salía con las letras muy separadas y «HORA DE SALIDA» no cabía en su recuadro (se cortaba por los lados). Ahora el parte impreso es igual que la vista previa.

## [1.4.2] - 2026-10-23

### Corregido

- **El QR del parte impreso no se podía leer.** Al imprimir o guardar en PDF, a los tres cuadros de las esquinas del QR les faltaba un lado y se perdían más trozos, así que ningún lector lo reconocía (la app del vigilante se quedaba con la cámara abierta sin hacer nada). Ahora el QR sale entero. **Los partes impresos con versiones anteriores no se pueden comprobar: hay que volver a imprimirlos.**

## [1.4.1] - 2026-10-23

### Corregido

- **La app del vigilante no leía el QR del parte impreso.** Leía el QR de alta y cualquier otro, pero con el del parte se quedaba con la cámara abierta sin hacer nada: es más denso y, a la distancia a la que el móvil enfoca, salía demasiado pequeño. Ahora la cámara se abre con más resolución, con zoom 2× y enfoque continuo si el móvil los tiene, y el lector busca el QR en el centro del marco sin reducir la imagen. Se actualiza sola la próxima vez que se abra con conexión.

## [1.4.0] - 2026-10-22

### Cambiado

- **La app del vigilante es ahora una web que se instala en el móvil, también en iPhone.** Se abre en <https://cferrerobonet.github.io/partes_salida/> (Chrome en Android, Safari en iPhone) y se añade a la pantalla de inicio: sin APK, sin tiendas y sin cuenta de desarrollador. Hace lo mismo que la app Android y con la misma pantalla: escanea el QR del parte y dice en grande si el alumno puede salir, si todavía no es su hora, si el parte es de otro día o si no vale. Funciona sin cobertura, mantiene la pantalla encendida, tiene botón de linterna si el móvil la trae y se actualiza sola. La hora que cuenta es la de Madrid.
- **Primer uso en el móvil de la puerta**: instalarla, permitir la cámara y volver a dar de alta cada equipo de jefatura («Equipos de confianza» → «Dar de alta» y el QR de Ajustes → QR y verificación). Si estaba la app Android, desinstalarla.
- Ajustes → QR y verificación indica la dirección de la app del vigilante.

### Eliminado

- **App Android del vigilante.** El release ya no trae `Vigilante-EPLA-X.Y.Z.apk`; la última es la de la 1.3.1.

## [1.3.1] - 2026-10-22

### Corregido

- **Paginación del seguimiento con cinco números.** Al llegar a la última página, el pie enseñaba solo tres números (8, 9, 10 de 10); ahora enseña siempre cinco (6 a 10), como en el resto de listados.

## [1.3.0] - 2026-10-20

### Añadido

- **Contacto de jefatura de ESO.** El aviso a la familia de un alumno de ESO lleva al pie el contacto de su jefatura (jefaturaestudios.eso@epla.es de serie, editable en Ajustes → Correo); el de Bachillerato, el de mañana, que es el mismo que el de FP; FP y el resto, mañana y tarde como hasta ahora.

- **App del vigilante (Android).** En cada versión, el release trae `Vigilante-EPLA-X.Y.Z.apk` (la primera salió adjunta a la 1.2.1): escanea el QR del parte y dice en grande si el alumno puede salir, si todavía no es su hora, si el parte es de otro día o si no vale. Los equipos de jefatura se dan de alta escaneando el QR de Ajustes → QR y verificación.

## [1.2.1] - 2026-10-19

### Corregido

- **El parte sale siempre en A6.** En las impresoras con márgenes mínimos (como la Brother del centro) el A6 que pedía la app no llegaba a aplicarse y el diálogo del sistema salía con el A4 por defecto, que había que cambiar a mano cada vez. Ahora el A6 se aplica de forma que el controlador lo acepta, el diálogo lo propone ya elegido (con el A6 de la propia impresora, si lo declara) y, si aun así el diálogo lo deja en otro papel, la app vuelve a poner el A6 en la orientación de los ajustes antes de imprimir.

## [1.2.0] - 2026-10-19

### Añadido

- **Tamaño del parte en papel.** En Ajustes → Impresión → «Tamaño», un zoom del 50 al 200 % (con botones −5 %, +5 % y 100 %) amplía o reduce el parte para aprovechar toda la superficie del A6, junto al ajuste fino de posición. 100 % es lo de siempre: lo que cabe en el área que declara la impresora. Solo cambia la impresión; la vista previa y el parte del correo siguen igual. Se comprueba con el parte de prueba y viaja en la copia de ajustes.

## [1.1.3] - 2026-10-19

### Corregido

- **macOS: la actualización sustituye la app allí donde está instalada.** Hasta ahora se abría el DMG y, al arrastrar la app al acceso «Applications», la versión nueva quedaba en `/Applications` mientras el Dock seguía abriendo la vieja (por ejemplo, la de `/Applications/EPLA`), que volvía a avisar de la misma actualización. Ahora, tras descargarla y comprobar su sha256, la app se cierra, se cambia sola por la nueva en su misma carpeta y se vuelve a abrir. Si algo falla, se queda la versión anterior y lo avisa; si la carpeta no admite escritura, abre el DMG como antes y dice a qué carpeta arrastrarla. Deja un registro en `~/Library/Application Support/PartesSalida/logs/actualizacion_mac_*.log`.
- **Solo funciona a partir de la versión que lo lleve.** La actualización *a* esa versión todavía va por el camino antiguo: arrastrar la app del DMG a la carpeta donde está instalada (por ejemplo, `/Applications/EPLA`) y sustituir la anterior. En Windows no cambia nada: el instalador ya sustituye en la carpeta de antes (mismo `AppId`).

## [1.1.2] - 2026-10-16

### Corregido

- **El parte ya no sale cortado por la derecha ni por abajo.** Muchas impresoras no llegan al filo del papel; ahora el parte se reduce lo justo para caber en lo que la impresora puede imprimir, centrado y sin deformarse. En una impresora que imprime hasta el borde sale igual que antes. También al imprimir varios partes de golpe (uno por hoja).

### Añadido

- **Impresión en color o en blanco y negro.** En Ajustes → Impresión → «Color» se elige para este equipo. En blanco y negro, la foto, los logos, el sello y la firma salen en grises aunque la impresora esté puesta en color, y la vista previa lo enseña así. El parte que llega por correo sigue en color.

### Seguridad

- **Las actualizaciones se comprueban antes de instalarse.** El instalador descargado solo se abre si es idéntico al publicado (misma suma sha256 que da GitHub). Si no coincide o no se puede comprobar, la app lo avisa y ofrece la página de descargas para hacerlo a mano. La descarga ya no se queda colgada si la red falla.

## [1.1.1] - 2026-10-16

### Seguridad

- El programa ya no trae de serie el servidor ni el buzón de correo.

### Cambiado

- **Barrera común contra secretos y datos personales, versión 2.** La comprobación del repositorio detecta también datos personales (DNI, móviles, correos personales, listados), documentos y bases de datos, y pasa gitleaks; la CI «Secretos» revisa además todo el historial y hay gancho `pre-push`.
- **El servidor y el remitente del correo ya no vienen de serie.** Se escriben una vez en Ajustes → Correo (o llegan al importar la copia de ajustes de otro equipo). Los equipos que ya tenían el correo configurado no notan nada. Si faltan, la app no intenta enviar y avisa de qué falta.

## [1.1.0] - 2026-10-13

### Añadido

- **Entrega del parte en papel o por correo al alumno.** Bajo la vista previa, «Entrega del parte: En papel · Por correo al alumno». Siempre empieza en papel y se elige en cada parte; «Por correo» solo se puede elegir si Educamos tiene el correo del alumno (columna EMAIL ALUMNO o, si falta, EMAILGOOGLE ALUMNO). Por correo no se imprime nada: el alumno recibe su parte en el cuerpo del mensaje, para enseñarlo en la puerta desde el móvil, y en PDF adjunto.
- El aviso a la familia lleva también el parte, dentro del mensaje y en PDF.
- **Historial de salidas de cada alumno.** Cada parte emitido queda apuntado (fecha y hora de salida, expedición, entrega, a quién se avisó y si el correo salió). Se consulta desde la ficha («Ver historial»), con buscador, páginas y orden por columnas, se imprime en A4 (o a PDF) y se vacía desde la misma ventana. Va cifrado. Se conserva al reimportar el Excel o las fotos mientras el alumno siga; se borra con el alumno, al vaciarlo a mano (de uno o de todos, en Ajustes → Datos del alumnado) o con «Vaciar todos los datos del alumnado».
- **Partes recurrentes.** Para el alumnado que sale los mismos días a la misma hora todo el curso (deportistas de élite, conservatorio…): en la ficha, «Parte recurrente» abre una rejilla con los días de la semana y la hora de cada uno, el motivo, la entrega (papel o correo al alumno) y si se avisa a la familia.
- Botón **«Partes recurrentes · N hoy»** en la barra superior, en verde mientras quede alguno por emitir: lista los de hoy de las etapas visibles en el equipo e imprime todos los de papel de una vez, uno por hoja, y envía los de correo. Los ya emitidos hoy salen desmarcados. Otra pestaña lista todos los recurrentes para editarlos o quitarlos.

### Cambiado

- Sustituye la decisión de no guardar historial (ADR-009 → ADR-012).

## [1.0.0] - 2026-10-08

Primera versión estable.

### Añadido

- Orientación del parte en Ajustes → Impresión: **horizontal** (148 × 105 mm, el diseño de siempre) o **vertical** (105 × 148 mm, con la hora en una franja a todo el ancho). La vista previa, la impresión y el parte de prueba siguen la elegida.

### Corregido

- La «h» de «12:30 h» ya no puede quedarse sola en otra línea del parte.

## [0.4.0] - 2026-10-08

### Cambiado

- La ayuda del Excel enseña las capturas de Educamos bajo cada paso (menú Datos → Import/Export y pestaña Exportación) y nombra la opción exacta: «Exportación de datos de los alumnos», no la de «histórico».

## [0.3.0] - 2026-10-08

### Añadido

- Botón de ayuda «?» junto a la importación del Excel (dónde descargarlo en Educamos: Datos → Import/Export → Exportación de datos de los alumnos → Exportar) y junto a la de las fotos (cómo preparar el ZIP y nombrar cada foto «APELLIDOS, NOMBRE»).
- Tras importar el Excel o los ZIP, la app ofrece enviarlos a la papelera: los datos ya están cifrados y el original tiene datos sensibles (RGPD).

### Cambiado

- «Vaciar todos los datos del alumnado» pasa al apartado «Fin de curso», para empezar de cero en septiembre.
- Ajustes explica qué pasa al volver a importar: un Excel nuevo sustituye a todo el alumnado (y borra las fotos de las bajas); unas fotos nuevas sustituyen a las anteriores y se añaden las que falten.

## [0.2.0] - 2026-10-08

Primera versión con instaladores para macOS y Windows.

### Añadido

- Pantalla de presentación al abrir la app, con el escudo, la versión, la autoría y el progreso real de la carga («Descifrando los datos del alumnado…»). La misma tarjeta, en Ajustes → General → «Acerca de…».
- Aviso de versión nueva bien visible: al abrir la app sale una ventana por encima con las novedades y «Actualizar ahora»; si se deja para más tarde, queda un botón dorado «Actualizar a X.Y.Z» en la barra superior. Con la app abierta todo el día, se vuelve a comprobar cada 4 horas.

### Corregido

- La prueba automática de arranque de macOS no llegaba a abrir la app (su ruta tiene espacios).

## [0.1.0] - 2026-10-08

Primera versión.

### Añadido

- Ventana principal en tres zonas: búsqueda sin tildes y tolerante a erratas con filtros de etapa y curso; ficha con foto, etapa, curso, NIA, edad y contactos de la familia (copiar teléfono); hora de salida, vista previa del parte e «Imprimir parte» (⌘P / Ctrl+P).
- Parte DIN-A6 horizontal con logos, foto, etapa, curso, nombre, hora de salida destacada, texto en femenino o masculino, fecha y hora de expedición, sello, firma y QR firmado.
- Aviso por correo a madre, padre o ambos, con logos y contactos de jefatura de mañana y tarde; desmarcado para mayores de edad y bloqueado si Educamos dice que el familiar no recibe información.
- Importación del Excel de Educamos (solo las columnas necesarias) y de uno o varios ZIP de fotos con subcarpetas; confirmación de fotos con nombre casi igual.
- Datos del alumnado y fotos cifrados en el equipo (AES-256-GCM, clave en el llavero del sistema).
- Ajustes: logos, sello y firma, textos, etapas visibles, correo (con correo de prueba), impresora y ajuste fino, QR para la app del vigilante, arranque con la sesión, exportar e importar ajustes.
- Icono en la barra de menús o la bandeja, una sola instancia y aviso de versiones nuevas.
- Compilación en GitHub para macOS y Windows (instalador y portable) con prueba de arranque.
