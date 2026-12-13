# LinkedIn Banner Kit — NodoSapien

Plantillas de banner para LinkedIn (**1584 × 396 px**) generadas con Python y
Pillow. Sin IA generativa: la geometría, la tipografía y el color son
deterministas y reproducibles.

> Los PNGs de ejemplo **no se versionan**: se generan en `examples/` al correr
> el script, junto con `contact-sheet.png`.

## Plantillas

| # | Nombre | Archivo | Idea |
|---|--------|---------|------|
| 01 | Monograma | `examples/01_monograma.png` | Iniciales gigantes al 10 % de opacidad |
| 02 | Blueprint | `examples/02_blueprint.png` | Retícula técnica y punto de mira |
| 03 | Órbita | `examples/03_orbita.png` | Anillos concéntricos con un punto de acento |
| 04 | Marco | `examples/04_marco.png` | Texto centrado y esquinas de encuadre |
| 05 | Tipográfica | `examples/05_tipografica.png` | Palabra gigante recortada como marca de agua |
| 06 | Señal | `examples/06_senal.png` | Onda fina en la base |
| 07 | Hex | `examples/07_hex.png` | Identidad codificada en UTF-8, sin nombre visible |

La plantilla **Hex** imita un dump real de `od -A x -t x1 identidad.utf8`:
los offsets y los bytes son exactamente la codificación UTF-8 de `--secret`.

## Requisitos

- Python 3.10+
- Pillow 10+

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## Uso

```bash
# Todas las plantillas -> examples/ + contact-sheet.png
python banner_kit.py

# Solo una
python banner_kit.py --template orbita

# Contenido propio
python banner_kit.py \
  --name "Tu Nombre" \
  --role "Tu rol · Tu especialidad" \
  --tagline "EXPLORAR · CONSTRUIR · COMPARTIR" \
  --handle "github.com/tu-usuario"

# Plantilla Hex: sin nombre; codifica lo que pongas en --secret
python banner_kit.py --template hex --secret "Tu Nombre Completo"
```

Opciones: `--out` cambia el directorio de salida y `--no-sheet` evita la hoja
de contacto.

## Personalización

- `TEXT_CX` (600 px): centro horizontal del bloque de texto. Súbelo para
  centrar más; no bajes de 340 px o el avatar tapará la primera letra.
- `NAME_PX`, `ROLE_PX`, `MICRO_PX`: tamaños de nombre, rol y tagline.
- `PALETTE`: acento de cada plantilla.
- `DEFAULT`: contenido de ejemplo; también se puede cambiar por CLI.
- `--secret`: texto que se codifica en la plantilla **Hex**. No se muestra como
  texto; solo como bytes UTF-8. La plantilla Hex ignora nombre, rol y tagline.
- El monograma usa las iniciales del nombre y la tipográfica usa los primeros
  cuatro caracteres de la primera palabra.
- Render a 3× y reducción LANCZOS para bordes limpios.

## Zona segura de LinkedIn

El avatar del perfil se superpone en la esquina inferior izquierda del banner
(aproximadamente los primeros 300 px). El bloque de texto se centra en
`TEXT_CX = 600` para quedar fuera de esa zona; en la plantilla **Marco** se
centra en el canvas completo.

## Fuentes

El script busca, en este orden:

1. **Windows:** Segoe UI, Segoe UI Semibold y Consolas.
2. **Linux:** DejaVu Sans, DejaVu Sans Bold y DejaVu Sans Mono.
3. **macOS:** Arial, Arial Bold y Menlo.
4. Si no encuentra ninguna, usa la fuente por defecto de Pillow.

## Estructura

```
linkedin-banner-kit/
├── banner_kit.py        # motor + 7 plantillas
├── examples/            # generado (no versionado)
├── contact-sheet.png    # generado (no versionado)
├── requirements.txt
├── LICENSE
└── README.md
```

## Licencia

MIT — NodoSapien
