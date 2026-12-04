# FloraKit

Identificación **offline** de plantas nativas del NOA a partir de una foto, con un sistema que **prefiere no responder antes que equivocarse**.

> **Estado:** prototipo de software (v0). El despliegue en un sistema embebido (Raspberry Pi) es la próxima etapa.

## ¿Qué problema resuelve?

En el campo y en instituciones educativas del NOA no siempre hay conexión a internet, y una identificación equivocada puede ser riesgosa (por ejemplo, con especies tóxicas). FloraKit está pensado para funcionar sin conexión y para **no afirmar una especie cuando no está seguro**.

## ¿Cómo funciona?

No entrena un modelo desde cero. Es un pipeline de **matching por similitud**:

1. **Embeddings:** una red `MobileNetV2` preentrenada en ImageNet (sin la capa final) convierte cada foto en un vector.
2. **Biblioteca de referencia:** se calculan los vectores de las fotos de cada especie y se guardan en `vectores_referencia.json`, con una firma por especie para no recalcular lo que no cambió.
3. **Clasificación por k-NN:** la foto nueva se compara por similitud coseno con la biblioteca y las `K = 5` más cercanas votan.
4. **Rechazo de resultados inseguros:** el sistema responde **"NO AFIRMAR"** si ocurre alguna de estas condiciones:
   - el ganador tiene menos de `MIN_VOTOS = 3` votos;
   - la similitud promedio es menor a `SIM_MIN = 0.55`;
   - el margen es chico contra un par de especies conocido por confundirse.

> La similitud que muestra el sistema es **similitud coseno**, no una probabilidad.

## Especies actuales (10)

ceibo, algarrobo blanco, ombú, lapacho rosado, palo borracho, jacarandá, achira, azucenita de bañado, aguapé/camalote y paico.

Pares que el sistema sabe que confunde (la diferencia real está en la flor o el fruto, no en la hoja): achira/aguapé, algarrobo blanco/jacarandá y ceibo/palo borracho.

## Evaluación

El script evalúa con fotos que no están en la biblioteca y reporta:

- precisión **entre las respuestas aceptadas**;
- precisión **forzando una respuesta en todas** las fotos;
- cantidad de **abstenciones** ("NO AFIRMAR");
- **matriz de confusión** y los errores más repetidos.

### Resultados de la prueba actual

| Métrica | Resultado |
|---|---|
| Fotos de prueba | [completar] |
| Aciertos | [completar] |
| Abstenciones ("NO AFIRMAR") | [completar] |
| Errores | 8 |
| Precisión entre respuestas aceptadas | [completar]% |

> Las fotos de prueba incluyen imágenes menos limpias que las del dataset. Todavía **no** se probó con fotos tomadas con el hardware final.

## Estructura de carpetas

```
FloraKit_demo/
├── base_datos/
│   ├── ceibo/
│   │   ├── hoja/
│   │   └── flor/
│   └── ...
├── fotos_prueba/
└── vectores_referencia.json   (se genera solo)
```

Cada especie puede tener subcarpetas `hoja/`, `flor/` y `fruto/`.

## Cómo usarlo

1. Armá la estructura de carpetas de arriba con tus fotos.
2. Instalá las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Ajustá `CARPETA_PROYECTO` en el script con la ruta de tu proyecto.
4. Ejecutá el notebook `flora_kit_v00.ipynb` (probado en Google Colab).

## Limitaciones conocidas

- Es **clasificación** de especies, no detección: no localiza la planta dentro de la imagen.
- Cubre solo 10 especies.
- Está pensado para **iluminación controlada**; con luz variable puede fallar.
- El dataset se armó a mano con imágenes de fuentes públicas.
- Todavía no incluye nombre científico ni alertas de toxicidad.

## Próximos pasos

- [ ] Validar con fotos tomadas en condiciones reales.
- [ ] Convertir el modelo a TensorFlow Lite y desplegarlo en una Raspberry Pi.
- [ ] Agregar nombre científico y alertas de toxicidad, solo con respaldo en datos.
- [ ] Ampliar las especies y mejorar el dataset.

## Tecnologías

Python · TensorFlow / Keras · MobileNetV2 · NumPy

## Autor

**Alan Coronel Armando** · Técnico en Instalaciones Electromecánicas · Estudiante de Ingeniería Informática (UNSTA) · elalanz232@gmail.com
