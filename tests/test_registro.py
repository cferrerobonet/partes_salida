"""Registro de partes: consulta por periodo, filtros y resúmenes (dominio, sin pantalla)."""

from datetime import date, datetime

import pytest

from partes_salida.almacen import Almacen
from partes_salida.cifrado import Cifrador
from partes_salida.modelo import Alumno
from partes_salida.registro import (
    FECHAS,
    HOY,
    MES,
    SEMANA,
    Filtro,
    Periodo,
    alumno_de,
    consultar,
    filas,
    informe_registro_html,
    resumir,
)
from partes_salida.seguimiento import CORREO, PAPEL, Salida, Seguimiento
from tests import ficticios

LUNES = date(2026, 10, 12)
SEMANA_MUESTRA = Periodo.de(SEMANA, LUNES)


def por_nombre(alumnos, nombre):
    return next(a for a in alumnos if a.nombre == nombre)


def parte(dia, hora="12:30", **kw):
    return Salida.nueva(datetime.combine(dia, datetime.strptime(hora, "%H:%M").time()), kw.pop("entrega", PAPEL),
                        kw.pop("avisados", []), **kw)


@pytest.fixture
def muestra(alumnos):
    """Historial inventado (`ficticios.partes_de_muestra`) y padrón, como los ve el registro."""
    historial: dict[str, list[Salida]] = {}
    for id_alumno, s in ficticios.partes_de_muestra(alumnos, LUNES):
        historial.setdefault(id_alumno, []).append(s)
    return historial, {a.id: a for a in alumnos}


def test_periodos_de_hoy_semana_y_mes():
    miercoles = date(2026, 12, 2)
    assert Periodo.de(HOY, miercoles) == Periodo(HOY, miercoles, miercoles)
    semana = Periodo.de(SEMANA, miercoles)
    assert (semana.desde, semana.hasta) == (date(2026, 11, 30), date(2026, 12, 6)), "de lunes a domingo"
    mes = Periodo.de(MES, miercoles)
    assert (mes.desde, mes.hasta, mes.dias) == (date(2026, 12, 1), date(2026, 12, 31), 31)
    assert Periodo.de(MES, date(2028, 2, 10)).hasta == date(2028, 2, 29), "febrero bisiesto"
    assert Periodo.entre(date(2026, 11, 27), date(2026, 11, 16)) == Periodo(FECHAS, date(2026, 11, 16), date(2026, 11, 27))


def test_flechas_al_periodo_anterior_y_siguiente():
    miercoles = date(2026, 12, 2)
    assert Periodo.de(HOY, miercoles).mover(-1).desde == date(2026, 12, 1)
    assert Periodo.de(SEMANA, miercoles).mover(1) == Periodo(SEMANA, date(2026, 12, 7), date(2026, 12, 13))
    assert Periodo.de(MES, miercoles).mover(1) == Periodo(MES, date(2027, 1, 1), date(2027, 1, 31)), "cambia de año"
    assert Periodo.de(MES, date(2027, 3, 31)).mover(-1) == Periodo(MES, date(2027, 2, 1), date(2027, 2, 28))
    tramo = Periodo.entre(date(2026, 11, 16), date(2026, 11, 27))  # 12 días
    assert tramo.mover(-1) == Periodo(FECHAS, date(2026, 11, 4), date(2026, 11, 15)), "un tramo igual de largo, pegado"
    assert tramo.mover(1).mover(-1) == tramo


def test_titulos_de_los_periodos():
    assert Periodo.de(HOY, date(2026, 12, 2)).titulo == "Miércoles, 2 de diciembre de 2026"
    assert Periodo.de(SEMANA, date(2026, 12, 9)).titulo == "Semana del 7 al 13 de diciembre de 2026"
    assert Periodo.de(SEMANA, date(2026, 12, 2)).titulo == "Semana del 30 de noviembre al 6 de diciembre de 2026"
    assert Periodo.de(SEMANA, date(2026, 12, 30)).titulo == "Semana del 28 de diciembre de 2026 al 3 de enero de 2027"
    assert Periodo.de(MES, date(2026, 12, 2)).titulo == "Diciembre de 2026"
    assert Periodo.entre(date(2026, 11, 16), date(2026, 11, 27)).titulo == "Del 16 al 27 de noviembre de 2026"


