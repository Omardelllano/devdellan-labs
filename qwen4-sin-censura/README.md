# Probé Qwen 4 Sin Censura en Local y Esto Salió Mal

Recursos del video: [Ver en YouTube](https://www.youtube.com/watch?v=HuA8bRFDoks)

## `comparar_gguf.py`

Script en Python puro (**sin dependencias externas**, **solo lectura**) que compara dos archivos `.gguf` **tensor por tensor** (calculando el hash `blake2b` de cada tensor) y te dice exactamente cuántos y cuáles tensores cambiaron entre un modelo oficial y un build *abliterated* / modificado de terceros.

### Uso

```bash
python comparar_gguf.py modelo_oficial.gguf modelo_modificado.gguf resultado.json
```

> **Nota:** Si el modelo viene dividido en varias partes (por ejemplo `00001-of-00002.gguf` y `00002-of-00002.gguf`), corre el script comparando cada parte contra su equivalente.

### Qué devuelve (`resultado.json`)

- `total_a` / `total_b`: cantidad total de tensores en cada archivo.
- `iguales`: tensores idénticos byte por byte.
- `distintos`: lista exacta de los tensores cuyo contenido cambió.
- `solo_a` / `solo_b`: tensores presentes solo en uno de los archivos.
- `tipo_distinto`: tensores que cambiaron de cuantización/tipo o dimensiones.
- `meta_distinta`: claves de metadatos diferentes entre ambos archivos.
- `segundos`: tiempo total de verificación.
