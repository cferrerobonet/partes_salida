"""Registro de partes: los emitidos en este equipo por día, semana, mes o entre fechas.

Es una vista sobre `Seguimiento.historial` (todos los alumnos): no guarda nada. Un parte
cuenta en el día de su salida, que es el que se ve en la tabla. Sin Qt: la ventana está
en `ui/registro.py`.
"""

from __future__ import annotations

import calendar
import html
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from .fechas import DIAS, MESES, fecha_corta, fecha_larga
from .modelo import ETAPA_CORTA, Alumno, analizar_clase
from .seguimiento import CORREO, PAPEL, Salida

HOY = "hoy"
SEMANA = "semana"
MES = "mes"
FECHAS = "fechas"

#: Con más días que estos, el «por día» del resumen se agrupa por semanas.
MAX_DIAS_SUELTOS = 31
SIN_NOMBRE = "—"


def _rango(desde: date, hasta: date) -> str:
    """`7 al 13 de diciembre de 2026`, sin repetir el mes ni el año si coinciden."""
    fin = f"{hasta.day} de {MESES[hasta.month - 1]} de {hasta.year}"
    if desde == hasta:
        return fin
    if (desde.year, desde.month) == (hasta.year, hasta.month):
        return f"{desde.day} al {fin}"
    if desde.year == hasta.year:
        return f"{desde.day} de {MESES[desde.month - 1]} al {fin}"
    return f"{desde.day} de {MESES[desde.month - 1]} de {desde.year} al {fin}"


