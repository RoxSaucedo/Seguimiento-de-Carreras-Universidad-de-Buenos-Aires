#!/usr/bin/env python3
"""Generate Step 4 FCEN curriculum JSON files (12 Profesorados + 9 new Licenciaturas)."""
import json
from pathlib import Path

OUT_DIR = Path("public/data/planes")
OUT_DIR.mkdir(parents=True, exist_ok=True)
TODAY = "2026-12-16"
FAC = "Facultad de Ciencias Exactas y Naturales"
SIGLA = "FCEN"


def write_plan(data):
    plan_id = data["id"]
    path = OUT_DIR / f"{plan_id}.json"
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Wrote {path} ({len(data['materias'])} materias)")


def cbc_rule(cond="aprobada"):
    return {"tipo": "tramoCompleto", "tramo": "cbc", "condicion": cond, "label": "CBC completo"}


def subj(sid, codigo, nombre, tramo="carrera", ciclo=None, carga_sem=None, carga_tot=None,
         oblig=True, corr_c=None, corr_f=None, desc=None, opciones=None, anio=None, cuat=None, creditos=None):
    d = {
        "id": sid,
        "codigo": str(codigo),
        "nombre": nombre,
        "tramo": tramo,
        "esObligatoria": oblig,
    }
    if ciclo is not None:
        d["ciclo"] = ciclo
    if anio is not None:
        d["anioSugerido"] = anio
    if cuat is not None:
        d["cuatrimestreSugerido"] = cuat
    if carga_sem is not None:
        d["cargaHoraria"] = carga_sem
    if carga_tot is not None:
        d["cargaHorariaTotal"] = carga_tot
    if creditos is not None:
        d["creditos"] = creditos
    if corr_c is not None:
        d["correlativasCursar"] = corr_c
    if corr_f is not None:
        d["correlativasFinal"] = corr_f
    if desc is not None:
        d["descripcion"] = desc
    if opciones is not None:
        d["opciones"] = opciones
    return d


def build_prof_plan(plan_id, prefix, carrera, plan_nombre, fuente, notas, rows, optativas_horas=None,
                    electivas_horas=None, electivas_desc=None, extra_otros=None):
    """
    rows: list of dicts with keys:
      num (str), nombre, tramo, ciclo, sem (float|int|None), tot (int|None),
      corr (list of str num or 'CBC' or raw rule dict), oblig (bool, default True), desc (opt)
    """
    num_to_id = {}
    for r in rows:
        sid = f"{prefix}-{r['num'].lower()}"
        num_to_id[r["num"]] = sid

    materias = []
    for r in rows:
        sid = num_to_id[r["num"]]
        corr_c = []
        corr_f = []
        for c in r.get("corr", []):
            if c == "CBC":
                corr_c.append(cbc_rule("aprobada"))
                corr_f.append(cbc_rule("aprobada"))
            elif isinstance(c, dict):
                corr_c.append(c)
                corr_f.append(c)
            else:
                mid = num_to_id[str(c)]
                corr_c.append(mid)
                corr_f.append(mid)
        materias.append(subj(
            sid=sid,
            codigo=r["num"],
            nombre=r["nombre"],
            tramo=r["tramo"],
            ciclo=r["ciclo"],
            carga_sem=r.get("sem"),
            carga_tot=r.get("tot"),
            oblig=r.get("oblig", True),
            corr_c=corr_c if corr_c else None,
            corr_f=corr_f if corr_f else None,
            desc=r.get("desc"),
        ))

    req = {}
    if optativas_horas is not None:
        req["optativas"] = {
            "descripcion": f"Asignaturas optativas por un total de {optativas_horas} horas."
        }
        if electivas_horas is not None:
            req["optativas"]["descripcion"] += f" Además, {electivas_horas} horas de asignaturas electivas ({electivas_desc or 'según nómina del plan'})."
    elif electivas_horas is not None:
        req["optativas"] = {
            "descripcion": f"Asignaturas electivas por un total de {electivas_horas} horas ({electivas_desc or 'según nómina del plan'})."
        }
    if extra_otros:
        req["otrosRequisitos"] = extra_otros

    plan = {
        "schemaVersion": 1,
        "id": plan_id,
        "facultad": FAC,
        "facultadSigla": SIGLA,
        "carrera": carrera,
        "planNombre": plan_nombre,
        "anioPlan": 2026,
        "esEjemplo": False,
        "fuenteOficial": fuente,
        "ultimaActualizacion": TODAY,
        "notasPlan": notas,
        "reglaCorrelativasPorDefecto": {"paraCursar": "regular", "paraFinal": "aprobada"},
        "materias": materias,
    }
    if req:
        plan["requisitosComplementarios"] = req
    return plan


