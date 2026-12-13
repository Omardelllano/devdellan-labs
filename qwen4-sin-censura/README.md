# Probé Qwen 4 Sin Censura en Local y Esto Salió Mal

Recursos del video: [Ver en YouTube](https://www.youtube.com/watch?v=HuA8bRFDoks)

## Estructura

```text
qwen4-sin-censura/
├── comparar_gguf.py           # Compara dos GGUF tensor por tensor (solo lectura, sin dependencias)
└── hrx-loom/
    ├── model.json             # Manifiesto y preset vision-mtp-128k usado en hrx-loom 0.3.0
    └── model.json.lock        # Lockfile de orígenes y hashes SHA-256 de los GGUF/tokenizer
```

---

## 1. `comparar_gguf.py`

Script en Python puro (**sin dependencias externas**, **solo lectura**) que compara dos archivos `.gguf` **tensor por tensor** (hash `blake2b`) y te dice exactamente cuántos y cuáles tensores cambiaron entre un modelo oficial y un build *abliterated* / modificado de terceros.

```bash
python comparar_gguf.py modelo_oficial.gguf modelo_modificado.gguf resultado.json
```

> **Nota:** Si el modelo viene dividido en varias partes (`00001-of-00002.gguf` y `00002-of-00002.gguf`), corre el script comparando cada parte contra su equivalente.

---

## 2. Configuración `hrx-loom` (`hrx-loom/model.json` y `model.json.lock`)

Configuración usada en el laboratorio sobre **ASUS ProArt PX13 (Ryzen AI Max+ 395 · 128 GB RAM unificada · Windows 11 · `hrx-loom 0.3.0`)** con el preset `vision-mtp-128k`:

- **Muestreo base:** `temperature: 1.0`, `top_p: 0.95`, `top_k: 20`, `minimum_probability: 0.85`
- **Acelerador (borrador):** `drafter: "auto"`, `draft_depth: 7` (MTP + DFlash2). *Para la prueba de velocidad sin acelerador se usó `draft_depth: 0`.*
- **Contexto:** `131072` (128K), `prefill_capacity: 16384`, `rows: 4`
- **Razonamiento en las pruebas:** `reasoning_effort: "medium"` y `max_completion_tokens: 16000` (enviados por request al servidor local)

> **Oficial vs Sin censura:** ambos usaron exactamente este mismo manifiesto y parámetros; en la carpeta del modelo sin censura solo se sustituyó la parte 1 (`00001-of-00002.gguf`) por el archivo `UD-Q4_K_XL` de `SC117/Qwen4-35B-A3B-abliterated-UD-GGUF` (la parte 2 es idéntica byte por byte).