@dataclass(frozen=True)
class Periodo:
    """Un día, una semana (de lunes a domingo), un mes o un tramo entre dos fechas, las dos incluidas."""

    tipo: str
    desde: date
    hasta: date

    @classmethod
    def de(cls, tipo: str, dia: date) -> Periodo:
        """El día, la semana o el mes en que cae `dia`."""
        if tipo == SEMANA:
            lunes = dia - timedelta(days=dia.weekday())
            return cls(SEMANA, lunes, lunes + timedelta(days=6))
        if tipo == MES:
            return cls(MES, dia.replace(day=1), dia.replace(day=calendar.monthrange(dia.year, dia.month)[1]))
        return cls(HOY, dia, dia)

    @classmethod
    def entre(cls, desde: date, hasta: date) -> Periodo:
        """Entre dos fechas; si vienen al revés, se ordenan."""
        return cls(FECHAS, min(desde, hasta), max(desde, hasta))

    @property
    def dias(self) -> int:
        return (self.hasta - self.desde).days + 1

    def contiene(self, dia: date) -> bool:
        return self.desde <= dia <= self.hasta

    def mover(self, pasos: int) -> Periodo:
        """El periodo anterior (−1) o siguiente (+1): otro día, semana o mes, o un tramo igual de largo."""
        if self.tipo == MES:
            meses = self.desde.year * 12 + self.desde.month - 1 + pasos
            return Periodo.de(MES, date(meses // 12, meses % 12 + 1, 1))
        salto = timedelta(days=pasos * self.dias)
        return Periodo(self.tipo, self.desde + salto, self.hasta + salto)

    @property
    def titulo(self) -> str:
        if self.tipo == HOY:
            return fecha_larga(self.desde).capitalize()
        if self.tipo == MES:
            return f"{MESES[self.desde.month - 1].capitalize()} de {self.desde.year}"
        return ("Semana del " if self.tipo == SEMANA else "Del ") + _rango(self.desde, self.hasta)


@dataclass(frozen=True)
class Fila:
    """Un parte del registro, con el alumno y el grupo del momento de emitirlo."""

    id_alumno: str
    salida: Salida
    nombre: str
    clase: str
    etapa_codigo: str
    curso: str
    baja: bool = False  # ya no está en el padrón

    @property
    def dia(self) -> date:
        return self.salida.momento_salida.date()

    @property
    def entrega_texto(self) -> str:
        return "Papel" if self.salida.entrega == PAPEL else "Correo"

    @property
    def recurrente_texto(self) -> str:
        return "Sí" if self.salida.recurrente else "No"


def filas(historial: dict[str, list[Salida]], por_id: dict[str, Alumno]) -> list[Fila]:
    """Todo el historial, parte a parte. El nombre y el grupo son los que guardó el parte; si los
    tiene vacíos (emitido antes de guardarlos), los del padrón."""
    todas = []
    for id_alumno, salidas in historial.items():
        a = por_id.get(id_alumno)
        for s in salidas:
            clase = s.clase or (a.clase if a else "")
            etapa, _nombre_etapa, curso = analizar_clase(clase)
            todas.append(Fila(id_alumno, s, s.nombre or (a.nombre_listado if a else SIN_NOMBRE), clase,
                              etapa, curso, baja=a is None))
    return todas


def alumno_de(fila: Fila, por_id: dict[str, Alumno]) -> Alumno:
    """El del padrón o, si ya no está, uno mínimo con lo que guardó su parte: basta para abrir su historial."""
    a = por_id.get(fila.id_alumno)
    if a is not None:
        return a
    apellidos, coma, nombre = fila.nombre.partition(", ")
    return Alumno(id=fila.id_alumno, nombre=nombre if coma else apellidos, apellido1=apellidos if coma else "",
                  clase=fila.clase)


@dataclass(frozen=True)
class Filtro:
    etapa: str = ""  # código de etapa (`modelo.ORDEN_ETAPAS`); "" = todas
    curso: str = ""  # grupo («2º SEA»); "" = todos
    entrega: str = ""  # `PAPEL`, `CORREO` o "" = las dos
    recurrente: bool | None = None  # None = da igual
    correo: str | None = None  # estado (`Salida.correo`; "" = parte sin correo); None = cualquiera

    @property
    def activo(self) -> bool:
        return self != Filtro()

    def pasa(self, f: Fila) -> bool:
        s = f.salida
        return (
            (not self.etapa or f.etapa_codigo == self.etapa)
            and (not self.curso or f.curso == self.curso)
            and (not self.entrega or s.entrega == self.entrega)
            and (self.recurrente is None or s.recurrente == self.recurrente)
            and (self.correo is None or s.correo == self.correo)
        )

    @property
    def texto(self) -> str:
        """Los filtros puestos, para la cabecera del informe: `ESO · 4º ESO B · en papel · correo rebotado`."""
        partes = [ETAPA_CORTA.get(self.etapa, self.etapa)] if self.etapa else []
        if self.curso:
            partes.append(self.curso)
        if self.entrega:
            partes.append("en papel" if self.entrega == PAPEL else "por correo al alumno")
        if self.recurrente is not None:
            partes.append("recurrentes" if self.recurrente else "no recurrentes")
        if self.correo is not None:
            partes.append("correo " + Salida("", "", correo=self.correo).correo_texto.lower()
                          if self.correo else "sin correo")
        return " · ".join(partes)


def consultar(historial: dict[str, list[Salida]], por_id: dict[str, Alumno], periodo: Periodo,
              filtro: Filtro | None = None, visibles: set[str] | None = None) -> list[Fila]:
    """Los partes cuya salida cae en el periodo, solo de las etapas visibles (None = todas) y que
    pasan el filtro; el más reciente primero."""
    filtro = filtro or Filtro()
    elegidas = [
        f for f in filas(historial, por_id)
        if periodo.contiene(f.dia) and (visibles is None or f.etapa_codigo in visibles) and filtro.pasa(f)
    ]
    return sorted(elegidas, key=lambda f: (f.salida.salida, f.salida.expedido, f.nombre), reverse=True)


@dataclass(frozen=True)
class Tramo:
    """Una barra del «por día»: un día o, en periodos largos, una semana (o el trozo que cae dentro)."""

    desde: date
    hasta: date
    n: int

    @property
    def etiqueta(self) -> str:
        """`mié 02/12`; una semana, `30/11–06/12`."""
        if self.desde == self.hasta:
            return f"{DIAS[self.desde.weekday()][:3]} {self.desde.day:02d}/{self.desde.month:02d}"
        return f"{self.desde.day:02d}/{self.desde.month:02d}–{self.hasta.day:02d}/{self.hasta.month:02d}"

    @property
    def descripcion(self) -> str:
        cuenta = f"{self.n} parte{'s' if self.n != 1 else ''}"
        if self.desde == self.hasta:
            return f"{fecha_larga(self.desde).capitalize()}: {cuenta}"
        return f"Semana del {_rango(self.desde, self.hasta)}: {cuenta}"


@dataclass(frozen=True)
class MasSalidas:
    id_alumno: str
    nombre: str
    curso: str
    n: int


@dataclass(frozen=True)
class Resumen:
    total: int
    alumnos: int
    papel: int
    correo: int
    recurrentes: int
    rebotados: int
    por_dia: list[Tramo]
    por_semanas: bool  # `por_dia` va agrupado por semanas (periodo de más de `MAX_DIAS_SUELTOS` días)
    por_grupo: list[tuple[str, int]]  # del que más partes tiene al que menos
    mas_salidas: list[MasSalidas]  # del que más sale al que menos

    @property
    def texto(self) -> str:
        """`23 partes · 9 alumnos · 17 en papel · 6 por correo · 4 recurrentes · 1 correo rebotado`."""
        if not self.total:
            return "Sin partes en este periodo"
        partes = [
            f"{self.total} parte{'s' if self.total != 1 else ''}",
            f"{self.alumnos} alumno{'s' if self.alumnos != 1 else ''}",
            f"{self.papel} en papel",
            f"{self.correo} por correo",
        ]
        if self.recurrentes:
            partes.append(f"{self.recurrentes} recurrente{'s' if self.recurrentes != 1 else ''}")
        if self.rebotados:
            partes.append(f"{self.rebotados} correo{'s' if self.rebotados != 1 else ''} "
                          f"rebotado{'s' if self.rebotados != 1 else ''}")
        return " · ".join(partes)


def _tramos(periodo: Periodo, por_fecha: Counter) -> tuple[list[Tramo], bool]:
    if periodo.dias > MAX_DIAS_SUELTOS:
        tramos = []
        inicio = periodo.desde
        while inicio <= periodo.hasta:
            fin = min(inicio + timedelta(days=6 - inicio.weekday()), periodo.hasta)
            n = sum(por_fecha[inicio + timedelta(days=d)] for d in range((fin - inicio).days + 1))
            tramos.append(Tramo(inicio, fin, n))
            inicio = fin + timedelta(days=1)
        return tramos, True
    dias = (periodo.desde + timedelta(days=d) for d in range(periodo.dias))
    # De lunes a viernes, siempre; un sábado o un domingo, solo si tiene partes (o si es el único día).
    return [Tramo(d, d, por_fecha[d]) for d in dias if d.weekday() < 5 or por_fecha[d] or periodo.dias == 1], False


def resumir(filas_periodo: list[Fila], periodo: Periodo) -> Resumen:
    """Total, por día, por grupo y quién sale más, de las filas que se le pasan (ya filtradas)."""
    por_fecha = Counter(f.dia for f in filas_periodo)
    por_grupo = Counter(f.curso for f in filas_periodo)
    por_alumno = Counter(f.id_alumno for f in filas_periodo)
    ultima: dict[str, Fila] = {}
    for f in sorted(filas_periodo, key=lambda f: f.salida.salida):
        ultima[f.id_alumno] = f  # el nombre y el grupo, los de su parte más reciente
    por_dia, por_semanas = _tramos(periodo, por_fecha)
    mas = [MasSalidas(i, ultima[i].nombre, ultima[i].curso, n) for i, n in por_alumno.items()]
    return Resumen(
        total=len(filas_periodo),
        alumnos=len(por_alumno),
        papel=sum(1 for f in filas_periodo if f.salida.entrega == PAPEL),
        correo=sum(1 for f in filas_periodo if f.salida.entrega == CORREO),
        recurrentes=sum(1 for f in filas_periodo if f.salida.recurrente),
        rebotados=sum(1 for f in filas_periodo if f.salida.correo == "rebotado"),
        por_dia=por_dia,
        por_semanas=por_semanas,
        por_grupo=sorted(por_grupo.items(), key=lambda g: (-g[1], g[0])),
        mas_salidas=sorted(mas, key=lambda m: (-m.n, m.nombre)),
    )


def informe_registro_html(periodo: Periodo, filas_periodo: list[Fila], centro: str, filtros: str = "",
                          ahora: datetime | None = None, mas: int = 5) -> str:
    """Registro imprimible (A4) de un periodo: cabecera, resumen y una fila por parte, en el orden recibido."""
    e = html.escape
    ahora = ahora or datetime.now()
    r = resumir(filas_periodo, periodo)
    cuerpo = "".join(
        "<tr>"
        f"<td nowrap>{f.salida.momento_salida:%d/%m/%Y}</td>"
        f"<td nowrap>{f.salida.momento_salida:%H:%M}</td>"
        f"<td>{e(f.nombre)}</td>"
        f"<td>{e(f.curso)}</td>"
        f"<td nowrap>{e(f.entrega_texto)}</td>"
        f"<td nowrap>{e(f.recurrente_texto)}</td>"
        f"<td>{e(f.salida.avisados_texto)}</td>"
        f"<td nowrap>{e(f.salida.correo_texto)}</td>"
        "</tr>"
        for f in filas_periodo
    ) or '<tr><td colspan="8">Sin partes en este periodo.</td></tr>'
    resumen = ""
    if r.total:
        lineas = [
            ("Por semana" if r.por_semanas else "Por día",
             " · ".join(f"{e(t.etiqueta)}: <b>{t.n}</b>" for t in r.por_dia if t.n)),
            ("Por grupo", " · ".join(f"{e(g)}: <b>{n}</b>" for g, n in r.por_grupo)),
            ("Alumnos con más salidas",
             " · ".join(f"{e(m.nombre)} ({e(m.curso)}): <b>{m.n}</b>" for m in r.mas_salidas[:mas])),
        ]
        resumen = (
            '<table width="100%" cellspacing="0" cellpadding="5" border="1" '
            'style="border-collapse:collapse;font-size:9pt;border-color:#d9e0d5;margin-bottom:10pt">'
            + "".join(f'<tr><td width="24%" style="background:#eef2ec"><b>{titulo}</b></td><td>{texto}</td></tr>'
                      for titulo, texto in lineas)
            + "</table>"
        )
    # Con el estilo de la app puesto (tipografía en píxeles), un <h2> sale diminuto en la impresora: el
    # título va en un párrafo con su tamaño en puntos. Los anchos evitan que se partan fechas y estados.
    cabeceras = "".join(
        f'<th align="left" width="{ancho}%">{titulo}</th>'
        for titulo, ancho in (("Fecha", 12), ("Salida", 8), ("Alumno", 24), ("Grupo", 14), ("Entrega", 9),
                              ("Recurr.", 9), ("Avisados", 12), ("Correo", 12))
    )
    con_filtros = f'<p style="font-size:9.5pt;margin:0 0 2pt">Filtros: {e(filtros)}</p>' if filtros else ""
    return f"""<html><body style="font-family:Arial,Helvetica,sans-serif;color:#1b1f1c">
<p style="font-size:9pt;color:#5a625c;margin:0">{e(centro)} · Jefatura de Estudios</p>
<p style="font-size:15pt;font-weight:bold;margin:4pt 0 2pt">Registro de partes de salida</p>
<p style="font-size:11pt;margin:0 0 2pt"><b>{e(periodo.titulo)}</b></p>
{con_filtros}<p style="font-size:9.5pt;margin:0 0 10pt">{e(r.texto)}</p>
{resumen}
<table width="100%" cellspacing="0" cellpadding="3" border="1" style="border-collapse:collapse;font-size:8pt;border-color:#d9e0d5">
<tr style="background:#eef2ec">{cabeceras}</tr>
{cuerpo}
</table>
<p style="font-size:8pt;color:#5a625c;margin-top:10pt">Impreso el {e(fecha_larga(ahora.date()))} a las {ahora:%H:%M}.
Del {fecha_corta(periodo.desde)} al {fecha_corta(periodo.hasta)}, partes emitidos en este equipo.
Documento interno de Jefatura de Estudios con datos personales: guárdese o destrúyase conforme al RGPD.</p>
</body></html>"""