# =====================================================================
# 1. PROFESORADO UNIVERSITARIO EN BIOLOGÍA (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-biologia-2026", "pbi",
    "Profesorado Universitario en Biología",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-en-biologia/",
    "Carga horaria por bloques según tabla oficial: CBC 560 h, Formación Pedagógica/General 832 h (incluye 256 h optativas), Bloque Biología Secundario 700 h, Materias específicas (22–24) y Nivel Superior 880 h. Las correlativas marcadas con (*) remiten a requisitos disciplinares específicos del texto oficial.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc="Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Química", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (05)."},
        {"num": "4", "nombre": "Biología", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (08)."},
        {"num": "5", "nombre": "Física", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (03)."},
        {"num": "6", "nombre": "Matemática", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (61)."},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Estadística para las Ciencias Naturales", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 6, "tot": 96, "corr": ["CBC"]},
        {"num": "13", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "14", "nombre": "Ambiente y Salud", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"]},
        {"num": "15", "nombre": "Introducción a la Biología Molecular y Celular", "tramo": "carrera", "ciclo": "Biología (Nivel Secundario)", "sem": 12, "tot": 192, "corr": ["CBC"]},
        {"num": "16", "nombre": "Ecología y Evolución", "tramo": "carrera", "ciclo": "Biología (Nivel Secundario)", "sem": 3.75, "tot": 60, "corr": ["18"]},
        {"num": "17", "nombre": "Tópicos Contemporáneos de la Biología", "tramo": "carrera", "ciclo": "Biología (Nivel Secundario)", "sem": 4, "tot": 64, "corr": ["16"]},
        {"num": "18", "nombre": "Genética", "tramo": "carrera", "ciclo": "Biología (Nivel Secundario)", "sem": 10, "tot": 160, "corr": ["12", "15"]},
        {"num": "19", "nombre": "Fisiología y Bioquímica Humana", "tramo": "carrera", "ciclo": "Biología (Nivel Secundario)", "sem": 4, "tot": 64, "corr": ["15"]},
        {"num": "20", "nombre": "Didáctica de la Biología", "tramo": "carrera", "ciclo": "Biología (Nivel Secundario)", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "21", "nombre": "Prácticas de Enseñanza de la Biología en el Nivel Secundario", "tramo": "carrera", "ciclo": "Biología (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["20"]},
        {"num": "22", "nombre": "Química Biológica", "tramo": "carrera", "ciclo": "Biología (Formación Específica)", "sem": 11, "tot": 176, "corr": ["15"]},
        {"num": "23", "nombre": "Introducción a la Botánica", "tramo": "carrera", "ciclo": "Biología (Formación Específica)", "sem": 12, "tot": 192, "corr": ["CBC"]},
        {"num": "24", "nombre": "Introducción a la Zoología", "tramo": "carrera", "ciclo": "Biología (Formación Específica)", "sem": 12, "tot": 192, "corr": ["15"]},
        {"num": "25", "nombre": "Astronomía y Ciencias de la Tierra", "tramo": "carrera", "ciclo": "Nivel Superior", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "26", "nombre": "Tópicos de Física para la Enseñanza de la Biología", "tramo": "carrera", "ciclo": "Nivel Superior", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "27", "nombre": "Didáctica Avanzada de la Biología", "tramo": "carrera", "ciclo": "Nivel Superior", "sem": 6, "tot": 96, "corr": ["20"]},
        {"num": "28", "nombre": "Prácticas de Enseñanza en el Nivel Superior", "tramo": "carrera", "ciclo": "Nivel Superior", "sem": 6, "tot": 96, "corr": ["27"]},
    ],
    optativas_horas=256,
))

# =====================================================================
# 2. PROFESORADO UNIVERSITARIO EN COMPUTACIÓN (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-computacion-2026", "pco",
    "Profesorado Universitario en Computación",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-en-computacion/",
    "Carga horaria oficial: CBC 608 h (incluye 1 electiva CBC de 96 h), Formación Pedagógica 576 h (incluye 160 h optativas), Matemática 400 h, Computación Nivel Secundario 800 h, Computación Nivel Superior 752 h. Total: 3136 h. Plan anterior: Res. CS 4932/93 y modificatorias.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Álgebra", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (27)."},
        {"num": "4", "nombre": "Análisis Matemático A", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (66)."},
        {"num": "5", "nombre": "Pensamiento Computacional", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (90)."},
        {"num": "6", "nombre": "Asignatura Electiva del CBC", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Elegir según oferta vigente del CBC (ej. Física (03) o Química (05))."},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "13", "nombre": "Análisis I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "14", "nombre": "Álgebra I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "15", "nombre": "Elementos de Álgebra Lineal", "tramo": "carrera", "ciclo": "Matemática", "sem": 5, "tot": 80, "corr": ["14"]},
        {"num": "16", "nombre": "Introducción a la Programación", "tramo": "carrera", "ciclo": "Computación (Nivel Secundario)", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "17", "nombre": "Algoritmos y Estructuras de Datos", "tramo": "carrera", "ciclo": "Computación (Nivel Secundario)", "sem": 15, "tot": 240, "corr": ["14", "16"]},
        {"num": "18", "nombre": "Paradigmas de Programación", "tramo": "carrera", "ciclo": "Computación (Nivel Secundario)", "sem": 10, "tot": 160, "corr": ["17"]},
        {"num": "19", "nombre": "Lenguajes Formales, Autómatas y Computabilidad", "tramo": "carrera", "ciclo": "Computación (Nivel Secundario)", "sem": 5, "tot": 80, "corr": ["17"]},
        {"num": "20", "nombre": "Didáctica de la Computación", "tramo": "carrera", "ciclo": "Computación (Nivel Secundario)", "sem": 4, "tot": 64, "corr": ["12"]},
        {"num": "21", "nombre": "Prácticas de Enseñanza de la Computación en el Nivel Secundario", "tramo": "carrera", "ciclo": "Computación (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["20"]},
        {"num": "22", "nombre": "Técnicas de Diseño de Algoritmos", "tramo": "carrera", "ciclo": "Computación (Nivel Superior)", "sem": 10, "tot": 160, "corr": ["17"]},
        {"num": "23", "nombre": "Sistemas Digitales", "tramo": "carrera", "ciclo": "Computación (Nivel Superior)", "sem": 5, "tot": 80, "corr": ["16"]},
        {"num": "24", "nombre": "Arquitectura y Organización de Computadores", "tramo": "carrera", "ciclo": "Computación (Nivel Superior)", "sem": 10, "tot": 160, "corr": ["23"]},
        {"num": "25", "nombre": "Estadística Computacional", "tramo": "carrera", "ciclo": "Computación (Nivel Superior)", "sem": 10, "tot": 160, "corr": ["13", "15"]},
        {"num": "26", "nombre": "Didáctica Avanzada de la Computación", "tramo": "carrera", "ciclo": "Computación (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["20"]},
        {"num": "27", "nombre": "Prácticas de Enseñanza en el Nivel Superior", "tramo": "carrera", "ciclo": "Computación (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["26"]},
    ],
    optativas_horas=160,
))

# =====================================================================
# 3. PROFESORADO UNIVERSITARIO EN FÍSICA (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-fisica-2026", "pfi",
    "Profesorado Universitario en Física",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-en-fisica/",
    "Carga horaria oficial: CBC 608 h, Formación Pedagógica 416 h, Matemática 496 h, Física Nivel Secundario 848 h, Física Nivel Superior 576 h (incluye 192 h optativas). Total: 2944 h. Plan anterior: Res. CS 4932/93 y modificatorias.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Álgebra", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (27)."},
        {"num": "4", "nombre": "Análisis Matemático A", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (66)."},
        {"num": "5", "nombre": "Física", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (03)."},
        {"num": "6", "nombre": "Pensamiento Computacional", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (90)."},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "13", "nombre": "Análisis I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "14", "nombre": "Análisis II", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["13"]},
        {"num": "15", "nombre": "Estadística para las Ciencias Naturales", "tramo": "carrera", "ciclo": "Matemática", "sem": 6, "tot": 96, "corr": ["CBC"]},
        {"num": "16", "nombre": "Elementos de Álgebra Lineal", "tramo": "carrera", "ciclo": "Matemática", "sem": 5, "tot": 80, "corr": ["13"]},
        {"num": "17", "nombre": "Física 1", "tramo": "carrera", "ciclo": "Física (Nivel Secundario)", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "18", "nombre": "Física 2", "tramo": "carrera", "ciclo": "Física (Nivel Secundario)", "sem": 8, "tot": 128, "corr": ["17"]},
        {"num": "19", "nombre": "Laboratorio de Física", "tramo": "carrera", "ciclo": "Física (Nivel Secundario)", "sem": 5, "tot": 80, "corr": ["17", "18"]},
        {"num": "20", "nombre": "Fluidos y Termodinámica", "tramo": "carrera", "ciclo": "Física (Nivel Secundario)", "sem": 8, "tot": 128, "corr": ["14", "16", "18"]},
        {"num": "21", "nombre": "Física Cuántica", "tramo": "carrera", "ciclo": "Física (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["14", "16", "18"]},
        {"num": "22", "nombre": "Física Contemporánea", "tramo": "carrera", "ciclo": "Física (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["20", "21"]},
        {"num": "23", "nombre": "Didáctica de la Física", "tramo": "carrera", "ciclo": "Física (Nivel Secundario)", "sem": 4, "tot": 64, "corr": ["12"]},
        {"num": "24", "nombre": "Prácticas de Enseñanza de la Física en el Nivel Secundario", "tramo": "carrera", "ciclo": "Física (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["23"]},
        {"num": "25", "nombre": "Laboratorio de Física Avanzada", "tramo": "carrera", "ciclo": "Física (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["19"]},
        {"num": "26", "nombre": "Física de la Sociedad Actual", "tramo": "carrera", "ciclo": "Física (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["22"]},
        {"num": "27", "nombre": "Didáctica Avanzada de la Física", "tramo": "carrera", "ciclo": "Física (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["23"]},
        {"num": "28", "nombre": "Prácticas de Enseñanza en el Nivel Superior", "tramo": "carrera", "ciclo": "Física (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["27"]},
    ],
    optativas_horas=192,
))

# =====================================================================
# 4. PROFESORADO UNIVERSITARIO EN MATEMÁTICA (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-matematica-2026", "pma",
    "Profesorado Universitario en Matemática",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-en-matematica/",
    "Carga horaria oficial: CBC 608 h (incluye 2 electivas CBC de 96 h c/u), Formación Pedagógica 704 h (incluye 192 h optativas), Matemática Nivel Secundario 816 h, Matemática Nivel Superior 832 h. Total: 2960 h. Plan anterior: Res. CS 4932/93 y modificatorias.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Álgebra", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (27)."},
        {"num": "4", "nombre": "Análisis Matemático A", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (66)."},
        {"num": "5", "nombre": "Asignatura Electiva del CBC (1)", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Elegir según oferta vigente del CBC (ej. Física (03), Química (05) o Pensamiento Computacional (90))."},
        {"num": "6", "nombre": "Asignatura Electiva del CBC (2)", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Elegir según oferta vigente del CBC (ej. Física (03), Química (05) o Pensamiento Computacional (90))."},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Probabilidad y Estadística", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 6, "tot": 96, "corr": ["14"]},
        {"num": "13", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "14", "nombre": "Análisis I", "tramo": "carrera", "ciclo": "Matemática (Nivel Secundario)", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "15", "nombre": "Álgebra I", "tramo": "carrera", "ciclo": "Matemática (Nivel Secundario)", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "16", "nombre": "Análisis II", "tramo": "carrera", "ciclo": "Matemática (Nivel Secundario)", "sem": 10, "tot": 160, "corr": ["14"]},
        {"num": "17", "nombre": "Elementos de Cálculo Avanzado", "tramo": "carrera", "ciclo": "Matemática (Nivel Secundario)", "sem": 5, "tot": 80, "corr": ["14"]},
        {"num": "18", "nombre": "Geometría", "tramo": "carrera", "ciclo": "Matemática (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["17"]},
        {"num": "19", "nombre": "Didáctica de la Matemática", "tramo": "carrera", "ciclo": "Matemática (Nivel Secundario)", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "20", "nombre": "Prácticas de Enseñanza de la Matemática en el Nivel Secundario", "tramo": "carrera", "ciclo": "Matemática (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["19"]},
        {"num": "21", "nombre": "Álgebra Lineal", "tramo": "carrera", "ciclo": "Matemática (Nivel Superior)", "sem": 10, "tot": 160, "corr": ["15"]},
        {"num": "22", "nombre": "Análisis III", "tramo": "carrera", "ciclo": "Matemática (Nivel Superior)", "sem": 10, "tot": 160, "corr": ["16", "17", "21"]},
        {"num": "23", "nombre": "Introducción a la Programación", "tramo": "carrera", "ciclo": "Matemática (Nivel Superior)", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "24", "nombre": "Asignatura Electiva de Física", "tramo": "carrera", "ciclo": "Matemática (Nivel Superior)", "sem": 10, "tot": 160, "corr": ["16"], "desc": "Según tabla de equivalencias: Física 1 o Mecánica y Termodinámica."},
        {"num": "25", "nombre": "Didáctica Avanzada de la Matemática", "tramo": "carrera", "ciclo": "Matemática (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["19"]},
        {"num": "26", "nombre": "Prácticas de Enseñanza en el Nivel Superior", "tramo": "carrera", "ciclo": "Matemática (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["25"]},
    ],
    optativas_horas=192,
))

# =====================================================================
# 5. PROFESORADO UNIVERSITARIO EN QUÍMICA (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-quimica-2026", "pqu",
    "Profesorado Universitario en Química",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-en-quimica/",
    "Carga horaria oficial: CBC 608 h, Formación Pedagógica 832 h (incluye 256 h optativas), Química Nivel Secundario 792 h, Química Nivel Superior 624 h. Total: 2856 h.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Álgebra", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (27)."},
        {"num": "4", "nombre": "Análisis Matemático A", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (66)."},
        {"num": "5", "nombre": "Química", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (05)."},
        {"num": "6", "nombre": "Física", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (03)."},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Estadística para las Ciencias Naturales", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 6, "tot": 96, "corr": ["CBC"]},
        {"num": "13", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "14", "nombre": "Ambiente y Salud", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"]},
        {"num": "15", "nombre": "Química General", "tramo": "carrera", "ciclo": "Química (Nivel Secundario)", "sem": 11, "tot": 176, "corr": ["CBC"]},
        {"num": "16", "nombre": "Química Inorgánica 1", "tramo": "carrera", "ciclo": "Química (Nivel Secundario)", "sem": 5, "tot": 80, "corr": ["15"]},
        {"num": "17", "nombre": "Química Orgánica 1", "tramo": "carrera", "ciclo": "Química (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["15"]},
        {"num": "18", "nombre": "Laboratorio 1 de Química Orgánica", "tramo": "carrera", "ciclo": "Química (Nivel Secundario)", "sem": 5, "tot": 80, "corr": ["17"]},
        {"num": "19", "nombre": "Química Analítica", "tramo": "carrera", "ciclo": "Química (Nivel Secundario)", "sem": 8, "tot": 64, "corr": ["12", "15"]},
        {"num": "20", "nombre": "Fundamentos Químicos de los Procesos Vitales", "tramo": "carrera", "ciclo": "Química (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["17"]},
        {"num": "21", "nombre": "Tópicos Contemporáneos de la Química", "tramo": "carrera", "ciclo": "Química (Nivel Secundario)", "sem": 5, "tot": 40, "corr": ["20"]},
        {"num": "22", "nombre": "Didáctica de la Química", "tramo": "carrera", "ciclo": "Química (Nivel Secundario)", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "23", "nombre": "Prácticas de Enseñanza de la Química en el Nivel Secundario", "tramo": "carrera", "ciclo": "Química (Nivel Secundario)", "sem": 6, "tot": 96, "corr": ["22"]},
        {"num": "24", "nombre": "Introducción a Química Biológica y Microbiología", "tramo": "carrera", "ciclo": "Química (Nivel Superior)", "sem": 12, "tot": 192, "corr": ["17"]},
        {"num": "25", "nombre": "Electromagnetismo y Óptica", "tramo": "carrera", "ciclo": "Química (Nivel Superior)", "sem": 10, "tot": 160, "corr": ["12"]},
        {"num": "26", "nombre": "Astronomía y Ciencias de la Tierra", "tramo": "carrera", "ciclo": "Química (Nivel Superior)", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "27", "nombre": "Didáctica Avanzada de la Química", "tramo": "carrera", "ciclo": "Química (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["22"]},
        {"num": "28", "nombre": "Prácticas de Enseñanza en el Nivel Superior", "tramo": "carrera", "ciclo": "Química (Nivel Superior)", "sem": 6, "tot": 96, "corr": ["27"]},
    ],
    optativas_horas=256,
))

# =====================================================================
# 6. PROF. UNIV. EDUC. SECUNDARIA EN BIOLOGÍA Y QUÍMICA (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-sec-biologia-quimica-2026", "pbq",
    "Profesorado Universitario para la Educación Secundaria en Biología y Química",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-para-la-educacion-secundaria-en-biologia-y-quimica/",
    "Carga horaria oficial: CBC 560 h, Formación Pedagógica 704 h (incluye 128 h optativas), Biología 820 h, Química 792 h. Total: 2876 h.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Química", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (05)."},
        {"num": "4", "nombre": "Biología", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (08)."},
        {"num": "5", "nombre": "Física", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (03)."},
        {"num": "6", "nombre": "Matemática", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (61)."},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Estadística para las Ciencias Naturales", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 6, "tot": 96, "corr": ["CBC"]},
        {"num": "13", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "14", "nombre": "Ambiente y Salud", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"]},
        {"num": "15", "nombre": "Introducción a la Biología Molecular y Celular", "tramo": "carrera", "ciclo": "Biología", "sem": 12, "tot": 192, "corr": ["CBC"]},
        {"num": "16", "nombre": "Diversidad, Fisiología y Aplicaciones Biotecnológicas de los Organismos", "tramo": "carrera", "ciclo": "Biología", "sem": 7.5, "tot": 120, "corr": ["CBC"]},
        {"num": "17", "nombre": "Ecología y Evolución", "tramo": "carrera", "ciclo": "Biología", "sem": 3.75, "tot": 60, "corr": ["19"]},
        {"num": "18", "nombre": "Tópicos Contemporáneos de la Biología", "tramo": "carrera", "ciclo": "Biología", "sem": 4, "tot": 64, "corr": ["17"]},
        {"num": "19", "nombre": "Genética", "tramo": "carrera", "ciclo": "Biología", "sem": 10, "tot": 160, "corr": ["12", "16", "30"], "desc": "La tabla oficial de codigo.rec.uba.ar lista literalmente las correlativas 12, 16 y 30 (Didáctica de la Química); se conserva tal cual figura."},
        {"num": "20", "nombre": "Fisiología y Bioquímica Humana", "tramo": "carrera", "ciclo": "Biología", "sem": 4, "tot": 64, "corr": ["15"]},
        {"num": "21", "nombre": "Didáctica de la Biología", "tramo": "carrera", "ciclo": "Biología", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "22", "nombre": "Prácticas de Enseñanza de la Biología en el Nivel Secundario", "tramo": "carrera", "ciclo": "Biología", "sem": 6, "tot": 96, "corr": ["21"]},
        {"num": "23", "nombre": "Química General", "tramo": "carrera", "ciclo": "Química", "sem": 11, "tot": 176, "corr": ["CBC"]},
        {"num": "24", "nombre": "Química Inorgánica 1", "tramo": "carrera", "ciclo": "Química", "sem": 5, "tot": 80, "corr": ["23"]},
        {"num": "25", "nombre": "Química Orgánica 1", "tramo": "carrera", "ciclo": "Química", "sem": 6, "tot": 96, "corr": ["23"]},
        {"num": "26", "nombre": "Laboratorio 1 de Química Orgánica", "tramo": "carrera", "ciclo": "Química", "sem": 5, "tot": 80, "corr": ["25"]},
        {"num": "27", "nombre": "Química Analítica", "tramo": "carrera", "ciclo": "Química", "sem": 8, "tot": 64, "corr": ["12", "23"]},
        {"num": "28", "nombre": "Fundamentos Químicos de los Procesos Vitales", "tramo": "carrera", "ciclo": "Química", "sem": 6, "tot": 96, "corr": ["25"]},
        {"num": "29", "nombre": "Tópicos Contemporáneos de la Química", "tramo": "carrera", "ciclo": "Química", "sem": 5, "tot": 40, "corr": ["28"]},
        {"num": "30", "nombre": "Didáctica de la Química", "tramo": "carrera", "ciclo": "Química", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "31", "nombre": "Prácticas de Enseñanza de la Química en el Nivel Secundario", "tramo": "carrera", "ciclo": "Química", "sem": 6, "tot": 96, "corr": ["30"]},
    ],
    optativas_horas=128,
))

# =====================================================================
# 7. PROF. UNIV. EDUC. SECUNDARIA EN COMPUTACIÓN Y FÍSICA (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-sec-computacion-fisica-2026", "pcf",
    "Profesorado Universitario para la Educación Secundaria en Computación y Física",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-para-la-educacion-secundaria-en-computacion-y-fisica/",
    "Carga horaria oficial: CBC 608 h, Formación Pedagógica 608 h (incluye 96 h optativas), Matemática 560 h, Computación 800 h (incluye 240 h de electivas I–VIII), Física 848 h. Total: 3424 h.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Álgebra", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (27)."},
        {"num": "4", "nombre": "Análisis Matemático A", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (66)."},
        {"num": "5", "nombre": "Física", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (03)."},
        {"num": "6", "nombre": "Pensamiento Computacional", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (90)."},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Probabilidad y Estadística", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 6, "tot": 96, "corr": ["14"]},
        {"num": "13", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "14", "nombre": "Análisis I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "15", "nombre": "Álgebra I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "16", "nombre": "Análisis II", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["14"]},
        {"num": "17", "nombre": "Elementos de Álgebra Lineal", "tramo": "carrera", "ciclo": "Matemática", "sem": 5, "tot": 80, "corr": ["14"]},
        {"num": "18", "nombre": "Introducción a la Programación", "tramo": "carrera", "ciclo": "Computación", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "19", "nombre": "Algoritmos y Estructuras de Datos", "tramo": "carrera", "ciclo": "Computación", "sem": 15, "tot": 240, "corr": ["15", "18"]},
        {"num": "20", "nombre": "Didáctica de la Computación", "tramo": "carrera", "ciclo": "Computación", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "21", "nombre": "Prácticas de Enseñanza de la Computación en el Nivel Secundario", "tramo": "carrera", "ciclo": "Computación", "sem": 6, "tot": 96, "corr": ["20"]},
        {"num": "22", "nombre": "Física 1", "tramo": "carrera", "ciclo": "Física", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "23", "nombre": "Física 2", "tramo": "carrera", "ciclo": "Física", "sem": 8, "tot": 128, "corr": ["22"]},
        {"num": "24", "nombre": "Laboratorio de Física", "tramo": "carrera", "ciclo": "Física", "sem": 5, "tot": 80, "corr": ["12", "22", "23"]},
        {"num": "25", "nombre": "Fluidos y Termodinámica", "tramo": "carrera", "ciclo": "Física", "sem": 8, "tot": 128, "corr": ["16", "17", "23"]},
        {"num": "26", "nombre": "Física Cuántica", "tramo": "carrera", "ciclo": "Física", "sem": 6, "tot": 96, "corr": ["16", "17", "23"]},
        {"num": "27", "nombre": "Física Contemporánea", "tramo": "carrera", "ciclo": "Física", "sem": 6, "tot": 96, "corr": ["25", "26"]},
        {"num": "28", "nombre": "Didáctica de la Física", "tramo": "carrera", "ciclo": "Física", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "29", "nombre": "Prácticas de Enseñanza de la Física en el Nivel Secundario", "tramo": "carrera", "ciclo": "Física", "sem": 6, "tot": 96, "corr": ["28"]},
        # Electivas de Computación (I-VIII)
        {"num": "I", "nombre": "Paradigmas de Programación", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["19"]},
        {"num": "II", "nombre": "Técnicas de Diseño de Algoritmos", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["19"]},
        {"num": "III", "nombre": "Sistemas Digitales", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 5, "tot": 80, "oblig": False, "corr": ["18"]},
        {"num": "IV", "nombre": "Arquitectura y Organización de Computadores", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["III"]},
        {"num": "V", "nombre": "Ingeniería de Software", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["I"]},
        {"num": "VI", "nombre": "Álgebra Lineal Computacional", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["15", "18"]},
        {"num": "VII", "nombre": "Laboratorio de Datos", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 6, "tot": 96, "oblig": False, "corr": ["19"]},
        {"num": "VIII", "nombre": "Lenguajes Formales, Autómatas y Computabilidad", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 5, "tot": 80, "oblig": False, "corr": ["19"]},
    ],
    optativas_horas=96,
    electivas_horas=240,
    electivas_desc="a elegir entre las asignaturas electivas de Computación I–VIII",
))

# =====================================================================
# 8. PROF. UNIV. EDUC. SECUNDARIA EN COMPUTACIÓN Y MATEMÁTICA (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-sec-computacion-matematica-2026", "pcm",
    "Profesorado Universitario para la Educación Secundaria en Computación y Matemática",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-para-la-educacion-secundaria-en-computacion-y-matematica/",
    "Carga horaria oficial: CBC 608 h (incluye 2 electivas CBC de 96 h c/u), Formación Pedagógica 672 h (incluye 160 h optativas), Matemática 896 h, Computación 896 h (incluye 336 h de electivas I–VIII). Total: 3072 h.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Álgebra", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (27)."},
        {"num": "4", "nombre": "Análisis Matemático A", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (66)."},
        {"num": "5", "nombre": "Asignatura Electiva del CBC (1)", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96},
        {"num": "6", "nombre": "Asignatura Electiva del CBC (2)", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Probabilidad y Estadística", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 6, "tot": 96, "corr": ["14"]},
        {"num": "13", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "14", "nombre": "Análisis I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "15", "nombre": "Álgebra I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "16", "nombre": "Análisis II", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["14"]},
        {"num": "17", "nombre": "Elementos de Álgebra Lineal", "tramo": "carrera", "ciclo": "Matemática", "sem": 5, "tot": 80, "corr": ["15"]},
        {"num": "18", "nombre": "Elementos de Cálculo Avanzado", "tramo": "carrera", "ciclo": "Matemática", "sem": 5, "tot": 80, "corr": ["14"]},
        {"num": "19", "nombre": "Geometría", "tramo": "carrera", "ciclo": "Matemática", "sem": 6, "tot": 96, "corr": ["18"]},
        {"num": "20", "nombre": "Didáctica de la Matemática", "tramo": "carrera", "ciclo": "Matemática", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "21", "nombre": "Prácticas de Enseñanza de la Matemática en el Nivel Secundario", "tramo": "carrera", "ciclo": "Matemática", "sem": 6, "tot": 96, "corr": ["20"]},
        {"num": "22", "nombre": "Introducción a la Programación", "tramo": "carrera", "ciclo": "Computación", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "23", "nombre": "Algoritmos y Estructuras de Datos", "tramo": "carrera", "ciclo": "Computación", "sem": 15, "tot": 240, "corr": ["15", "22"]},
        {"num": "24", "nombre": "Didáctica de la Computación", "tramo": "carrera", "ciclo": "Computación", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "25", "nombre": "Prácticas de Enseñanza de la Computación en el Nivel Secundario", "tramo": "carrera", "ciclo": "Computación", "sem": 6, "tot": 96, "corr": ["24"]},
        # Electivas de Computación (I-VIII)
        {"num": "I", "nombre": "Paradigmas de Programación", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["23"]},
        {"num": "II", "nombre": "Técnicas de Diseño de Algoritmos", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["23"]},
        {"num": "III", "nombre": "Sistemas Digitales", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 5, "tot": 80, "oblig": False, "corr": ["22"]},
        {"num": "IV", "nombre": "Arquitectura y Organización de Computadores", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["III"]},
        {"num": "V", "nombre": "Ingeniería de Software", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["I"]},
        {"num": "VI", "nombre": "Álgebra Lineal Computacional", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 10, "tot": 160, "oblig": False, "corr": ["23"]},
        {"num": "VII", "nombre": "Laboratorio de Datos", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 6, "tot": 96, "oblig": False, "corr": ["23"]},
        {"num": "VIII", "nombre": "Lenguajes Formales, Autómatas y Computabilidad", "tramo": "carrera", "ciclo": "Electivas de Computación", "sem": 5, "tot": 80, "oblig": False, "corr": ["23"]},
    ],
    optativas_horas=160,
    electivas_horas=336,
    electivas_desc="a elegir entre las asignaturas electivas de Computación I–VIII",
))

# =====================================================================
# 9. PROF. UNIV. EDUC. SECUNDARIA EN MATEMÁTICA Y FÍSICA (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-sec-matematica-fisica-2026", "pmf",
    "Profesorado Universitario para la Educación Secundaria en Matemática y Física",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-para-la-educacion-secundaria-en-matematica-y-fisica/",
    "Carga horaria oficial: CBC 608 h (incluye 1 electiva CBC de 96 h), Formación Pedagógica 640 h (incluye 128 h optativas), Física 848 h, Matemática 896 h. Total: 2992 h.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Álgebra", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (27)."},
        {"num": "4", "nombre": "Análisis Matemático A", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (66)."},
        {"num": "5", "nombre": "Física", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (03)."},
        {"num": "6", "nombre": "Asignatura Electiva del CBC", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Estadística para las Ciencias Naturales", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 6, "tot": 96, "corr": ["22"]},
        {"num": "13", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "14", "nombre": "Física 1", "tramo": "carrera", "ciclo": "Física", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "15", "nombre": "Física 2", "tramo": "carrera", "ciclo": "Física", "sem": 8, "tot": 128, "corr": ["14"]},
        {"num": "16", "nombre": "Laboratorio de Física", "tramo": "carrera", "ciclo": "Física", "sem": 5, "tot": 80, "corr": ["12", "14", "15"]},
        {"num": "17", "nombre": "Fluidos y Termodinámica", "tramo": "carrera", "ciclo": "Física", "sem": 8, "tot": 128, "corr": ["15", "24", "25"]},
        {"num": "18", "nombre": "Física Cuántica", "tramo": "carrera", "ciclo": "Física", "sem": 6, "tot": 96, "corr": ["15", "24", "25"]},
        {"num": "19", "nombre": "Física Contemporánea", "tramo": "carrera", "ciclo": "Física", "sem": 6, "tot": 96, "corr": ["17", "18"]},
        {"num": "20", "nombre": "Didáctica de la Física", "tramo": "carrera", "ciclo": "Física", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "21", "nombre": "Prácticas de Enseñanza de la Física en el Nivel Secundario", "tramo": "carrera", "ciclo": "Física", "sem": 6, "tot": 96, "corr": ["20"]},
        {"num": "22", "nombre": "Análisis I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "23", "nombre": "Álgebra I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "24", "nombre": "Análisis II", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["22"]},
        {"num": "25", "nombre": "Elementos de Álgebra Lineal", "tramo": "carrera", "ciclo": "Matemática", "sem": 5, "tot": 80, "corr": ["23"]},
        {"num": "26", "nombre": "Elementos de Cálculo Avanzado", "tramo": "carrera", "ciclo": "Matemática", "sem": 5, "tot": 80, "corr": ["22"]},
        {"num": "27", "nombre": "Geometría", "tramo": "carrera", "ciclo": "Matemática", "sem": 6, "tot": 96, "corr": ["26"]},
        {"num": "28", "nombre": "Didáctica de la Matemática", "tramo": "carrera", "ciclo": "Matemática", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "29", "nombre": "Prácticas de Enseñanza de la Matemática en el Nivel Secundario", "tramo": "carrera", "ciclo": "Matemática", "sem": 6, "tot": 96, "corr": ["28"]},
    ],
    optativas_horas=128,
))

# =====================================================================
# 10. PROF. UNIV. EDUC. SECUNDARIA EN QUÍMICA Y FÍSICA (Plan 2026)
# =====================================================================
write_plan(build_prof_plan(
    "fcen-prof-sec-quimica-fisica-2026", "pqf",
    "Profesorado Universitario para la Educación Secundaria en Química y Física",
    "Plan 2026",
    "https://codigo.rec.uba.ar/profesorado-universitario-para-la-educacion-secundaria-en-quimica-y-fisica/",
    "Carga horaria oficial: CBC 608 h, Formación Pedagógica 640 h (incluye 128 h optativas), Matemática 400 h, Química 792 h, Física 848 h. Total: 3288 h.",
    [
        {"num": "1", "nombre": "Introducción al Conocimiento de la Sociedad y el Estado", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (24)."},
        {"num": "2", "nombre": "Introducción al Pensamiento Científico", "tramo": "cbc", "ciclo": "CBC", "sem": 4, "tot": 64, "desc": "Código CBC (40)."},
        {"num": "3", "nombre": "Álgebra", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (27)."},
        {"num": "4", "nombre": "Análisis Matemático A", "tramo": "cbc", "ciclo": "CBC", "sem": 9, "tot": 144, "desc": "Código CBC (66)."},
        {"num": "5", "nombre": "Física", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (03)."},
        {"num": "6", "nombre": "Química", "tramo": "cbc", "ciclo": "CBC", "sem": 6, "tot": 96, "desc": "Código CBC (05)."},
        {"num": "7", "nombre": "Sistema Educativo, Sociedad y Política", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["CBC"]},
        {"num": "8", "nombre": "Psicología y Aprendizaje", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["CBC"]},
        {"num": "9", "nombre": "Didáctica General", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["7", "8"]},
        {"num": "10", "nombre": "Prácticas Sociales Educativas", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 3, "tot": 48, "corr": ["CBC"]},
        {"num": "11", "nombre": "Epistemología e Historia de la Ciencia", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 5, "tot": 80, "corr": ["9"]},
        {"num": "12", "nombre": "Estadística para las Ciencias Naturales", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 6, "tot": 96, "corr": ["CBC"]},
        {"num": "13", "nombre": "Integración Disciplinar para la Enseñanza de las Ciencias", "tramo": "carrera", "ciclo": "Formación Pedagógica y General", "sem": 4, "tot": 64, "corr": ["9"], "desc": "La tabla oficial indica correlativa N° 9 y requisito adicional (*)."},
        {"num": "14", "nombre": "Análisis I", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "15", "nombre": "Análisis II", "tramo": "carrera", "ciclo": "Matemática", "sem": 10, "tot": 160, "corr": ["14"]},
        {"num": "16", "nombre": "Elementos de Álgebra Lineal", "tramo": "carrera", "ciclo": "Matemática", "sem": 5, "tot": 80, "corr": ["14"]},
        {"num": "17", "nombre": "Química General", "tramo": "carrera", "ciclo": "Química", "sem": 11, "tot": 176, "corr": ["CBC"]},
        {"num": "18", "nombre": "Química Inorgánica 1", "tramo": "carrera", "ciclo": "Química", "sem": 5, "tot": 80, "corr": ["17"]},
        {"num": "19", "nombre": "Química Orgánica 1", "tramo": "carrera", "ciclo": "Química", "sem": 6, "tot": 96, "corr": ["17"]},
        {"num": "20", "nombre": "Laboratorio 1 de Química Orgánica", "tramo": "carrera", "ciclo": "Química", "sem": 5, "tot": 80, "corr": ["19"]},
        {"num": "21", "nombre": "Química Analítica", "tramo": "carrera", "ciclo": "Química", "sem": 8, "tot": 64, "corr": ["12", "17"]},
        {"num": "22", "nombre": "Fundamentos Químicos de los Procesos Vitales", "tramo": "carrera", "ciclo": "Química", "sem": 6, "tot": 96, "corr": ["19"]},
        {"num": "23", "nombre": "Tópicos Contemporáneos de la Química", "tramo": "carrera", "ciclo": "Química", "sem": 5, "tot": 40, "corr": ["22"]},
        {"num": "24", "nombre": "Didáctica de la Química", "tramo": "carrera", "ciclo": "Química", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "25", "nombre": "Prácticas de Enseñanza de la Química en el Nivel Secundario", "tramo": "carrera", "ciclo": "Química", "sem": 6, "tot": 96, "corr": ["24"]},
        {"num": "26", "nombre": "Física 1", "tramo": "carrera", "ciclo": "Física", "sem": 10, "tot": 160, "corr": ["CBC"]},
        {"num": "27", "nombre": "Física 2", "tramo": "carrera", "ciclo": "Física", "sem": 8, "tot": 128, "corr": ["26"]},
        {"num": "28", "nombre": "Laboratorio de Física", "tramo": "carrera", "ciclo": "Física", "sem": 5, "tot": 80, "corr": ["12", "26", "27"]},
        {"num": "29", "nombre": "Fluidos y Termodinámica", "tramo": "carrera", "ciclo": "Física", "sem": 8, "tot": 128, "corr": ["15", "16", "27"]},
        {"num": "30", "nombre": "Física Cuántica", "tramo": "carrera", "ciclo": "Física", "sem": 6, "tot": 96, "corr": ["15", "16", "27"]},
        {"num": "31", "nombre": "Física Contemporánea", "tramo": "carrera", "ciclo": "Física", "sem": 6, "tot": 96, "corr": ["29", "30"]},
        {"num": "32", "nombre": "Didáctica de la Física", "tramo": "carrera", "ciclo": "Física", "sem": 4, "tot": 64, "corr": ["13"]},
        {"num": "33", "nombre": "Prácticas de Enseñanza de la Física en el Nivel Secundario", "tramo": "carrera", "ciclo": "Física", "sem": 6, "tot": 96, "corr": ["32"]},
    ],
    optativas_horas=128,
))

# =====================================================================
# 11. PROF. ENSEÑANZA MEDIA Y SUPERIOR EN CS. DE LA ATMÓSFERA (RM 1862/2014)
# =====================================================================
patm_rows = [
    ("1", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC", 4, 64),
    ("2", "Introducción al Pensamiento Científico", "cbc", "CBC", 4, 64),
    ("3", "Análisis Matemático", "cbc", "CBC", 9, 144),
    ("4", "Álgebra", "cbc", "CBC", 9, 144),
    ("5", "Química", "cbc", "CBC", 6, 96),
    ("6", "Física", "cbc", "CBC", 6, 96),
    ("7", "Matemática 1", "carrera", "Ciclo Disciplinar", 9, 144),
    ("8", "Matemática 2", "carrera", "Ciclo Disciplinar", 9, 144),
    ("9", "Matemática 3", "carrera", "Ciclo Disciplinar", 9, 144),
    ("10", "Matemática 4", "carrera", "Ciclo Disciplinar", 11, 176),
    ("11", "Cálculo Numérico", "carrera", "Ciclo Disciplinar", 9, 144),
    ("12", "Probabilidades y Estadísticas", "carrera", "Ciclo Disciplinar", 8, 128),
    ("13", "Física 1", "carrera", "Ciclo Disciplinar", 9, 144),
    ("14", "Física 2", "carrera", "Ciclo Disciplinar", 6, 96),
    ("15", "Física 3", "carrera", "Ciclo Disciplinar", 9, 144),
    ("16", "Laboratorio 1", "carrera", "Ciclo Disciplinar", 6, 96),
    ("17", "Laboratorio 2", "carrera", "Ciclo Disciplinar", 9, 144),
    ("18", "Meteorología General", "carrera", "Ciclo Disciplinar", 8, 128),
    ("19", "Meteorología Teórica", "carrera", "Ciclo Disciplinar", 9, 144),
    ("20", "Meteorología Sinóptica", "carrera", "Ciclo Disciplinar", 10, 160),
    ("21", "Dinámica de la Atmósfera 1", "carrera", "Ciclo Disciplinar", 9, 144),
    ("22", "Convección y Microfísica de Nubes", "carrera", "Ciclo Disciplinar", 9, 144),
    ("23", "Climatología", "carrera", "Ciclo Disciplinar", 9, 144),
    ("24", "Problemática Educativa", "carrera", "Bloque de Formación Pedagógica", 4, 64),
    ("25", "Didáctica General", "carrera", "Bloque de Formación Pedagógica", 6, 96),
    ("26", "Didáctica Especial y Práctica de la Enseñanza 1", "carrera", "Bloque de Formación Pedagógica", 6, 96),
    ("27", "Didáctica Especial y Práctica de la Enseñanza 2", "carrera", "Bloque de Formación Pedagógica", 6, 96),
    ("28", "Psicología y Aprendizaje", "carrera", "Bloque de Formación Pedagógica", 6, 96),
    ("29", "Historia de la Ciencia", "carrera", "Bloque de Formación Pedagógica", 4, 64),
    ("30", "Informática Educativa", "carrera", "Bloque de Formación Pedagógica", 6, 96),
]
write_plan({
    "schemaVersion": 1,
    "id": "fcen-prof-atmosfera-2012",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Profesorado de Enseñanza Media y Superior en Ciencias de la Atmósfera",
    "planNombre": "Res. CS 4576/89, 4306/00, 6688/01 y 5653/12 (RM 1862/2014)",
    "anioPlan": 2012,
    "esEjemplo": False,
    "fuenteOficial": "Resolución Ministerial N° 1862/2014 (Expte. 0245604/12), Anexo II (Resol. CS 4576/89, 4306/00, 6688/01 y 5653/12).",
    "ultimaActualizacion": TODAY,
    "notasPlan": "Carga horaria total oficial: 3584 horas (30 asignaturas cuatrimestrales presenciales). La resolución ministerial no incluye cuadro de correlatividades.",
    "materias": [
        subj(f"patm-{num}", num, nombre, tramo, ciclo, carga_sem=sem, carga_tot=tot, oblig=True)
        for num, nombre, tramo, ciclo, sem, tot in patm_rows
    ],
})

# =====================================================================
# 12. PROF. ENSEÑANZA MEDIA Y SUPERIOR EN CS. GEOLÓGICAS (Res. CS 4462/99)
# =====================================================================
pgeo_cbc = [
    ("CBC1", "Introducción al Conocimiento de la Sociedad y el Estado"),
    ("CBC2", "Introducción al Pensamiento Científico"),
    ("CBC3", "Análisis Matemático A"),
    ("CBC4", "Álgebra"),
    ("CBC5", "Física"),
    ("CBC6", "Química"),
]
pgeo_bas = [
    "Análisis Matemático I",
    "Química General e Inorgánica",
    "Física I",
    "Introducción a la Geología",
    "Taller de Informática",
    "Física II",
    "Mineralogía",
    "Geoestadística",
    "Petrografía",
    "Sedimentología",
    "Geoquímica",
    "Geología Estructural",
    "Ambientes Sedimentarios",
    "Paleontología",
    "Geomorfología",
    "Geología Histórica",
    "Prospección Geofísica",
    "Geología de Yacimientos",
    "Geotectónica",
    "Geología Regional",
    "Levantamiento Geológico",
]
pgeo_ped = [
    "Problemática Educativa",
    "Didáctica General",
    "Didáctica Especial y Práctica de la Enseñanza I",
    "Didáctica Especial y Práctica de la Enseñanza II",
    "Psicología y Aprendizaje",
    "Historia de la Ciencia",
    "Informática Educativa",
]
write_plan({
    "schemaVersion": 1,
    "id": "fcen-prof-geologia-1999",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Profesorado de Enseñanza Media y Superior en Ciencias Geológicas",
    "planNombre": "Res. CS 4462/99",
    "anioPlan": 1999,
    "esEjemplo": False,
    "fuenteOficial": "Resolución CS N° 4462/99 (Expte. 463.126/99), Anexo.",
    "ultimaActualizacion": TODAY,
    "notasPlan": "El Ciclo Básico coincide con la Licenciatura en Ciencias Geológicas (Res. CS 3739/93 y modificatorias). El Bloque de Formación Pedagógica coincide con el Profesorado en Física (Res. CS 4932/93). La resolución no detalla carga horaria ni correlatividades.",
    "materias": (
        [subj(f"pgeo-{c.lower()}", c, n, "cbc", "CBC", oblig=True) for c, n in pgeo_cbc] +
        [subj(f"pgeo-b{i+1}", f"B{i+1}", n, "carrera", "Ciclo Básico", oblig=True) for i, n in enumerate(pgeo_bas)] +
        [subj(f"pgeo-p{i+1}", f"P{i+1}", n, "carrera", "Bloque de Formación Pedagógica", oblig=True) for i, n in enumerate(pgeo_ped)]
    ),
})

# =====================================================================
# 13. LICENCIATURA EN CIENCIAS FÍSICAS (Plan 2026) — 100% verbatim PDF
# =====================================================================
def mat_reg(mid):
    return {"tipo": "materia", "materiaId": mid, "condicion": "regular"}

def mat_apr(mid):
    return {"tipo": "materia", "materiaId": mid, "condicion": "aprobada"}

fis_init_pool = {"tipo": "tramoCompleto", "tramo": "carrera", "ciclo": "Ciclo Inicial", "condicion": "regular", "label": "Ciclo Inicial regularizado"}

write_plan({
    "schemaVersion": 1,
    "id": "fcen-fisicas-2026",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Licenciatura en Ciencias Físicas",
    "planNombre": "Plan 2026",
    "anioPlan": 2026,
    "esEjemplo": False,
    "fuenteOficial": "Plan de estudios 2026 — Departamento de Física 'Juan José Giambiagi', FCEN-UBA (aprobado por CS el 26/11/2025, vigencia 1°C 2026).",
    "ultimaActualizacion": TODAY,
    "notasPlan": "Carga horaria total: 3904 h (CBC 608 h + Ciclo Inicial 1344 h + Ciclo Avanzado 1952 h). Título intermedio: Bachiller Universitario/a en Ciencias Físicas al completar el Ciclo Inicial (1952 h). El plan anterior (Res. CS 1886/87) caduca en los complementarios de 2033. Para rendir el examen final de una materia se requieren finales aprobados de todas sus correlativas.",
    "reglaCorrelativasPorDefecto": {"paraCursar": "regular", "paraFinal": "aprobada"},
    "materias": [
        # CBC (608 h)
        subj("fis-cbc1", "CBC1", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC", carga_sem=4, carga_tot=64, anio=1, cuat=2),
        subj("fis-cbc2", "CBC2", "Introducción al Pensamiento Científico", "cbc", "CBC", carga_sem=4, carga_tot=64, anio=1, cuat=1),
        subj("fis-cbc3", "CBC3", "Análisis Matemático A", "cbc", "CBC", carga_sem=9, carga_tot=144, anio=1, cuat=1),
        subj("fis-cbc4", "CBC4", "Álgebra", "cbc", "CBC", carga_sem=9, carga_tot=144, anio=1, cuat=2),
        subj("fis-cbc5", "CBC5", "Química", "cbc", "CBC", carga_sem=6, carga_tot=96, anio=1, cuat=2),
        subj("fis-cbc6", "CBC6", "Física", "cbc", "CBC", carga_sem=6, carga_tot=96, anio=1, cuat=1),
        # Ciclo Inicial (1344 h)
        subj("fis-f1", "F1", "Física 1", "carrera", "Ciclo Inicial", carga_sem=10, carga_tot=160, anio=2, cuat=1, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("fis-a1", "A1", "Análisis 1", "carrera", "Ciclo Inicial", carga_sem=10, carga_tot=160, anio=2, cuat=1, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("fis-l1", "L1", "Laboratorio 1", "carrera", "Ciclo Inicial", carga_sem=6, carga_tot=96, anio=2, cuat=1, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("fis-ma1", "MA1", "Matemática Aplicada 1", "carrera", "Ciclo Inicial", carga_sem=6, carga_tot=96, anio=2, cuat=2, corr_c=[mat_reg("fis-a1")], corr_f=[mat_apr("fis-a1")]),
        subj("fis-f2", "F2", "Física 2", "carrera", "Ciclo Inicial", carga_sem=10, carga_tot=160, anio=2, cuat=2, corr_c=[mat_reg("fis-f1")], corr_f=[mat_apr("fis-f1")]),
        subj("fis-a2", "A2", "Análisis 2", "carrera", "Ciclo Inicial", carga_sem=10, carga_tot=160, anio=2, cuat=2, corr_c=[mat_reg("fis-a1")], corr_f=[mat_apr("fis-a1")]),
        subj("fis-l2", "L2", "Laboratorio 2", "carrera", "Ciclo Inicial", carga_sem=6, carga_tot=96, anio=3, cuat=1, corr_c=[mat_reg("fis-f1"), mat_reg("fis-l1")], corr_f=[mat_apr("fis-f1"), mat_apr("fis-l1")]),
        subj("fis-f3", "F3", "Física 3", "carrera", "Ciclo Inicial", carga_sem=10, carga_tot=160, anio=3, cuat=1, corr_c=[mat_reg("fis-l1"), mat_apr("fis-a2"), mat_apr("fis-f1")], corr_f=[mat_apr("fis-l1"), mat_apr("fis-a2"), mat_apr("fis-f1")]),
        subj("fis-l3", "L3", "Laboratorio 3", "carrera", "Ciclo Inicial", carga_sem=6, carga_tot=96, anio=3, cuat=2, corr_c=[mat_reg("fis-l2"), mat_reg("fis-f2"), mat_reg("fis-f3")], corr_f=[mat_apr("fis-l2"), mat_apr("fis-f2"), mat_apr("fis-f3")]),
        subj("fis-f4", "F4", "Física 4", "carrera", "Ciclo Inicial", carga_sem=10, carga_tot=160, anio=3, cuat=2, corr_c=[mat_reg("fis-f3"), mat_apr("fis-f1"), mat_apr("fis-f2")], corr_f=[mat_apr("fis-f3"), mat_apr("fis-f1"), mat_apr("fis-f2")]),
        # Ciclo Avanzado (1952 h)
        subj("fis-a3", "A3", "Análisis 3", "carrera", "Ciclo Avanzado", carga_sem=10, carga_tot=160, anio=3, cuat=1, corr_c=[mat_reg("fis-a1"), mat_reg("fis-a2")], corr_f=[mat_apr("fis-a1"), mat_apr("fis-a2")]),
        subj("fis-mc", "MC", "Mecánica Clásica", "carrera", "Ciclo Avanzado", carga_sem=10, carga_tot=160, anio=3, cuat=2, corr_c=[mat_reg("fis-f3"), mat_reg("fis-a2")], corr_f=[mat_apr("fis-f3"), mat_apr("fis-a2")]),
        subj("fis-ma2", "MA2", "Matemática Aplicada 2", "carrera", "Ciclo Avanzado", carga_sem=6, carga_tot=96, anio=4, cuat=1, corr_c=[mat_reg("fis-ma1")], corr_f=[mat_apr("fis-ma1")]),
        subj("fis-el", "ED", "Electrodinámica", "carrera", "Ciclo Avanzado", carga_sem=10, carga_tot=160, anio=4, cuat=1, corr_c=[mat_reg("fis-l3"), mat_reg("fis-ma1"), mat_reg("fis-a3"), mat_reg("fis-mc")], corr_f=[mat_apr("fis-l3"), mat_apr("fis-ma1"), mat_apr("fis-a3"), mat_apr("fis-mc")]),
        subj("fis-qc", "MCU", "Mecánica Cuántica", "carrera", "Ciclo Avanzado", carga_sem=10, carga_tot=160, anio=4, cuat=2, corr_c=[mat_reg("fis-f4"), mat_reg("fis-mc"), mat_reg("fis-l3"), mat_reg("fis-ma1"), mat_reg("fis-a3")], corr_f=[mat_apr("fis-f4"), mat_apr("fis-mc"), mat_apr("fis-l3"), mat_apr("fis-ma1"), mat_apr("fis-a3")]),
        subj("fis-me", "ME", "Mecánica Estadística", "carrera", "Ciclo Avanzado", carga_sem=10, carga_tot=160, anio=4, cuat=2, corr_c=[mat_reg("fis-f4"), mat_reg("fis-mc"), mat_reg("fis-l3"), mat_reg("fis-ma1"), mat_reg("fis-ma2")], corr_f=[mat_apr("fis-f4"), mat_apr("fis-mc"), mat_apr("fis-l3"), mat_apr("fis-ma1"), mat_apr("fis-ma2")]),
        subj("fis-l4", "L4", "Laboratorio 4", "carrera", "Ciclo Avanzado", carga_sem=6, carga_tot=96, anio=4, cuat=1, corr_c=[mat_reg("fis-f4"), mat_reg("fis-l3"), mat_reg("fis-ma1")], corr_f=[mat_apr("fis-f4"), mat_apr("fis-l3"), mat_apr("fis-ma1")]),
        subj("fis-l5", "L5", "Laboratorio 5", "carrera", "Ciclo Avanzado", carga_sem=6, carga_tot=96, anio=4, cuat=2, corr_c=[mat_reg("fis-l4"), mat_reg("fis-ma2"), mat_apr("fis-a2"), mat_apr("fis-f1")], corr_f=[mat_apr("fis-l4"), mat_apr("fis-ma2"), mat_apr("fis-a2"), mat_apr("fis-f1")]),
        subj("fis-l6", "L6", "Laboratorio 6", "carrera", "Ciclo Avanzado", carga_sem=10, carga_tot=160, anio=5, cuat=1, corr_c=[mat_reg("fis-l5")], corr_f=[mat_apr("fis-l5")]),
        # Electivas (elegir 2 de 4, 96 h c/u)
        subj("fis-eflu", "E1", "Física de Fluidos", "carrera", "Electivas", carga_sem=6, carga_tot=96, oblig=False, corr_c=[fis_init_pool, mat_apr("fis-f1"), mat_apr("fis-f2"), mat_reg("fis-mc"), mat_reg("fis-ma1"), mat_reg("fis-a2")], corr_f=[mat_apr("fis-mc"), mat_apr("fis-ma1"), mat_apr("fis-a2"), mat_apr("fis-f1"), mat_apr("fis-f2")]),
        subj("fis-esol", "E2", "Física del Sólido", "carrera", "Electivas", carga_sem=6, carga_tot=96, oblig=False, corr_c=[fis_init_pool, mat_apr("fis-f1"), mat_apr("fis-f2"), mat_reg("fis-qc"), mat_reg("fis-me")], corr_f=[mat_apr("fis-qc"), mat_apr("fis-me"), mat_apr("fis-f1"), mat_apr("fis-f2")]),
        subj("fis-eato", "E3", "Física Atómica y Molecular", "carrera", "Electivas", carga_sem=6, carga_tot=96, oblig=False, corr_c=[fis_init_pool, mat_apr("fis-f1"), mat_apr("fis-f2"), mat_reg("fis-qc"), mat_reg("fis-me")], corr_f=[mat_apr("fis-qc"), mat_apr("fis-me"), mat_apr("fis-f1"), mat_apr("fis-f2")]),
        subj("fis-eint", "E4", "Física de Interacciones Fundamentales", "carrera", "Electivas", carga_sem=6, carga_tot=96, oblig=False, corr_c=[fis_init_pool, mat_apr("fis-f1"), mat_apr("fis-f2"), mat_reg("fis-qc"), mat_reg("fis-el")], corr_f=[mat_apr("fis-qc"), mat_apr("fis-el"), mat_apr("fis-f1"), mat_apr("fis-f2")]),
        subj("fis-tesis", "Tesis", "Tesis de Licenciatura", "carrera", "Ciclo Avanzado", carga_sem=10, carga_tot=320, anio=5, cuat=2, corr_c=[mat_reg("fis-el"), mat_reg("fis-qc"), mat_reg("fis-me"), mat_reg("fis-l6")], corr_f=[mat_apr("fis-el"), mat_apr("fis-qc"), mat_apr("fis-me"), mat_apr("fis-l6")]),
    ],
    "requisitosComplementarios": {
        "optativas": {
            "requeridasCantidad": 2,
            "descripcion": "Elegir 2 materias electivas (96 h c/u) y cursar optativas por un total de 192 h (entre 2 y 4 materias; requiere Ciclo Inicial regularizado + Física 1 y Física 2 aprobadas)."
        },
        "otrosRequisitos": [
            {"id": "fis-bachiller", "tipo": "otro", "nombre": "Título intermedio: Bachiller Universitario/a en Ciencias Físicas", "descripcion": "Se obtiene al completar CBC + Ciclo Inicial (1952 h)."}
        ],
    },
})

# =====================================================================
# 14. LICENCIATURA EN CIENCIAS DE LA COMPUTACIÓN (Plan 2023 v1.6)
# =====================================================================
write_plan({
    "schemaVersion": 1,
    "id": "fcen-computacion-2023",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Licenciatura en Ciencias de la Computación",
    "planNombre": "Plan 2023 (v1.6 Nov 2025)",
    "anioPlan": 2023,
    "esEjemplo": False,
    "fuenteOficial": "Departamento de Computación, FCEN-UBA — Plan de Estudios 2023 (v1.6, noviembre 2025).",
    "ultimaActualizacion": TODAY,
    "notasPlan": "Suma de la tabla oficial (p. 18): CBC 608 h + 17 Obligatorias 2560 h + Seminario de Tecnología y Sociedad 56 h + Práctica Social Educativa 48 h + Optativas 320 h (16 créditos) + Tesis/Trabajo Final 240 h = 3832 h (el texto en p. 17 menciona 3808 h). Título intermedio: Bachiller Universitario en Ciencias de la Computación. Nota: Análisis Matemático I figura como 'Análisis Matemático II' en la tabla de p. 8 y 'Análisis I' en el diagrama de p. 7 y tabla de p. 17.",
    "reglaCorrelativasPorDefecto": {"paraCursar": "regular", "paraFinal": "aprobada"},
    "materias": [
        subj("comp-cbc1", "CBC1", "Introducción al Pensamiento Científico", "cbc", "CBC", carga_sem=4, carga_tot=64),
        subj("comp-cbc2", "CBC2", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC", carga_sem=4, carga_tot=64),
        subj("comp-cbc3", "CBC3", "Análisis Matemático", "cbc", "CBC", carga_sem=9, carga_tot=144),
        subj("comp-cbc4", "CBC4", "Álgebra", "cbc", "CBC", carga_sem=9, carga_tot=144),
        subj("comp-cbc5", "CBC5", "Física", "cbc", "CBC", carga_sem=6, carga_tot=96),
        subj("comp-cbc6", "CBC6", "Química", "cbc", "CBC", carga_sem=6, carga_tot=96),
        # 17 Obligatorias (2560 h)
        subj("comp-ip", "IP", "Introducción a la Programación", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("comp-al", "AL", "Álgebra I", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("comp-am", "AM", "Análisis Matemático I", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("comp-aed", "AED", "Algoritmos y Estructuras de Datos", "carrera", "Ciclo Obligatorio", carga_tot=240, corr_c=["comp-ip", "comp-al"], corr_f=["comp-ip", "comp-al"]),
        subj("comp-sd", "SD", "Sistemas Digitales", "carrera", "Ciclo Obligatorio", carga_tot=80, corr_c=["comp-ip"], corr_f=["comp-ip"]),
        subj("comp-tda", "TDA", "Técnicas de Diseño de Algoritmos", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-aed"], corr_f=["comp-aed"]),
        subj("comp-pp", "PP", "Paradigmas de Programación", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-aed"], corr_f=["comp-aed"]),
        subj("comp-oc", "OC", "Arquitectura y Organización de Computadores", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-sd"], corr_f=["comp-sd"]),
        subj("comp-is", "IS", "Ingeniería de Software", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-pp"], corr_f=["comp-pp"]),
        subj("comp-so", "SO", "Sistemas Operativos", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-oc"], corr_f=["comp-oc"]),
        subj("comp-alc", "ALC", "Álgebra Lineal Computacional", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-aed"], corr_f=["comp-aed"]),
        subj("comp-lac", "LAC", "Lenguajes Formales, Autómatas y Computabilidad", "carrera", "Ciclo Obligatorio", carga_tot=80, corr_c=["comp-pp", "comp-oc"], corr_f=["comp-pp", "comp-oc"]),
        subj("comp-ec", "EC", "Estadística Computacional", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-alc", "comp-am"], corr_f=["comp-alc", "comp-am"]),
        subj("comp-cc", "CC", "Complejidad Computacional", "carrera", "Ciclo Obligatorio", carga_tot=80, corr_c=["comp-tda", "comp-lac"], corr_f=["comp-tda", "comp-lac"]),
        subj("comp-ari", "ARI", "Almacenamiento y Recuperación de la Información", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-is"], corr_f=["comp-is"]),
        subj("comp-rcd", "RCD", "Redes de Comunicaciones y Cómputo Distribuido", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-oc", "comp-tda", "comp-ec"], corr_f=["comp-oc", "comp-tda", "comp-ec"]),
        subj("comp-pcp", "PCP", "Programación Concurrente y Paralela", "carrera", "Ciclo Obligatorio", carga_tot=160, corr_c=["comp-rcd"], corr_f=["comp-rcd"]),
        # Complementarias obligatorias y Tesis
        subj("comp-sem", "STS", "Seminario de Tecnología y Sociedad", "carrera", "Ciclo Superior", carga_tot=56),
        subj("comp-pse", "PSE", "Práctica Social Educativa", "carrera", "Ciclo Superior", carga_tot=48),
        subj("comp-tesis", "Tesis", "Trabajo Final / Tesis de Licenciatura", "carrera", "Ciclo Superior", carga_tot=240, desc="Requiere tener como máximo 3 finales obligatorios pendientes."),
    ],
    "requisitosComplementarios": {
        "optativas": {
            "requeridosCreditos": 16,
            "descripcion": "320 h (16 créditos) en asignaturas optativas. Prioritarias: Seguridad Informática, Inteligencia Artificial, Optimización, Gestión de Proyectos de Software, Métodos Formales de Ing. de Software, Computación Cuántica, Computación Gráfica."
        },
        "otrosRequisitos": [
            {"id": "comp-bachiller", "tipo": "otro", "nombre": "Título intermedio: Bachiller Universitario en Ciencias de la Computación"}
        ],
    },
})

# =====================================================================
# 15. LICENCIATURA EN CIENCIA DE DATOS (Plan 2020)
# =====================================================================
write_plan({
    "schemaVersion": 1,
    "id": "fcen-datos-2020",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Licenciatura en Ciencia de Datos",
    "planNombre": "Plan 2020",
    "anioPlan": 2020,
    "esEjemplo": False,
    "fuenteOficial": "https://lcd.exactas.uba.ar/materias/",
    "ultimaActualizacion": TODAY,
    "notasPlan": "CBC: ICSE, IPC, Análisis Matemático A, Álgebra + 2 electivas entre Química, Física y Pensamiento Computacional. Las materias del 2° Ciclo marcadas con (*) otorgan el título intermedio Bachiller Universitario en Ciencias de Datos. La correlatividad de AED II con Álgebra Lineal Computacional es obligatoria a partir de 2025. No se incluyen cargas horarias por materia ya que la página oficial solo indica 640 h para el 3° Ciclo.",
    "reglaCorrelativasPorDefecto": {"paraCursar": "regular", "paraFinal": "aprobada"},
    "materias": [
        subj("lcd-cbc1", "CBC1", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC"),
        subj("lcd-cbc2", "CBC2", "Introducción al Pensamiento Científico", "cbc", "CBC"),
        subj("lcd-cbc3", "CBC3", "Análisis Matemático A", "cbc", "CBC"),
        subj("lcd-cbc4", "CBC4", "Álgebra", "cbc", "CBC"),
        subj("lcd-cbc5", "CBC5", "Electiva del CBC (1)", "cbc", "CBC", desc": "Elegir 2 entre: Química, Física y Pensamiento Computacional."),
        subj("lcd-cbc6", "CBC6", "Electiva del CBC (2)", "cbc", "CBC", desc": "Elegir 2 entre: Química, Física y Pensamiento Computacional."),
        # 2° Ciclo
        subj("lcd-alg1", "ALG1", "Álgebra I (*)", "carrera", "Segundo Ciclo", cuat=3, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("lcd-aed1", "AED1", "Algoritmos y Estructuras de Datos I (*)", "carrera", "Segundo Ciclo", cuat=3, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("lcd-am1", "AM1", "Análisis I (*)", "carrera", "Segundo Ciclo", cuat=4, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("lcd-aed2", "AED2", "Algoritmos y Estructuras de Datos II (*)", "carrera", "Segundo Ciclo", cuat=4, corr_c=["lcd-aed1", "lcd-alg1"], corr_f=["lcd-aed1", "lcd-alg1"]),
        subj("lcd-am2", "AM2", "Análisis II (*)", "carrera", "Segundo Ciclo", cuat=5, corr_c=["lcd-am1"], corr_f=["lcd-am1"]),
        subj("lcd-alc", "ALC", "Álgebra Lineal Computacional (*)", "carrera", "Segundo Ciclo", cuat=5, corr_c=["lcd-alg1", "lcd-aed2"], corr_f=["lcd-alg1", "lcd-aed2"], desc="La correlatividad con AED II es obligatoria desde 2025."),
        subj("lcd-ld", "LD", "Laboratorio de Datos (*)", "carrera", "Segundo Ciclo", cuat=5, corr_c=["lcd-aed1"], corr_f=["lcd-aed1"]),
        subj("lcd-aa", "AA", "Análisis Avanzado", "carrera", "Segundo Ciclo", cuat=6, corr_c=["lcd-am2", "lcd-alg1"], corr_f=["lcd-am2", "lcd-alg1"]),
        subj("lcd-ecn", "ECN", "Electiva de Introducción a las Ciencias Naturales (*)", "carrera", "Segundo Ciclo", cuat=6, corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("lcd-prob", "PROB", "Probabilidad", "carrera", "Segundo Ciclo", cuat=7, corr_c=["lcd-aa"], corr_f=["lcd-aa"]),
        subj("lcd-aed3", "AED3", "Algoritmos y Estructuras de Datos III", "carrera", "Segundo Ciclo", cuat=7, corr_c=["lcd-aed2"], corr_f=["lcd-aed2"]),
        subj("lcd-ecd", "ECD", "Introducción a la Estadística y Ciencia de Datos", "carrera", "Segundo Ciclo", cuat=8, corr_c=["lcd-ld", "lcd-prob", "lcd-alc"], corr_f=["lcd-ld", "lcd-prob", "lcd-alc"]),
        subj("lcd-ioo", "IOO", "Introducción a la Investigación Operativa y Optimización", "carrera", "Segundo Ciclo", cuat=8, corr_c=["lcd-aed3", "lcd-am2", "lcd-alc"], corr_f=["lcd-aed3", "lcd-am2", "lcd-alc"]),
        subj("lcd-imc", "IMC", "Introducción al Modelado Continuo", "carrera", "Segundo Ciclo", cuat=8, corr_c=["lcd-aa", "lcd-alc"], corr_f=["lcd-aa", "lcd-alc"]),
        subj("lcd-tesis", "Tesis", "Tesis o Proyecto Final", "carrera", "Tercer Ciclo", desc="Forma parte del 3° Ciclo (640 h totales entre materias optativas y tesis/proyecto final acordadas con tutor/a)."),
    ],
    "requisitosComplementarios": {
        "optativas": {
            "descripcion": "Tercer Ciclo: plan individual de materias optativas + tesis/proyecto final acordado con tutor/a por un total de 640 horas."
        },
        "otrosRequisitos": [
            {"id": "lcd-bachiller", "tipo": "otro", "nombre": "Título intermedio: Bachiller Universitario en Ciencias de Datos", "descripcion": "CBC + materias marcadas con (*) + electiva de Introducción a las Ciencias Naturales."}
        ],
    },
})

# =====================================================================
# 16. LICENCIATURA EN CIENCIAS BIOLÓGICAS (Plan 2019)
# =====================================================================
write_plan({
    "schemaVersion": 1,
    "id": "fcen-biologia-2019",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Licenciatura en Ciencias Biológicas",
    "planNombre": "Plan 2019",
    "anioPlan": 2019,
    "esEjemplo": False,
    "fuenteOficial": "Comisión de Carrera de Ciencias Biológicas (CCCB), FCEN-UBA — Plan 2019.",
    "ultimaActualizacion": TODAY,
    "notasPlan": "Carga parcial verificada: 6 materias del CBC + 14 materias obligatorias del Ciclo Troncal + Ciclo Superior flexible (Plan Individual de Estudios con tutor/a, 1120 h orientadas) y Tesis de Licenciatura (320 h). No se incluyen cargas horarias ni correlatividades individuales por materia no publicadas en tabla verificada.",
    "materias": [
        subj("bio-cbc1", "CBC1", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC"),
        subj("bio-cbc2", "CBC2", "Introducción al Pensamiento Científico", "cbc", "CBC"),
        subj("bio-cbc3", "CBC3", "Química", "cbc", "CBC"),
        subj("bio-cbc4", "CBC4", "Biología", "cbc", "CBC"),
        subj("bio-cbc5", "CBC5", "Física", "cbc", "CBC"),
        subj("bio-cbc6", "CBC6", "Matemática", "cbc", "CBC"),
        subj("bio-01", "CT1", "Introducción a la Biología Molecular y Celular", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-02", "CT2", "Matemática I", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-03", "CT3", "Introducción a la Botánica", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-04", "CT4", "Química General e Inorgánica I", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-05", "CT5", "Introducción a la Zoología", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-06", "CT6", "Mecánica y Termodinámica", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-07", "CT7", "Biometría", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-08", "CT8", "Química Orgánica", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-09", "CT9", "Química Biológica", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-10", "CT10", "Ecología General", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-11", "CT11", "Genética", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-12", "CT12", "Matemática II", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-13", "CT13", "Evolución", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-14", "CT14", "Electromagnetismo y Óptica", "carrera", "Ciclo Troncal", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("bio-tesis", "Tesis", "Tesis de Licenciatura", "carrera", "Ciclo Superior", carga_tot=320),
    ],
    "requisitosComplementarios": {
        "optativas": {
            "descripcion": "Ciclo Superior: Plan Individual de Estudios (PIE) acordado con tutor/a."
        }
    },
})

# =====================================================================
# 17. LICENCIATURA EN CIENCIAS MATEMÁTICAS (Plan 1982)
# =====================================================================
write_plan({
    "schemaVersion": 1,
    "id": "fcen-matematica-1982",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Licenciatura en Ciencias Matemáticas",
    "planNombre": "Plan 1982 (parcial)",
    "anioPlan": 1982,
    "esEjemplo": False,
    "fuenteOficial": "Departamento de Matemática, FCEN-UBA — Plan 1982.",
    "ultimaActualizacion": TODAY,
    "notasPlan": "Carga parcial verificada: CBC + 8 obligatorias del Tronco Común + 8 obligatorias de Orientación Matemática Pura (MP1–MP8) + 4 obligatorias verificadas de Orientación Matemática Aplicada (MA1–MA4). El listado completo de correlatividades, cargas horarias y asignaturas optativas se omite hasta acceder a la tabla oficial del DM.",
    "materias": [
        subj("mat-cbc1", "CBC1", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC"),
        subj("mat-cbc2", "CBC2", "Introducción al Pensamiento Científico", "cbc", "CBC"),
        subj("mat-cbc3", "CBC3", "Análisis Matemático A", "cbc", "CBC"),
        subj("mat-cbc4", "CBC4", "Álgebra", "cbc", "CBC"),
        subj("mat-cbc5", "CBC5", "Electiva del CBC (1)", "cbc", "CBC", desc": "Física, Química o Pensamiento Computacional según oferta vigente."),
        subj("mat-cbc6", "CBC6", "Electiva del CBC (2)", "cbc", "CBC", desc": "Física, Química o Pensamiento Computacional según oferta vigente."),
        # Tronco común (8)
        subj("mat-a1", "TC1", "Análisis I", "carrera", "Tronco Común", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("mat-a2", "TC2", "Análisis II", "carrera", "Tronco Común", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("mat-ca", "TC3", "Cálculo Avanzado", "carrera", "Tronco Común", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("mat-ac", "TC4", "Análisis Complejo", "carrera", "Tronco Común", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("mat-alg1", "TC5", "Álgebra I", "carrera", "Tronco Común", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("mat-algl", "TC6", "Álgebra Lineal", "carrera", "Tronco Común", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("mat-ecn", "TC7", "Elementos de Cálculo Numérico", "carrera", "Tronco Común", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("mat-pe", "TC8", "Probabilidades y Estadística", "carrera", "Tronco Común", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        # Orientación Pura (8)
        subj("mat-mp1", "MP1", "Ecuaciones Diferenciales A", "carrera", "Orientación Pura", oblig=False),
        subj("mat-mp2", "MP2", "Análisis Real", "carrera", "Orientación Pura", oblig=False),
        subj("mat-mp3", "MP3", "Análisis Funcional", "carrera", "Orientación Pura", oblig=False),
        subj("mat-mp4", "MP4", "Álgebra II", "carrera", "Orientación Pura", oblig=False),
        subj("mat-mp5", "MP5", "Álgebra III", "carrera", "Orientación Pura", oblig=False),
        subj("mat-mp6", "MP6", "Geometría Proyectiva", "carrera", "Orientación Pura", oblig=False),
        subj("mat-mp7", "MP7", "Geometría Diferencial", "carrera", "Orientación Pura", oblig=False),
        subj("mat-mp8", "MP8", "Topología", "carrera", "Orientación Pura", oblig=False),
        # Orientación Aplicada (verificadas)
        subj("mat-ma1", "MA1", "Introducción a la Computación", "carrera", "Orientación Aplicada", oblig=False),
        subj("mat-ma2", "MA2", "Ecuaciones Diferenciales B", "carrera", "Orientación Aplicada", oblig=False),
        subj("mat-ma3", "MA3", "Medida y Probabilidad", "carrera", "Orientación Aplicada", oblig=False),
        subj("mat-ma4", "MA4", "Estadística", "carrera", "Orientación Aplicada", oblig=False),
    ],
    "requisitosComplementarios": {
        "optativas": {
            "descripcion": "Se elige una orientación (Matemática Pura o Matemática Aplicada) más materias optativas según reglamento del Departamento de Matemática."
        }
    },
})

# =====================================================================
# 18. LICENCIATURA EN CIENCIAS DE LA ATMÓSFERA (Plan 2018 — Res. CS 6443/17)
# =====================================================================
write_plan({
    "schemaVersion": 1,
    "id": "fcen-atmosfera-2018",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Licenciatura en Ciencias de la Atmósfera",
    "planNombre": "Plan 2018 (Res. CS 6443/17, parcial)",
    "anioPlan": 2018,
    "esEjemplo": False,
    "fuenteOficial": "Resolución CS N° 6443/17 — Departamento de Ciencias de la Atmósfera y los Océanos (DCAO), FCEN-UBA.",
    "ultimaActualizacion": TODAY,
    "notasPlan": "Carga parcial verificada. Incluye el CBC y asignaturas obligatorias principales de la Res. CS 6443/17. No se incluyen cargas horarias ni correlatividades individuales por no haberse podido descargar el PDF completo del DCAO.",
    "materias": [
        subj("atm-cbc1", "CBC1", "Análisis Matemático A", "cbc", "CBC"),
        subj("atm-cbc2", "CBC2", "Álgebra", "cbc", "CBC"),
        subj("atm-cbc3", "CBC3", "Física", "cbc", "CBC"),
        subj("atm-cbc4", "CBC4", "Química", "cbc", "CBC"),
        subj("atm-cbc5", "CBC5", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC"),
        subj("atm-cbc6", "CBC6", "Introducción al Pensamiento Científico", "cbc", "CBC"),
        subj("atm-m1", "M1", "Matemática 1", "carrera", "Formación Inicial e Intermedia", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("atm-m3", "M3", "Matemática 3", "carrera", "Formación Inicial e Intermedia", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("atm-f1", "F1", "Física 1", "carrera", "Formación Inicial e Intermedia", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("atm-f2", "F2", "Física 2", "carrera", "Formación Inicial e Intermedia", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("atm-qgi", "QGI", "Química General e Inorgánica para Ciencias de la Atmósfera", "carrera", "Formación Inicial e Intermedia", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("atm-esc1", "ESC1", "Estadística para el Sistema Climático 1", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-pta", "PTA", "Procesos Termodinámicos en la Atmósfera", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-cli", "CLI", "Climatología", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-ida", "IDA", "Introducción a la Dinámica de la Atmósfera", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-pape", "PAPE", "Procesos Atmosféricos en Pequeña Escala", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-oa1", "OA1", "Ondas en la Atmósfera 1", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-oa2", "OA2", "Ondas en la Atmósfera 2", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-rad", "RAD", "Radiación", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-lpim", "LPIM", "Laboratorio de Procesamiento de Información Meteorológica", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-msin", "MSIN", "Meteorología Sinóptica", "carrera", "Formación Inicial e Intermedia"),
        subj("atm-tesis", "Tesis", "Tesis de Licenciatura", "carrera", "Ciclo Superior"),
    ],
    "requisitosComplementarios": {
        "optativas": {
            "descripcion": "Se requieren asignaturas electivas y optativas según la Resolución CS 6443/17."
        }
    },
})

# =====================================================================
# 19. LICENCIATURA EN CIENCIAS OCEANOGRÁFICAS (Plan 2018 — Res. CS 6444/17)
# =====================================================================
write_plan({
    "schemaVersion": 1,
    "id": "fcen-oceanografia-2018",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Licenciatura en Ciencias Oceanográficas",
    "planNombre": "Plan 2018 (Res. CS 6444/17, parcial)",
    "anioPlan": 2018,
    "esEjemplo": False,
    "fuenteOficial": "Resolución CS N° 6444/17 — Departamento de Ciencias de la Atmósfera y los Océanos (DCAO), FCEN-UBA.",
    "ultimaActualizacion": TODAY,
    "notasPlan": "Carga parcial verificada (Res. CS 6444/17, anteriormente Licenciatura en Oceanografía). El plan consta de Ciclo de Formación Básica (6 CBC + 12 de Exactas), Ciclo de Formación Introductoria (5 materias) y Ciclo de Especialización (incluye Tesis). Se listan únicamente las asignaturas verificadas sin fabricar cargas horarias ni correlatividades.",
    "materias": [
        subj("oce-cbc1", "CBC1", "Análisis Matemático A", "cbc", "CBC"),
        subj("oce-cbc2", "CBC2", "Álgebra", "cbc", "CBC"),
        subj("oce-cbc3", "CBC3", "Física", "cbc", "CBC"),
        subj("oce-cbc4", "CBC4", "Química", "cbc", "CBC"),
        subj("oce-cbc5", "CBC5", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC"),
        subj("oce-cbc6", "CBC6", "Introducción al Pensamiento Científico", "cbc", "CBC"),
        subj("oce-m1", "M1", "Matemática I", "carrera", "Formación Básica", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("oce-m2", "M2", "Matemática II", "carrera", "Formación Básica"),
        subj("oce-m3", "M3", "Matemática III", "carrera", "Formación Básica"),
        subj("oce-m4", "M4", "Matemática IV", "carrera", "Formación Básica"),
        subj("oce-f1", "F1", "Física I", "carrera", "Formación Básica", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("oce-f2", "F2", "Física II", "carrera", "Formación Básica"),
        subj("oce-f3", "F3", "Física III", "carrera", "Formación Básica"),
        subj("oce-qgi", "QGI", "Química Inorgánica para Oceanógrafos", "carrera", "Formación Básica"),
        subj("oce-pe", "PE", "Probabilidades y Estadística", "carrera", "Formación Básica"),
        subj("oce-og", "OG", "Oceanografía General", "carrera", "Formación Introductoria"),
        subj("oce-mot", "MOT", "Meteorología y Oceanografía Teórica", "carrera", "Formación Introductoria"),
        subj("oce-l1", "L1", "Laboratorio I", "carrera", "Formación Introductoria"),
        subj("oce-do", "DO", "Dinámica del Océano", "carrera", "Especialización"),
        subj("oce-imoo", "IMOO", "Instrumentos y Métodos de Observación Oceanográficos", "carrera", "Especialización"),
        subj("oce-mf", "MF", "Mecánica de los Fluidos", "carrera", "Especialización"),
        subj("oce-cg", "CG", "Circulación General", "carrera", "Especialización"),
        subj("oce-tesis", "Tesis", "Tesis de Licenciatura", "carrera", "Especialización"),
    ],
    "requisitosComplementarios": {
        "optativas": {
            "descripcion": "Se requieren materias electivas y optativas (ME-MO) según la Resolución CS 6444/17."
        }
    },
})

# =====================================================================
# 20. LICENCIATURA EN CIENCIAS GEOLÓGICAS (Plan 1993 — Res. CS 3739/93)
# =====================================================================
write_plan({
    "schemaVersion": 1,
    "id": "fcen-geologia-1993",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Licenciatura en Ciencias Geológicas",
    "planNombre": "Plan 1993 (Res. CS 3739/93)",
    "anioPlan": 1993,
    "esEjemplo": False,
    "fuenteOficial": "Resolución CS N° 3739/93 (y listado de Ciclo Básico coincidente en Anexo de Res. CS 4462/99).",
    "ultimaActualizacion": TODAY,
    "notasPlan": "Incluye las 6 materias del CBC, las 21 asignaturas del Ciclo Básico (verificadas en Anexo de Res. CS 4462/99) con sus correlatividades de cursada (TP) publicadas, y el Trabajo Final de Licenciatura. No se incluyen cargas horarias.",
    "reglaCorrelativasPorDefecto": {"paraCursar": "regular", "paraFinal": "aprobada"},
    "materias": [
        subj("geo-cbc1", "CBC1", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC"),
        subj("geo-cbc2", "CBC2", "Introducción al Pensamiento Científico", "cbc", "CBC"),
        subj("geo-cbc3", "CBC3", "Análisis Matemático A", "cbc", "CBC"),
        subj("geo-cbc4", "CBC4", "Álgebra", "cbc", "CBC"),
        subj("geo-cbc5", "CBC5", "Física", "cbc", "CBC"),
        subj("geo-cbc6", "CBC6", "Química", "cbc", "CBC"),
        subj("geo-am1", "G1", "Análisis Matemático I", "carrera", "Ciclo Básico", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("geo-qgi", "G2", "Química General e Inorgánica I", "carrera", "Ciclo Básico", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("geo-ti", "G3", "Taller de Informática", "carrera", "Ciclo Básico", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("geo-f1", "G4", "Física I", "carrera", "Ciclo Básico", corr_c=["geo-am1"]),
        subj("geo-f2", "G5", "Física II", "carrera", "Ciclo Básico", corr_c=["geo-f1", "geo-am1"]),
        subj("geo-ig", "G6", "Introducción a la Geología", "carrera", "Ciclo Básico", corr_c=["geo-qgi"]),
        subj("geo-min", "G7", "Mineralogía", "carrera", "Ciclo Básico", corr_c=["geo-ig"]),
        subj("geo-geoe", "G8", "Geoestadística", "carrera", "Ciclo Básico", corr_c=["geo-ig"]),
        subj("geo-pet", "G9", "Petrografía", "carrera", "Ciclo Básico", corr_c=["geo-min"]),
        subj("geo-sed", "G10", "Sedimentología", "carrera", "Ciclo Básico", corr_c=["geo-min"]),
        subj("geo-lg", "G11", "Levantamiento Geológico", "carrera", "Ciclo Básico", corr_c=["geo-ig"]),
        subj("geo-geoq", "G12", "Geoquímica", "carrera", "Ciclo Básico", corr_c=["geo-qgi"]),
        subj("geo-est", "G13", "Geología Estructural", "carrera", "Ciclo Básico", corr_c=["geo-sed", "geo-pet", "geo-lg"]),
        subj("geo-amb", "G14", "Ambientes Sedimentarios", "carrera", "Ciclo Básico", corr_c=["geo-sed"]),
        subj("geo-pal", "G15", "Paleontología", "carrera", "Ciclo Básico", corr_c=["geo-ig"]),
        subj("geo-geom", "G16", "Geomorfología", "carrera", "Ciclo Básico", corr_c=["geo-est", "geo-amb"]),
        subj("geo-pg", "G17", "Prospección Geofísica", "carrera", "Ciclo Básico", corr_c=["geo-est", "geo-f2"]),
        subj("geo-gh", "G18", "Geología Histórica", "carrera", "Ciclo Básico", corr_c=["geo-sed", "geo-pal", "geo-est"]),
        subj("geo-gy", "G19", "Geología de Yacimientos", "carrera", "Ciclo Básico", corr_c=["geo-est"]),
        subj("geo-gt", "G20", "Geotectónica", "carrera", "Ciclo Básico", corr_c=["geo-pg"]),
        subj("geo-gr", "G21", "Geología Regional", "carrera", "Ciclo Básico", corr_c=["geo-gh", "geo-gt"]),
        subj("geo-tfl", "TFL", "Trabajo Final de Licenciatura", "carrera", "Ciclo Superior"),
    ],
    "requisitosComplementarios": {
        "optativas": {
            "descripcion": "Asignaturas optativas/electivas del Ciclo Superior según reglamento vigente de Ciencias Geológicas."
        }
    },
})

# =====================================================================
# 21. LICENCIATURA EN PALEONTOLOGÍA (Plan 2001)
# =====================================================================
write_plan({
    "schemaVersion": 1,
    "id": "fcen-paleontologia-2001",
    "facultad": FAC,
    "facultadSigla": SIGLA,
    "carrera": "Licenciatura en Paleontología",
    "planNombre": "Plan 2001 (parcial)",
    "anioPlan": 2001,
    "esEjemplo": False,
    "fuenteOficial": "Plan de estudios 2001 — Licenciatura en Paleontología, FCEN-UBA.",
    "ultimaActualizacion": TODAY,
    "notasPlan": "Carga parcial verificada: 6 materias del CBC + 20 asignaturas obligatorias verificadas con sus correlatividades de cursada + Tesis de Licenciatura. No se incluyen cargas horarias.",
    "reglaCorrelativasPorDefecto": {"paraCursar": "regular", "paraFinal": "aprobada"},
    "materias": [
        subj("pal-cbc1", "CBC1", "Análisis Matemático A", "cbc", "CBC"),
        subj("pal-cbc2", "CBC2", "Biología", "cbc", "CBC"),
        subj("pal-cbc3", "CBC3", "Física", "cbc", "CBC"),
        subj("pal-cbc4", "CBC4", "Química", "cbc", "CBC"),
        subj("pal-cbc5", "CBC5", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC"),
        subj("pal-cbc6", "CBC6", "Introducción al Pensamiento Científico", "cbc", "CBC"),
        subj("pal-gg", "P1", "Geología General", "carrera", "Ciclo Obligatorio", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("pal-ba", "P2", "Biodiversidad Animal", "carrera", "Ciclo Obligatorio", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("pal-bv", "P3", "Biodiversidad de Vegetales", "carrera", "Ciclo Obligatorio", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("pal-icao", "P4", "Introducción a las Ciencias de la Atmósfera y los Océanos", "carrera", "Ciclo Obligatorio", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("pal-ibm", "P5", "Introducción a la Biología Molecular para Paleontólogos", "carrera", "Ciclo Obligatorio", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("pal-fp", "P6", "Física para Paleontólogos", "carrera", "Ciclo Obligatorio", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("pal-qgi", "P7", "Química General e Inorgánica para Paleontólogos", "carrera", "Ciclo Obligatorio", corr_c=[cbc_rule("aprobada")], corr_f=[cbc_rule("aprobada")]),
        subj("pal-pal", "P8", "Paleontología", "carrera", "Ciclo Obligatorio", corr_c=["pal-ba", "pal-bv", "pal-gg"]),
        subj("pal-bio", "P9", "Biometría", "carrera", "Ciclo Obligatorio", corr_c=["pal-ba", "pal-bv"]),
        subj("pal-fse", "P10", "Fundamentos de Sedimentología y Estratigrafía", "carrera", "Ciclo Obligatorio", corr_c=["pal-gg"]),
        subj("pal-pbot", "P11", "Paleobotánica", "carrera", "Ciclo Obligatorio", corr_c=["pal-pal"]),
        subj("pal-qo", "P12", "Química Orgánica para Paleontólogos", "carrera", "Ciclo Obligatorio", corr_c=["pal-qgi"]),
        subj("pal-amb", "P13", "Ambientes Sedimentarios", "carrera", "Ciclo Obligatorio", corr_c=["pal-fse"]),
        subj("pal-pinv", "P14", "Paleontología de Invertebrados", "carrera", "Ciclo Obligatorio", corr_c=["pal-pal"]),
        subj("pal-gen", "P15", "Genética General", "carrera", "Ciclo Obligatorio", corr_c=["pal-ibm", "pal-qo"]),
        subj("pal-vert", "P16", "Vertebrados", "carrera", "Ciclo Obligatorio", corr_c=["pal-ba"]),
        subj("pal-mic", "P17", "Fundamentos de Micropaleontología", "carrera", "Ciclo Obligatorio", corr_c=["pal-pal"]),
        subj("pal-evo", "P18", "Evolución para Paleontólogos", "carrera", "Ciclo Obligatorio", corr_c=["pal-gen"]),
        subj("pal-pvert", "P19", "Paleontología de Vertebrados", "carrera", "Ciclo Obligatorio", corr_c=["pal-pal", "pal-vert"]),
        subj("pal-bioest", "P20", "Bioestratigrafía", "carrera", "Ciclo Obligatorio", corr_c=["pal-pal"]),
        subj("pal-tesis", "Tesis", "Tesis de Licenciatura", "carrera", "Ciclo Superior"),
    ],
    "requisitosComplementarios": {
        "optativas": {
            "descripcion": "Asignaturas electivas/optativas según reglamento de la carrera."
        }
    },
})

print("Step 4 complete: 21 FCEN plans generated.")
