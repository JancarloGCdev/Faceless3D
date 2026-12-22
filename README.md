# Faceless3D - prueba de velocidad

Mide segundos por fotograma (720x1280) de una escena de Blender 4.5.

    blender -b --python bench.py -- EEVEE 16 40,41,42,995
    blender -b --python bench.py -- CYCLES 32 40,41

Referencia (PC local, EEVEE 16 muestras): unos 4 s por fotograma.