def test_un_parte_cuenta_en_el_dia_de_su_salida_con_los_extremos_dentro():
    domingo, lunes_siguiente = date(2026, 10, 18), date(2026, 10, 19)
    historial = {
        "1": [parte(LUNES, "00:00"), parte(domingo, "23:59"), parte(lunes_siguiente, "00:00")],
        # Expedido el viernes para el lunes: es del lunes
        "2": [parte(LUNES, "09:00", expedido=datetime(2026, 10, 9, 13, 0))],
    }
    semana = consultar(historial, {}, SEMANA_MUESTRA)
    assert [(f.id_alumno, f"{f.salida.momento_salida:%d %H:%M}") for f in semana] == [
        ("1", "18 23:59"), ("2", "12 09:00"), ("1", "12 00:00")], "la más reciente primero"
    assert len(consultar(historial, {}, Periodo.de(HOY, LUNES))) == 2
    assert len(consultar(historial, {}, Periodo.de(MES, LUNES))) == 4
    assert consultar(historial, {}, Periodo.de(HOY, date(2026, 10, 13))) == []


def test_consulta_de_la_semana_el_mes_y_entre_fechas(muestra):
    historial, por_id = muestra
    assert len(consultar(historial, por_id, SEMANA_MUESTRA)) == len(ficticios.SEMANA_DE_PARTES) == 23
    assert len(consultar(historial, por_id, SEMANA_MUESTRA.mover(-1))) == 11
    assert len(consultar(historial, por_id, Periodo.de(HOY, date(2026, 10, 14)))) == 6
    assert len(consultar(historial, por_id, Periodo.entre(date(2026, 10, 9), date(2026, 10, 13)))) == 3 + 4 + 5
    # Octubre: la semana de muestra, la anterior y el jueves 1 y el viernes 2 de la otra
    assert len(consultar(historial, por_id, Periodo.de(MES, LUNES))) == 23 + 11 + (1 + 3)
    assert consultar(historial, por_id, SEMANA_MUESTRA.mover(1)) == []


def test_filtros_de_etapa_grupo_entrega_recurrente_y_correo(muestra):
    historial, por_id = muestra

    def nombres(**filtro):
        return sorted({f.nombre.split(", ")[1] for f in consultar(historial, por_id, SEMANA_MUESTRA, Filtro(**filtro))})

    assert nombres(etapa="ESO") == ["LAIA", "MARTA", "PAU"]
    assert nombres(etapa="BAC") == ["AITANA", "NEREA"], "Humanidades va con Bachillerato"
    assert nombres(etapa="CFS", curso="2º AUT") == ["HUGO"]
    assert nombres(entrega=CORREO) == ["MARC", "NEREA"]
    assert nombres(recurrente=True) == ["HUGO", "MARC"]
    assert len(consultar(historial, por_id, SEMANA_MUESTRA, Filtro(recurrente=False))) == 23 - 8
    rebotados = consultar(historial, por_id, SEMANA_MUESTRA, Filtro(correo="rebotado"))
    assert [(f.nombre, f.dia.day) for f in rebotados] == [("DOMÉNECH SANZ, CARLA", 15), ("DOMÉNECH SANZ, CARLA", 13)]
    assert nombres(correo="") == ["JORDI", "NEREA", "SARA"], "partes sin correo"
    assert nombres(etapa="CFS", entrega=PAPEL, recurrente=False) == ["IVÁN"], "los filtros se suman"
    assert not Filtro().activo and Filtro(correo="").activo and Filtro(recurrente=False).activo
    assert Filtro(etapa="CFB", entrega=PAPEL, recurrente=True, correo="rebotado").texto == \
        "G. Básico · en papel · recurrentes · correo rebotado"


def test_solo_las_etapas_visibles_en_el_equipo(muestra):
    historial, por_id = muestra
    visibles = consultar(historial, por_id, SEMANA_MUESTRA, visibles={"CFM", "CFS"})
    assert {f.etapa_codigo for f in visibles} == {"CFM", "CFS"} and len(visibles) == 5 + 3 + 1 + 2 + 2
    assert consultar(historial, por_id, SEMANA_MUESTRA, Filtro(etapa="ESO"), visibles={"CFS"}) == []


