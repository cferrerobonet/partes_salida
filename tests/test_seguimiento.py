"""Historial de salidas, partes recurrentes y correo del alumno (dominio, sin pantalla)."""

from datetime import date, datetime

import pytest

from partes_salida.almacen import Almacen, DatosIlegibles
from partes_salida.cifrado import Cifrador
from partes_salida.seguimiento import CORREO, PAPEL, Recurrencia, Salida, Seguimiento, informe_html

LUNES = date(2026, 10, 12)


def por_nombre(alumnos, nombre):
    return next(a for a in alumnos if a.nombre == nombre)


@pytest.fixture
def seguimiento(datos):
    return Seguimiento(Almacen(datos, Cifrador.del_llavero()))


def salida(hora="12:30", dia=LUNES, **kw):
    return Salida.nueva(datetime.combine(dia, datetime.strptime(hora, "%H:%M").time()), kw.pop("entrega", PAPEL),
                        kw.pop("avisados", []), **kw)


def test_importa_el_correo_del_alumno_y_si_falta_el_de_google(alumnos):
    assert por_nombre(alumnos, "MARC").email == "marc.albert@ejemplo.es"
    assert por_nombre(alumnos, "HUGO").email == "hugo.gimeno@ejemplo.es"
    assert por_nombre(alumnos, "IVÁN").email == ""


def test_historial_y_recurrentes_cifrados_y_persistentes(datos, seguimiento, alumnos):
    marc = por_nombre(alumnos, "MARC")
    seguimiento.registrar(marc.id, salida(avisados=["madre"]))
    seguimiento.poner_recurrencia(marc.id, Recurrencia({0: "12:30"}, motivo="Conservatorio"))
    crudo = (datos / "seguimiento.bin").read_bytes()
    assert b"Conservatorio" not in crudo and b"madre" not in crudo and marc.id.encode() not in crudo
    otra = Seguimiento(Almacen(datos, Cifrador.del_llavero()))
    assert otra.salidas(marc.id)[0].avisados == ["madre"]
    assert otra.recurrentes[marc.id].hora(0).strftime("%H:%M") == "12:30"
    with pytest.raises(DatosIlegibles):
        Seguimiento(Almacen(datos, Cifrador(b"\1" * 32)))


def test_reimportar_el_excel_conserva_lo_de_quien_sigue_y_de_las_bajas_solo_sus_partes(contexto):
    sigue, baja = contexto.alumnos[0], contexto.alumnos[1]
    for a in (sigue, baja):
        contexto.seguimiento.registrar(a.id, salida(dia=date.today()))
        contexto.seguimiento.poner_recurrencia(a.id, Recurrencia({1: "10:00"}))
        contexto.poner_patria_potestad(a, a.tutores[0].clave)
        contexto.corregir_correo(a, None, f"nuevo{a.id}@ejemplo.es")
        contexto.poner_autorizacion(a, True)
    contexto.nuevo_padron([a for a in contexto.alumnos if a.id != baja.id], "nuevo.xlsx")
    seg = contexto.seguimiento
    assert sigue.id in seg.patria_potestad and baja.id not in seg.patria_potestad
    assert len(seg.salidas(sigue.id)) == 1 and sigue.id in seg.recurrentes
    assert len(seg.salidas(baja.id)) == 1, "el parte de la baja sigue en el registro este curso"
    assert baja.id not in seg.recurrentes and baja.id not in seg.correcciones and not seg.autorizado(baja.id)


def test_al_dar_de_baja_se_sellan_el_nombre_y_el_grupo_de_sus_partes(contexto):
    baja = contexto.alumnos[1]
    antiguo = contexto.seguimiento.registrar(baja.id, salida(dia=date.today()))  # emitido sin sellar
    sellado = contexto.seguimiento.registrar(baja.id, salida("13:00", dia=date.today(), nombre="OTRO, NOMBRE",
                                                             clase="1º ESO A"))
    contexto.nuevo_padron([a for a in contexto.alumnos if a.id != baja.id], "nuevo.xlsx")
    assert (antiguo.nombre, antiguo.clase) == (baja.nombre_listado, baja.clase)
    assert (sellado.nombre, sellado.clase) == ("OTRO, NOMBRE", "1º ESO A"), "lo ya guardado no se pisa"
    from partes_salida.contexto import Contexto

    reabierto = Contexto(contexto.carpeta).seguimiento.salidas(baja.id)
    assert {(s.nombre, s.clase) for s in reabierto} == {(baja.nombre_listado, baja.clase), ("OTRO, NOMBRE", "1º ESO A")}


