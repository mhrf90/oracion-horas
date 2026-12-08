# Oración de la Hora — app de escritorio (PyQt6)

Aplicación sencilla, lo mismo que el applet pero como ventana normal:
muestra **solo la oración de la hora actual** — una de las 24 oraciones
horarias de San Juan Crisóstomo, y en las Horas (6, 9, 12 y 15) también
la oración de cierre de San Basilio el Grande. Nada más: sin calendario,
sin lecturas, sin santoral.

## Qué hace

- Ventana de 460 px con la oración de la hora, fondo casi negro, marca
  de agua del santo, marco doble dorado, Cinzel con gradiente leve por
  letra, capitular roja y sombra suave — igual que los mockups aprobados.
  En las Horas de Basilio (6, 9, 12 y 15) la ventana se limita a 900 px
  de alto y el contenido se desplaza dentro del marco (barra de
  desplazamiento), para que entre en una pantalla de portátil; las
  demás horas quedan compactas y sin desplazamiento.
- Botón **ES/EN** en la ventana (el idioma se guarda).
- Vive en la **bandeja del sistema** (cruz ortodoxa blanca). Un click en
  el icono abre/cierra la ventana. Cerrar la ventana la esconde en la
  bandeja, **no** cierra la app. Menú de la bandeja: Mostrar/Ocultar y
  Salir.
- **Notificación cada hora** con la oración (en las Horas de Basilio,
  una sola notificación con las dos oraciones juntas).
- La ventana se actualiza sola cada 30 segundos y al abrirse, así
  siempre muestra la hora actual.

## Requisitos

- Python 3 y PyQt6. Si falta PyQt6:

```fish
sudo pacman -S python-pyqt6
```

## Instalar

```fish
sh install.sh
```

Instala en `~/.local/share/oracion-hora/`, el lanzador en
`~/.local/bin/oracion-hora` y el acceso directo en
`~/.local/share/applications/`. Para actualizar, correrlo de nuevo.

## Ejecutar

```fish
oracion-hora
```

O desde el menú de aplicaciones: **Oración de la Hora**. Al arrancar
muestra la ventana una vez; después se cierra a la bandeja con la X.

Para arrancar escondida en la bandeja (por ejemplo, al inicio de
sesión):

```fish
oracion-hora --tray
```

## Inicio automático (opcional, apagado por defecto)

```fish
cp ~/.local/share/applications/org.oracionhora.OracionHora.desktop ~/.config/autostart/
```

Y para que arranque escondida, editar esa copia y cambiar la línea
`Exec=` por `Exec=/home/TU_USUARIO/.local/bin/oracion-hora --tray`.

## Desinstalar

```fish
sh uninstall.sh
```

## Windows

La misma app funciona en Windows: ver `windows/README-WINDOWS.md`
(correrla con `windows\run.bat` o compilar un solo `OracionHora.exe`
con `windows\build.bat`).

## Opciones de prueba

```fish
oracion-hora --time 06:00 --screenshot /tmp/hora6.png   # ventana de las 6:00 a un PNG y sale
oracion-hora --lang en                                  # arranca en inglés
```

## Límites honestos

- Las notificaciones solo llegan mientras la app está corriendo (es
  una app normal, no un servicio). Si se cierra del todo con Salir,
  esa hora no avisa.
- Probada en esta máquina solo sin pantalla (Xvfb): ventana, textos,
  horas, gradiente y sombra se verificaron en capturas reales (ver
  `VERIFICATION.md`). La bandeja del sistema, el click en el icono y
  las notificaciones **no** se pudieron probar en una sesión Plasma
  real: si el icono no aparece, revisar que la bandeja del sistema
  esté habilitada en el panel.
- En las Horas de Basilio la ventana llega a 900 px de alto y el
  contenido se desplaza con la rueda del ratón o la barra lateral
  dentro del marco dorado; la marca de agua queda fija detrás.
