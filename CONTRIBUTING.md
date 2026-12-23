# Cómo colaborar

## Regla fundamental

**Ninguna herramienta puede eliminar funciones, cambiar las diferencias entre Normal y Lite, sustituir modelos o incorporar nuevas dependencias importantes sin documentar y justificar el cambio** en el Pull Request, y sin la aprobación del propietario.

## Ramas

| Rama | Quién | Para qué |
|---|---|---|
| `main` | Solo por Pull Request aprobado por el propietario | Versión integrada |
| `development` | Destino de los Pull Requests | Integración |
| `integration/claude` | Claude principal | Arquitectura, correcciones, documentación |
| `design/ui-redesign` | Segundo Claude | Interfaz y experiencia de usuario |
| `testing/antigravity` | Antigravity | Pruebas, diagnóstico, rendimiento |
| `correcciones-fase3` | Histórica | No añadir trabajo |

Todas parten del mismo commit inicial de colaboración. Si la herramienta crea una rama propia (por ejemplo `claude/...`), debe partir de la suya y abrir el PR hacia `development`.

## Flujo

1. `git fetch`, cambiar a tu rama y traer `development`: `git merge origin/development`.
2. Cambios pequeños y commits descriptivos.
3. `sh PRUEBAS-DESARROLLO.sh`.
4. Actualizar `CHANGELOG.md` y `docs/ESTADO_PROYECTO.md`.
5. Pull Request hacia `development`. Lo revisa otra herramienta o el propietario.
6. De `development` a `main` decide el propietario.

No usar `push --force` en ramas compartidas ni mover etiquetas.

## Reglas técnicas

- La cámara es la prioridad: no reiniciarla al cambiar de menú y no bloquear el hilo principal.
- La web está copiada en cuatro carpetas (Android y Desktop de cada edición). Un cambio de lógica va en las cuatro. `edition.mjs` e `index.html` difieren entre Normal y Lite a propósito.
- No llevar herramientas de Normal a Lite.
- No declarar que algo funciona sin probarlo; indicar si fue simulación o dispositivo real.
- No subir claves, tokens, `.env` ni datos personales o imágenes de personas.
- Coordinar `index.html`, `style.css` y `app.js`: el rediseño y las optimizaciones los tocan a la vez. El PR de diseño no cambia la lógica de cámara ni los `id` que usa `app.js`.
