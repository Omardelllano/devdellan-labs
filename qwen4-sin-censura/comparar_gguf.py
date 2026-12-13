"""Compara dos GGUF tensor por tensor (solo lectura). Uso: python comparar_gguf.py A.gguf B.gguf salida.json"""
import hashlib
import json
import struct
import sys
import time


def leer_tensores(ruta):
    f = open(ruta, "rb")

    def u(fmt):
        return struct.unpack("<" + fmt, f.read(struct.calcsize("<" + fmt)))[0]

    def s():
        n = u("Q")
        return f.read(n).decode("utf-8", "replace")

    tam = {0: "B", 1: "b", 2: "H", 3: "h", 4: "I", 5: "i", 6: "f", 7: "?", 10: "Q", 11: "q", 12: "d"}

    def valor(t):
        if t == 8:
            return s()
        if t == 9:
            it = u("I")
            n = u("Q")
            return [valor(it) for _ in range(n)] if n < 64 else [valor(it) for _ in range(n)][:4]
        return u(tam[t])

    assert f.read(4) == b"GGUF", "El archivo no tiene cabecera GGUF válida"
    ver = u("I")
    nt = u("Q")
    nkv = u("Q")
    meta = {}
    for _ in range(nkv):
        k = s()
        t = u("I")
        meta[k] = valor(t)
    tens = []
    for _ in range(nt):
        nombre = s()
        nd = u("I")
        dims = [u("Q") for _ in range(nd)]
        tipo = u("I")
        off = u("Q")
        tens.append({"n": nombre, "dims": dims, "tipo": tipo, "off": off})
    al = meta.get("general.alignment", 32)
    pos = f.tell()
    inicio = (pos + al - 1) // al * al
    f.seek(0, 2)
    fin = f.tell()
    orden = sorted(tens, key=lambda x: x["off"])
    for i, t in enumerate(orden):
        sig = orden[i + 1]["off"] if i + 1 < len(orden) else fin - inicio
        t["len"] = sig - t["off"]
    return f, inicio, {t["n"]: t for t in tens}, meta


def hashear(f, inicio, t):
    f.seek(inicio + t["off"])
    h = hashlib.blake2b(digest_size=16)
    quedan = t["len"]
    while quedan:
        b = f.read(min(quedan, 64 << 20))
        h.update(b)
        quedan -= len(b)
    return h.hexdigest()


def main():
    if len(sys.argv) < 4:
        print("Uso: python comparar_gguf.py A.gguf B.gguf salida.json")
        sys.exit(1)

    a, b, salida = sys.argv[1:4]
    t0 = time.time()
    fa, ia, ta, ma = leer_tensores(a)
    fb, ib, tb, mb = leer_tensores(b)
    res = {
        "total_a": len(ta),
        "total_b": len(tb),
        "solo_a": sorted(set(ta) - set(tb)),
        "solo_b": sorted(set(tb) - set(ta)),
        "meta_distinta": sorted(k for k in set(ma) | set(mb) if ma.get(k) != mb.get(k)),
        "distintos": [],
        "tipo_distinto": [],
    }
    for n in sorted(set(ta) & set(tb)):
        x, y = ta[n], tb[n]
        if x["tipo"] != y["tipo"] or x["dims"] != y["dims"]:
            res["tipo_distinto"].append(n)
        if hashear(fa, ia, x) != hashear(fb, ib, y):
            res["distintos"].append(n)
    res["iguales"] = len(set(ta) & set(tb)) - len(res["distintos"])
    res["segundos"] = round(time.time() - t0)
    with open(salida, "w", encoding="utf-8") as out:
        json.dump(res, out, indent=1)
    print(
        json.dumps(
            {k: (v if not isinstance(v, list) or len(v) < 12 else f"{len(v)} elementos") for k, v in res.items()},
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
