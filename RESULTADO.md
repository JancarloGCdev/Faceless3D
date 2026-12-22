# Resultado: render en la nube

**La nube no compensa: es unas 6 a 12 veces más lenta que el PC**, porque esta máquina no tiene GPU.

## Tiempos (720x1280)

| Motor | Primer fotograma (40) | Siguiente (41) | 1761 fotogramas |
|---|---|---|---|
| EEVEE Next, 16 muestras (llvmpipe) | 120,0 s | 46,2 s | unas 22,6 h |
| Cycles CPU, 32 muestras + denoise | 120,6 s | 110,6 s | unas 54,1 h |
| PC de referencia, EEVEE 16 | – | 4 s continuo / 7,5 s con `bench.py` | unas 2 h continuo |

- Horas = primer fotograma + 1760 × el siguiente, en una sola máquina.
- En EEVEE, el primer fotograma incluye compilar shaders. Cycles en CPU no los compila; su primer fotograma incluye preparar la escena.
- Frente al PC, EEVEE tarda 6,2 veces más con el mismo `bench.py` (7,5 s) y 11,6 veces más contra el render continuo (4 s).
- El tiempo "siguiente" sale de un solo fotograma por motor, un primer plano. Otros planos pueden tardar más o menos, así que las horas son una estimación.
- No se midió el render continuo (`animation=True`) en la nube; en el PC baja de 7,5 a 4 s, y aquí también podría bajar algo.

## Hardware

- CPU: Intel Xeon a 2,10 GHz (virtual, KVM), 4 núcleos (`nproc` = 4)
- RAM: 15 GiB, sin swap
- GPU: ninguna (`nvidia-smi` no existe)
- Disco libre: 60 GB
- Sistema: Ubuntu 24.04

## Software

- `download.blender.org` está bloqueado por la red (403), así que se usó el módulo `bpy` 4.5.18 LTS de PyPI con Python 3.11.
- OpenGL por software: Mesa 25.2.8, llvmpipe (LLVM 20.1.2, 256 bits), con Xvfb.
- `bench.py` se ejecutó sin cambios:

```
xvfb-run -a python bench.py -- EEVEE 16 40,41
python bench.py -- CYCLES 32 40,41
```

Las dos pruebas terminaron dentro del límite de 10 minutos (2 min 48 s y 3 min 52 s en total).

## Calidad

Las cuatro imágenes salieron bien: la cara del oficial con uniforme y el cartel rojo detrás, ni negras ni rosadas.
EEVEE muestra algo de grano en la sien y la mejilla; Cycles sale más limpio.

| | Fotograma 40 | Fotograma 41 |
|---|---|---|
| EEVEE | ![](resultado/EEVEE_00040.jpg) | ![](resultado/EEVEE_00041.jpg) |
| Cycles | ![](resultado/CYCLES_00040.jpg) | ![](resultado/CYCLES_00041.jpg) |