@pytest.mark.parametrize(("hoy", "quedan"), [(date(2027, 8, 31), 1), (date(2027, 9, 1), 0)])
def test_los_partes_de_una_baja_duran_hasta_el_fin_de_curso_de_su_salida(seguimiento, hoy, quedan):
    seguimiento.registrar("baja", salida(dia=LUNES))  # curso 2026-2027
    seguimiento.poner_recurrencia("baja", Recurrencia({0: "12:30"}))
    seguimiento.poner_autorizacion("baja", True, hoy=LUNES)
    seguimiento.poner_correccion("baja", "madre", "a@ejemplo.es", "b@ejemplo.es")
    seguimiento.poner_patria_potestad("baja", "madre")
    seguimiento.conservar_solo(["otro"], hoy=hoy)
    assert len(seguimiento.salidas("baja")) == quedan
    assert not (seguimiento.recurrentes or seguimiento.autorizados or seguimiento.correcciones
                or seguimiento.patria_potestad), "lo demás de la baja se borra al momento"


@pytest.mark.parametrize(("hoy", "quedan"), [(date(2027, 8, 31), 1), (date(2027, 9, 1), 0)])
def test_caducar_bajas_borra_solo_los_partes_vencidos_de_quien_no_esta(datos, seguimiento, hoy, quedan):
    seguimiento.registrar("baja", salida(dia=LUNES))
    seguimiento.registrar("sigue", salida(dia=date(2024, 10, 14)))  # curso pasado de quien sigue: se queda
    assert seguimiento.caducar_bajas(["sigue"], hoy=hoy) == 1 - quedan
    assert len(seguimiento.salidas("baja")) == quedan and len(seguimiento.salidas("sigue")) == 1
    assert len(Seguimiento(Almacen(datos, Cifrador.del_llavero())).salidas("baja")) == quedan, "guardado"


def test_al_abrir_la_app_caducan_los_partes_vencidos_de_las_bajas(contexto, datos):
    from partes_salida.contexto import Contexto

    sigue = contexto.alumnos[0]
    contexto.seguimiento.registrar("baja-vieja", salida(dia=date(2024, 10, 14)))
    contexto.seguimiento.registrar("baja-reciente", salida(dia=date.today()))
    contexto.seguimiento.registrar(sigue.id, salida(dia=date(2024, 10, 14)))
    seg = Contexto(datos).seguimiento
    assert seg.salidas("baja-vieja") == [] and "baja-vieja" not in seg.historial
    assert len(seg.salidas("baja-reciente")) == 1 and len(seg.salidas(sigue.id)) == 1
    assert "baja-vieja" not in Seguimiento(Almacen(datos, Cifrador.del_llavero())).historial, "guardado"


def test_caducar_bajas_no_guarda_si_no_cambia_nada(seguimiento, monkeypatch):
    seguimiento.registrar("baja", salida(dia=LUNES))
    guardados = []
    monkeypatch.setattr(seguimiento, "_guardar", lambda: guardados.append(1))
    assert seguimiento.caducar_bajas(["otro"], hoy=date(2027, 8, 31)) == 0 and not guardados


def test_sin_padron_caducar_bajas_no_borra_nada(seguimiento):
    seguimiento.registrar("1", salida(dia=date(2024, 10, 14)))  # curso pasado
    assert seguimiento.caducar_bajas([], hoy=date(2027, 9, 1)) == 0
    assert len(seguimiento.salidas("1")) == 1


def test_vaciar_el_historial_tambien_borra_el_de_las_bajas(contexto):
    baja = contexto.alumnos[1]
    contexto.seguimiento.registrar(baja.id, salida(dia=date.today()))
    contexto.nuevo_padron([a for a in contexto.alumnos if a.id != baja.id], "nuevo.xlsx")
    assert contexto.seguimiento.vaciar_historial(baja.id) == 1
    contexto.seguimiento.registrar(baja.id, salida(dia=date.today()))
    assert contexto.seguimiento.vaciar_historial() == 1 and not contexto.seguimiento.historial
    contexto.seguimiento.registrar(baja.id, salida(dia=date.today()))
    contexto.borrar_datos()
    assert contexto.seguimiento.total_salidas == 0


def test_importar_fotos_no_toca_el_historial(contexto, zip_fotos):
    from partes_salida.importar_fotos import importar_fotos

    a = contexto.alumnos[0]
    contexto.seguimiento.registrar(a.id, salida())
    importar_fotos([zip_fotos], contexto.alumnos, contexto.almacen)
    contexto.fotos_cambiadas()
    assert len(contexto.seguimiento.salidas(a.id)) == 1


def test_vaciar_todos_los_datos_borra_historial_y_recurrentes(contexto, datos):
    a = contexto.alumnos[0]
    contexto.seguimiento.registrar(a.id, salida())
    contexto.seguimiento.poner_recurrencia(a.id, Recurrencia({0: "12:30"}))
    contexto.poner_patria_potestad(a, a.tutores[0].clave)
    contexto.borrar_datos()
    assert not contexto.seguimiento.patria_potestad
    assert not (datos / "seguimiento.bin").exists()
    assert contexto.seguimiento.total_salidas == 0 and not contexto.seguimiento.recurrentes


