# Pendiente y hoja de ruta

Única lista de trabajo del proyecto. Lo más reciente arriba en cada tabla.

## Datos que faltan (los aporta CarlosFB o cada jefatura)

| Desde | Qué | Dónde se pone |
| --- | --- | --- |
| 2026-12-02 | Motivo de cada parte en el registro: falta la lista de motivos | CarlosFB · `seguimiento.Salida`, ventana del parte y `registro.py` (ADR-024) |
| 2026-12-02 | Margen real de 35 mm en el A4 (`imprimir_documento` añade 2 cm): corregir con hoja impresa de prueba | `impresion.py` · hoja A4 impresa de prueba |
| 2026-12-02 | Título del historial impreso diminuto (`<h2>` en `informe_html`): confirmar con hoja impresa y corregir | `seguimiento.informe_html` · hoja A4 impresa de prueba |
| 2026-11-06 | Buzón propio de Partes en el servidor de correo, con respuesta automática que remita a las tres jefaturas; después, remitente, contraseña y servidor IMAP en cada equipo (ADR-020) | Servidor de correo · Ajustes → Correo |

## Hoja de ruta

| Prioridad | Qué | Notas |
| --- | --- | --- |
| Alta | Probar la web del vigilante en el móvil de la puerta con partes impresos: uno bueno de hoy, uno de otro día, uno antes de su hora y uno de un equipo sin dar de alta; también sin cobertura | Las pruebas automáticas cubren Chromium con cámara simulada, no un móvil real ni Safari en iPhone |
| — | Las pruebas en equipos reales de la app de escritorio (lote de recurrentes, QR con el móvil, parte de prueba en la bandeja A6, primera instalación) las da por hechas CarlosFB (2026-10-20) | — |

## Aparcado (CarlosFB, 2026-10-19: no se pregunta hasta que lo retome)

| Prioridad | Qué | Notas |
| --- | --- | --- |
| Baja | Atajo de teclado global para traer la ventana desde cualquier app | Exige una librería por sistema |
| Baja | Firma de código de pago (Apple Developer ID, certificado de Windows) | Quita los avisos al instalar |
