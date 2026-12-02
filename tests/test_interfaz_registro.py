"""Ventana «Registro de partes» con pytest-qt (sin pantalla): periodo, filtros, resumen, A4 e historial."""

from datetime import date, timedelta

import pytest
from PyQt6.QtCore import Qt, QTime

from partes_salida.registro import FECHAS, HOY, MES, SEMANA
from tests import ficticios

pytestmark = pytest.mark.ui
LUNES = date(2026, 10, 12)
VIERNES = LUNES + timedelta(days=4)


@pytest.fixture
def con_partes(contexto):
    for id_alumno, salida in ficticios.partes_de_muestra(contexto.alumnos, LUNES):
        contexto.seguimiento.registrar(id_alumno, salida)
    return contexto


@pytest.fixture
def registro(qtbot, con_partes):
    from partes_salida.ui.registro import DialogoRegistro

    d = DialogoRegistro(con_partes, hoy=VIERNES)
    qtbot.addWidget(d)
    d.show()
    return d


def test_abre_en_la_semana_con_su_resumen_y_la_tabla_paginada(registro):
    d = registro
    assert d.periodo.tipo == SEMANA and d.chips[SEMANA].isChecked()
    assert d.titulo_periodo.text() == "Semana del 12 al 18 de octubre de 2026"
    assert not d.caja_fechas.isVisibleTo(d), "las fechas solo se ven en «Entre fechas»"
    assert d.tabla.total == 23 and d.tabla.recuento.text() == "Mostrando 1–10 de 23 partes"
    assert d.tabla.paginacion.isVisibleTo(d)
    assert [d.tabla.tabla.horizontalHeaderItem(c).text() for c in range(8)] == [
        "Fecha", "Salida", "Alumno", "Grupo", "Entrega", "Recurrente", "Avisados", "Correo"]
    primera = [d.tabla.tabla.item(0, c).text() for c in range(8)]
    assert primera == ["vie 16/10/2026", "13:15", "ALBERT FERRANDO, MARC", "1º SEA", "Correo", "Sí", "alumno", "Enviado"]
    assert d.rotulo_total.text() == "Total del periodo" and d.cifra_total.text() == "23"
    assert "12 alumnos" in d.detalle_total.text() and "19 en papel · 4 por correo" in d.detalle_total.text()
    assert d.rebotados.text() == "2 correos rebotados"
    assert d.por_grupo.textos() == ["2º AUT 5", "1º SEA 3", "2º Bach. Ciencias C 3", "y 9 grupos más"]
    assert d.mas_salidas.textos()[0] == "GIMENO VIDAL, HUGO · 2º AUT 5" and d.mas_salidas.textos()[-1] == "y 9 alumnos más"
    assert d.barras.accessibleDescription().startswith("Lunes, 12 de octubre de 2026: 4 partes. Martes")
    assert d.barras.tramo_en(d.barras.width() / 2).descripcion == "Miércoles, 14 de octubre de 2026: 6 partes"
    assert not d.tabla.limpiar.isEnabled()


def test_chips_de_periodo_y_flechas(qtbot, registro):
    d = registro
    qtbot.mouseClick(d.anterior, Qt.MouseButton.LeftButton)
    assert d.titulo_periodo.text() == "Semana del 5 al 11 de octubre de 2026" and d.tabla.total == 11
    qtbot.mouseClick(d.siguiente, Qt.MouseButton.LeftButton)
    qtbot.mouseClick(d.siguiente, Qt.MouseButton.LeftButton)
    assert d.tabla.total == 0 and d.tabla.recuento.text() == "Sin resultados"
    assert d.cifra_total.text() == "0" and d.detalle_total.text() == "Sin partes en este periodo"
    assert not d.boton_imprimir.isEnabled()
    qtbot.mouseClick(d.chips[HOY], Qt.MouseButton.LeftButton)
    assert d.titulo_periodo.text() == "Viernes, 16 de octubre de 2026" and d.tabla.total == 5, "el chip vuelve a hoy"
    qtbot.mouseClick(d.anterior, Qt.MouseButton.LeftButton)
    assert d.titulo_periodo.text() == "Jueves, 15 de octubre de 2026" and d.tabla.total == 3
    qtbot.mouseClick(d.chips[MES], Qt.MouseButton.LeftButton)
    assert d.titulo_periodo.text() == "Octubre de 2026" and d.tabla.total == 23 + 11 + 4
    assert d.rotulo_dias.text() == "Por día"


