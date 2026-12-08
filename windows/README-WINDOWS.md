# Oración de la Hora — Windows

La misma app que en Linux: muestra **solo la oración de la hora actual**
— una de las 24 oraciones horarias de San Juan Crisóstomo, y en las Horas
(6, 9, 12 y 15) también la oración de cierre de San Basilio el Grande.
Ventana de 460 px, vive en la bandeja del sistema (cruz ortodoxa blanca),
click en el icono para abrir/cerrar, notificación cada hora, botón ES/EN.

## Opción A — correrla sin compilar

1. Instalá **Python 3.12** desde <https://www.python.org/downloads/>
   marcando la casilla **"Add python.exe to PATH"** (importante, si no
   no la encuentra).
2. Abrí una terminal (cmd) en la carpeta de la app y corré:

   ```
   pip install -r windows\requirements-windows.txt
   ```

3. Doble click en `windows\run.bat`. Listo.

Para que arranque escondida en la bandeja: `windows\run.bat --tray`.

## Opción B — compilar un solo OracionHora.exe

1. Hacé los pasos 1 y 2 de la Opción A.
2. Doble click en `windows\build.bat`.
3. El ejecutable queda en `windows\dist\OracionHora.exe`. Es un solo
   archivo portable: las fuentes (Cinzel) y las imágenes ya van adentro,
   no necesita nada más. Copialo donde quieras y doble click.

## Inicio automático (opcional)

1. Apretá `Win + R`, escribí `shell:startup` y Enter.
2. Ahí creá un acceso directo a `OracionHora.exe` (click derecho →
   Crear acceso directo, o copiarlo ahí).
3. Para que arranque escondido en la bandeja: click derecho en el
   acceso directo → Propiedades → en Destino agregá ` --tray` al final.

## Notas honestas

- El .exe **no está firmado**: la primera vez Windows puede mostrar
  "Windows protegió tu PC" (SmartScreen). Click en "Más información" →
  "Ejecutar de todas formas". Es normal para un ejecutable sin firma.
- La primera vez que se abre el .exe tarda unos segundos (se descomprime
  a una carpeta temporal).
- La bandeja, el click en el icono y las notificaciones **no se pudieron
  probar en un Windows real** (se verificaron solo en Linux): si el icono
  no aparece, revisá que la bandeja del sistema esté habilitada.
- El icono de la bandeja es la cruz blanca: en una barra de tareas clara
  se ve poco; con el tema oscuro de Windows se ve bien.
- El idioma (ES/EN) se guarda en el registro de Windows
  (`HKCU\Software\OracionHora`).
- Las notificaciones solo llegan mientras la app está corriendo.
