"""Registro de partes: los emitidos en este equipo por día, semana, mes o entre fechas."""

from __future__ import annotations

from datetime import date

from PyQt6.QtCore import QDate, QLocale, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QKeySequence, QPainter, QPainterPath, QShortcut
from PyQt6.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QDateEdit,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QToolTip,
    QVBoxLayout,
    QWidget,
)

from .. import registro
from ..fechas import DIAS
from ..impresion import imprimir_documento
from ..modelo import ETAPA_CORTA, ORDEN_ETAPAS, sin_tildes
from ..registro import FECHAS, HOY, MES, SEMANA, Fila, Filtro, Periodo, Resumen, Tramo
from ..seguimiento import CORREO, DIAS_CORTOS, PAPEL
from . import estilo
from .componentes import boton, etiqueta
from .listado import Columna, TablaPaginada
from .seguimiento import DialogoHistorial

PERIODOS = ((HOY, "Hoy"), (SEMANA, "Esta semana"), (MES, "Este mes"), (FECHAS, "Entre fechas"))
ENTREGAS = (("Papel y correo", ""), ("En papel", PAPEL), ("Por correo al alumno", CORREO))
RECURRENTES = (("Recurrentes y no", None), ("Solo recurrentes", True), ("Sin los recurrentes", False))
CORREOS = (("Cualquier correo", None), ("Enviado", "enviado"), ("Rebotado", "rebotado"),
           ("No enviado", "no enviado"), ("Sin confirmar", "sin confirmar"), ("Sin correo", ""))
#: Filas de «Por grupo» y de «Alumnos con más salidas» que caben en su tarjeta.
FILAS_TARJETA = 4


class Elidida(QLabel):
    """Texto de una línea que, si no cabe, acaba en «…» y se lee entero al pasar el ratón."""

    def __init__(self, rol: str | None = None):
        super().__init__()
        self._texto = ""
        if rol:
            self.setProperty("rol", rol)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)

    def poner(self, texto: str) -> None:
        self._texto = texto
        self._ajustar()

    def texto(self) -> str:
        return self._texto

    def resizeEvent(self, e):  # noqa: N802
        super().resizeEvent(e)
        self._ajustar()

    def _ajustar(self) -> None:
        corto = self.fontMetrics().elidedText(self._texto, Qt.TextElideMode.ElideRight, max(0, self.width()))
        self.setText(corto)
        self.setToolTip(self._texto if corto != self._texto else "")