def test_entre_fechas_con_sus_campos_y_un_tramo_largo_por_semanas(qtbot, registro):
    d = registro
    qtbot.mouseClick(d.chips[FECHAS], Qt.MouseButton.LeftButton)
    assert d.caja_fechas.isVisibleTo(d) and d.tabla.total == 23, "parte de la semana que se estaba viendo"
    assert (d.desde.date().toPyDate(), d.hasta.date().toPyDate()) == (LUNES, date(2026, 10, 18))
    d.desde.setDate(date(2026, 10, 7))
    d.hasta.setDate(date(2026, 10, 13))
    assert d.titulo_periodo.text() == "Del 7 al 13 de octubre de 2026" and d.tabla.total == 3 + 1 + 3 + 4 + 5
    qtbot.mouseClick(d.anterior, Qt.MouseButton.LeftButton)
    assert d.desde.date().toPyDate() == date(2026, 9, 30) and d.hasta.date().toPyDate() == date(2026, 10, 6)
    d.hasta.setDate(date(2026, 9, 1))  # al revés: se ordenan
    assert d.titulo_periodo.text() == "Del 1 al 30 de septiembre de 2026"
    d.poner_fechas(date(2026, 9, 1), VIERNES)
    assert d.rotulo_dias.text() == "Por semana" and d.cifra_total.text() == str(23 + 3 * 11)


def test_filtros_y_limpiar_filtros(qtbot, registro):
    d = registro
    assert [d.f_etapa.itemText(i) for i in range(d.f_etapa.count())] == [
        "Todas las etapas", "Infantil", "Primaria", "ESO", "Bachillerato", "G. Básico", "G. Medio", "G. Superior"]
    d.f_etapa.setCurrentIndex(d.f_etapa.findData("CFS"))
    assert d.tabla.total == 5 + 3 + 1 and d.rotulo_total.text() == "Total con los filtros"
    assert [d.f_curso.itemText(i) for i in range(d.f_curso.count())] == ["Todos los grupos", "1º ARI", "1º SEA", "2º AUT"]
    d.f_curso.setCurrentIndex(d.f_curso.findData("2º AUT"))
    assert d.tabla.total == 5 and d.por_grupo.textos() == ["2º AUT 5"]
    d.f_etapa.setCurrentIndex(0)
    assert d.f_curso.currentIndex() == 0 and d.tabla.total == 23, "cambiar de etapa quita el grupo"
    d.f_entrega.setCurrentIndex(2)
    assert d.tabla.total == 4
    d.f_recurrente.setCurrentIndex(2)
    assert d.tabla.total == 1 and d.tabla.tabla.item(0, 2).text() == "BELTRÁN ROIG, NEREA"
    d.f_entrega.setCurrentIndex(0)
    d.f_recurrente.setCurrentIndex(0)
    d.f_correo.setCurrentIndex(d.f_correo.findText("Rebotado"))
    assert d.tabla.total == 2 and {d.tabla.tabla.item(r, 7).text() for r in range(2)} == {"Rebotado"}
    assert d.tabla.limpiar.isEnabled(), "«Limpiar filtros» también vale para los filtros de la ventana"
    d.tabla.buscador.setText("no hay nadie")
    assert d.tabla.total == 0
    qtbot.mouseClick(d.tabla.limpiar, Qt.MouseButton.LeftButton)
    assert d.tabla.total == 23 and not d.tabla.buscador.text() and not d.filtro().activo
    assert d.f_correo.currentIndex() == 0 and not d.tabla.limpiar.isEnabled()
    assert d.rotulo_total.text() == "Total del periodo"


def test_el_buscador_tambien_cambia_el_resumen_y_lo_que_se_imprime(qtbot, registro, monkeypatch):
    from partes_salida.ui import registro as ui_registro

    d = registro
    d.tabla.buscador.setText("beltran")
    assert d.tabla.total == 3 and d.cifra_total.text() == "3" and d.rotulo_total.text() == "Total con los filtros"
    assert d.mas_salidas.textos() == ["BELTRÁN ROIG, NEREA · 2º Bach. Ciencias C 3"]
    impresos = []
    monkeypatch.setattr(ui_registro, "imprimir_documento", lambda html, titulo, padre: impresos.append((titulo, html)) or True)
    qtbot.mouseClick(d.boton_imprimir, Qt.MouseButton.LeftButton)
    titulo, html = impresos[0]
    assert titulo == "Registro de partes · Semana del 12 al 18 de octubre de 2026"
    assert html.count("<tr><td nowrap>") == 3 and "Filtros: búsqueda «beltran»" in html and "3 partes · 1 alumno" in html
    d.tabla.limpiar_filtros()
    d.tabla._ordenar_por(1)  # por hora de salida, de menor a mayor: el A4 sale en el orden de la tabla
    d.imprimir()
    html = impresos[1][1]
    assert html.count("<tr><td nowrap>") == 23, "todas las páginas, no solo la que se ve"
    assert html.index("<td nowrap>09:15") < html.index("<td nowrap>13:20") and "Filtros" not in html


