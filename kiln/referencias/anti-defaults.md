# Anti-defaults: lo que sale «de fábrica»

Lista viva, revisada el 2026-10-26 y ampliada el 2026-11-26: los defaults cambian por oleadas, así que cada ítem nuevo se agrega con su fecha. Sin dirección, el modelo cae en unos pocos estilos; una instrucción general («que no parezca hecho por IA»)
sólo cambia un default por otro. Lo que funciona es **nombrar el patrón**. El pedido del usuario manda sobre esta
lista: si pide un fondo crema, va crema.

**Sacar no alcanza.** Una página a la que se le quitaron todos los adornos y no se le puso nada en su lugar también
se nota hecha de apuro. Por cada cosa que se saca, el contrato dice qué la reemplaza: una cifra real, una foto con
crédito, una tipografía con carácter, el contenido mismo.

## Evitar por defecto

- Fondo crema, beige o blanco roto cálido con acentos bronce, terracota u ocre.
- Gradientes violeta o azul, texto con gradiente, brillos de botón.
- Glassmorphism decorativo (desenfoque de fondo sin motivo).
- Palabra en cursiva o en otra familia para «destacar» dentro de un título.
- Secciones numeradas «01 / 02 / 03» cuando el orden no informa nada.
- Etiquetas en monoespaciada como adorno (la mono es para código y cifras tabulares).
- Botones en forma de píldora como estilo por defecto.
- Kicker o eyebrow en mayúsculas chicas encima de cada título.
- Grilla de tres tarjetas iguales con ícono, título y texto; tarjetas dentro de tarjetas.
- Hero centrado sobre fondo oscuro con malla de color.
- «Número grande + etiqueta chica + tres stats» para cualquier cifra.
- Contadores animados, sparklines de relleno, anillos de progreso decorativos.
- Emoji como íconos; íconos dibujados a mano en SVG.
- Fotos de stock, mockups genéricos, personas con laptop. En su lugar: fotos reales del proyecto o de archivos
  abiertos (bibliotecas públicas, museos), con su crédito, y nunca presentadas como propias del cliente.
- Sombra dura, borde lateral grueso de color, modales donde alcanza un panel.
- Animaciones en loop sin función.
- Fondo casi negro con un único acento verde ácido o bermellón como estética por defecto (2026-11-24).
- Estilo diario (*broadsheet*) con líneas *hairline*, `border-radius: 0` y columnas densas sin que el brief lo pida (2026-11-24).
- Flecha `→` pegada a cada botón o enlace, cadenas meta mecánicas `A · B · C` y etiquetas `PALABRA — fragmento` (2026-11-24).
- Entradas *fade-and-slide-up* repetidas en cada sección y *hover* idéntico en todas las tarjetas, en vez de un solo momento orquestado (2026-11-24).
- Badges promocionales de relleno (`NEW`, `POPULAR`, `Since YYYY` sobre fotos) y CTAs duplicados con la misma intención en la misma página (2026-11-24).
- Grilla Bento uniforme (2×2 tarjetas blancas con píldora arriba a la derecha, `<input type="range">` nativos y gráficos pasivos desconectados) cuando el dominio admite un instrumento unificado o un objeto propio (2026-11-25).
- Gráficos pasivos con leyenda lejana, barras planas sin desglose y tooltips de una sola cifra suelta cuando el tablero pide micro-instrumentos precisos, etiquetas directas y popovers sincronizados (2026-11-26).
- Curvas `ease-in` en entradas de UI, `transition: all`, popovers que escalan desde `scale(0)` sin `transform-origin`, o radios desalineados entre contenedor padre y tarjeta hija (2026-11-29).
- Formularios que bloquean el pegado (`onPaste`), muestran errores genéricos lejos del campo o dejan cabeceras fijas tapando el foco de teclado (2026-11-29).

## El método

1. Después del primer render, mirá qué patrones repitió que no estaban en el contrato.
2. Si alguno es un default nuevo, **proponéselo al usuario** para sumarlo a esta lista. Editar la skill y hacer el
   commit es decisión suya, no parte de la tarea en curso.
3. Si el proyecto tiene su propia lista en `DESIGN.md`, las dos se suman.