def test_vaciar_historial_de_uno_y_de_todos_conserva_los_recurrentes(seguimiento):
    seguimiento.registrar("1", salida())
    seguimiento.registrar("1", salida("13:00"))
    seguimiento.registrar("2", salida())
    seguimiento.poner_recurrencia("1", Recurrencia({0: "12:30"}))
    assert seguimiento.vaciar_historial("1") == 2
    assert seguimiento.total_salidas == 1
    assert seguimiento.vaciar_historial() == 1
    assert seguimiento.total_salidas == 0 and "1" in seguimiento.recurrentes


def test_las_salidas_salen_de_la_mas_reciente_a_la_mas_antigua(seguimiento):
    seguimiento.registrar("1", salida("09:00", expedido=datetime(2026, 10, 12, 8, 50)))
    seguimiento.registrar("1", salida("13:00", expedido=datetime(2026, 10, 12, 12, 55)))
    assert [s.momento_salida.hour for s in seguimiento.salidas("1")] == [13, 9]


def test_un_correo_a_medias_al_cerrar_queda_sin_confirmar(datos, seguimiento):
    seguimiento.registrar("1", salida(avisados=["madre"]))
    assert seguimiento.salidas("1")[0].correo == "enviando"
    otra = Seguimiento(Almacen(datos, Cifrador.del_llavero()))
    assert otra.salidas("1")[0].correo_texto == "Sin confirmar"


def test_partes_del_dia_solo_de_las_etapas_visibles_y_por_hora(contexto):
    marc, nerea, pau = (por_nombre(contexto.alumnos, n) for n in ("MARC", "NEREA", "PAU"))  # CFS, BAC, ESO
    seg = contexto.seguimiento
    seg.poner_recurrencia(marc.id, Recurrencia({0: "12:30", 2: "12:30"}))
    seg.poner_recurrencia(pau.id, Recurrencia({0: "10:00"}))
    seg.poner_recurrencia(nerea.id, Recurrencia({1: "11:00"}))
    lunes = seg.partes_del_dia(LUNES, contexto.por_id, None)
    assert [(p.alumno.nombre, f"{p.salida:%H:%M}") for p in lunes] == [("PAU", "10:00"), ("MARC", "12:30")]
    assert [p.alumno.nombre for p in seg.partes_del_dia(LUNES, contexto.por_id, {"CFS"})] == ["MARC"]
    assert seg.partes_del_dia(date(2026, 10, 17), contexto.por_id, None) == []  # sábado
    seg.registrar(marc.id, Salida.nueva(datetime(2026, 10, 12, 12, 30), PAPEL, [], recurrente=True))
    marc_hoy = next(p for p in seg.partes_del_dia(LUNES, contexto.por_id, None) if p.alumno.id == marc.id)
    assert marc_hoy.emitido is not None
    assert seg.emitido_hoy(marc.id, date(2026, 10, 14)) is None  # el miércoles vuelve a estar pendiente


def test_resumen_de_la_rejilla_agrupa_dias_por_hora():
    assert Recurrencia({0: "12:30", 2: "12:30", 4: "13:15"}).resumen == "L, X 12:30 · V 13:15"
    r = Recurrencia.de_dict(Recurrencia({1: "09:00"}, entrega=CORREO).a_dict())
    assert r.horas == {1: "09:00"} and r.entrega == CORREO


def test_informe_imprimible_del_historial(alumnos):
    marc = por_nombre(alumnos, "MARC")
    html = informe_html(marc, [salida(avisados=["madre", "alumno"], entrega=CORREO)], "Centro <de prueba>")
    assert "ALBERT FERRANDO, MARC" in html and "Centro &lt;de prueba&gt;" in html
    assert "12/10/2026" in html and "Por correo al alumno" in html and "madre, alumno" in html
    assert "Sin salidas registradas" in informe_html(marc, [], "C")


