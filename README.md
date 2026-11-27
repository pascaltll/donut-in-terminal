<!-- PROJECT SHIELDS -->
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![MIT License][license-shield]][license-url]

<!-- PROJECT LOGO -->
<br />
<p align="center">
  <a href="https://github.com/pascaltll/donut-in-terminal">
    <img src="images/donut.png" alt="Donut in Terminal Logo" width="80" height="80">
  </a>

  <h3 align="center">Donut in Terminal</h3>

  <p align="center">
    Renderizado 3D rotatorio de un toroide en caracteres ASCII y secuencias ANSI dentro de la terminal
    <br />
    <a href="https://github.com/pascaltll/donut-in-terminal#comparativa-de-rendimiento"><strong>Ver métricas de rendimiento »</strong></a>
    <br />
    <br />
    <a href="https://github.com/pascaltll/donut-in-terminal">Repositorio</a>
    ·
    <a href="https://github.com/pascaltll/donut-in-terminal/issues">Reportar Bug</a>
    ·
    <a href="https://github.com/pascaltll/donut-in-terminal/issues">Solicitar Mejora</a>
  </p>
</p>

<!-- TABLE OF CONTENTS -->
## Tabla de Contenidos

- [Sobre el Proyecto](#sobre-el-proyecto)
- [Implementaciones](#implementaciones)
- [Instalación y Uso](#instalación-y-uso)
- [Comparativa de Rendimiento](#comparativa-de-rendimiento)
- [Estado y Mejoras](#estado-y-mejoras)
- [Referencias](#referencias)

---

## Sobre el Proyecto

[![Donut in Terminal Screenshot][product-screenshot]][product]

Proyecto enfocado en gráficos por software en terminal (`80x22`), proyección en perspectiva, *z-buffer* y sombreado por luminancia en C y Python. Permite contrastar implementaciones clásicas y modernas, así como el impacto del lenguaje y las optimizaciones matemáticas en tiempo de ejecución.

## Implementaciones

* **`src/donut/donut_deobfuscated.c`** — Versión clásica en C desofuscada con bucle `for(;;)` y pausa de `30 ms` (`usleep(30000)`).
* **`src/donut/donut_modern.c`** — Variante moderna en C preparada para compilación limpia con estándares actuales (`-std=c17 -O2`).
* **`src/donut/donut_modern.py`** — Implementación en Python optimizada eliminando `struct.pack`/`struct.unpack` en favor de `1.0 / math.sqrt(x)` y referencias locales en el bucle de renderizado.

---

## Instalación y Uso

### 1. Clonar el repositorio (SSH)

```bash
git clone git@github.com:pascaltll/donut-in-terminal.git
cd donut-in-terminal
```

### 2. Compilar y ejecutar en C

```bash
gcc -std=c17 -O2 src/donut/donut_modern.c -lm -o /tmp/donut_modern
/tmp/donut_modern
```

Para la versión clásica desofuscada:

```bash
gcc -std=gnu17 -O2 src/donut/donut_deobfuscated.c -lm -o /tmp/donut_deobfuscated
/tmp/donut_deobfuscated
```

### 3. Ejecutar en Python

```bash
python3 src/donut/donut_modern.py
```

---

## Comparativa de Rendimiento

### Uso de CPU en ventana de `5.00 s` (`real 5.00 s`, con pausa de `30 ms` por *frame*)

| Implementación | CPU `user` | CPU `sys` | Relación vs. `donut_modern.c` |
| :--- | :---: | :---: | :---: |
| `donut_modern.c` | `0.08 s` | `0.00 s` | `1.0x` (menor consumo) |
| `donut_deobfuscated.c` | `0.11 s` | `0.00 s` | `~1.38x` |
| `donut_modern.py` | `1.56 s` | `0.01 s` | `~19.5x` |

### Cómputo puro (sin `sleep` ni salida a terminal)

| Implementación | `ms/frame` | FPS teóricos | Notas |
| :--- | :---: | :---: | :--- |
| `donut_modern.c` | *pendiente* | *pendiente* | Compilado con `-std=c17 -O2` (`500` *frames*) |
| `donut_deobfuscated.c` | *pendiente* | *pendiente* | Compilado con `-std=gnu17 -O2` (`500` *frames*) |
| `donut_modern.py` (con `struct`) | `14.4036 ms` | `69.4 FPS` | `200` *frames* medidos con `time.perf_counter()` |
| `donut_modern.py` (`1.0 / math.sqrt(x)`) | *por verificar* | *por verificar* | Sin `struct.pack`/`unpack` y con variables locales |

> En ejecución normal con `30 ms` de pausa por *frame* (`~33.3 FPS` teóricos máximos), el tiempo de espera domina el reloj de pared (`real`), mientras que la diferencia real entre lenguajes aparece en el uso de CPU y en el tiempo de cómputo puro por *frame*.

---

## Estado y Mejoras

- [x] Configuración del repositorio con autenticación SSH y `.gitignore`
- [x] *Benchmark* de CPU (`real` / `user` / `sys`) y cómputo puro previo en Python
- [x] Eliminación de `struct.pack`/`struct.unpack` en `donut_modern.py` usando `1.0 / math.sqrt(x)`
- [ ] Registrar los `ms/frame` y `FPS` sin `sleep` de `donut_modern.c` y `donut_deobfuscated.c`
- [ ] Comparar opciones de compilación en GCC (`-O2` vs. `-O3` / `-ffast-math`)

---

## Referencias

1. [Blog: Optimizing Donut](https://www.a1k0n.net/2021/01/13/optimizing-donut.html)
2. [Blog: Donut Math](https://www.a1k0n.net/2011/07/20/donut-math.html)
3. [YouTube: C Tutorial](https://www.youtube.com/watch?v=CPjZKsUYSXg&list=PL_c9BZzLwBRKKqOc9TJz1pP0ASrxLMtp2&index=2)
4. [GitHub: have-a-donut](https://github.com/kairess/have-a-donut)

<!-- MARKDOWN LINKS & IMAGES -->
[forks-shield]: https://img.shields.io/github/forks/pascaltll/donut-in-terminal.svg?style=flat-square
[forks-url]: https://github.com/pascaltll/donut-in-terminal/network/members
[stars-shield]: https://img.shields.io/github/stars/pascaltll/donut-in-terminal.svg?style=flat-square
[stars-url]: https://github.com/pascaltll/donut-in-terminal/stargazers
[issues-shield]: https://img.shields.io/github/issues/pascaltll/donut-in-terminal.svg?style=flat-square
[issues-url]: https://github.com/pascaltll/donut-in-terminal/issues
[license-shield]: https://img.shields.io/github/license/pascaltll/donut-in-terminal.svg?style=flat-square
[license-url]: https://github.com/pascaltll/donut-in-terminal/blob/main/LICENSE
[product-screenshot]: images/donut.png
[product]: https://github.com/pascaltll/donut-in-terminal