def test_solo_las_etapas_visibles_del_equipo(qtbot, con_partes):
    from partes_salida.ui.registro import DialogoRegistro

    con_partes.gestor.poner(etapas_ocultas=["INF", "PRI", "ESO", "BAC"])
    d = DialogoRegistro(con_partes, hoy=VIERNES)
    qtbot.addWidget(d)
    assert [d.f_etapa.itemText(i) for i in range(1, d.f_etapa.count())] == ["G. Básico", "G. Medio", "G. Superior"]
    assert d.tabla.total == 23 - 4 - 4 - 1, "sin ESO, Bachillerato ni Primaria"
    assert "Bach" not in " ".join(d.por_grupo.textos()) and d.f_curso.findText("4º ESO B") == -1


def test_doble_clic_abre_el_historial_del_alumno(qtbot, registro, monkeypatch):
    from partes_salida.ui import registro as ui_registro

    abiertos = []
    monkeypatch.setattr(ui_registro.DialogoHistorial, "exec", lambda self: abiertos.append(self))
    d = registro
    d.tabla.buscador.setText("navarro")
    d.tabla.tabla.selectRow(0)
    d.tabla.tabla.itemDoubleClicked.emit(d.tabla.tabla.item(0, 2))
    assert abiertos[0].alumno.nombre == "IVÁN" and abiertos[0].tabla.total == 1 + 1, "el de la semana y uno anterior"
    assert abiertos[0].parent() is d
    d.abrir_historial(None)
    assert len(abiertos) == 1


def test_se_actualiza_si_cambia_el_estado_de_un_correo(registro, con_partes):
    d = registro
    fila = next(f for f in d.tabla.visibles() if f.salida.correo == "no enviado")
    con_partes.seguimiento.marcar_rebote(fila.id_alumno, fila.salida.id, ["rafa.navarro@ejemplo.es"])
    con_partes.seguimiento_cambiado.emit()
    assert d.rebotados.text() == "3 correos rebotados"


def test_la_barra_abre_el_registro_y_cada_parte_emitido_guarda_nombre_y_grupo(qtbot, contexto, monkeypatch):
    from partes_salida.ui import ventana as ui_ventana

    monkeypatch.setattr(ui_ventana, "imprimir_varios", lambda partes, ctx, padre: True)
    monkeypatch.setattr("partes_salida.ui.envios.contrasena_smtp", lambda a: "clave")
    monkeypatch.setattr("partes_salida.ui.envios.enviar", lambda msg, a, c: None)
    abiertos = []
    monkeypatch.setattr(ui_ventana.VentanaPrincipal, "_abrir", staticmethod(abiertos.append))
    v = ui_ventana.VentanaPrincipal(contexto)
    qtbot.addWidget(v)
    v.show()
    assert v.boton_registro.isVisible() and v.boton_registro.accessibleName() == "Registro de partes"
    v.buscador.setText("beltran")
    v.actualizar_lista()
    qtbot.wait(10)
    v.hora.setTime(QTime(12, 30))
    v.imprimir()
    nerea = v.ficha.alumno
    guardada = contexto.seguimiento.salidas(nerea.id)[0]
    assert (guardada.nombre, guardada.clase) == ("BELTRÁN ROIG, NEREA", "2BACC")
    qtbot.waitUntil(lambda: contexto.seguimiento.salidas(nerea.id)[0].correo != "enviando", timeout=3000)
    qtbot.mouseClick(v.boton_registro, Qt.MouseButton.LeftButton)
    d = abiertos[0]
    qtbot.addWidget(d)
    assert d.windowTitle() == "Registro de partes" and d.periodo.tipo == SEMANA
    d.elegir(HOY)
    assert d.tabla.total == 1 and d.tabla.tabla.item(0, 3).text() == "2º Bach. Ciencias C"
    contexto.borrar_datos()
    assert not v.boton_registro.isVisible(), "sin datos importados no hay registro que abrir"
