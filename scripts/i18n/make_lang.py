"""
Genera products/*/i18n/<idioma>.json desde es.json con la memoria de traducción de scripts/i18n/memory_<idioma>.py
(diccionario texto en español -> texto traducido) y aplica la tipografía (espacio indivisible entre número y unidad en fr y de; en francés también
antes de ? ! : ; »).

    python3 scripts/i18n/make_lang.py fr

Si falta alguna frase en la memoria, las lista y no escribe nada (productos nuevos: añadirlas a la memoria).
La interfaz (src/i18n/<idioma>.json) se escribe a mano; aquí solo se le aplica la tipografía.
"""
import glob, json, re, sys, importlib.util, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
lang = sys.argv[1]
spec = importlib.util.spec_from_file_location('mem', HERE / f'memory_{lang}.py'); mem = importlib.util.module_from_spec(spec); spec.loader.exec_module(mem)
TR = mem.MEMORY
def tr(v, miss):
    if isinstance(v, dict): return {k: tr(x, miss) for k, x in v.items()}
    if isinstance(v, str):
        if v not in TR: miss.add(v); return v
        return TR[v]
    return v
def polish(s):
    nb = '\u00a0'
    if lang in ('fr', 'de', 'it', 'pt'):  # número y unidad no se separan al cambiar de línea
        s = re.sub(r'(\d) (cm|mm|m|kg)\b', r'\1' + nb + r'\2', s)
    if lang == 'fr':  # tipografía francesa: espacio indivisible antes de ? ! : ; » y después de «
        s = re.sub(r' ([?!:;»])', nb + r'\1', s)
        s = re.sub(r'« ', '«' + nb, s)
    return s
def polish_all(v):
    if isinstance(v, dict): return {k: polish_all(x) for k, x in v.items()}
    return polish(v) if isinstance(v, str) else v
miss = set()
for f in sorted(glob.glob(str(ROOT / 'products/*/i18n/es.json'))):
    out = polish_all(tr(json.load(open(f)), miss))
    open(f.replace('es.json', f'{lang}.json'), 'w').write(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
if miss:
    print('SIN TRADUCIR:'); [print(' ', m) for m in sorted(miss)]; sys.exit(1)
if lang in ('fr', 'de', 'it', 'pt'):  # también la interfaz: la misma tipografía
    p = ROOT / f'src/i18n/{lang}.json'; d = json.load(open(p))
    open(p, 'w').write(json.dumps(polish_all(d), ensure_ascii=False, indent=2) + '\n')
print('ok', lang)