def test_resumen_total_por_dia_por_grupo_y_quien_sale_mas(muestra):
    historial, por_id = muestra
    r = resumir(consultar(historial, por_id, SEMANA_MUESTRA), SEMANA_MUESTRA)
    assert (r.total, r.alumnos, r.papel, r.correo, r.recurrentes, r.rebotados) == (23, 12, 19, 4, 8, 2)
    assert [(t.etiqueta, t.n) for t in r.por_dia] == [
        ("lun 12/10", 4), ("mar 13/10", 5), ("mié 14/10", 6), ("jue 15/10", 3), ("vie 16/10", 5)]
    assert not r.por_semanas and r.por_dia[2].descripcion == "Miércoles, 14 de octubre de 2026: 6 partes"
    assert r.por_grupo[:3] == [("2º AUT", 5), ("1º SEA", 3), ("2º Bach. Ciencias C", 3)], "de más a menos; empate, por nombre"
    assert [(m.nombre, m.curso, m.n) for m in r.mas_salidas[:4]] == [
        ("GIMENO VIDAL, HUGO", "2º AUT", 5), ("ALBERT FERRANDO, MARC", "1º SEA", 3),
        ("BELTRÁN ROIG, NEREA", "2º Bach. Ciencias C", 3), ("CASTELLÓ MIRA, PAU", "4º ESO B", 2)]
    assert r.texto == "23 partes · 12 alumnos · 19 en papel · 4 por correo · 8 recurrentes · 2 correos rebotados"
    vacio = resumir([], SEMANA_MUESTRA)
    assert vacio.total == 0 and [t.n for t in vacio.por_dia] == [0] * 5 and vacio.texto == "Sin partes en este periodo"


def test_por_dia_lleva_los_dias_sin_partes_y_el_fin_de_semana_solo_si_tiene():
    sabado = date(2026, 10, 17)
    r = resumir(consultar({"1": [parte(LUNES), parte(sabado)]}, {}, SEMANA_MUESTRA), SEMANA_MUESTRA)
    assert [(t.desde.day, t.n) for t in r.por_dia] == [(12, 1), (13, 0), (14, 0), (15, 0), (16, 0), (17, 1)]
    un_domingo = Periodo.de(HOY, date(2026, 10, 18))
    assert [t.n for t in resumir([], un_domingo).por_dia] == [0], "un día suelto sale aunque sea domingo"


def test_un_periodo_largo_se_resume_por_semanas(muestra):
    historial, por_id = muestra
    periodo = Periodo.entre(date(2026, 9, 23), date(2026, 10, 16))  # de miércoles a viernes: 24 días
    assert not resumir([], periodo).por_semanas
    periodo = Periodo.entre(date(2026, 9, 9), date(2026, 10, 16))  # 38 días
    r = resumir(consultar(historial, por_id, periodo), periodo)
    assert r.por_semanas and sum(t.n for t in r.por_dia) == r.total == 23 + 3 * 11
    assert (r.por_dia[0].desde, r.por_dia[0].hasta) == (date(2026, 9, 9), date(2026, 9, 13)), "la primera, recortada"
    assert [(t.etiqueta, t.n) for t in r.por_dia[-2:]] == [("05/10–11/10", 11), ("12/10–16/10", 23)]
    assert r.por_dia[-1].descripcion == "Semana del 12 al 16 de octubre de 2026: 23 partes"


def test_cada_parte_guarda_el_nombre_y_el_grupo_del_momento(datos, alumnos):
    marc = por_nombre(alumnos, "MARC")
    seg = Seguimiento(Almacen(datos, Cifrador.del_llavero()))
    seg.registrar(marc.id, parte(LUNES, nombre=marc.nombre_listado, clase=marc.clase))
    crudo = (datos / "seguimiento.bin").read_bytes()
    assert b"ALBERT" not in crudo and b"1CFS-SEA" not in crudo, "cifrados, como el resto"
    guardada = Seguimiento(Almacen(datos, Cifrador.del_llavero())).salidas(marc.id)[0]
    assert (guardada.nombre, guardada.clase) == ("ALBERT FERRANDO, MARC", "1CFS-SEA")
    # El curso siguiente Educamos lo trae en 2º: el parte sigue siendo de 1º SEA
    ahora = Alumno.de_dict({**marc.a_dict(), "clase": "2CFS-SEA"})
    fila = filas({marc.id: [guardada]}, {marc.id: ahora})[0]
    assert (fila.nombre, fila.curso, fila.etapa_codigo, fila.baja) == ("ALBERT FERRANDO, MARC", "1º SEA", "CFS", False)