def test_correo_del_alumno_con_el_parte_y_aviso_a_la_familia(alumnos, datos):
    from partes_salida.ajustes import GestorAjustes
    from partes_salida.correo import ParteAdjunto, mensajes_del_parte

    marc = por_nombre(alumnos, "MARC")
    parte = ParteAdjunto(b"\x89PNG-parte", b"%PDF-parte", "Parte de salida ALBERT FERRANDO, MARC")
    gestor = GestorAjustes(datos)
    cuando = datetime(2026, 10, 12, 12, 30)
    familia, alumno = mensajes_del_parte(gestor, marc, cuando, ["rosa@ejemplo.es"], True, parte)
    assert alumno["To"] == "marc.albert@ejemplo.es" and alumno["Subject"].startswith("Tu parte de salida")
    assert "Hola, Marc" in alumno.get_body(("plain",)).get_content()
    for m in (familia, alumno):
        adjuntos = [p for p in m.iter_attachments() if p.get_content_type() == "application/pdf"]
        assert adjuntos and adjuntos[0].get_payload(decode=True) == b"%PDF-parte"
        assert 'alt="Parte de salida"' in m.get_body(("html",)).get_content()
    assert familia["To"] == "rosa@ejemplo.es" and "Estimada familia" in familia.get_body(("plain",)).get_content()
    assert len(mensajes_del_parte(gestor, marc, cuando, [], False, parte)) == 0
    ivan = por_nombre(alumnos, "IVÁN")
    assert mensajes_del_parte(gestor, ivan, cuando, [], True, parte) == [], "sin correo no hay parte por correo"


def test_paginacion_como_en_web_pedidos():
    from partes_salida.ui.listado import texto_recuento, ventana_paginas

    assert ventana_paginas(1, 10) == [1, 2, 3, 4, 5]
    assert ventana_paginas(6, 10) == [4, 5, 6, 7, 8]
    assert ventana_paginas(10, 10) == [6, 7, 8, 9, 10], "siempre cinco números, también al final"
    assert ventana_paginas(9, 10) == [6, 7, 8, 9, 10]
    assert ventana_paginas(1, 12) == [1, 2, 3, 4, 5]
    assert ventana_paginas(6, 12) == [4, 5, 6, 7, 8]
    assert ventana_paginas(12, 12) == [8, 9, 10, 11, 12]
    assert ventana_paginas(3, 3) == [1, 2, 3]
    assert ventana_paginas(1, 1) == [1]
    assert texto_recuento(2, 10, 42, "salidas") == "Mostrando 11–20 de 42 salidas"
    assert texto_recuento(1, 10, 0, "salidas") == "Sin resultados"


def test_correos_corregidos_sobreviven_a_reimportar_y_a_reabrir(contexto, alumnos):
    from partes_salida.contexto import Contexto

    nerea = por_nombre(contexto.alumnos, "NEREA")
    lucia = por_nombre(contexto.alumnos, "LUCÍA")
    madre = nerea.tutores[0]
    educamos = madre.email
    contexto.corregir_correo(nerea, madre, "amparo@ejemplo.es")
    contexto.corregir_correo(lucia, None, "lucia@ejemplo.es")  # sin correo en Educamos: se le pone
    assert madre.email == "amparo@ejemplo.es" and lucia.email == "lucia@ejemplo.es"
    # Reimportar el mismo Excel y reabrir la app: siguen
    contexto.nuevo_padron(alumnos, "alumnos.xlsx")
    assert por_nombre(contexto.alumnos, "NEREA").tutores[0].email == "amparo@ejemplo.es"
    otro = Contexto(contexto.carpeta)
    assert por_nombre(otro.alumnos, "NEREA").tutores[0].email == "amparo@ejemplo.es"
    assert por_nombre(otro.alumnos, "LUCÍA").email == "lucia@ejemplo.es"
    # Lo guardado en el padrón es lo de Educamos
    assert otro.almacen.cargar_padron().alumnos[1].tutores[0].email == educamos
    # Quitarla devuelve el de Educamos
    otro.corregir_correo(por_nombre(otro.alumnos, "NEREA"), por_nombre(otro.alumnos, "NEREA").tutores[0], "")
    assert por_nombre(otro.alumnos, "NEREA").tutores[0].email == educamos
    assert nerea.id not in otro.seguimiento.correcciones
    # Educamos trae otro correo para Lucía: manda Educamos y la corrección se olvida
    nuevos = [type(a).de_dict(a.a_dict()) for a in otro.alumnos]
    por_nombre(nuevos, "LUCÍA").email = "lucia.quiles@ejemplo.es"
    otro.nuevo_padron(nuevos, "nuevo.xlsx")
    assert por_nombre(otro.alumnos, "LUCÍA").email == "lucia.quiles@ejemplo.es"
    assert not otro.seguimiento.correcciones


def test_correos_corregidos_se_borran_con_la_baja_y_al_vaciar(contexto):
    sigue, baja = contexto.alumnos[0], contexto.alumnos[1]
    for a in (sigue, baja):
        contexto.corregir_correo(a, None, f"nuevo{a.id}@ejemplo.es")
    contexto.nuevo_padron([a for a in contexto.alumnos if a.id != baja.id], "nuevo.xlsx")
    assert set(contexto.seguimiento.correcciones) == {sigue.id}
    contexto.borrar_datos()
    assert not contexto.seguimiento.correcciones