class Barras(QWidget):
    """«Por día» del resumen: una barra por día (o por semana en un periodo largo), con su cuenta
    al pasar el ratón. Un solo color: la altura es el dato."""

    ARRIBA, ABAJO = 15, 17

    def __init__(self):
        super().__init__()
        self._tramos: list[Tramo] = []
        self.setMinimumHeight(74)
        self.setMouseTracking(True)

    def poner(self, tramos: list[Tramo]) -> None:
        self._tramos = list(tramos)
        con_partes = [t.descripcion for t in tramos if t.n]
        self.setAccessibleName("Partes por día")
        self.setAccessibleDescription(". ".join(con_partes) if con_partes else "Sin partes en este periodo")
        self.update()

    def _paso(self) -> float:
        return self.width() / max(1, len(self._tramos))

    def _rotulos(self) -> dict[int, str]:
        """Qué barras llevan rótulo debajo: todas si son pocas; si no, los lunes (o una semana de cada tantas)."""
        tramos = self._tramos
        if len(tramos) <= 7:
            return {i: (f"{DIAS_CORTOS[t.desde.weekday()]} {t.desde.day}" if t.desde.weekday() < 5
                        else f"{DIAS[t.desde.weekday()][:1].upper()} {t.desde.day}") if t.desde == t.hasta
                    else f"{t.desde.day:02d}/{t.desde.month:02d}" for i, t in enumerate(tramos)}
        if tramos[0].desde == tramos[0].hasta:
            return {i: f"{t.desde.day}" for i, t in enumerate(tramos) if t.desde.weekday() == 0}
        cada = max(1, -(-46 // max(1, int(self._paso()))))
        return {i: f"{t.desde.day:02d}/{t.desde.month:02d}" for i, t in enumerate(tramos) if i % cada == 0}

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = estilo.T
        base = self.height() - self.ABAJO
        alto = base - self.ARRIBA
        p.setPen(QColor(t["line"]))
        p.drawLine(0, base, self.width(), base)
        if not self._tramos:
            return
        paso = self._paso()
        ancho = max(1.0, min(26.0, paso - (2 if paso >= 5 else 1)))
        maximo = max(tr.n for tr in self._tramos)
        pocas = len(self._tramos) <= 7
        del_maximo = next((i for i, tr in enumerate(self._tramos) if tr.n == maximo), -1)
        rotulos = self._rotulos()
        cifra, pie = estilo.fuente(11, QFont.Weight.Bold), estilo.fuente(11)
        for i, tr in enumerate(self._tramos):
            centro = paso * (i + 0.5)
            if tr.n:
                h = max(3.0, alto * tr.n / maximo)
                radio = min(3.0, ancho / 2)
                camino = QPainterPath()  # redondeada por arriba y recta sobre la línea de base
                camino.addRoundedRect(QRectF(centro - ancho / 2, base - h, ancho, h + radio), radio, radio)
                p.save()
                p.setClipRect(QRectF(0, 0, self.width(), base))
                p.fillPath(camino, QColor(t["accent"]))
                p.restore()
                if pocas or i == del_maximo:  # cifra encima: todas si son pocas; si no, solo la mayor
                    p.setPen(QColor(t["fg"]))
                    p.setFont(cifra)
                    p.drawText(QRectF(centro - 30, base - h - self.ARRIBA, 60, self.ARRIBA - 1),
                               Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom, str(tr.n))
            if i in rotulos:
                p.setPen(QColor(t["muted"]))
                p.setFont(pie)
                p.drawText(QRectF(centro - 30, base + 2, 60, self.ABAJO - 2),
                           Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, rotulos[i])
        p.end()

    def tramo_en(self, x: float) -> Tramo | None:
        if not self._tramos or not 0 <= x < self.width():
            return None
        return self._tramos[min(len(self._tramos) - 1, int(x / self._paso()))]

    def mouseMoveEvent(self, e):  # noqa: N802
        tramo = self.tramo_en(e.position().x())
        if tramo:
            QToolTip.showText(e.globalPosition().toPoint(), tramo.descripcion, self)
        else:
            QToolTip.hideText()

    def leaveEvent(self, _e):  # noqa: N802
        QToolTip.hideText()


class ListaCifras(QWidget):
    """Filas «texto · detalle · cifra» de una tarjeta del resumen; si hay más de las que caben, la
    última dice cuántas quedan (y todas se leen al pasar el ratón)."""

    def __init__(self, filas: int = FILAS_TARJETA):
        super().__init__()
        self._max = filas
        self._capa = QGridLayout(self)
        self._capa.setContentsMargins(0, 0, 0, 0)
        self._capa.setHorizontalSpacing(8)
        self._capa.setVerticalSpacing(3)
        self._capa.setColumnStretch(0, 1)
        self._celdas: list[tuple[Elidida, QLabel]] = []
        for r in range(filas):
            texto, cifra = Elidida(), QLabel()
            cifra.setFont(estilo.fuente(14, QFont.Weight.Bold))
            cifra.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._capa.addWidget(texto, r, 0)
            self._capa.addWidget(cifra, r, 1)
            self._celdas.append((texto, cifra))
        self._capa.setRowStretch(filas, 1)

    def poner(self, filas: list[tuple[str, int]], vacio: str, resto: str) -> None:
        """`resto`: «grupos» o «alumnos», para «y 3 grupos más»."""
        caben = self._max if len(filas) <= self._max else self._max - 1
        visibles = [(texto, str(n)) for texto, n in filas[:caben]]
        if len(filas) > caben:
            visibles.append((f"y {len(filas) - caben} {resto} más", ""))
        if not filas:
            visibles = [(vacio, "")]
        for r, (texto, cifra) in enumerate(self._celdas):
            t, n = visibles[r] if r < len(visibles) else ("", "")
            texto.poner(t)
            texto.setProperty("rol", "pequeno" if not n else None)
            texto.style().unpolish(texto)
            texto.style().polish(texto)
            cifra.setText(n)
        self.setToolTip("\n".join(f"{t}: {n}" for t, n in filas) if len(filas) > caben else "")

    def textos(self) -> list[str]:
        return [f"{t.texto()} {c.text()}".strip() for t, c in self._celdas if t.texto()]


class DialogoRegistro(QDialog):
    """Los partes de todos los alumnos (de las etapas visibles) en un periodo: resumen, filtros,
    tabla e informe en A4. Doble clic en un parte abre el historial de su alumno."""

    def __init__(self, contexto, padre=None, hoy: date | None = None):
        super().__init__(padre)
        self.ctx = contexto
        self.hoy = hoy or date.today()
        self.periodo = Periodo.de(SEMANA, self.hoy)
        self.setWindowTitle("Registro de partes")
        self.resize(1120, 760)
        self.setMinimumSize(980, 620)
        v = QVBoxLayout(self)
        v.setContentsMargins(20, 16, 20, 14)
        v.setSpacing(10)
        v.addLayout(self._cabecera())
        v.addLayout(self._navegacion())
        v.addLayout(self._resumen())
        v.addLayout(self._filtros())
        self.tabla = TablaPaginada(
            [
                Columna("Fecha", lambda f: f"{DIAS[f.dia.weekday()][:3]} {f.dia:%d/%m/%Y}", lambda f: f.salida.salida, 122),
                Columna("Salida", lambda f: f"{f.salida.momento_salida:%H:%M}", lambda f: f.salida.salida[11:], 66),
                Columna("Alumno", lambda f: f.nombre + (" (baja)" if f.baja else ""),
                        lambda f: sin_tildes(f.nombre).lower()),
                Columna("Grupo", lambda f: f.curso, ancho=170),
                Columna("Entrega", lambda f: f.entrega_texto, ancho=82),
                Columna("Recurrente", lambda f: f.recurrente_texto, ancho=96),
                Columna("Avisados", lambda f: f.salida.avisados_texto, ancho=150),
                Columna("Correo", lambda f: f.salida.correo_texto, ancho=112),
            ],
            "partes", lambda f: f.salida.id, orden_inicial=(0, True),
            marcador="Buscar por alumno, grupo, fecha, avisados o correo",
        )
        self.tabla.con_filtros(lambda: self.filtro().activo, self._quitar_filtros)
        self.tabla.filtrada.connect(self._resumir)
        self.tabla.activada.connect(self.abrir_historial)
        v.addWidget(self.tabla, 1)
        botones = QHBoxLayout()
        botones.addWidget(etiqueta("Doble clic en un parte: historial de su alumno. Solo las etapas visibles en "
                                   "este equipo.", "pequeno"))
        botones.addStretch(1)
        self.boton_imprimir = boton("Imprimir…")
        self.boton_imprimir.setToolTip("Lo que se ve, en A4: a una impresora o a PDF")
        self.boton_imprimir.clicked.connect(self.imprimir)
        botones.addWidget(self.boton_imprimir)
        cerrar = boton("Cerrar", primario=True)
        cerrar.clicked.connect(self.accept)
        botones.addWidget(cerrar)
        v.addLayout(botones)
        QShortcut(QKeySequence(QKeySequence.StandardKey.Print), self, activated=self.imprimir)
        QShortcut(QKeySequence("Alt+Left"), self, activated=lambda: self.mover(-1))
        QShortcut(QKeySequence("Alt+Right"), self, activated=lambda: self.mover(1))
        self.ctx.seguimiento_cambiado.connect(self.recargar)
        self.ctx.padron_cambiado.connect(self.recargar)
        self._pintar_periodo()
        self.recargar()
        self.tabla.buscador.setFocus()

    # Construcción
    def _cabecera(self) -> QHBoxLayout:
        fila = QHBoxLayout()
        titulo = QLabel("Registro de partes")
        titulo.setFont(estilo.fuente(22, QFont.Weight.Bold, estilo.TITULAR))
        fila.addWidget(titulo)
        fila.addStretch(1)
        self.grupo_periodo = QButtonGroup(self)
        self.chips: dict[str, object] = {}
        for tipo, texto in PERIODOS:
            chip = boton(texto, chip=True)
            chip.setCheckable(True)
            chip.setChecked(tipo == self.periodo.tipo)
            chip.clicked.connect(lambda _=False, t=tipo: self.elegir(t))
            self.grupo_periodo.addButton(chip)
            self.chips[tipo] = chip
            fila.addWidget(chip)
        return fila

    def _campo_fecha(self, nombre: str) -> QDateEdit:
        espanol = QLocale(QLocale.Language.Spanish, QLocale.Country.Spain)
        campo = QDateEdit()
        campo.setLocale(espanol)
        campo.setDisplayFormat("dd/MM/yyyy")
        campo.setCalendarPopup(True)
        campo.setAccessibleName(nombre)
        campo.calendarWidget().setLocale(espanol)
        campo.calendarWidget().setFirstDayOfWeek(Qt.DayOfWeek.Monday)
        campo.dateChanged.connect(self._fechas_cambiadas)
        return campo

    def _navegacion(self) -> QHBoxLayout:
        fila = QHBoxLayout()
        fila.setSpacing(6)
        self.anterior = boton("◀", pequeno=True)
        self.siguiente = boton("▶", pequeno=True)
        for b, ayuda, pasos in ((self.anterior, "Periodo anterior (Alt+←)", -1),
                                (self.siguiente, "Periodo siguiente (Alt+→)", 1)):
            b.setToolTip(ayuda)
            b.setAccessibleName(ayuda)
            b.setFixedWidth(40)
            b.clicked.connect(lambda _=False, n=pasos: self.mover(n))
            fila.addWidget(b)
        fila.addSpacing(6)
        self.titulo_periodo = QLabel()
        self.titulo_periodo.setFont(estilo.fuente(19, QFont.Weight.Bold, estilo.TITULAR))
        fila.addWidget(self.titulo_periodo)
        fila.addStretch(1)
        self.caja_fechas = QWidget()
        fechas = QHBoxLayout(self.caja_fechas)
        fechas.setContentsMargins(0, 0, 0, 0)
        fechas.setSpacing(6)
        self.desde, self.hasta = self._campo_fecha("Desde"), self._campo_fecha("Hasta")
        for texto, campo in (("Desde", self.desde), ("Hasta", self.hasta)):
            fechas.addWidget(etiqueta(texto, "muted"))
            fechas.addWidget(campo)
        fila.addWidget(self.caja_fechas)
        # La fila mide lo mismo con las fechas a la vista que sin ellas: nada salta al cambiar de periodo.
        self.titulo_periodo.setFixedHeight(self.desde.sizeHint().height())
        return fila

    @staticmethod
    def _tarjeta(titulo: str, estira: int, capa: QHBoxLayout) -> tuple[QVBoxLayout, QLabel]:
        caja = QFrame()
        caja.setProperty("rol", "dato")
        caja.setFixedHeight(128)
        c = QVBoxLayout(caja)
        c.setContentsMargins(12, 9, 12, 9)
        c.setSpacing(4)
        rotulo = etiqueta(titulo, "etiqueta")
        c.addWidget(rotulo)
        capa.addWidget(caja, estira)
        return c, rotulo

    def _resumen(self) -> QHBoxLayout:
        fila = QHBoxLayout()
        fila.setSpacing(10)
        c, self.rotulo_total = self._tarjeta("Total del periodo", 3, fila)
        self.cifra_total = QLabel("0")
        self.cifra_total.setFont(estilo.fuente(40, QFont.Weight.Bold, estilo.TITULAR))
        c.addWidget(self.cifra_total)
        self.detalle_total = etiqueta("", "pequeno", envolver=True)
        c.addWidget(self.detalle_total)
        self.rebotados = etiqueta("", "pequeno")
        self.rebotados.setStyleSheet(f"color: {estilo.T['warn']}; font-weight: 600;")
        c.addWidget(self.rebotados)
        c.addStretch(1)
        c, self.rotulo_dias = self._tarjeta("Por día", 5, fila)
        self.barras = Barras()
        c.addWidget(self.barras, 1)
        c, _ = self._tarjeta("Por grupo", 4, fila)
        self.por_grupo = ListaCifras()
        c.addWidget(self.por_grupo, 1)
        c, _ = self._tarjeta("Alumnos con más salidas", 5, fila)
        self.mas_salidas = ListaCifras()
        c.addWidget(self.mas_salidas, 1)
        return fila

    def _filtros(self) -> QHBoxLayout:
        fila = QHBoxLayout()
        fila.setSpacing(8)
        self.f_etapa, self.f_curso = QComboBox(), QComboBox()
        self.f_entrega, self.f_recurrente, self.f_correo = QComboBox(), QComboBox(), QComboBox()
        for combo, nombre, opciones in (
            (self.f_etapa, "Etapa", ()), (self.f_curso, "Grupo", ()), (self.f_entrega, "Entrega", ENTREGAS),
            (self.f_recurrente, "Recurrente", RECURRENTES), (self.f_correo, "Estado del correo", CORREOS),
        ):
            combo.setAccessibleName(nombre)
            combo.setToolTip(nombre)
            for texto, _valor in opciones:
                combo.addItem(texto)
            fila.addWidget(combo, 3 if combo is self.f_curso else 2)
        self.f_etapa.currentIndexChanged.connect(self._etapa_cambiada)
        for combo in (self.f_curso, self.f_entrega, self.f_recurrente, self.f_correo):
            combo.currentIndexChanged.connect(self.recargar)
        return fila

    # Periodo
    def elegir(self, tipo: str) -> None:
        """Un chip: el día, la semana o el mes de hoy; «Entre fechas» parte del periodo que se estaba viendo."""
        self.periodo = Periodo.entre(self.periodo.desde, self.periodo.hasta) if tipo == FECHAS \
            else Periodo.de(tipo, self.hoy)
        self._pintar_periodo()
        self.recargar()

    def mover(self, pasos: int) -> None:
        self.periodo = self.periodo.mover(pasos)
        self._pintar_periodo()
        self.recargar()

    def poner_fechas(self, desde: date, hasta: date) -> None:
        self.periodo = Periodo.entre(desde, hasta)
        self._pintar_periodo()
        self.recargar()

    def _fechas_cambiadas(self) -> None:
        if self.periodo.tipo == FECHAS:
            self.poner_fechas(self.desde.date().toPyDate(), self.hasta.date().toPyDate())

    def _pintar_periodo(self) -> None:
        p = self.periodo
        self.chips[p.tipo].setChecked(True)
        self.titulo_periodo.setText(p.titulo)
        self.caja_fechas.setVisible(p.tipo == FECHAS)
        for campo, dia in ((self.desde, p.desde), (self.hasta, p.hasta)):
            campo.blockSignals(True)
            campo.setDate(QDate(dia.year, dia.month, dia.day))
            campo.blockSignals(False)

    # Filtros
    def filtro(self) -> Filtro:
        return Filtro(
            etapa=self.f_etapa.currentData() or "",
            curso=self.f_curso.currentData() or "",
            entrega=ENTREGAS[max(0, self.f_entrega.currentIndex())][1],
            recurrente=RECURRENTES[max(0, self.f_recurrente.currentIndex())][1],
            correo=CORREOS[max(0, self.f_correo.currentIndex())][1],
        )

    def _etapa_cambiada(self) -> None:
        self.f_curso.blockSignals(True)
        self.f_curso.setCurrentIndex(0)
        self.f_curso.blockSignals(False)
        self.recargar()

    def _quitar_filtros(self) -> None:
        for combo in (self.f_etapa, self.f_curso, self.f_entrega, self.f_recurrente, self.f_correo):
            combo.blockSignals(True)
            combo.setCurrentIndex(0)
            combo.blockSignals(False)
        self.recargar()

    def _opciones(self, todas: list[Fila]) -> None:
        """Etapas visibles y grupos con algún parte en el registro (de cualquier periodo)."""
        etapa, curso = self.f_etapa.currentData() or "", self.f_curso.currentData() or ""
        visibles = self.ctx.etapas_visibles()
        etapas = [e for e in ORDEN_ETAPAS
                  if (visibles is None or e in visibles) and (e in self.ctx.etapas or any(f.etapa_codigo == e for f in todas))]
        cursos = sorted({f.curso for f in todas if not etapa or f.etapa_codigo == etapa})
        for combo, primera, opciones, actual in (
            (self.f_etapa, "Todas las etapas", [(ETAPA_CORTA.get(e, e), e) for e in etapas], etapa),
            (self.f_curso, "Todos los grupos", [(c, c) for c in cursos], curso),
        ):
            combo.blockSignals(True)
            combo.clear()
            combo.addItem(primera, "")
            for texto, valor in opciones:
                combo.addItem(texto, valor)
            combo.setCurrentIndex(max(0, combo.findData(actual)))
            combo.blockSignals(False)

    # Datos
    def recargar(self) -> None:
        seg, visibles = self.ctx.seguimiento, self.ctx.etapas_visibles()
        self._opciones([f for f in registro.filas(seg.historial, self.ctx.por_id)
                        if visibles is None or f.etapa_codigo in visibles])
        self.tabla.poner(registro.consultar(seg.historial, self.ctx.por_id, self.periodo, self.filtro(), visibles))

    def resumen(self) -> Resumen:
        return registro.resumir(self.tabla.visibles(), self.periodo)

    def _resumir(self) -> None:
        r = self.resumen()
        filtrado = self.filtro().activo or bool(self.tabla.buscador.text().strip())
        self.rotulo_total.setText("Total con los filtros" if filtrado else "Total del periodo")
        self.cifra_total.setText(f"{r.total:,}".replace(",", "."))
        self.detalle_total.setText(
            f"parte{'s' if r.total != 1 else ''} · {r.alumnos} alumno{'s' if r.alumnos != 1 else ''}\n"
            f"{r.papel} en papel · {r.correo} por correo" if r.total else "Sin partes en este periodo"
        )
        self.rebotados.setText(
            f"{r.rebotados} correo{'s' if r.rebotados != 1 else ''} rebotado{'s' if r.rebotados != 1 else ''}"
            if r.rebotados else ""
        )
        self.rebotados.setVisible(bool(r.rebotados))
        self.rotulo_dias.setText("Por semana" if r.por_semanas else "Por día")
        self.barras.poner(r.por_dia)
        self.por_grupo.poner(r.por_grupo, "—", "grupos")
        self.mas_salidas.poner([(f"{m.nombre} · {m.curso}", m.n) for m in r.mas_salidas], "—", "alumnos")
        self.boton_imprimir.setEnabled(bool(r.total))

    # Acciones
    def informe(self) -> str:
        """El A4 de lo que se ve: el periodo, con los filtros y el buscador, en el orden de la tabla."""
        filtros = self.filtro().texto
        buscado = self.tabla.buscador.text().strip()
        if buscado:
            filtros = " · ".join(x for x in (filtros, f"búsqueda «{buscado}»") if x)
        return registro.informe_registro_html(self.periodo, self.tabla.visibles(), self.ctx.gestor.valores.centro,
                                              filtros)

    def imprimir(self) -> None:
        if self.tabla.total:
            imprimir_documento(self.informe(), f"Registro de partes · {self.periodo.titulo}", self)

    def abrir_historial(self, fila: Fila | None) -> None:
        if fila is None:
            return
        d = DialogoHistorial(self.ctx, registro.alumno_de(fila, self.ctx.por_id), self)
        d.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        d.exec()