def test_un_archivo_anterior_sin_nombre_ni_grupo_sigue_valiendo_y_los_toma_del_padron(datos, alumnos):
    marc = por_nombre(alumnos, "MARC")
    almacen = Almacen(datos, Cifrador.del_llavero())
    almacen.guardar_seguimiento({"version": 1, "historial": {marc.id: [
        {"expedido": "2026-10-12T12:20", "salida": "2026-10-12T12:30", "entrega": "papel", "recurrente": False,
         "avisados": ["madre"], "correo": "enviado", "equipo": "", "id": "a1", "mensajes": [], "rebotes": [],
         "compania": "-"},
    ]}})
    seg = Seguimiento(almacen)
    assert (seg.salidas(marc.id)[0].nombre, seg.salidas(marc.id)[0].clase) == ("", "")
    fila = consultar(seg.historial, {marc.id: marc}, SEMANA_MUESTRA)[0]
    assert (fila.nombre, fila.curso, fila.baja) == ("ALBERT FERRANDO, MARC", "1º SEA", False)


def test_el_parte_de_quien_ya_no_esta_en_el_padron_conserva_su_nombre_y_su_grupo(alumnos):
    nerea = por_nombre(alumnos, "NEREA")
    historial = {nerea.id: [parte(LUNES, nombre=nerea.nombre_listado, clase=nerea.clase)], "9": [parte(LUNES)]}
    con_nombre, sin_nombre = sorted(consultar(historial, {}, SEMANA_MUESTRA), key=lambda f: f.id_alumno != nerea.id)
    assert (con_nombre.nombre, con_nombre.curso, con_nombre.baja) == ("BELTRÁN ROIG, NEREA", "2º Bach. Ciencias C", True)
    assert consultar(historial, {}, SEMANA_MUESTRA, Filtro(etapa="BAC")) == [con_nombre]
    reconstruido = alumno_de(con_nombre, {})
    assert (reconstruido.id, reconstruido.nombre_listado, reconstruido.curso) == (
        nerea.id, "BELTRÁN ROIG, NEREA", "2º Bach. Ciencias C")
    assert alumno_de(con_nombre, {nerea.id: nerea}) is nerea
    assert (sin_nombre.nombre, sin_nombre.etapa_codigo, sin_nombre.baja) == ("—", "OTR", True)


def test_informe_imprimible_del_registro(muestra):
    historial, por_id = muestra
    partes = consultar(historial, por_id, SEMANA_MUESTRA)
    html = informe_registro_html(SEMANA_MUESTRA, partes, "Centro <de prueba>", "ESO · búsqueda «a&b»",
                                 ahora=datetime(2026, 10, 16, 14, 5))
    assert "Centro &lt;de prueba&gt;" in html and "Semana del 12 al 18 de octubre de 2026" in html
    assert "Filtros: ESO · búsqueda «a&amp;b»" in html
    assert "23 partes · 12 alumnos · 19 en papel · 4 por correo · 8 recurrentes · 2 correos rebotados" in html
    assert "mié 14/10: <b>6</b>" in html and "2º AUT: <b>5</b>" in html
    assert "GIMENO VIDAL, HUGO (2º AUT): <b>5</b>" in html
    assert html.count("<tr><td nowrap>") == 23, "una fila por parte"
    assert html.index("16/10/2026</td><td nowrap>13:15") < html.index("12/10/2026</td><td nowrap>10:15"), "en el orden recibido"
    assert "Impreso el viernes, 16 de octubre de 2026 a las 14:05" in html and "RGPD" in html
    # Con la tipografía de la app (en píxeles), un <h2> sale diminuto en la impresora: título en puntos
    assert "<h2" not in html and 'font-size:15pt;font-weight:bold;margin:4pt 0 2pt">Registro de partes de salida' in html
    vacio = informe_registro_html(SEMANA_MUESTRA, [], "C")
    assert "Sin partes en este periodo." in vacio and "Por grupo" not in vacio and "Filtros" not in vacio
