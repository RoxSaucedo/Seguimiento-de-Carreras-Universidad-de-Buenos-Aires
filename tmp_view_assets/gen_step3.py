import json
import os

OUT = "public/data/planes"
TODAY = "2026-12-16"

def R(mid, cond="regular"):
    return {"materiaId": mid, "condicion": cond}

def A(mid):
    return {"materiaId": mid, "condicion": "aprobada"}

def TC(tramo=None, ciclo=None, cond="aprobada", exclude=None, label=None):
    d = {"tipo": "tramoCompleto", "condicion": cond}
    if tramo: d["tramo"] = tramo
    if ciclo: d["ciclo"] = ciclo
    if exclude: d["excludeIds"] = exclude
    if label: d["label"] = label
    return d

def M(mid, codigo, nombre, tramo="carrera", ciclo=None, anio=None, cuat=None,
      horas=None, oblig=True, cc=None, cf=None, desc=None):
    s = {
        "id": mid,
        "codigo": str(codigo),
        "nombre": nombre,
        "tramo": tramo,
        "esObligatoria": oblig,
        "correlativasCursar": cc if cc is not None else [],
        "correlativasFinal": cf if cf is not None else [],
    }
    if ciclo is not None: s["ciclo"] = ciclo
    if anio is not None: s["anioSugerido"] = anio
    if cuat is not None: s["cuatrimestreSugerido"] = cuat
    if horas is not None: s["cargaHorariaTotal"] = horas
    if desc is not None: s["descripcion"] = desc
    return s

def plan(pid, fac, sigla, carrera, plan_nombre, materias, anio_plan=None,
         fuente=None, notas=None, regla_def=None, req_comp=None):
    p = {
        "schemaVersion": 1,
        "id": pid,
        "facultad": fac,
        "facultadSigla": sigla,
        "carrera": carrera,
        "planNombre": plan_nombre,
        "esEjemplo": False,
        "ultimaActualizacion": TODAY,
        "reglaCorrelativasPorDefecto": regla_def or {"paraCursar": "regular", "paraFinal": "aprobada"},
        "materias": materias,
    }
    if anio_plan is not None: p["anioPlan"] = anio_plan
    if fuente: p["fuenteOficial"] = fuente
    if notas: p["notasPlan"] = notas
    if req_comp: p["requisitosComplementarios"] = req_comp
    path = os.path.join(OUT, f"{pid}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False, indent=2)
    print(f"WROTE {path} ({len(materias)} materias)")

# =====================================================================
# 1. PATCH FOUBA: fodo-odontologia-2021.json
# =====================================================================
fodo_path = os.path.join(OUT, "fodo-odontologia-2021.json")
fodo = json.load(open(fodo_path, encoding="utf-8"))
fodo["id"] = "fodo-odontologia-2021"
fodo["ultimaActualizacion"] = TODAY
fodo["fuenteOficial"] = (
    "Texto ordenado Plan 2021 (EX-2021-04547284-UBA-DMEDA#FODON; ACS-2021-299-UBA-SG#REC), "
    "actualizado por RESCS-2024-1828-E-UBA-REC / ACS-2024-342-UBA-SG#REC y modificatoria "
    "RESCD-2026-433-E-UBA-DCT#FODON."
)
fodo["notasPlan"] = (
    "Carga horaria total: 5572 h (56 obligatorias: 6 CBC + 50 ciclo profesional; "
    "1 electiva de 68 h del Módulo Electivo Asistencial Orientado N601–N610; "
    "1 optativa de 20 h). Las asignaturas N406, N408 y N505 pasaron a ser electivas (N609, N608 y N610)."
)
mats = [m for m in fodo["materias"] if m["id"] not in ("odo-n406", "odo-n408", "odo-n505")]
for m in mats:
    if m["id"] == "odo-n501":
        m["correlativasCursar"] = [A("odo-n401"), A("odo-n402"), A("odo-n404"), A("odo-n405")]
    elif m["id"] == "odo-n503":
        m["correlativasCursar"] = [A("odo-n403"), A("odo-n409")]
    elif m["id"] == "odo-n506":
        m["correlativasCursar"] = [A("odo-n403"), A("odo-n407")]
    elif m["id"] == "odo-n507":
        m["nombre"] = "Odontología Forense"
existing_ids = {m["id"] for m in mats}
extra_odo = [
    ("odo-n608", "N608", "Módulo Asistencial Integrado de Baja Complejidad", [A("odo-n308"), A("odo-n310")]),
    ("odo-n609", "N609", "Nuevas Tecnologías en Odontología Rehabilitadora", [A("odo-n302"), A("odo-n407")]),
    ("odo-n610", "N610", "Módulo Asistencial de Urgencias Odontológicas", [A("odo-n304"), A("odo-n308")]),
]
for mid, cod, nom, cc in extra_odo:
    if mid not in existing_ids:
        mats.append(M(mid, cod, nom, tramo="carrera", ciclo="Módulo Electivo Asistencial Orientado",
                      horas=68, oblig=False, cc=cc, cf=[]))
fodo["materias"] = mats
with open(fodo_path, "w", encoding="utf-8") as f:
    json.dump(fodo, f, ensure_ascii=False, indent=2)
print(f"PATCHED {fodo_path} ({len(mats)} materias)")

# =====================================================================
# 2. PATCH FFyB 2023: ffyb-bioquimica-2023.json & ffyb-farmacia-2023.json
# =====================================================================
bioq23_path = os.path.join(OUT, "ffyb-bioquimica-2023.json")
bioq23 = json.load(open(bioq23_path, encoding="utf-8"))
bioq23["ultimaActualizacion"] = TODAY
bioq23["fuenteOficial"] = (
    "Texto ordenado 2023 (EX-2023-07073437-UBA-DME#SSA_FFYB; RESCS-2023-1930-UBA-REC / "
    "ACS-2023-475-E-UBA-SG#REC). Modificada posteriormente por RESCS-2026-1699-E-UBA-REC / ACS-2026-329-E-UBA-SG#REC (ver plan Bioquímica 2026)."
)
for m in bioq23["materias"]:
    if m["id"] in ("bioq-04", "bioq-05", "bioq-06"):
        m["tramo"] = "cbc"
with open(bioq23_path, "w", encoding="utf-8") as f:
    json.dump(bioq23, f, ensure_ascii=False, indent=2)
print(f"PATCHED {bioq23_path} ({len(bioq23['materias'])} materias)")

farm23_path = os.path.join(OUT, "ffyb-farmacia-2023.json")
farm23 = json.load(open(farm23_path, encoding="utf-8"))
farm23["ultimaActualizacion"] = TODAY
farm23["fuenteOficial"] = (
    "RESCS-2023-1929-UBA-REC (ACS-2023-474-UBA-SG#REC) y Texto Ordenado RESCS-2024-496-E-UBA-REC "
    "(ACS-2024-95-UBA-SG#REC; EX-2024-02555192--UBA-DME#SSA_FFYB). Carga horaria total: 3934 h, 10 cuatrimestres."
)
farm_corr = {
    "farm-10": ([R("farm-08")], []),
    "farm-11": ([R("farm-09")], []),
    "farm-12": ([R("farm-07")], [A("farm-07")]),
    "farm-13": ([R("farm-10"), R("farm-12")], [A("farm-12")]),
    "farm-14": ([A("farm-09"), R("farm-11")], [A("farm-11")]),
    "farm-15": ([A("farm-07"), R("farm-08")], [A("farm-08")]),
    "farm-16": ([A("farm-07"), R("farm-10")], [A("farm-10")]),
    "farm-17": ([A("farm-10"), R("farm-15")], [A("farm-15")]),
    "farm-18": ([A("farm-11"), R("farm-13")], [A("farm-13")]),
    "farm-19": ([R("farm-14")], [A("farm-14")]),
    "farm-20": ([R("farm-18")], []),
    "farm-21": ([A("farm-11")], []),
    "farm-22": ([R("farm-14"), R("farm-18")], [A("farm-14")]),
    "farm-23": ([A("farm-14"), R("farm-18"), R("farm-19")], [A("farm-18")]),
    "farm-24": ([A("farm-13"), R("farm-17"), R("farm-21")], [A("farm-17"), A("farm-21")]),
    "farm-25": ([A("farm-14"), A("farm-18"), R("farm-19")], [A("farm-19")]),
    "farm-26": ([R("farm-15"), R("farm-20")], [A("farm-15")]),
    "farm-27": ([R("farm-23")], [A("farm-23")]),
    "farm-28": ([A("farm-15"), A("farm-18"), R("farm-17"), R("farm-23")], [A("farm-17"), A("farm-23")]),
    "farm-29": ([A("farm-16"), R("farm-24")], [A("farm-24")]),
    "farm-30": ([A("farm-19"), R("farm-22"), R("farm-23")], [A("farm-22"), A("farm-23")]),
    "farm-31": ([A("farm-19"), R("farm-22"), R("farm-23")], [A("farm-22"), A("farm-23")]),
    "farm-32": ([A("farm-17"), R("farm-20"), R("farm-29")], [A("farm-29")]),
    "farm-33": ([R("farm-20"), R("farm-25")], [A("farm-20")]),
    "farm-34": ([R("farm-29")], [A("farm-29")]),
    "farm-35": ([R("farm-24"), R("farm-27")], [A("farm-24"), A("farm-27")]),
    "farm-40": ([R("farm-08")], [A("farm-08")]),
}
for m in farm23["materias"]:
    if m["id"] in ("farm-04", "farm-05", "farm-06"):
        m["tramo"] = "cbc"
    if m["id"] in farm_corr:
        m["correlativasCursar"], m["correlativasFinal"] = farm_corr[m["id"]]
with open(farm23_path, "w", encoding="utf-8") as f:
    json.dump(farm23, f, ensure_ascii=False, indent=2)
print(f"PATCHED {farm23_path} ({len(farm23['materias'])} materias)")

# =====================================================================
# 3. NEW FFyB PLANS (6)
# =====================================================================
FFYB = "Facultad de Farmacia y Bioquímica"

# 3a. Bioquímica 2026
b26_ids_1_35 = [f"b26-{i:02d}" for i in range(1, 36)]
bioq26_mats = [
    M("b26-01", "01", "Matemática (51)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 96),
    M("b26-02", "02", "Química (5)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 96),
    M("b26-03", "03", "Introducción al Conocimiento de la Sociedad y el Estado (24)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 64),
    M("b26-04", "04", "Biología e Introducción a la Biología Celular (54)", "cbc", "2° cuatrimestre (CBC)", 1, 2, 96),
    M("b26-05", "05", "Física e Introducción a la Biofísica (53)", "cbc", "2° cuatrimestre (CBC)", 1, 2, 96),
    M("b26-06", "06", "Introducción al Pensamiento Científico (40)", "cbc", "2° cuatrimestre (CBC)", 1, 2, 64),
    M("b26-07", "07", "Química General e Inorgánica", "carrera", "3° cuatrimestre", 2, 1, 126, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("b26-08", "08", "Matemática", "carrera", "3° cuatrimestre", 2, 1, 98, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("b26-09", "09", "Anatomía e Histología", "carrera", "3° cuatrimestre", 2, 1, 98, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("b26-10", "10", "Física", "carrera", "4° cuatrimestre", 2, 2, 112, cc=[R("b26-08")]),
    M("b26-11", "11", "Biología Celular y Molecular", "carrera", "4° cuatrimestre", 2, 2, 112, cc=[R("b26-09")]),
    M("b26-12", "12", "Química Orgánica I", "carrera", "4° cuatrimestre", 2, 2, 126, cc=[R("b26-07")], cf=[A("b26-07")]),
    M("b26-13", "13", "Química Orgánica II", "carrera", "5° cuatrimestre", 3, 1, 126, cc=[R("b26-10"), R("b26-12")], cf=[A("b26-12")]),
    M("b26-14", "14", "Fisiología", "carrera", "5° cuatrimestre", 3, 1, 112, cc=[A("b26-09"), R("b26-11")], cf=[A("b26-11")]),
    M("b26-15", "15", "Química Analítica", "carrera", "5° cuatrimestre", 3, 1, 119, cc=[A("b26-07"), R("b26-08")], cf=[A("b26-08")]),
    M("b26-16", "16", "Fisicoquímica", "carrera", "6° cuatrimestre", 3, 2, 112, cc=[A("b26-07"), R("b26-10")], cf=[A("b26-10")]),
    M("b26-17", "17", "Química Analítica Instrumental", "carrera", "6° cuatrimestre", 3, 2, 112, cc=[A("b26-10"), R("b26-15")], cf=[A("b26-15")]),
    M("b26-18", "18", "Química Biológica", "carrera", "6° cuatrimestre", 3, 2, 112, cc=[A("b26-11"), R("b26-13")], cf=[A("b26-13")]),
    M("b26-19", "19", "Fisiopatología", "carrera", "7° cuatrimestre", 4, 1, 98, cc=[R("b26-14")], cf=[A("b26-14")]),
    M("b26-20", "20", "Microbiología", "carrera", "7° cuatrimestre", 4, 1, 112, cc=[R("b26-18")]),
    M("b26-21", "21", "Química Biológica Superior", "carrera", "7° cuatrimestre", 4, 1, 70, cc=[R("b26-16"), R("b26-17"), R("b26-18")], cf=[A("b26-16"), A("b26-18")]),
    M("b26-22", "22", "Genética Molecular", "carrera", "7° cuatrimestre", 4, 1, 70, cc=[R("b26-18")]),
    M("b26-23", "23", "Inmunología", "carrera", "8° cuatrimestre", 4, 2, 112, cc=[A("b26-14"), R("b26-20")], cf=[A("b26-18")]),
    M("b26-24", "24", "Farmacología", "carrera", "8° cuatrimestre", 4, 2, 119, cc=[A("b26-14"), R("b26-18"), R("b26-19")], cf=[A("b26-18")]),
    M("b26-25", "25", "Biotecnología", "carrera", "8° cuatrimestre", 4, 2, 49, cc=[R("b26-20"), R("b26-22")], cf=[A("b26-20"), A("b26-22")], desc="Bimestral obligatoria."),
    M("b26-26", "26", "Virología", "carrera", "8° cuatrimestre", 4, 2, 56, cc=[R("b26-20"), R("b26-22")], cf=[A("b26-20"), A("b26-22")], desc="Bimestral obligatoria."),
    M("b26-27", "27", "Nutrición", "carrera", "8° cuatrimestre", 4, 2, 63, cc=[A("b26-14"), A("b26-18"), R("b26-19")], cf=[A("b26-19")]),
    M("b26-28", "28", "Microbiología Clínica", "carrera", "9° cuatrimestre", 5, 1, 126, cc=[R("b26-19"), R("b26-23"), R("b26-26")], cf=[A("b26-19"), A("b26-20"), A("b26-23")]),
    M("b26-29", "29", "Bioquímica Clínica I", "carrera", "9° cuatrimestre", 5, 1, 126, cc=[A("b26-18"), R("b26-19"), R("b26-21"), R("b26-23")], cf=[A("b26-19"), A("b26-23")]),
    M("b26-30", "30", "Práctica Profesional Bioquímica Interna", "carrera", "9° cuatrimestre", 5, 1, 200, desc="134 h en 9° cuatrimestre + 66 h en 10° cuatrimestre (simultánea con 9° y Bioquímica Clínica II)."),
    M("b26-31", "31", "Toxicología y Química Legal", "carrera", "10° cuatrimestre", 5, 2, 91, cc=[A("b26-15"), A("b26-18"), R("b26-17"), R("b26-24")], cf=[A("b26-17"), A("b26-24")]),
    M("b26-32", "32", "Bromatología", "carrera", "10° cuatrimestre", 5, 2, 63, cc=[R("b26-20"), R("b26-27")], cf=[A("b26-20")]),
    M("b26-33", "33", "Bioquímica de Metabolopatías", "carrera", "10° cuatrimestre", 5, 2, 70, cc=[R("b26-18"), R("b26-19")], cf=[A("b26-18"), A("b26-19")]),
    M("b26-34", "34", "Genética Forense", "carrera", "10° cuatrimestre", 5, 2, 35, cc=[R("b26-22")], cf=[A("b26-22")], desc="Bimestral obligatoria."),
    M("b26-35", "35", "Bioquímica Clínica II", "carrera", "10° cuatrimestre", 5, 2, 126, cc=[A("b26-19"), R("b26-29")], cf=[A("b26-21")]),
    M("b26-36", "36", "Práctica Profesional Bioquímica Externa", "carrera", "11° cuatrimestre", 6, 1, 300, cc=[R("b26-30")]),
    M("b26-37", "37", "Bioquímica Clínica III", "carrera", "11° cuatrimestre", 6, 1, 70, cc=[R(i) for i in b26_ids_1_35], desc="Requiere TP de todas las materias hasta 10° cuatrimestre inclusive."),
    M("b26-38", "38", "Elementos de Bioinformática y Biología Computacional", "carrera", "11° cuatrimestre", 6, 1, 49, cc=[R(i) for i in b26_ids_1_35], desc="Bimestral obligatoria. Requiere TP hasta 10° cuatrimestre inclusive."),
    M("b26-39", "39", "Atención Bioquímica", "carrera", "11° cuatrimestre", 6, 1, 56, cc=[R(i) for i in b26_ids_1_35], desc="Bimestral obligatoria. Requiere TP hasta 10° cuatrimestre inclusive."),
    M("b26-40", "40", "Asignatura Electiva de Orientación", "carrera", "11° cuatrimestre", 6, 1, 35, oblig=False, cc=[R(i) for i in b26_ids_1_35],
      desc="Bimestral. Orientaciones: Ambiental (Ambiente y Salud), Microbiología e Inmunología (Inmunología de los Procesos Infecciosos), Investigación Básica (Cinética Enzimática), Industrial (Procesos de Biotecnología), Legal y Forense (Toxicología Forense)."),
    M("b26-41", "41", "Asignatura Optativa 1", "carrera", "11° cuatrimestre", 6, 1, 35, oblig=False, cc=[R(i) for i in b26_ids_1_35], desc="Bimestral."),
    M("b26-42", "42", "Asignatura Optativa 2", "carrera", "11° cuatrimestre", 6, 1, 35, oblig=False, cc=[R(i) for i in b26_ids_1_35], desc="Bimestral."),
    M("b26-43", "43", "Inglés", "carrera", "Flexibles", horas=42, cc=[TC(tramo="cbc", label="CBC aprobado")], desc="TP antes del 7° cuatrimestre; Final antes del 9° cuatrimestre."),
    M("b26-44", "44", "Bioestadística", "carrera", "Flexibles", horas=56, cc=[R("b26-08")], cf=[A("b26-08")], desc="TP antes del 7° cuatrimestre; Final antes del 9° cuatrimestre."),
    M("b26-45", "45", "Legislación Bioquímica y Derechos Humanos", "carrera", "Flexibles", horas=35, desc="Bimestral. Requiere estar en condiciones de cursar 7° cuatrimestre."),
    M("b26-46", "46", "Salud Pública", "carrera", "Flexibles", horas=35, cc=[R("b26-20")], desc="Bimestral."),
    M("b26-47", "47", "Práctica Social Educativa", "carrera", "Flexibles", horas=42),
]
plan(
    "ffyb-bioquimica-2026", FFYB, "FFyB", "Bioquímica", "Plan 2026 (vigencia 2027)", bioq26_mats,
    anio_plan=2026,
    fuente="EX-2026-04789109--UBA-DME#SSA_FFYB; RESCS-2026-1699-E-UBA-REC / ACS-2026-329-E-UBA-SG#REC (30/09/2026).",
    notas="Carga horaria total: 4285 h (5 años y 1 cuatrimestre). Título intermedio: Bachiller Universitario en Farmacia y Bioquímica (2007 h).",
    req_comp={
        "idiomas": [{"id": "b26-ing", "idioma": "Inglés", "nivelExigido": "Asignatura 43 (42 h)", "descripcion": "TP antes del 7° cuatrimestre y final antes del 9° cuatrimestre."}],
        "otrosRequisitos": [
            {"id": "b26-lab-int", "tipo": "practica", "nombre": "Laboratorio Integrador", "descripcion": "20 h (5 días), requiere TP de 1–18 antes del 9° cuatrimestre.", "valorObjetivo": 20, "unidad": "horas"},
            {"id": "b26-talleres", "tipo": "otro", "nombre": "Talleres introductorios al rol profesional y científico", "descripcion": "4 talleres (12 h totales) entre 3° y 6° cuatrimestre.", "valorObjetivo": 12, "unidad": "horas"},
            {"id": "b26-intermedio", "tipo": "otro", "nombre": "Título intermedio: Bachiller Universitario en Farmacia y Bioquímica", "descripcion": "2007 h (1–18, Inglés, Bioestadística, Laboratorio Integrador y Talleres)."},
        ],
    },
)

# 3b. Licenciatura en Biotecnología 2026 (compartida FAUBA/FCEN/FCV/FFyB)
bt_ids_1_31 = [f"bt26-{i:02d}" for i in range(1, 32)]
bt_mats = [
    M("bt26-01", "01", "Matemática (61)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 144),
    M("bt26-02", "02", "Química (5)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 96),
    M("bt26-03", "03", "Introducción al Conocimiento de la Sociedad y el Estado (24)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 64),
    M("bt26-04", "04", "Biología e Introducción a la Biología Celular (54)", "cbc", "2° cuatrimestre (CBC)", 1, 2, 96),
    M("bt26-05", "05", "Física e Introducción a la Biofísica (53)", "cbc", "2° cuatrimestre (CBC)", 1, 2, 96),
    M("bt26-06", "06", "Introducción al Pensamiento Científico (40)", "cbc", "2° cuatrimestre (CBC)", 1, 2, 64),
    M("bt26-07", "07", "Química General e Inorgánica", "carrera", "3° cuatrimestre", 2, 1, 126, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("bt26-08", "08", "Matemática", "carrera", "3° cuatrimestre", 2, 1, 98, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("bt26-09", "09", "Biología Celular y Molecular", "carrera", "3° cuatrimestre", 2, 1, 112, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("bt26-10", "10", "Física", "carrera", "4° cuatrimestre", 2, 2, 112, cc=[R("bt26-08")], cf=[R("bt26-08")]),
    M("bt26-11", "11", "Introducción a la Biotecnología", "carrera", "4° cuatrimestre", 2, 2, 56, cc=[TC(tramo="cbc", label="CBC aprobado")], desc="Bimestral."),
    M("bt26-12", "12", "Química Orgánica", "carrera", "4° cuatrimestre", 2, 2, 126, cc=[R("bt26-07")], cf=[A("bt26-07")]),
    M("bt26-13", "13", "Ecología", "carrera", "4° cuatrimestre", 2, 2, 56, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("bt26-14", "14", "Química Analítica", "carrera", "5° cuatrimestre", 3, 1, 84, cc=[A("bt26-07"), R("bt26-08")], cf=[A("bt26-07"), A("bt26-08")]),
    M("bt26-15", "15", "Química Biológica I", "carrera", "5° cuatrimestre", 3, 1, 112, cc=[A("bt26-09"), R("bt26-12")], cf=[A("bt26-09"), A("bt26-12")]),
    M("bt26-16", "16", "Microbiología", "carrera", "5° cuatrimestre", 3, 1, 84, cc=[A("bt26-09"), R("bt26-12"), R("bt26-13")], cf=[A("bt26-09"), A("bt26-12"), R("bt26-13")]),
    M("bt26-17", "17", "Genética Molecular", "carrera", "5° cuatrimestre", 3, 1, 70, cc=[A("bt26-09"), R("bt26-13")], cf=[A("bt26-09"), R("bt26-13")]),
    M("bt26-18", "18", "Fisicoquímica", "carrera", "6° cuatrimestre", 3, 2, 112, cc=[A("bt26-07"), R("bt26-10")], cf=[A("bt26-07"), A("bt26-10")]),
    M("bt26-19", "19", "Química Analítica Instrumental", "carrera", "6° cuatrimestre", 3, 2, 112, cc=[A("bt26-10"), R("bt26-14")], cf=[A("bt26-10"), A("bt26-14")]),
    M("bt26-20", "20", "Biotecnología", "carrera", "6° cuatrimestre", 3, 2, 49, cc=[A("bt26-11"), R("bt26-16"), R("bt26-17")], cf=[A("bt26-11"), A("bt26-16"), A("bt26-17")], desc="Bimestral."),
    M("bt26-21", "21", "Fisiología Vegetal", "carrera", "6° cuatrimestre", 3, 2, 70, cc=[A("bt26-13"), R("bt26-15")], cf=[A("bt26-13"), A("bt26-15")]),
    M("bt26-22", "22", "Química Biológica II", "carrera", "7° cuatrimestre", 4, 1, 70, cc=[A("bt26-15")], cf=[A("bt26-15")]),
    M("bt26-23", "23", "Ingeniería Genética", "carrera", "7° cuatrimestre", 4, 1, 98, cc=[R("bt26-16"), A("bt26-17")], cf=[A("bt26-16"), A("bt26-17")]),
    M("bt26-24", "24", "Microbiología Industrial", "carrera", "7° cuatrimestre", 4, 1, 56, cc=[A("bt26-16")], cf=[A("bt26-16")]),
    M("bt26-25", "25", "Fisiología Animal", "carrera", "7° cuatrimestre", 4, 1, 70, cc=[A("bt26-13"), R("bt26-15")], cf=[A("bt26-13"), A("bt26-15")]),
    M("bt26-26", "26", "Bioinformática Aplicada a la Biotecnología", "carrera", "7° cuatrimestre", 4, 1, 42, cc=[A("bt26-11"), R("bt26-17")], cf=[A("bt26-11"), A("bt26-17")], desc="Bimestral."),
    M("bt26-27", "27", "Inmunología Básica y Técnicas Inmunológicas", "carrera", "8° cuatrimestre", 4, 2, 84, cc=[R("bt26-22"), R("bt26-25")], cf=[A("bt26-22"), A("bt26-25")]),
    M("bt26-28", "28", "Gestión de Calidad en Biotecnología", "carrera", "8° cuatrimestre", 4, 2, 84, cc=[A("bt26-15"), A("bt26-18"), A("bt26-19")], cf=[A("bt26-15"), A("bt26-18"), A("bt26-19")]),
    M("bt26-29", "29", "Nanobiotecnología", "carrera", "8° cuatrimestre", 4, 2, 49, cc=[A("bt26-18"), A("bt26-20")], cf=[A("bt26-18"), A("bt26-20")]),
    M("bt26-30", "30", "Desarrollo Emprendedor", "carrera", "8° cuatrimestre", 4, 2, 42, cc=[A("bt26-11"), A("bt26-20")], cf=[A("bt26-11"), A("bt26-20")]),
    M("bt26-31", "31", "Legislación en Biotecnología y Bioética", "carrera", "8° cuatrimestre", 4, 2, 49, cc=[A("bt26-11"), R("bt26-20")], cf=[A("bt26-11"), A("bt26-20")], desc="Bimestral."),
    M("bt26-32", "32", "Inglés", "carrera", "Flexibles", horas=42, cc=[TC(tramo="cbc", label="CBC aprobado")], desc="TP antes del 7° cuatrimestre; Final antes del 9° cuatrimestre."),
    M("bt26-33", "33", "Bioestadística", "carrera", "Flexibles", horas=56, cc=[R("bt26-08")], cf=[A("bt26-08")], desc="TP antes del 7° cuatrimestre; Final antes del 9° cuatrimestre."),
    M("bt26-34", "34", "Tesis de Grado o Práctica Profesional", "carrera", "Flexibles", horas=300, cc=[R(i) for i in bt_ids_1_31], desc="Requiere TP de todas las materias hasta 8° cuatrimestre inclusive."),
    # Orientación Salud Humana (FFyB, 350 h)
    M("bt26-35h", "35H", "Procesos de Biotecnología", "carrera", "9° cuatrimestre · Orientación Salud Humana (FFyB)", 5, 1, 112, oblig=False, cc=[A("bt26-20"), R("bt26-23"), R("bt26-24")], cf=[A("bt26-20"), R("bt26-23"), R("bt26-24")]),
    M("bt26-36h", "36H", "Fisiopatología Humana", "carrera", "9° cuatrimestre · Orientación Salud Humana (FFyB)", 5, 1, 84, oblig=False, cc=[A("bt26-22"), R("bt26-25")], cf=[A("bt26-22"), A("bt26-25")]),
    M("bt26-37h", "37H", "Aspectos Farmacológicos de la Terapia Biológica", "carrera", "9° cuatrimestre · Orientación Salud Humana (FFyB)", 5, 1, 56, oblig=False, cc=[R("bt26-27"), R("bt26-29")], cf=[A("bt26-27"), A("bt26-29")]),
    M("bt26-38h", "38H", "Avances en Biotecnología Aplicada a la Salud Humana", "carrera", "9° cuatrimestre · Orientación Salud Humana (FFyB)", 5, 1, 98, oblig=False, cc=[A("bt26-20"), R("bt26-23"), R("bt26-24")], cf=[A("bt26-20"), R("bt26-23"), R("bt26-24")]),
    # Orientación Salud y Producción Animal (FCV, 350 h)
    M("bt26-35a", "35A", "Biotecnología de la Reproducción y Criopreservación de Gametas y Embriones", "carrera", "9° cuatrimestre · Orientación Animal (FCV)", 5, 1, 98, oblig=False, cc=[A("bt26-20"), A("bt26-25")], cf=[A("bt26-20"), A("bt26-25")]),
    M("bt26-36a", "36A", "Técnicas de Diagnóstico Molecular", "carrera", "9° cuatrimestre · Orientación Animal (FCV)", 5, 1, 84, oblig=False, cc=[A("bt26-22"), R("bt26-25")], cf=[A("bt26-22"), A("bt26-25")]),
    M("bt26-37a", "37A", "Aspectos Farmacológicos e Inmunológicos de la Terapia Biotecnológica", "carrera", "9° cuatrimestre · Orientación Animal (FCV)", 5, 1, 84, oblig=False, cc=[R("bt26-27")], cf=[A("bt26-27")]),
    M("bt26-38a", "38A", "Biotecnología Aplicada a la Producción Animal", "carrera", "9° cuatrimestre · Orientación Animal (FCV)", 5, 1, 84, oblig=False, cc=[A("bt26-20"), R("bt26-23"), R("bt26-24")], cf=[A("bt26-20"), R("bt26-23"), R("bt26-24")]),
    # Orientación Vegetal (FAUBA, 350 h)
    M("bt26-35v", "35V", "Producción Vegetal", "carrera", "9° cuatrimestre · Orientación Vegetal (FAUBA)", 5, 1, 56, oblig=False, cc=[A("bt26-21")], cf=[A("bt26-21")], desc="Bimestral."),
    M("bt26-36v", "36V", "Microbiología Agrícola y Ambiental", "carrera", "9° cuatrimestre · Orientación Vegetal (FAUBA)", 5, 1, 56, oblig=False, cc=[A("bt26-24")], cf=[A("bt26-24")], desc="Bimestral."),
    M("bt26-37v", "37V", "Bioinsumos Microbianos Aplicados a la Producción Vegetal", "carrera", "9° cuatrimestre · Orientación Vegetal (FAUBA)", 5, 1, 56, oblig=False, cc=[R("bt26-36v")], cf=[A("bt26-36v")], desc="Bimestral."),
    M("bt26-38v", "38V", "Mejoramiento Genético Vegetal", "carrera", "9° cuatrimestre · Orientación Vegetal (FAUBA)", 5, 1, 98, oblig=False, cc=[A("bt26-21"), A("bt26-23")], cf=[A("bt26-21"), A("bt26-23")]),
    M("bt26-39v", "39V", "Biotecnología Agrícola", "carrera", "9° cuatrimestre · Orientación Vegetal (FAUBA)", 5, 1, 84, oblig=False, cc=[A("bt26-21"), A("bt26-23")], cf=[A("bt26-21"), A("bt26-23")]),
    # Orientación Desarrollo Sostenible (FCEN, 350 h)
    M("bt26-35d", "35D", "Desarrollo Sostenible", "carrera", "9° cuatrimestre · Orientación Desarrollo Sostenible (FCEN)", 5, 1, 32, oblig=False, cc=[A("bt26-23"), A("bt26-24")], cf=[A("bt26-23"), A("bt26-24")],
      desc="Bimestral. Completar 350 h totales de la orientación con electivas/optativas ofrecidas por FCEN (Biotecnología microbiana ambiental, Economía circular, Biotecnología Vegetal, Botánica económica, Genómica aplicada, Ingeniería genética avanzada, Fisiología animal comparada, Intro. a la bioinformática molecular, etc.)."),
]
plan(
    "ffyb-licenciatura-biotecnologia-2026", FFYB, "FFyB",
    "Licenciatura en Biotecnología", "Plan 2026 (interfacultad FFyB / FAUBA / FCEN / FCV)", bt_mats,
    anio_plan=2026,
    fuente="EX-2026-05162901--UBA-DME#SSA_FFYB; ACS-2026-453-E-UBA-SG#REC (25/11/2026).",
    notas="Carrera compartida entre FAUBA, FCEN, FCV y FFyB. Carga horaria total: 3382 h (4 años y medio / 9 cuatrimestres). En 9° cuatrimestre se elige una orientación (350 h). Título intermedio: Bachiller Universitario en Biotecnología (1752 h).",
    req_comp={
        "idiomas": [{"id": "bt26-ing", "idioma": "Inglés", "nivelExigido": "Asignatura 32 (42 h)", "descripcion": "TP antes del 7° cuatrimestre y final antes del 9° cuatrimestre."}],
        "otrosRequisitos": [
            {"id": "bt26-act", "tipo": "otro", "nombre": "Actividades complementarias de intro. al rol profesional y científico", "descripcion": "3 actividades (9 h) entre 3° y 6° cuatrimestre.", "valorObjetivo": 9, "unidad": "horas"},
            {"id": "bt26-pse", "tipo": "practica", "nombre": "Práctica Social Educativa", "descripcion": "42 h a partir del 7° cuatrimestre.", "valorObjetivo": 42, "unidad": "horas"},
            {"id": "bt26-intermedio", "tipo": "otro", "nombre": "Título intermedio: Bachiller Universitario en Biotecnología", "descripcion": "1752 h."},
        ],
    },
)

# 3c. Licenciatura en Ciencia y Tecnología de Alimentos (RESCS 919/18, FFyB / FCEN)
alim_mats = [
    M("alim-01", "01", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC", 1, 1, 64),
    M("alim-02", "02", "Introducción al Pensamiento Científico", "cbc", "CBC", 1, 1, 64),
    M("alim-03", "03", "Química", "cbc", "CBC", 1, 1, 96),
    M("alim-04", "04", "Análisis Matemático A", "cbc", "CBC", 1, 2, 144),
    M("alim-05", "05", "Biología e Introducción a la Biología Celular", "cbc", "CBC", 1, 2, 96),
    M("alim-06", "06", "Física", "cbc", "CBC", 1, 2, 96),
    # Formación General (8 obligatorias)
    M("alim-07", "07", "Análisis Matemático 1 (FCEN)", "carrera", "Formación General", horas=144, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("alim-08", "08", "Biología Celular e Introducción a la Biología Molecular (FFyB)", "carrera", "Formación General", horas=84, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("alim-09", "09", "Química General (FCEN)", "carrera", "Formación General", horas=168, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("alim-10", "10", "Física 1 (FFyB)", "carrera", "Formación General", horas=112, cc=[R("alim-07")], cf=[A("alim-07")]),
    M("alim-11", "11", "Química Orgánica (FCEN)", "carrera", "Formación General", horas=240, cc=[R("alim-09")], cf=[A("alim-09")], desc="Anual."),
    M("alim-12", "12", "Química Analítica (FFyB)", "carrera", "Formación General", horas=119, cc=[R("alim-09"), R("alim-07")], cf=[A("alim-09"), A("alim-07")]),
    M("alim-13", "13", "Química Biológica General (FFyB)", "carrera", "Formación General", horas=98, cc=[R("alim-08")], cf=[A("alim-11"), A("alim-08")], desc="Para cursar requiere también TP 11 (Química Orgánica) o cursado simultáneo."),
    M("alim-14", "14", "Fisicoquímica de Alimentos (FCEN)", "carrera", "Formación General", horas=128, cc=[A("alim-07"), A("alim-09"), R("alim-10")], cf=[A("alim-10")]),
    # Formación Específica (22 obligatorias)
    M("alim-15", "15", "Estadística (FFyB)", "carrera", "Formación Específica", horas=56, cc=[A("alim-07")]),
    M("alim-16", "16", "Química de Alimentos (FCEN)", "carrera", "Formación Específica", horas=128, cc=[R("alim-11"), R("alim-12"), R("alim-13")], cf=[A("alim-11"), A("alim-12"), A("alim-13")]),
    M("alim-17", "17", "Microbiología General (FFyB)", "carrera", "Formación Específica", horas=64, cc=[A("alim-08"), R("alim-13")], cf=[A("alim-13")], desc="Bimestral. Para cursar requiere también TP 16 o cursado simultáneo."),
    M("alim-18", "18", "Microbiología de Alimentos (FCEN)", "carrera", "Formación Específica", horas=64, cc=[R("alim-17")], cf=[A("alim-16"), A("alim-17")], desc="Bimestral. Para cursar requiere también TP 16 o cursado simultáneo."),
    M("alim-19", "19", "Operaciones Unitarias I (FCEN)", "carrera", "Formación Específica", horas=128, cc=[R("alim-14")], cf=[A("alim-14")]),
    M("alim-20", "20", "Nutrición (FFyB)", "carrera", "Formación Específica", horas=84, cc=[A("alim-13"), R("alim-16")], cf=[A("alim-16")]),
    M("alim-21", "21", "Toxicología de Alimentos I (FFyB)", "carrera", "Formación Específica", horas=56, cc=[A("alim-13"), R("alim-16")], cf=[A("alim-16")], desc="Bimestral."),
    M("alim-22", "22", "Toxicología de Alimentos II (FCEN)", "carrera", "Formación Específica", horas=32, cc=[R("alim-21")], cf=[A("alim-21")], desc="Bimestral."),
    M("alim-23", "23", "Legislación Alimentaria (FFyB)", "carrera", "Formación Específica", horas=56, cc=[], cf=[A("alim-21"), A("alim-20")], desc="Para cursar requiere TP 20 y TP 21 o cursado simultáneo."),
    M("alim-24", "24", "Operaciones Unitarias II (FCEN)", "carrera", "Formación Específica", horas=128, cc=[A("alim-14"), R("alim-19")], cf=[A("alim-19")]),
    M("alim-25", "25", "Fundamentos de Preservación de Alimentos I (FCEN)", "carrera", "Formación Específica", horas=128, cc=[A("alim-18")], cf=[A("alim-24")], desc="Para cursar requiere también TP 24 o cursado simultáneo."),
    M("alim-26", "26", "Análisis Avanzado de Alimentos (FCEN)", "carrera", "Formación Específica", horas=128, cc=[A("alim-16")]),
    M("alim-27", "27", "Fundamentos de Preservación de Alimentos II (FCEN)", "carrera", "Formación Específica", horas=128, cc=[R("alim-25")], cf=[A("alim-25")]),
    M("alim-28", "28", "Biotecnología de Alimentos I (FCEN)", "carrera", "Formación Específica", horas=56, cc=[A("alim-18"), R("alim-24")], cf=[A("alim-24")], desc="Bimestral."),
    M("alim-29", "29", "Biotecnología de Alimentos II (FFyB)", "carrera", "Formación Específica", horas=56, cc=[], cf=[], desc="Bimestral. Nota: la Res. CS 919/18 imprime por errata 'TP 29 / Final 29' en lugar de 28 (Biotecnología de Alimentos I)."),
    M("alim-30", "30", "Tecnología de Alimentos I (FCEN/FFyB)", "carrera", "Formación Específica", horas=112, cc=[R("alim-25")], cf=[A("alim-25")]),
    M("alim-31", "31", "Tecnología de Alimentos II (FCEN/FFyB)", "carrera", "Formación Específica", horas=56, cc=[R("alim-25")], cf=[A("alim-25")], desc="Bimestral."),
    M("alim-32", "32", "Tecnología de Alimentos III (FCEN/FFyB)", "carrera", "Formación Específica", horas=56, cc=[R("alim-25")], cf=[A("alim-25")], desc="Bimestral."),
    M("alim-33", "33", "Procesamiento de Alimentos en Planta Piloto (FCEN)", "carrera", "Formación Específica", horas=60, cc=[], desc="Anual. Requiere TP 30, 31 y 32 o cursado simultáneo."),
    M("alim-34", "34", "Gestión, Control y Garantía de la Calidad (FFyB)", "carrera", "Formación Específica", horas=56, cc=[R("alim-25")], cf=[A("alim-25")]),
    M("alim-35", "35", "Economía de la Empresa Alimentaria (FCEN)", "carrera", "Formación Específica", horas=64, cc=[R("alim-24")], cf=[A("alim-24")], desc="Bimestral."),
    M("alim-36", "36", "Práctica Profesional (FCEN/FFyB)", "carrera", "Formación Específica", horas=300),
    # Electivas (elegir al menos 2 / 125 h)
    M("alim-37", "37", "Análisis Sensorial", "carrera", "Electivas", horas=64, oblig=False, cc=[A("alim-15"), R("alim-25")], cf=[A("alim-25")]),
    M("alim-38", "38", "Protección Ambiental e Higiene Industrial", "carrera", "Electivas", horas=64, oblig=False, cc=[R("alim-24")], cf=[A("alim-24")]),
    M("alim-39", "39", "Organización y Gerenciamiento Empresarial", "carrera", "Electivas", horas=64, oblig=False, cc=[R("alim-35")], cf=[A("alim-35")], desc="Bimestral."),
    M("alim-40", "40", "Desarrollo de Nuevos Productos", "carrera", "Electivas", horas=64, oblig=False, cc=[R("alim-27")], cf=[A("alim-27")]),
    M("alim-41", "41", "Control Microbiológico de Alimentos", "carrera", "Electivas", horas=72, oblig=False, cc=[R("alim-18")], cf=[A("alim-18")], desc="Bimestral."),
    M("alim-42", "42", "Materiales para Envases Alimentarios (FFyB)", "carrera", "Electivas", horas=63, oblig=False, cc=[A("alim-16"), A("alim-18")]),
    M("alim-43", "43", "Componentes Bioactivos en Alimentos de Origen Vegetal (FFyB)", "carrera", "Electivas", horas=40, oblig=False, cc=[A("alim-14"), A("alim-16"), R("alim-20")], cf=[A("alim-20")], desc="Bimestral."),
    M("alim-44", "44", "Especies Vegetales de Importancia en Alimentos (FFyB)", "carrera", "Electivas", horas=40, oblig=False, cc=[R("alim-26"), R("alim-34")], cf=[A("alim-26"), A("alim-34")], desc="Bimestral."),
]
plan(
    "ffyb-ciencia-tecnologia-alimentos-2018", FFYB, "FFyB",
    "Licenciatura en Ciencia y Tecnología de Alimentos", "Plan 2018 (compartida FFyB / FCEN)", alim_mats,
    anio_plan=2018,
    fuente="Res. CS 919/18 (15/08/2018, EXP-UBA 87.537/2017).",
    notas="Carrera compartida entre FFyB y FCEN. Carga horaria total: 3774 h (5 años; CBC 560 h, Formación General 1093 h, Formación Específica 2121 h incl. 125 h electivas). Se deben aprobar al menos 2 electivas (125 h).",
    req_comp={
        "optativas": {"requeridasCantidad": 2, "descripcion": "Mínimo 2 asignaturas electivas (al menos 125 h totales)."},
        "otrosRequisitos": [{"id": "alim-pse", "tipo": "practica", "nombre": "Práctica Social Educativa", "descripcion": "Requisito obligatorio para la obtención del título."}],
    },
)

# 3d. TU en Medicina Nuclear (2022)
tumn_mats = [
    M("tumn-01", "01", "Trabajo y Sociedad (70)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 64),
    M("tumn-02", "02", "Biología e Introducción a la Biología Celular (54)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 96),
    M("tumn-03", "03", "Química (05)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 96),
    M("tumn-04", "04", "Matemática", "carrera", "2° cuatrimestre", 1, 2, 42, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tumn-05", "05", "Física Aplicada", "carrera", "2° cuatrimestre", 1, 2, 49, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")], desc="Bimestral (1° bimestre)."),
    M("tumn-06", "06", "Radiofísica", "carrera", "2° cuatrimestre", 1, 2, 42, cc=[R("tumn-05")], cf=[A("tumn-05")], desc="Bimestral (2° bimestre)."),
    M("tumn-07", "07", "Anatomía", "carrera", "2° cuatrimestre", 1, 2, 70, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tumn-08", "08", "Comunicación", "carrera", "2° cuatrimestre", 1, 2, 28, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tumn-09", "09", "Instrumentación en Medicina Nuclear", "carrera", "3° cuatrimestre", 2, 1, 42, cc=[R("tumn-04"), R("tumn-06")], cf=[A("tumn-04"), A("tumn-06")], desc="Bimestral (1° bimestre)."),
    M("tumn-10", "10", "Dosimetría y Protección Radiológica I", "carrera", "3° cuatrimestre", 2, 1, 42, cc=[R("tumn-05"), R("tumn-06")], cf=[A("tumn-05"), A("tumn-06")], desc="Bimestral (1° bimestre)."),
    M("tumn-11", "11", "Laboratorio de Fuentes Abiertas", "carrera", "3° cuatrimestre", 2, 1, 35, cc=[R("tumn-09"), R("tumn-10")], cf=[A("tumn-09"), A("tumn-10")], desc="Bimestral (2° bimestre)."),
    M("tumn-12", "12", "Dosimetría y Protección Radiológica II", "carrera", "3° cuatrimestre", 2, 1, 42, cc=[R("tumn-09"), R("tumn-10")], cf=[A("tumn-09"), A("tumn-10")], desc="Bimestral (2° bimestre)."),
    M("tumn-13", "13", "Fisiología", "carrera", "3° cuatrimestre", 2, 1, 56, cc=[R("tumn-07")], cf=[A("tumn-07")]),
    M("tumn-14", "14", "Bioestadística", "carrera", "3° cuatrimestre", 2, 1, 42, cc=[R("tumn-04")], cf=[A("tumn-04")]),
    M("tumn-15", "15", "Radiofarmacia y Radiofarmacología", "carrera", "4° cuatrimestre", 2, 2, 84, cc=[R("tumn-09"), R("tumn-11"), R("tumn-12"), R("tumn-13")], cf=[A("tumn-09"), A("tumn-11"), A("tumn-12"), A("tumn-13")]),
    M("tumn-16", "16", "Instrumentación y Procedimientos Tecnológicos", "carrera", "4° cuatrimestre", 2, 2, 70, cc=[R("tumn-14"), A("tumn-05"), A("tumn-09")], cf=[A("tumn-14")]),
    M("tumn-17", "17", "Fisiopatología", "carrera", "4° cuatrimestre", 2, 2, 70, cc=[A("tumn-07"), R("tumn-13")], cf=[A("tumn-13")]),
    M("tumn-18", "18", "Primeros Auxilios", "carrera", "5° cuatrimestre", 3, 1, 28, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tumn-19", "19", "Organización y Gestión en el Ámbito Laboral", "carrera", "5° cuatrimestre", 3, 1, 42, cc=[A("tumn-08"), A("tumn-12")], desc="Bimestral (1° bimestre)."),
    M("tumn-20", "20", "Procedimientos en Medicina Nuclear I (SPECT)", "carrera", "5° cuatrimestre", 3, 1, 112, cc=[R("tumn-25"), A("tumn-11"), A("tumn-12"), R("tumn-15"), R("tumn-16"), R("tumn-17")], cf=[A("tumn-25"), A("tumn-15"), A("tumn-16"), A("tumn-17")]),
    M("tumn-21", "21", "Práctica Social Educativa", "carrera", "5° cuatrimestre", 3, 1, 42, cc=[A("tumn-08"), A("tumn-12")]),
    M("tumn-22", "22", "Elementos de Salud Pública", "carrera", "5° cuatrimestre", 3, 1, 42, cc=[R("tumn-19")], cf=[A("tumn-19")], desc="Bimestral (2° bimestre)."),
    M("tumn-23", "23", "Procedimientos en Medicina Nuclear II (PET y Terapia)", "carrera", "6° cuatrimestre", 3, 2, 84, cc=[A("tumn-15"), A("tumn-16"), A("tumn-17"), R("tumn-20")], cf=[A("tumn-20")]),
    M("tumn-24", "24", "Práctica Profesional", "carrera", "6° cuatrimestre", 3, 2, 430, cc=[R(f"tumn-{i:02d}") for i in range(18, 23)], cf=[TC(tramo="carrera", exclude=["tumn-24"], label="Final de todas las asignaturas")]),
    M("tumn-25", "25", "Inglés", "carrera", "Antes del 5° cuatrimestre", horas=56, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")], desc="Se requieren TP de Inglés aprobados antes de cursar 5° cuatrimestre."),
]
plan(
    "ffyb-tu-medicina-nuclear-2022", FFYB, "FFyB",
    "Tecnicatura Universitaria en Medicina Nuclear", "Plan 2022 (vigencia 2023)", tumn_mats,
    anio_plan=2022,
    fuente="RESCS-2022-591-E-UBA-REC / ACS-2022-357-E-UBA-SG#REC (EX-2022-06398868--UBA-DME#SSA_FFYB).",
    notas="Duración: 3 años (6 cuatrimestres). Carga horaria total oficial: 1806 h. 25 asignaturas obligatorias.",
)

# 3e. TU en Óptica y Contactología (2022)
tuoc_mats = [
    M("tuoc-01", "01", "Trabajo y Sociedad (70)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 64),
    M("tuoc-02", "02", "Matemática (51)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 96),
    M("tuoc-03", "03", "Biología e Introducción a la Biología Celular (54)", "cbc", "1° cuatrimestre (CBC)", 1, 1, 96),
    M("tuoc-04", "04", "Matemática Aplicada", "carrera", "2° cuatrimestre", 1, 2, 56, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tuoc-05", "05", "Óptica Geométrica", "carrera", "2° cuatrimestre", 1, 2, 56, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tuoc-06", "06", "Laboratorio de Calibrado I", "carrera", "2° cuatrimestre", 1, 2, 56, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tuoc-07", "07", "Química General e Inorgánica Aplicada", "carrera", "2° cuatrimestre", 1, 2, 56, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tuoc-08", "08", "Anatomía y Fisiología del Sistema Visual", "carrera", "2° cuatrimestre", 1, 2, 56, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tuoc-09", "09", "Óptica Física", "carrera", "3° cuatrimestre", 2, 1, 56, cc=[R("tuoc-04"), R("tuoc-05"), R("tuoc-06")], cf=[A("tuoc-04"), A("tuoc-05"), A("tuoc-06")], desc="Bimestral."),
    M("tuoc-10", "10", "Óptica Oftálmica I", "carrera", "3° cuatrimestre", 2, 1, 56, cc=[R("tuoc-08"), R("tuoc-09")], cf=[A("tuoc-08"), A("tuoc-09")], desc="Bimestral."),
    M("tuoc-11", "11", "Laboratorio de Calibrado II", "carrera", "3° cuatrimestre", 2, 1, 56, cc=[A("tuoc-06"), R("tuoc-05")], cf=[A("tuoc-05"), A("tuoc-07"), A("tuoc-08")]),
    M("tuoc-12", "12", "Legislación y Derechos Humanos", "carrera", "3° cuatrimestre", 2, 1, 70, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tuoc-13", "13", "Inglés", "carrera", "3° cuatrimestre", 2, 1, 42, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("tuoc-14", "14", "Óptica Oftálmica II", "carrera", "4° cuatrimestre", 2, 2, 56, cc=[A("tuoc-05"), A("tuoc-11"), R("tuoc-10")], cf=[A("tuoc-10")]),
    M("tuoc-15", "15", "Laboratorio de Calibrado III", "carrera", "4° cuatrimestre", 2, 2, 56, cc=[A("tuoc-11"), R("tuoc-09"), R("tuoc-10")], cf=[A("tuoc-09"), A("tuoc-10")]),
    M("tuoc-16", "16", "Microbiología", "carrera", "4° cuatrimestre", 2, 2, 63, cc=[A("tuoc-07"), A("tuoc-08"), R("tuoc-09"), R("tuoc-10")], cf=[A("tuoc-09"), A("tuoc-10")]),
    M("tuoc-17", "17", "Patología Ocular", "carrera", "4° cuatrimestre", 2, 2, 56, cc=[A("tuoc-08"), R("tuoc-09"), R("tuoc-10")], cf=[A("tuoc-09"), A("tuoc-10")]),
    M("tuoc-18", "18", "Contactología I", "carrera", "5° cuatrimestre", 3, 1, 84, cc=[A("tuoc-10"), A("tuoc-15"), R("tuoc-14"), R("tuoc-16"), R("tuoc-17")], cf=[A("tuoc-13"), A("tuoc-14"), A("tuoc-16"), A("tuoc-17")]),
    M("tuoc-19", "19", "Laboratorio de Calibrado IV", "carrera", "5° cuatrimestre", 3, 1, 56, cc=[A("tuoc-10"), A("tuoc-15"), R("tuoc-14")], cf=[A("tuoc-14")]),
    M("tuoc-20", "20", "Farmacología Aplicada", "carrera", "5° cuatrimestre", 3, 1, 42, cc=[A("tuoc-07"), A("tuoc-10"), A("tuoc-13"), R("tuoc-14"), R("tuoc-16"), R("tuoc-17")], cf=[A("tuoc-14"), A("tuoc-16"), A("tuoc-17")]),
    M("tuoc-21", "21", "Prótesis Oculares", "carrera", "5° cuatrimestre", 3, 1, 56, cc=[A("tuoc-10"), A("tuoc-12"), A("tuoc-13"), A("tuoc-15"), R("tuoc-14"), R("tuoc-16"), R("tuoc-17")], cf=[A("tuoc-14"), A("tuoc-16"), A("tuoc-17")]),
    M("tuoc-22", "22", "Práctica Social Educativa", "carrera", "5° cuatrimestre", 3, 1, 50, cc=[A("tuoc-09"), A("tuoc-10"), A("tuoc-12"), A("tuoc-15"), R("tuoc-14"), R("tuoc-16"), R("tuoc-17")], cf=[A("tuoc-14"), A("tuoc-16"), A("tuoc-17")]),
    M("tuoc-23", "23", "Contactología II", "carrera", "6° cuatrimestre", 3, 2, 84, cc=[A("tuoc-14"), A("tuoc-19"), R("tuoc-18"), R("tuoc-20"), R("tuoc-21")], cf=[A("tuoc-18"), A("tuoc-20"), A("tuoc-21")]),
    M("tuoc-24", "24", "Práctica Profesional", "carrera", "6° cuatrimestre", 3, 2, 300, cc=[R(f"tuoc-{i:02d}") for i in range(18, 23)], cf=[TC(tramo="carrera", exclude=["tuoc-24"], label="Final de todas las asignaturas")]),
]
plan(
    "ffyb-tu-optica-contactologia-2022", FFYB, "FFyB",
    "Tecnicatura Universitaria en Óptica y Contactología", "Plan 2022 (vigencia 2023)", tuoc_mats,
    anio_plan=2022,
    fuente="RESCS-2022-591-E-UBA-REC / ACS-2022-356-E-UBA-SG#REC (EX-2022-06398914--UBA-DME#SSA_FFYB).",
    notas="Duración: 3 años (6 cuatrimestres). Carga horaria total: 1719 h. 24 asignaturas obligatorias.",
)

# 3f. TU en Gestión Integral de Bioterio (compartida FFyB / FCV)
biot_mats = [
    M("biot-01", "01", "Anatomía", "carrera", "1° cuatrimestre", 1, 1),
    M("biot-02", "02", "Histología", "carrera", "1° cuatrimestre", 1, 1),
    M("biot-03", "03", "Física", "carrera", "1° cuatrimestre", 1, 1),
    M("biot-04", "04", "Informática y Bioestadística", "carrera", "1° cuatrimestre", 1, 1),
    M("biot-05", "05", "Técnica de Bioterio I", "carrera", "1° cuatrimestre", 1, 1),
    M("biot-06", "06", "Fisiología", "carrera", "2° cuatrimestre", 1, 2),
    M("biot-07", "07", "Microbiología", "carrera", "2° cuatrimestre", 1, 2),
    M("biot-08", "08", "Parasitología", "carrera", "2° cuatrimestre", 1, 2),
    M("biot-09", "09", "Higiene", "carrera", "2° cuatrimestre", 1, 2),
    M("biot-10", "10", "Genética", "carrera", "2° cuatrimestre", 1, 2),
    M("biot-11", "11", "Técnica de Bioterio II", "carrera", "2° cuatrimestre", 1, 2),
    M("biot-12", "12", "Principios de Nutrición", "carrera", "3° cuatrimestre", 2, 1),
    M("biot-13", "13", "Toxicología", "carrera", "3° cuatrimestre", 2, 1),
    M("biot-14", "14", "Legislación y Ética", "carrera", "3° cuatrimestre", 2, 1),
    M("biot-15", "15", "Epidemiología", "carrera", "3° cuatrimestre", 2, 1),
    M("biot-16", "16", "Técnica de Bioterio III", "carrera", "3° cuatrimestre", 2, 1),
    M("biot-17", "17", "Farmacología", "carrera", "4° cuatrimestre", 2, 2),
    M("biot-18", "18", "Técnicas de Laboratorio", "carrera", "4° cuatrimestre", 2, 2),
    M("biot-19", "19", "Patología", "carrera", "4° cuatrimestre", 2, 2),
    M("biot-20", "20", "Técnica de Bioterio IV", "carrera", "4° cuatrimestre", 2, 2),
    M("biot-21", "21", "Cirugía Experimental", "carrera", "5° cuatrimestre", 3, 1),
    M("biot-22", "22", "Etología", "carrera", "5° cuatrimestre", 3, 1),
    M("biot-23", "23", "Técnica de Bioterio V", "carrera", "5° cuatrimestre", 3, 1),
]
plan(
    "ffyb-tu-gestion-integral-bioterio", FFYB, "FFyB",
    "Tecnicatura Universitaria en Gestión Integral de Bioterio", "Plan vigente (Res. CS 7438/13)", biot_mats,
    anio_plan=2013,
    fuente="Folleto oficial FFyB (bioterio_plan.pdf); Res. CS 7438/13 y modificatoria Res. CS 6451/17 (compartida FFyB / FCV).",
    notas="El folleto oficial publicado por FFyB lista únicamente las 23 asignaturas del ciclo técnico (5 cuatrimestres) sin detallar cargas horarias ni correlatividades.",
)

# =====================================================================
# 4. FMED PLANS (17)
# =====================================================================
FMED = "Facultad de Medicina"

# 4a. Medicina Plan '24
med_mats = [
    M("med24-cbc1", "CBC1", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC", 1),
    M("med24-cbc2", "CBC2", "Introducción al Pensamiento Científico", "cbc", "CBC", 1),
    M("med24-cbc3", "CBC3", "Química", "cbc", "CBC", 1),
    M("med24-cbc4", "CBC4", "Física e Introducción a la Biofísica", "cbc", "CBC", 1),
    M("med24-cbc5", "CBC5", "Biología e Introducción a la Biología Celular", "cbc", "CBC", 1),
    M("med24-cbc6", "CBC6", "Matemática", "cbc", "CBC", 1),
    # Ciclo Biomédico
    M("med24-b1", "B01", "Anatomía", "carrera", "Ciclo Biomédico", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("med24-b2", "B02", "Histología", "carrera", "Ciclo Biomédico", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("med24-b3", "B03", "Embriología", "carrera", "Ciclo Biomédico", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("med24-b4", "B04", "Biología Molecular y Genética", "carrera", "Ciclo Biomédico", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("med24-b5", "B05", "Fisiología y Biofísica", "carrera", "Ciclo Biomédico", cc=[A("med24-b1"), A("med24-b2"), R("med24-b3"), R("med24-b4")], cf=[A("med24-b3"), A("med24-b4")]),
    M("med24-b6", "B06", "Bioquímica", "carrera", "Ciclo Biomédico", cc=[A("med24-b1"), A("med24-b2"), R("med24-b3"), R("med24-b4")], cf=[A("med24-b3"), A("med24-b4")]),
    M("med24-b7", "B07", "Inmunología Humana", "carrera", "Ciclo Biomédico", cc=[A("med24-b1"), A("med24-b2"), R("med24-b3"), R("med24-b4")], cf=[A("med24-b3"), A("med24-b4")]),
    M("med24-b8", "B08", "Microbiología y Parasitología", "carrera", "Ciclo Biomédico", cc=[R("med24-b7"), R("med24-b6")], cf=[A("med24-b7"), A("med24-b6")]),
    # Transversales
    M("med24-t1", "T01", "Salud Mental", "carrera", "Asignaturas Transversales", cc=[TC(tramo="cbc", label="CBC aprobado")], desc="Cursable en Ciclo Biomédico o Clínico."),
    M("med24-t2", "T02", "Salud Pública", "carrera", "Asignaturas Transversales", cc=[TC(tramo="cbc", label="CBC aprobado")], desc="Cursable en Ciclo Biomédico o Clínico."),
    M("med24-t3", "T03", "Bioética", "carrera", "Asignaturas Transversales", cc=[TC(tramo="cbc", label="CBC aprobado")], desc="Cursable en Ciclo Biomédico o Clínico."),
    M("med24-t4", "T04", "Curso de Inglés para Ciencias de la Salud", "carrera", "Asignaturas Transversales", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    # Ciclo Clínico
    M("med24-c1", "C01", "Medicina I", "carrera", "Ciclo Clínico", cc=[TC(ciclo="Ciclo Biomédico", cond="aprobada", label="Ciclo Biomédico aprobado")]),
    M("med24-c2", "C02", "Patología", "carrera", "Ciclo Clínico", cc=[TC(ciclo="Ciclo Biomédico", cond="aprobada", label="Ciclo Biomédico aprobado")]),
    M("med24-c3", "C03", "Farmacología I", "carrera", "Ciclo Clínico", cc=[TC(ciclo="Ciclo Biomédico", cond="aprobada", label="Ciclo Biomédico aprobado")]),
    M("med24-c4", "C04", "Farmacología II", "carrera", "Ciclo Clínico", cc=[R("med24-c1"), A("med24-c3")], cf=[A("med24-c1")]),
    M("med24-c5", "C05", "Psiquiatría", "carrera", "Ciclo Clínico", cc=[A("med24-c1"), A("med24-c2"), A("med24-t1")]),
    M("med24-c6", "C06", "Medicina Legal y Deontología Médica", "carrera", "Ciclo Clínico", cc=[A("med24-c1"), A("med24-c2")], cf=[A("med24-c3")]),
]
for idx, nom in enumerate([
    "Medicina II", "Diagnóstico por Imágenes", "Nutrición", "Dermatología", "Infectología",
    "Neumonología", "Neurología", "Cirugía General", "Urología", "Traumatología y Ortopedia",
    "Oftalmología", "Otorrinolaringología", "Neurocirugía", "Obstetricia", "Ginecología",
    "Pediatría", "Toxicología"
], start=7):
    med_mats.append(M(f"med24-c{idx}", f"C{idx:02d}", nom, "carrera", "Ciclo Clínico", cc=[A("med24-c1"), A("med24-c2")]))
med_mats.append(M("med24-pfo", "PFO", "Práctica Final Obligatoria (PFO)", "carrera", "Práctica Final Obligatoria",
                  cc=[TC(ciclo="Ciclo Clínico", cond="aprobada", label="Ciclo Clínico aprobado")]))
plan(
    "fmed-medicina-2024", FMED, "FMED", "Medicina", "Plan 2024 (RESCS-2023-1217-UBA-REC)", med_mats,
    anio_plan=2024,
    fuente="RESCS-2023-1217-UBA-REC; infografía oficial FMED Plan de Estudios Medicina '24.",
    notas="Estructura: CBC (6), Ciclo Biomédico (8), Transversales (4), Ciclo Clínico (23) y Práctica Final Obligatoria (PFO). Sin cargas horarias detalladas en la infografía oficial.",
)

# 4b. Enfermería Universitaria (074)
enf74_1 = ["enf74-601a", "enf74-601b", "enf74-602", "enf74-603", "enf74-604", "enf74-605", "enf74-606", "enf74-607", "enf74-608", "enf74-609", "enf74-610"]
enf74_mats = [
    M("enf74-cbc1", "CBC1", "Introducción al Pensamiento Científico (IPC)", "cbc", "CBC (Requisito de ingreso)", 1),
    M("enf74-cbc2", "CBC2", "Introducción al Conocimiento de la Sociedad y el Estado (ICSE)", "cbc", "CBC (Requisito de ingreso)", 1),
    # 1° Año
    M("enf74-601a", "601-A", "Anatomofisiología · Módulo de Anatomía", "carrera", "1° año · 1° cuatrimestre", 1, 1, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")], desc="Se puede rendir libre (ambos módulos juntos) o promocionar."),
    M("enf74-602", "602", "Química Biológica", "carrera", "1° año · 1° cuatrimestre", 1, 1, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")], desc="Se puede rendir libre o promocionar."),
    M("enf74-603", "603", "Física Biológica", "carrera", "1° año · 1° cuatrimestre", 1, 1, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")], desc="Se puede rendir libre o promocionar."),
    M("enf74-604", "604", "Introducción a la Enfermería en Salud Pública", "carrera", "1° año · 1° cuatrimestre", 1, 1, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")], desc="Se puede rendir libre o promocionar."),
    M("enf74-605", "605", "Introducción a las Ciencias Psicosociales", "carrera", "1° año · 1° cuatrimestre", 1, 1, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")], desc="Se puede rendir libre o promocionar."),
    M("enf74-609", "609", "Nutrición", "carrera", "1° año · 1° cuatrimestre", 1, 1, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")], desc="Se puede rendir libre o promocionar."),
    M("enf74-601b", "601-F", "Anatomofisiología · Módulo de Fisiología", "carrera", "1° año · 2° cuatrimestre", 1, 2, cc=[R("enf74-601a")], desc="Requiere regular/promocionado Módulo de Anatomía. Se puede rendir libre (ambos módulos juntos) o promocionar."),
    M("enf74-606", "606", "Enfermería Médica I", "carrera", "1° año · 2° cuatrimestre", 1, 2, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")]),
    M("enf74-607", "607", "Deontología I", "carrera", "1° año · 2° cuatrimestre", 1, 2, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")], desc="Se puede rendir libre o promocionar."),
    M("enf74-608", "608", "Microbiología y Parasitología", "carrera", "1° año · 2° cuatrimestre", 1, 2, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")], desc="Se puede rendir libre o promocionar."),
    M("enf74-610", "610", "Enfermería en Salud Pública I", "carrera", "1° año · 2° cuatrimestre", 1, 2, cc=[TC(tramo="cbc", label="IPC e ICSE aprobadas")], cf=[A("enf74-604")]),
    # 2° Año
    M("enf74-623", "623", "Enfermería en Salud Mental", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[R("enf74-610"), R("enf74-606"), A("enf74-601a"), A("enf74-601b"), A("enf74-604"), A("enf74-605"), A("enf74-608"), A("enf74-609")]),
    M("enf74-624", "624", "Enfermería en Salud Pública II", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[R("enf74-610"), R("enf74-606"), A("enf74-601a"), A("enf74-601b"), A("enf74-604"), A("enf74-605"), A("enf74-608"), A("enf74-609")]),
    M("enf74-625", "625", "Enfermería Médica II", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[R("enf74-610"), R("enf74-606"), A("enf74-601a"), A("enf74-601b"), A("enf74-604"), A("enf74-605"), A("enf74-608"), A("enf74-609")]),
    M("enf74-627", "627", "Dietoterapia", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[R("enf74-610"), R("enf74-606"), A("enf74-601a"), A("enf74-601b"), A("enf74-604"), A("enf74-605"), A("enf74-608"), A("enf74-609")], desc="Se puede rendir libre o promocionar."),
    M("enf74-621", "621", "Enfermería en Salud Materno Infantil", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R("enf74-610"), R("enf74-606"), A("enf74-601a"), A("enf74-601b"), A("enf74-604"), A("enf74-605"), A("enf74-608"), A("enf74-609")]),
    M("enf74-626", "626", "Enfermería Quirúrgica", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R("enf74-610"), R("enf74-606"), R("enf74-625"), A("enf74-601a"), A("enf74-601b"), A("enf74-604"), A("enf74-605"), A("enf74-608"), A("enf74-609")]),
    M("enf74-622", "622", "Psicología Evolutiva", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R("enf74-610"), R("enf74-606"), A("enf74-601a"), A("enf74-601b"), A("enf74-604"), A("enf74-605"), A("enf74-608"), A("enf74-609")], desc="Se puede rendir libre o promocionar."),
    # 3° Año
    M("enf74-641", "641", "Enfermería Psiquiátrica", "carrera", "3° año", 3, 1, cc=[A(i) for i in enf74_1] + [A("enf74-622"), A("enf74-627"), R("enf74-621"), R("enf74-623"), R("enf74-625"), R("enf74-626")]),
    M("enf74-642", "642", "Deontología II", "carrera", "3° año", 3, 1, cc=[A(i) for i in enf74_1] + [A("enf74-622"), A("enf74-627"), R("enf74-621"), R("enf74-623"), R("enf74-625"), R("enf74-626")], desc="Se puede rendir libre o promocionar."),
    M("enf74-643", "643", "Enfermería Obstétrica", "carrera", "3° año", 3, 1, cc=[A(i) for i in enf74_1] + [A("enf74-622"), A("enf74-627"), R("enf74-621"), R("enf74-623"), R("enf74-625"), R("enf74-626")]),
    M("enf74-644", "644", "Enfermería Pediátrica", "carrera", "3° año", 3, 1, cc=[A(i) for i in enf74_1] + [A("enf74-622"), A("enf74-627"), R("enf74-621"), R("enf74-623"), R("enf74-625"), R("enf74-626")]),
    M("enf74-645", "645", "Introducción a la Administración en Enfermería", "carrera", "3° año", 3, 1, cc=[A(i) for i in enf74_1] + [A("enf74-622"), A("enf74-627"), R("enf74-621"), R("enf74-623"), R("enf74-625"), R("enf74-626")]),
]
plan("fmed-enfermeria-universitaria", FMED, "FMED", "Enfermería Universitaria", "Plan 074", enf74_mats,
     fuente="Infografías oficiales FMED – Escuela de Enfermería (Plan 074).",
     notas="Duración: 2 años y medio. Para ingresar se requieren aprobadas IPC e ICSE (CBC). Anatomofisiología (601) se cursa en dos módulos (Anatomía en 1°C y Fisiología en 2°C).")

# 4c. Licenciatura en Enfermería (075)
enf75_mats = [
    M("enf75-681", "681", "Didáctica en Enfermería", "carrera", "1° año · 1° cuatrimestre", 1, 1),
    M("enf75-682", "682", "Bioestadística", "carrera", "1° año · 1° cuatrimestre", 1, 1),
    M("enf75-683", "683", "Investigación I", "carrera", "1° año · 1° cuatrimestre", 1, 1),
    M("enf75-691", "691", "Dinámica de Grupos", "carrera", "1° año · 2° cuatrimestre", 1, 2),
    M("enf75-692", "692", "Enfermería Avanzada", "carrera", "1° año · 2° cuatrimestre", 1, 2),
    M("enf75-693", "693", "Seminario", "carrera", "1° año · 2° cuatrimestre", 1, 2),
    M("enf75-694", "694", "Administración en Enfermería", "carrera", "2° año · 1° cuatrimestre", 2, 1),
    M("enf75-695", "695", "Enfermería en Salud Pública III", "carrera", "2° año · 1° cuatrimestre", 2, 1),
    M("enf75-696", "696", "Investigación II", "carrera", "2° año · 1° cuatrimestre", 2, 1),
]
plan("fmed-lic-enfermeria", FMED, "FMED", "Licenciatura en Enfermería", "Plan 075", enf75_mats,
     fuente="Infografía oficial FMED – Escuela de Enfermería (Plan 075).",
     notas="Duración: 1 año y medio. Requisito de ingreso: IPC, ICSE y 4 materias CBC a elección de: Química, Psicología, Sociología, Antropología, Economía, Ciencias Políticas, Filosofía, Semiología, Matemática, Biofísica, Biología Celular.",
     req_comp={"otrosRequisitos": [{"id": "enf75-tesis", "tipo": "tesis", "nombre": "Trabajo Científico", "descripcion": "Defensa de la tesis una vez culminado el plan de estudios."}]})

# 4d. Licenciatura en Enfermería – CCC (076)
e76_14 = [f"enf76-{c}" for c in ("650", "651", "652", "653")]
e76_111 = e76_14 + [f"enf76-{c}" for c in ("657", "658", "654", "656", "655", "659", "660")]
enf76_mats = [
    M("enf76-650", "650", "Sociología", "carrera", "1° año · 1° cuatrimestre", 1, 1),
    M("enf76-651", "651", "Antropología", "carrera", "1° año · 1° cuatrimestre", 1, 1),
    M("enf76-652", "652", "Psicología", "carrera", "1° año · 1° cuatrimestre", 1, 1),
    M("enf76-653", "653", "Filosofía", "carrera", "1° año · 1° cuatrimestre", 1, 1),
    M("enf76-657", "657", "Metodología de la Enseñanza", "carrera", "1° año · 2° cuatrimestre", 1, 2, cc=[R(i) for i in e76_14], cf=[A(i) for i in e76_14]),
    M("enf76-658", "658", "Bioestadística", "carrera", "1° año · 2° cuatrimestre", 1, 2, cc=[R(i) for i in e76_14], cf=[A(i) for i in e76_14]),
    M("enf76-654", "654", "Investigación en Enfermería", "carrera", "1° año · 2° cuatrimestre", 1, 2, cc=[R(i) for i in e76_14], cf=[A(i) for i in e76_14]),
    M("enf76-656", "656", "Liderazgo y Dinámica de Grupos", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[R(i) for i in e76_14], cf=[A(i) for i in e76_14]),
    M("enf76-655", "655", "Enfermería en Cuidados Críticos", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[R(i) for i in e76_14], cf=[A(i) for i in e76_14]),
    M("enf76-659", "659", "Ética y Socialización Profesional", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[R(i) for i in e76_14], cf=[A(i) for i in e76_14]),
    M("enf76-660", "660", "Práctica Integrada", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[R(i) for i in e76_14], cf=[A(i) for i in e76_14]),
    M("enf76-661", "661", "Gestión en Enfermería", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R(i) for i in e76_111], cf=[A(i) for i in e76_111]),
    M("enf76-662", "662", "Seminario en Salud Pública", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R(i) for i in e76_111], cf=[A(i) for i in e76_111]),
    M("enf76-663", "663", "Inglés Técnico", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R(i) for i in e76_111], cf=[A(i) for i in e76_111]),
    M("enf76-664", "664", "Informática", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R(i) for i in e76_111], cf=[A(i) for i in e76_111]),
    M("enf76-665", "665", "Taller de Investigación", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R(i) for i in e76_111], cf=[A(i) for i in e76_111]),
]
plan("fmed-lic-enfermeria-ccc", FMED, "FMED", "Licenciatura en Enfermería (CCC)", "Plan 076 (Ciclo de Complementación Curricular)", enf76_mats,
     fuente="Infografías oficiales FMED – Escuela de Enfermería (Plan 076 CCC).",
     notas="Duración: 2 años.",
     req_comp={"otrosRequisitos": [{"id": "enf76-tesis", "tipo": "tesis", "nombre": "Trabajo Científico", "descripcion": "Defensa del trabajo científico para la obtención del título de grado."}]})

# 4e. Licenciatura en Fonoaudiología
fono_mats = [
    M("fono-01", "01", "Sociedad y Estado", "cbc", "1° año (CBC)", 1),
    M("fono-02", "02", "Pensamiento Científico", "cbc", "1° año (CBC)", 1),
    M("fono-03", "03", "Física", "cbc", "1° año (CBC)", 1),
    M("fono-04", "04", "Biología", "cbc", "1° año (CBC)", 1),
    M("fono-05", "05", "Química", "cbc", "1° año (CBC)", 1),
    M("fono-06", "06", "Matemática", "cbc", "1° año (CBC)", 1),
    # 2° Año 1C
    M("fono-07", "07", "Introducción a la Fonoaudiología", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[TC(tramo="cbc", label="CBC completo")]),
    M("fono-08", "08", "Anatomía", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[TC(tramo="cbc", label="CBC completo")]),
    M("fono-09", "09", "Biología Celular, Histología, Embriología y Genética", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[TC(tramo="cbc", label="CBC completo")]),
    M("fono-10", "10", "Física Acústica", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[TC(tramo="cbc", label="CBC completo")]),
    M("fono-11", "11", "Lingüística I", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[TC(tramo="cbc", label="CBC completo")]),
    M("fono-12", "12", "Psicología I", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[TC(tramo="cbc", label="CBC completo")]),
    # 2° Año 2C
    M("fono-13", "13", "Fisiología", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R("fono-08"), R("fono-09")], cf=[A("fono-08"), A("fono-09"), A("fono-10")]),
    M("fono-14", "14", "Neurología y Neurofisiología", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R("fono-08"), R("fono-09")], cf=[A("fono-08"), A("fono-09"), A("fono-13")]),
    M("fono-15", "15", "Fisiopatología y Clínica de la Voz", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R("fono-07"), R("fono-08"), R("fono-09"), R("fono-10")], cf=[A("fono-07"), A("fono-08"), A("fono-09"), A("fono-10"), A("fono-13")]),
    M("fono-16", "16", "Fisiopatología y Clínica de la Audición", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R("fono-07"), R("fono-08"), R("fono-09"), R("fono-10")], cf=[A("fono-07"), A("fono-08"), A("fono-09"), A("fono-10"), A("fono-13")]),
    M("fono-17", "17", "Lingüística II", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R("fono-11")], cf=[A("fono-11")]),
    M("fono-18", "18", "Psicología II", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[R("fono-07"), R("fono-12")], cf=[A("fono-07"), A("fono-12")]),
    # 3° Año Anuales
    M("fono-19", "19", "Adquisición de la Lengua Materna y el Lenguaje", "carrera", "3° año · anual", 3, desc="Anual.", cc=[R("fono-13"), R("fono-14"), R("fono-17"), A("fono-07"), A("fono-08")], cf=[A("fono-14"), A("fono-17")]),
    M("fono-20", "20", "Audiología Funcional", "carrera", "3° año · anual", 3, desc="Anual.", cc=[R("fono-13"), R("fono-14"), R("fono-16"), A("fono-08"), A("fono-09"), A("fono-10")], cf=[A("fono-13"), A("fono-14"), A("fono-16")]),
    # 3° Año 1C
    M("fono-21", "21", "Neurodesarrollo", "carrera", "3° año · 1° cuatrimestre", 3, 1, cc=[R("fono-13"), R("fono-14"), A("fono-08"), A("fono-09")], cf=[A("fono-13"), A("fono-14")]),
    M("fono-22", "22", "Psicología III", "carrera", "3° año · 1° cuatrimestre", 3, 1, cc=[R("fono-18"), A("fono-12")], cf=[A("fono-18")]),
    M("fono-23", "23", "Metodología de la Investigación y Estadística I", "carrera", "3° año · 1° cuatrimestre", 3, 1, cc=[R("fono-12"), A("fono-07")], cf=[A("fono-12")]),
    # 3° Año 2C
    M("fono-24", "24", "Psicomotricidad y Fonoaudiología", "carrera", "3° año · 2° cuatrimestre", 3, 2, cc=[R("fono-21"), A("fono-18")], cf=[A("fono-18"), A("fono-21")]),
    M("fono-25", "25", "Educación Vocal", "carrera", "3° año · 2° cuatrimestre", 3, 2, cc=[R("fono-15"), R("fono-16"), R("fono-18"), A("fono-11")], cf=[A("fono-15"), A("fono-16"), A("fono-18")]),
    M("fono-26", "26", "Epistemología Genética", "carrera", "3° año · 2° cuatrimestre", 3, 2, cc=[R("fono-21"), R("fono-22")], cf=[A("fono-18")]),
    M("fono-27", "27", "Seminario 3er. Año", "carrera", "3° año · 2° cuatrimestre", 3, 2, desc="Requiere cursar 2 materias de 3° año."),
    # 4° Año Anual
    M("fono-28", "28", "Terapéutica Vocal", "carrera", "4° año · anual", 4, desc="Anual.", cc=[R("fono-24"), R("fono-25"), A("fono-22")], cf=[A("fono-24"), A("fono-25")]),
    # 4° Año 1C
    M("fono-29", "29", "Atención Primaria de la Salud", "carrera", "4° año · 1° cuatrimestre", 4, 1, cc=[R("fono-21"), R("fono-23"), A("fono-07"), A("fono-15"), A("fono-16")], cf=[A("fono-21"), A("fono-23")]),
    M("fono-30", "30", "Patología del Lenguaje I", "carrera", "4° año · 1° cuatrimestre", 4, 1, cc=[R("fono-19"), R("fono-21"), R("fono-24"), A("fono-15"), A("fono-16")], cf=[A("fono-19"), A("fono-21"), A("fono-24")]),
    M("fono-31", "31", "Audiología y Equilibrio", "carrera", "4° año · 1° cuatrimestre", 4, 1, cc=[R("fono-20"), R("fono-24"), A("fono-21")], cf=[A("fono-20"), A("fono-24")]),
    M("fono-32", "32", "Audiología Infantil", "carrera", "4° año · 1° cuatrimestre", 4, 1, cc=[R("fono-20"), R("fono-24"), R("fono-25"), R("fono-26"), A("fono-21"), A("fono-22")], cf=[A("fono-20"), A("fono-24"), A("fono-25"), A("fono-26")]),
    # 4° Año 2C
    M("fono-33", "33", "Metodología de la Investigación y Estadística II", "carrera", "4° año · 2° cuatrimestre", 4, 2, cc=[R("fono-25"), R("fono-29"), A("fono-23")], cf=[R("fono-30"), A("fono-25"), A("fono-29")]),
    M("fono-34", "34", "Terapéutica del Lenguaje I", "carrera", "4° año · 2° cuatrimestre", 4, 2, cc=[R("fono-30"), R("fono-32"), A("fono-19"), A("fono-20"), A("fono-23")], cf=[A("fono-30"), A("fono-32")]),
    M("fono-35", "35", "Terapéutica Audiológica", "carrera", "4° año · 2° cuatrimestre", 4, 2, cc=[R("fono-29"), R("fono-31"), R("fono-32"), A("fono-23"), A("fono-24")], cf=[A("fono-29"), A("fono-31"), A("fono-32")]),
    M("fono-36", "36", "Seminario 4to. Año", "carrera", "4° año · 2° cuatrimestre", 4, 2, desc="Requiere cursar 2 materias de 4° año."),
    # 5° Año 1C
    M("fono-37", "37", "Deontología y Ejercicio Profesional", "carrera", "5° año · 1° cuatrimestre", 5, 1, cc=[R("fono-28"), R("fono-33"), R("fono-34"), R("fono-35"), A("fono-22"), A("fono-29")], cf=[A("fono-28"), A("fono-33"), A("fono-34"), A("fono-35")]),
    M("fono-38", "38", "Sanitarismo", "carrera", "5° año · 1° cuatrimestre", 5, 1, cc=[R("fono-28"), R("fono-33"), R("fono-34"), R("fono-35"), A("fono-22"), A("fono-29")], cf=[A("fono-28"), A("fono-33"), A("fono-34"), A("fono-35")]),
    M("fono-39", "39", "Bioinformática y Rehabilitación Computacional", "carrera", "5° año · 1° cuatrimestre", 5, 1, cc=[R("fono-28"), R("fono-33"), R("fono-34"), R("fono-35"), A("fono-24"), A("fono-26"), A("fono-30")], cf=[A("fono-28"), A("fono-33"), A("fono-34"), A("fono-35")]),
    M("fono-40", "40", "Odontoestomatología y Fonoaudiología", "carrera", "5° año · 1° cuatrimestre", 5, 1, cc=[R("fono-28"), R("fono-30"), R("fono-34"), R("fono-35"), A("fono-25")], cf=[A("fono-28"), A("fono-30"), A("fono-34"), A("fono-35")]),
    M("fono-41", "41", "Patología del Lenguaje II", "carrera", "5° año · 1° cuatrimestre", 5, 1, cc=[R("fono-28"), R("fono-34"), R("fono-35"), A("fono-30"), A("fono-31")], cf=[A("fono-28"), A("fono-34"), A("fono-35")]),
    M("fono-42", "42", "Seminario 5to. Año", "carrera", "5° año · 1° cuatrimestre", 5, 1, cc=[R("fono-28"), R("fono-33"), R("fono-34"), R("fono-35")], cf=[A("fono-28"), A("fono-33"), A("fono-34"), A("fono-35")]),
    # 5° Año 2C
    M("fono-43", "43", "Fonoaudiología Preventiva", "carrera", "5° año · 2° cuatrimestre", 5, 2, cc=[R("fono-37"), R("fono-38"), R("fono-40"), A("fono-29")], cf=[A("fono-37"), A("fono-38"), A("fono-40")]),
    M("fono-44", "44", "Terapéutica del Lenguaje II", "carrera", "5° año · 2° cuatrimestre", 5, 2, cc=[R("fono-33"), R("fono-39"), R("fono-41"), A("fono-28"), A("fono-24")], cf=[A("fono-33"), A("fono-39"), A("fono-41")]),
    M("fono-45", "45", "Capacitación Práctica Asistencial Hospitalaria", "carrera", "5° año · 2° cuatrimestre", 5, 2, cc=[R("fono-37"), R("fono-38"), R("fono-39"), R("fono-40"), R("fono-41"), A("fono-28"), A("fono-33"), A("fono-34"), A("fono-35")]),
    # Optativa
    M("fono-46", "46", "Idioma", "carrera", "Optativa · anual", oblig=False, desc="Asignatura optativa anual."),
]
plan("fmed-fonoaudiologia", FMED, "FMED", "Licenciatura en Fonoaudiología", "Plan vigente", fono_mats,
     fuente="Cuadro oficial de correlatividades FMED – Licenciatura en Fonoaudiología.")

# 4f. Licenciatura en Kinesiología y Fisiatría
k2 = ["kine-21", "kine-22", "kine-23", "kine-24", "kine-25", "kine-26"]
k3 = ["kine-31", "kine-32", "kine-33", "kine-34", "kine-35", "kine-36"]
k4 = ["kine-41", "kine-42", "kine-43", "kine-44", "kine-45", "kine-46", "kine-47"]
kine_mats = [
    M("kine-cbc1", "CBC1", "Química", "cbc", "1° año (CBC)", 1),
    M("kine-cbc2", "CBC2", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "1° año (CBC)", 1),
    M("kine-cbc3", "CBC3", "Introducción al Pensamiento Científico", "cbc", "1° año (CBC)", 1),
    M("kine-cbc4", "CBC4", "Matemática", "cbc", "1° año (CBC)", 1),
    M("kine-cbc5", "CBC5", "Física e Introducción a la Biofísica", "cbc", "1° año (CBC)", 1),
    M("kine-cbc6", "CBC6", "Biología e Introducción a la Biología Celular", "cbc", "1° año (CBC)", 1),
    # 2° Año
    M("kine-21", "201", "Anatomía", "carrera", "2° año", 2, horas=180, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("kine-22", "202", "Biofísica", "carrera", "2° año", 2, horas=120, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("kine-23", "203", "Biología Celular, Histología, Embriología y Genética", "carrera", "2° año", 2, horas=180, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("kine-24", "204", "Fisiología", "carrera", "2° año", 2, horas=180, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("kine-25", "205", "Módulo de Introducción a la Kinesiología y Fisiatría", "carrera", "2° año", 2, horas=30, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("kine-26", "206", "Psicología Médica", "carrera", "2° año", 2, horas=75, cc=[TC(tramo="cbc", label="CBC aprobado")]),
    # 3° Año
    M("kine-31", "301", "Biomecánica y Anatomía Funcional", "carrera", "3° año", 3, horas=120, cc=[A("kine-21"), A("kine-22"), A("kine-24"), A("kine-25"), R("kine-23")]),
    M("kine-32", "302", "Técnicas Kinésicas I", "carrera", "3° año", 3, horas=180, cc=[A("kine-21"), A("kine-24"), A("kine-25"), R("kine-23"), R("kine-22")]),
    M("kine-33", "303", "Semiología / Semiopatología Médica", "carrera", "3° año", 3, horas=180, cc=[A("kine-21"), A("kine-24"), A("kine-25"), A("kine-23"), R("kine-26")]),
    M("kine-34", "304", "Evaluaciones Kinefisiátricas", "carrera", "3° año", 3, horas=75, cc=[A("kine-21"), A("kine-24"), A("kine-25"), R("kine-23"), R("kine-22")]),
    M("kine-35", "305", "Fisioterapia I", "carrera", "3° año", 3, horas=75, cc=[A("kine-21"), A("kine-24"), A("kine-22"), A("kine-25"), R("kine-23")]),
    M("kine-36", "306", "Química Biológica", "carrera", "3° año", 3, horas=75, cc=[A("kine-24"), A("kine-25"), R("kine-23")]),
    # 4° Año
    M("kine-41", "401", "Semiopatología Quirúrgica", "carrera", "4° año", 4, horas=180, cc=[A(i) for i in k2] + [A("kine-31"), R("kine-33"), R("kine-34")]),
    M("kine-42", "402", "Técnicas Kinésicas II", "carrera", "4° año", 4, horas=180, cc=[A(i) for i in k2] + [A("kine-31"), R("kine-32"), R("kine-33"), R("kine-34")]),
    M("kine-43", "403", "Farmacología", "carrera", "4° año", 4, horas=75, cc=[A(i) for i in k2] + [A("kine-36"), R("kine-33")]),
    M("kine-44", "404", "Fisioterapia II y Climatoterapia", "carrera", "4° año", 4, horas=75, cc=[A(i) for i in k2] + [A("kine-35"), A("kine-33"), R("kine-36")]),
    M("kine-45", "405", "Kinefilaxia", "carrera", "4° año", 4, horas=90, cc=[A(i) for i in k2] + [A("kine-31"), A("kine-34"), R("kine-32")]),
    M("kine-46", "406", "Metodología de la Investigación Científica", "carrera", "4° año", 4, horas=30, cc=[A(i) for i in k2] + [A("kine-31"), A("kine-33"), A("kine-32"), R("kine-36")]),
    M("kine-47", "407", "Módulo de Atención Primaria", "carrera", "4° año", 4, horas=75, cc=[A(i) for i in k2] + [A("kine-31"), A("kine-33"), A("kine-32"), R("kine-34"), R("kine-35")]),
    # 5° Año
    M("kine-51", "501", "Clínica Fisiátrica Médica", "carrera", "5° año", 5, horas=480, cc=[A(i) for i in k3] + [A("kine-42"), A("kine-43")]),
    M("kine-52", "502", "Psicomotricidad y Neurodesarrollo", "carrera", "5° año", 5, horas=120, cc=[A(i) for i in k3] + [A("kine-42"), R("kine-46"), R("kine-41"), R("kine-45")]),
    M("kine-53", "503", "Técnicas Kinésicas III", "carrera", "5° año", 5, horas=180, cc=[A(i) for i in k3] + [A("kine-41"), R("kine-46"), R("kine-42"), R("kine-45")]),
    M("kine-54", "504", "Kinesiología Deportiva", "carrera", "5° año", 5, horas=75, cc=[A(i) for i in k3] + [A("kine-46"), A("kine-45"), R("kine-41")]),
    M("kine-55", "505", "Ortesis y Prótesis", "carrera", "5° año", 5, horas=60, cc=[A(i) for i in k3] + [A("kine-46"), A("kine-41")]),
    # 6° Año
    M("kine-61", "601", "Clínica Kinefisiátrica Quirúrgica", "carrera", "6° año", 6, horas=480, cc=[A(i) for i in k4] + [R("kine-51"), R("kine-52"), R("kine-53")]),
    M("kine-62", "602", "Bioinformática y Rehabilitación Computacional", "carrera", "6° año", 6, horas=75, cc=[A(i) for i in k4] + [R("kine-55")]),
    M("kine-63", "603", "Kinefisiatría Estética", "carrera", "6° año", 6, horas=75, cc=[A(i) for i in k4] + [R("kine-51")]),
    M("kine-64", "604", "Kinesiología Ocupacional y Laboral", "carrera", "6° año", 6, horas=75, cc=[A(i) for i in k4] + [R("kine-51"), R("kine-55")]),
    M("kine-65", "605", "Kinefisiatría Legal y Deontología", "carrera", "6° año", 6, horas=60, cc=[A(i) for i in k4] + [R("kine-51")]),
    M("kine-66", "606", "Organización Hospitalaria, Institucional y de Centro de Rehabilitación", "carrera", "6° año", 6, horas=60, cc=[A(i) for i in k4] + [R("kine-51")]),
]
plan("fmed-kinesiologia-fisiatria", FMED, "FMED", "Licenciatura en Kinesiología y Fisiatría", "Plan vigente", kine_mats,
     fuente="Plan de estudios oficial FMED (kine_plan.pdf).")

# 4g. Licenciatura en Nutrición
nut_2 = ["nut-21", "nut-22", "nut-23", "nut-24", "nut-25", "nut-26", "nut-27"]
nut_3 = [f"nut-{i}" for i in range(301, 313)]
nut_4 = [f"nut-{i}" for i in range(401, 411)]
nut_mats = [
    M("nut-cbc1", "CBC1", "Química", "cbc", "CBC", 1),
    M("nut-cbc2", "CBC2", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "CBC", 1),
    M("nut-cbc3", "CBC3", "Introducción al Pensamiento Científico", "cbc", "CBC", 1),
    M("nut-cbc4", "CBC4", "Matemática", "cbc", "CBC", 1),
    M("nut-cbc5", "CBC5", "Física e Introducción a la Biofísica", "cbc", "CBC", 1, cc=[A("nut-cbc4")]),
    M("nut-cbc6", "CBC6", "Biología e Introducción a la Biología Celular", "cbc", "CBC", 1, cc=[A("nut-cbc1")]),
    # 2° Año
    M("nut-21", "201", "Bioquímica de la Nutrición", "carrera", "2° año", 2, desc="Anual.", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("nut-22", "202", "Anatomía", "carrera", "2° año", 2, desc="Anual.", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("nut-23", "203", "Fisiología", "carrera", "2° año", 2, desc="Anual.", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("nut-24", "204", "Nutrición Normal", "carrera", "2° año", 2, desc="Anual.", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("nut-25", "205", "Introducción a la Salud Pública", "carrera", "2° año", 2, desc="Cuatrimestral.", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("nut-26", "206", "Socioantropología", "carrera", "2° año", 2, desc="Cuatrimestral.", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("nut-27", "207", "Estadística", "carrera", "2° año", 2, desc="Cuatrimestral.", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    # 3° Año
    M("nut-301", "301", "Fisiopatología", "carrera", "3° año", 3, desc="Anual.", cc=[A("nut-22"), A("nut-23"), A("nut-21"), A("nut-24")]),
    M("nut-302", "302", "Técnica Dietética", "carrera", "3° año", 3, desc="Anual.", cc=[A("nut-21"), A("nut-24")]),
    M("nut-303", "303", "Bromatología y Tecnología Alimentaria", "carrera", "3° año", 3, desc="Anual.", cc=[A("nut-21"), A("nut-24")]),
    M("nut-304", "304", "Microbiología y Parasitología", "carrera", "3° año", 3, desc="Cuatrimestral.", cc=[A("nut-21"), A("nut-22"), A("nut-23")]),
    M("nut-305", "305", "Alimentación del Niño Sano", "carrera", "3° año", 3, desc="Cuatrimestral.", cc=[A("nut-22"), A("nut-23"), A("nut-21"), A("nut-24")]),
    M("nut-306", "306", "Desarrollo de la Comunidad", "carrera", "3° año", 3, desc="Cuatrimestral.", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("nut-307", "307", "Economía General y Familiar", "carrera", "3° año", 3, desc="Cuatrimestral.", cc=[A("nut-24")]),
    M("nut-308", "308", "Bioestadística", "carrera", "3° año", 3, desc="Cuatrimestral.", cc=[A("nut-27")]),
    M("nut-309", "309", "Relaciones Humanas y Éticas", "carrera", "3° año", 3, desc="Cuatrimestral.", cc=[TC(tramo="cbc", label="CBC aprobado")]),
    M("nut-310", "310", "Saneamiento Ambiental e Higiene de los Alimentos", "carrera", "3° año", 3, desc="Cuatrimestral.", cc=[A("nut-25")]),
    M("nut-311", "311", "Producción y Mercadeo de Alimentos", "carrera", "3° año", 3, desc="Cuatrimestral.", cc=[R("nut-307")], cf=[A("nut-307")]),
    M("nut-312", "312", "Metodología de la Investigación en Nutrición", "carrera", "3° año", 3, desc="Cuatrimestral.", cc=[R("nut-308")], cf=[A("nut-308")]),
    # 4° Año
    M("nut-401", "401", "Psicología de la Nutrición", "carrera", "4° año", 4, desc="Cuatrimestral.", cc=[A("nut-26"), A("nut-305")]),
    M("nut-402", "402", "Educación en Nutrición", "carrera", "4° año", 4, desc="Anual.", cc=[A("nut-305"), A("nut-306"), A("nut-302"), A("nut-303")]),
    M("nut-403", "403", "Administración de Servicios de Alimentación", "carrera", "4° año", 4, desc="Anual.", cc=[A("nut-311"), A("nut-302"), A("nut-303")]),
    M("nut-404", "404", "Planificación y Administración General y Sanitaria", "carrera", "4° año", 4, desc="Cuatrimestral.", cc=[A("nut-25"), A("nut-307")]),
    M("nut-405", "405", "Epidemiología en Nutrición", "carrera", "4° año", 4, desc="Cuatrimestral.", cc=[A("nut-312")]),
    M("nut-406", "406", "Evaluación Nutricional", "carrera", "4° año", 4, desc="Cuatrimestral.", cc=[A("nut-308"), A("nut-305")]),
    M("nut-407", "407", "Técnica Dietoterápica", "carrera", "4° año", 4, desc="Anual.", cc=[A("nut-301"), A("nut-302"), A("nut-303")]),
    M("nut-408", "408", "Fisiopatología y Dietoterapia del Niño", "carrera", "4° año", 4, desc="Cuatrimestral.", cc=[A("nut-305"), A("nut-301"), A("nut-302"), A("nut-303")]),
    M("nut-409", "409", "Nutrición en Salud Pública", "carrera", "4° año", 4, desc="Cuatrimestral.", cc=[A("nut-25"), R("nut-405"), R("nut-406")], cf=[A("nut-405"), A("nut-406")]),
    M("nut-410", "410", "Dietoterapia del Adulto", "carrera", "4° año", 4, desc="Anual.", cc=[A("nut-301"), A("nut-302"), A("nut-303")]),
    # 5° Año obligatorias
    M("nut-501", "501", "Prácticas de Nutrición en Salud Pública", "carrera", "5° año", 5, desc="Cuatrimestral.", cc=[A(i) for i in nut_2 + nut_3 + nut_4]),
    M("nut-502", "502", "Prácticas de Dietoterapia y Administración de Servicios de Alimentación", "carrera", "5° año", 5, desc="Cuatrimestral.", cc=[A(i) for i in nut_2 + nut_3 + nut_4]),
    M("nut-503", "503", "Seminarios", "carrera", "5° año", 5, desc="Cuatrimestral.", cc=[A(i) for i in nut_2 + nut_3 + nut_4]),
]
for idx, (nom, extra) in enumerate([
    ("Política Alimentaria", "Además: 3 materias anuales y 3 cuatrimestrales de 4° año aprobadas."),
    ("Informática", "Además: 3 materias anuales y 3 cuatrimestrales de 4° año aprobadas."),
    ("Comunicación y Audiovisuales", "Además: 3 materias anuales y 3 cuatrimestrales de 4° año aprobadas."),
    ("Extensión Rural", "Además: 3 materias anuales y 3 cuatrimestrales de 4° año aprobadas."),
    ("Técnica Dietética Experimental", "Además: 3 materias anuales y 3 cuatrimestrales de 4° año aprobadas."),
    ("Inglés Técnico", "Además: 3 materias anuales y 3 cuatrimestrales de 4° año aprobadas."),
    ("Interacción Droga-Alimentos en Enfermedades de la Nutrición", "Además: aprobadas Dietoterapia del Adulto, Fisiopatología y Dietoterapia del Niño, 2 anuales y 2 cuatrimestrales de 4° año."),
    ("Nutrición y Deporte", "Además: 3 materias anuales y 3 cuatrimestrales de 4° año aprobadas."),
    ("Nutrición en el Paciente Crítico", "Además: 3 materias anuales y 3 cuatrimestrales de 4° año aprobadas."),
], start=1):
    nut_mats.append(M(f"nut-e{idx:02d}", f"E{idx:02d}", nom, "carrera", "5° año · electivas", 5, oblig=False,
                      cc=[A(i) for i in nut_3], desc=f"Cuatrimestral electiva. {extra}"))
plan("fmed-nutricion", FMED, "FMED", "Licenciatura en Nutrición", "Plan vigente", nut_mats,
     fuente="Sitio oficial FMED – Licenciatura en Nutrición (Plan de Estudios).",
     notas="Se deben seleccionar y aprobar 3 asignaturas electivas en 5° año.",
     req_comp={"optativas": {"requeridasCantidad": 3, "descripcion": "Elegir 3 asignaturas electivas entre las 9 ofrecidas en 5° año."}})

# 4h. Licenciatura en Obstetricia (2011)
obst_2 = [f"obst-{i:02d}" for i in range(7, 16)]
obst_3 = [f"obst-{i:02d}" for i in range(16, 24)]
obst_4 = [f"obst-{i:02d}" for i in range(24, 32)]
obst_mats = [
    M("obst-01", "01", "Introducción al Pensamiento Científico", "cbc", "1° año (CBC)", 1),
    M("obst-02", "02", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "1° año (CBC)", 1),
    M("obst-03", "03", "Física e Introducción a la Biofísica", "cbc", "1° año (CBC)", 1),
    M("obst-04", "04", "Química", "cbc", "1° año (CBC)", 1),
    M("obst-05", "05", "Biología e Introducción a la Biología Celular", "cbc", "1° año (CBC)", 1),
    M("obst-06", "06", "Matemática", "cbc", "1° año (CBC)", 1),
    # 2° Año
    M("obst-07", "07", "Anatomía", "carrera", "2° año", 2, desc="Anual.", cc=[TC(tramo="cbc", label="1 a 6 aprobadas")], cf=[TC(tramo="cbc", label="1 a 6 aprobadas")]),
    M("obst-08", "08", "Fisiología", "carrera", "2° año", 2, desc="Anual.", cc=[TC(tramo="cbc", label="1 a 6 aprobadas")], cf=[TC(tramo="cbc", label="1 a 6 aprobadas")]),
    M("obst-09", "09", "Histología, Biología Celular, Embriología y Genética", "carrera", "2° año", 2, desc="Anual.", cc=[TC(tramo="cbc", label="1 a 6 aprobadas")], cf=[TC(tramo="cbc", label="1 a 6 aprobadas")]),
    M("obst-10", "10", "Microbiología, Parasitología e Inmunología", "carrera", "2° año", 2, cc=[TC(tramo="cbc", label="1 a 6 aprobadas")], cf=[TC(tramo="cbc", label="1 a 6 aprobadas")]),
    M("obst-11", "11", "Física Biológica", "carrera", "2° año", 2, cc=[TC(tramo="cbc", label="1 a 6 aprobadas")], cf=[TC(tramo="cbc", label="1 a 6 aprobadas")]),
    M("obst-12", "12", "Salud Mental", "carrera", "2° año", 2, cc=[TC(tramo="cbc", label="1 a 6 aprobadas")], cf=[TC(tramo="cbc", label="1 a 6 aprobadas")]),
    M("obst-13", "13", "Química Biológica", "carrera", "2° año", 2, cc=[TC(tramo="cbc", label="1 a 6 aprobadas")], cf=[TC(tramo="cbc", label="1 a 6 aprobadas")]),
    M("obst-14", "14", "Introducción a la Disciplina Obstétrica", "carrera", "2° año", 2, cc=[TC(tramo="cbc", label="1 a 6 aprobadas")], cf=[TC(tramo="cbc", label="1 a 6 aprobadas")]),
    M("obst-15", "15", "Introducción al Ambiente Hospitalario", "carrera", "2° año", 2, cc=[TC(tramo="cbc", label="1 a 6 aprobadas")], cf=[TC(tramo="cbc", label="1 a 6 aprobadas")]),
]
cc3 = [A("obst-07"), A("obst-08"), A("obst-09"), A("obst-10"), A("obst-12"), R("obst-11"), R("obst-13"), R("obst-14"), R("obst-15")]
cf3 = [A(i) for i in obst_2]
for cod, nom, desc in [
    (16, "Obstetricia Normal", "Anual."), (17, "Psicología General", None), (18, "Neonatología Normal", None),
    (19, "Farmacología General y Aplicada a la Salud Reproductiva", None), (20, "Nutrición Materno Infantil", None),
    (21, "APS en la Disciplina Obstétrica", None), (22, "Atención Preconcepcional y Perinatológica", None),
    (23, "Práctica Hospitalaria I", "Anual.")
]:
    obst_mats.append(M(f"obst-{cod:02d}", f"{cod:02d}", nom, "carrera", "3° año", 3, desc=desc, cc=cc3, cf=cf3))
cc4 = [A("obst-16"), A("obst-17"), A("obst-18"), A("obst-23"), R("obst-19"), R("obst-20"), R("obst-21"), R("obst-22")]
cf4 = [A(i) for i in obst_3]
for cod, nom, desc in [
    (24, "Obstetricia Patológica y Quirúrgica", "Anual."), (25, "Neonatología Patológica", None),
    (26, "Salud Pública en la Disciplina Obstétrica", None), (27, "Deontología y Bioética Aplicada a la Obstetricia", "Anual."),
    (28, "Psicología Evolutiva y del Embarazo", None), (29, "Antropología en la Disciplina Obstétrica", None),
    (30, "Educación para la Salud de la Mujer y el Niño", None), (31, "Práctica Hospitalaria II", "Anual.")
]:
    obst_mats.append(M(f"obst-{cod:02d}", f"{cod:02d}", nom, "carrera", "4° año", 4, desc=desc, cc=cc4, cf=cf4))
cc5 = [A("obst-24"), A("obst-25"), A("obst-28"), A("obst-31"), R("obst-26"), R("obst-27"), R("obst-29"), R("obst-30")]
cf5 = [A(i) for i in obst_4]
for cod, nom, desc in [
    (32, "Clínica Obstétrica", "Anual."), (33, "Salud Reproductiva", None),
    (34, "Metodología de la Investigación y Estadística Aplicada a la Obstetricia", "Anual."),
    (35, "Psicoprofilaxis Obstétrica", "Anual."), (36, "Salud Comunitaria y Social en la Disciplina Obstétrica", None),
    (37, "Educación Sexual", None), (38, "Administración Hospitalaria y Gestión en la Disciplina Obstétrica", None),
    (39, "Tecnología Apropiada en Diagnóstico Ecográfico", None), (40, "Práctica Hospitalaria III", "Anual.")
]:
    obst_mats.append(M(f"obst-{cod:02d}", f"{cod:02d}", nom, "carrera", "5° año", 5, desc=desc, cc=cc5, cf=cf5))
for idx, nom in enumerate(["Puericultura", "Didáctica Aplicada a la Obstetricia", "Inglés Técnico", "Seminario"], start=1):
    obst_mats.append(M(f"obst-e{idx}", f"E{idx}", nom, "carrera", "Electivas", oblig=False))
plan("fmed-obstetricia-2011", FMED, "FMED", "Licenciatura en Obstetricia", "Plan 2011 (Res. CS 3828/2011)", obst_mats,
     anio_plan=2011, fuente="Res. CS N° 3828/2011 (obst_plan.pdf).")

# 4i. TU en Podología
podo_1_all = ["podo-01", "podo-02", "podo-03", "podo-04", "podo-05", "podo-06", "podo-07", "podo-08", "podo-09", "podo-10", "podo-11", "podo-12"]
podo_2_all = ["podo-13", "podo-14", "podo-15", "podo-16", "podo-17", "podo-18", "podo-19", "podo-20"]
podo_3_base = [A("podo-cbc1"), A("podo-cbc3")] + [A(i) for i in podo_1_all]
podo_mats = [
    M("podo-cbc1", "CBC1", "Introducción al Pensamiento Científico", "cbc", "1° año (CBC)", 1, horas=72),
    M("podo-cbc2", "CBC2", "Filosofía", "cbc", "1° año (CBC)", 1, horas=72),
    M("podo-cbc3", "CBC3", "Introducción al Conocimiento de la Sociedad y el Estado", "cbc", "1° año (CBC)", 1, horas=72),
    M("podo-03", "03", "Biología, Histología y Embriología", "carrera", "1° año · anual", 1, horas=120, desc="Anual (70 T + 50 P). Requiere inscripción al CBC."),
    M("podo-04", "04", "Introducción a la Terapéutica Podológica", "carrera", "1° año · anual", 1, horas=120, desc="Anual (50 T + 70 P). Requiere inscripción al CBC."),
    M("podo-05", "05", "Anatomía", "carrera", "1° año · 1° cuatrimestre", 1, 1, horas=64),
    M("podo-06", "06", "Historia de la Podología", "carrera", "1° año · 1° cuatrimestre", 1, 1, horas=48),
    M("podo-07", "07", "Psicología General y Aplicada", "carrera", "1° año · 1° cuatrimestre", 1, 1, horas=60),
    M("podo-08", "08", "Físico-Química", "carrera", "1° año · 1° cuatrimestre", 1, 1, horas=48),
    M("podo-09", "09", "Onicología", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=60, cc=[R("podo-05")], cf=[A("podo-05")]),
    M("podo-10", "10", "Primeros Auxilios", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=50, cc=[R("podo-05")], cf=[A("podo-05")]),
    M("podo-11", "11", "Fisiología", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=50, cc=[R("podo-05")], cf=[A("podo-05")]),
    M("podo-12", "12", "Patología Médica", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=40, cc=[R("podo-05")], cf=[A("podo-05")]),
    # 2° Año
    M("podo-13", "13", "Terapéutica Podológica", "carrera", "2° año · anual", 2, horas=140, desc="Anual.", cc=[A("podo-05"), R("podo-03"), R("podo-04"), R("podo-09"), R("podo-11")], cf=[A("podo-04"), A("podo-09"), A("podo-11")]),
    M("podo-14", "14", "Patología Podológica", "carrera", "2° año · anual", 2, horas=180, desc="Anual.", cc=[A("podo-05"), R("podo-08"), R("podo-11"), R("podo-12")], cf=[A("podo-03"), A("podo-11"), A("podo-12")]),
    M("podo-15", "15", "Ortopodología", "carrera", "2° año · anual", 2, horas=128, desc="Anual.", cc=[A("podo-05"), R("podo-09"), R("podo-11"), R("podo-12")], cf=[A("podo-03"), A("podo-09"), A("podo-11"), A("podo-12")]),
    M("podo-16", "16", "Biomecánica del Miembro Inferior", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=60, cc=[A("podo-05"), R("podo-11")], cf=[A("podo-11")]),
    M("podo-17", "17", "Microbiología y Parasitología", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=48, cc=[R("podo-03")], cf=[A("podo-03")]),
    M("podo-18", "18", "Semiología Podológica", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=48, cc=[A("podo-05"), R("podo-03")]),
    M("podo-19", "19", "Estudio Funcional Podológico en Patologías Ortopédicas y Traumatológicas", "carrera", "2° año · 2° cuatrimestre", 2, 2, horas=48, cc=[A("podo-05"), R("podo-11"), R("podo-12"), R("podo-18")], cf=[A("podo-11"), A("podo-12")]),
    M("podo-20", "20", "Dermatología", "carrera", "2° año · 2° cuatrimestre", 2, 2, horas=64, cc=[A("podo-05"), R("podo-03"), R("podo-17")], cf=[A("podo-03"), A("podo-17")]),
    # 3° Año
    M("podo-21", "21", "Capacitación Profesional", "carrera", "3° año · anual", 3, horas=380, desc="Anual.", cc=podo_3_base + [A("podo-16"), A("podo-18"), R("podo-13"), R("podo-14")], cf=[A(i) for i in podo_2_all]),
    M("podo-22", "22", "Farmacología General y Aplicada en Podología", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=40, cc=podo_3_base + [A("podo-17"), R("podo-18"), R("podo-20")], cf=[A("podo-20")]),
    M("podo-23", "23", "Podología Legal y Deontología", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=40, cc=podo_3_base + [R("podo-14")], cf=[A("podo-14")]),
    M("podo-24", "24", "Podología Técnica", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=60, cc=podo_3_base + [A("podo-16"), R("podo-13"), R("podo-15"), R("podo-19")], cf=[A("podo-13"), A("podo-15"), A("podo-19")]),
    M("podo-25", "25", "Podología Física", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=92, cc=podo_3_base + [A("podo-16"), R("podo-13"), R("podo-14")], cf=[A("podo-13"), A("podo-14"), A("podo-19")]),
    M("podo-26", "26", "Ortoprotésica Podológica", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=80, cc=podo_3_base + [A("podo-16"), R("podo-13"), R("podo-15")], cf=[A("podo-13"), A("podo-15"), A("podo-19")]),
    M("podo-27", "27", "Estudio Funcional Podológico en Patologías Neurológicas", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=48, cc=podo_3_base + [A("podo-13"), A("podo-15"), A("podo-16"), R("podo-19")], cf=[A("podo-19")]),
    M("podo-28", "28", "Bioética", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=32, cc=podo_3_base, cf=[A("podo-13"), A("podo-14")]),
    # Electivas (elegir 3 = 108 h)
    M("podo-e1", "E1", "Inglés Técnico", "carrera", "Electivas", horas=36, oblig=False),
    M("podo-e2", "E2", "Portugués Técnico", "carrera", "Electivas", horas=36, oblig=False),
    M("podo-e3", "E3", "Introducción a la Informática", "carrera", "Electivas", horas=36, oblig=False),
    M("podo-e4", "E4", "Reflexología Podológica", "carrera", "Electivas", horas=36, oblig=False, desc="Cursable a partir de 2° año."),
    M("podo-e5", "E5", "Organización Hospitalaria y Centros de Atención Podológica", "carrera", "Electivas", horas=36, oblig=False, desc="Cursable a partir de 2° año."),
]
plan("fmed-tu-podologia", FMED, "FMED", "Tecnicatura Universitaria en Podología", "Plan vigente", podo_mats,
     fuente="Plan de estudios y régimen de correlatividades oficial FMED (podo_plan.pdf).",
     notas="Carga horaria total: 2400 h (1356 h teóricas + 1044 h prácticas), incluyendo 3 electivas (108 h). Para inscribirse a 3° año se exige aprobar todo 1° año + IPC e ICSE.",
     req_comp={"optativas": {"requeridasCantidad": 3, "descripcion": "Aprobar 3 asignaturas electivas (108 h totales)."}})

# 4j. Curso de Técnicos Radiólogos Universitarios
rad_1 = ["rad-01", "rad-02", "rad-03"]
rad_2 = rad_1 + ["rad-04", "rad-05"]
rad_3 = rad_2 + ["rad-06", "rad-07", "rad-08"]
rad_4 = rad_3 + ["rad-09", "rad-10", "rad-11"]
rad_mats = [
    M("rad-01", "01", "Físico-Química", "carrera", "1° cuatrimestre", 1, 1, desc="Requiere aprobar Curso de Nivelación."),
    M("rad-02", "02", "Anatomía 1", "carrera", "1° cuatrimestre", 1, 1, desc="Requiere aprobar Curso de Nivelación."),
    M("rad-03", "03", "Biología y Fisiología Celular y del Desarrollo", "carrera", "1° cuatrimestre", 1, 1, desc="Requiere aprobar Curso de Nivelación."),
    M("rad-04", "04", "Física Aplicada", "carrera", "2° cuatrimestre", 1, 2, cc=[R("rad-01")], cf=[A("rad-01")]),
    M("rad-05", "05", "Anatomía 2", "carrera", "2° cuatrimestre", 1, 2, cc=[A("rad-02")], cf=[A("rad-02")]),
    M("rad-06", "06", "Enfermería en Radiología", "carrera", "3° cuatrimestre", 2, 1, cc=[R("rad-05"), A("rad-03")], cf=[A(i) for i in rad_2]),
    M("rad-07", "07", "Anatomía 3", "carrera", "3° cuatrimestre", 2, 1, cc=[R("rad-05")], cf=[A("rad-05")]),
    M("rad-08", "08", "Introducción a la Radiología", "carrera", "3° cuatrimestre", 2, 1, cc=[R("rad-04"), R("rad-05")], cf=[A(i) for i in rad_2]),
    M("rad-09", "09", "Nociones de Terapéutica de Urgencia", "carrera", "4° cuatrimestre", 2, 2, cc=[A("rad-06")], cf=[A(i) for i in rad_3]),
    M("rad-10", "10", "Nociones de Radiobiología y Radioprotección", "carrera", "4° cuatrimestre", 2, 2, cc=[A("rad-04")], cf=[A(i) for i in rad_3]),
    M("rad-11", "11", "Tecnología Radiológica 1", "carrera", "4° cuatrimestre", 2, 2, cc=[A("rad-08"), R("rad-07"), R("rad-06")], cf=[A(i) for i in rad_3]),
    M("rad-12", "12", "Tecnología Radiológica 2", "carrera", "5° cuatrimestre", 3, 1, cc=[A("rad-11")], cf=[A(i) for i in rad_4]),
    M("rad-13", "13", "Ética y Deontología Profesional", "carrera", "5° cuatrimestre", 3, 1, cc=[A("rad-11")], cf=[A(i) for i in rad_4]),
]
plan("fmed-tec-radiologo-universitario", FMED, "FMED", "Curso de Técnicos Radiólogos Universitarios", "Plan vigente", rad_mats,
     fuente="Cuadro oficial FMED – Bioimágenes / Radiología (bioimag_plan_Captura1_4.JPG).")

# 4k. TU en Producción de Bioimágenes
bioim_mats = [
    M("bioim-01", "01", "Introducción a la Físico Química", "carrera", "1° cuatrimestre", 1, 1, cc=[TC(tramo="cbc", label="CBC")]),
    M("bioim-02", "02", "Anatomía I", "carrera", "1° cuatrimestre", 1, 1, cc=[TC(tramo="cbc", label="CBC")]),
    M("bioim-03", "03", "Introducción a la Biología y Fisiología Humana", "carrera", "2° cuatrimestre", 1, 2, cc=[TC(tramo="cbc", label="CBC")]),
    M("bioim-04", "04", "Anatomía II", "carrera", "2° cuatrimestre", 1, 2, cc=[R("bioim-02")]),
    M("bioim-05", "05", "Física Aplicada", "carrera", "2° cuatrimestre", 1, 2, cc=[R("bioim-01")]),
    M("bioim-06", "06", "Anatomía III", "carrera", "3° cuatrimestre", 2, 1, cc=[R("bioim-02")]),
    M("bioim-07", "07", "Clínica en Bioimágenes", "carrera", "3° cuatrimestre", 2, 1, cc=[R("bioim-03")]),
    M("bioim-08", "08", "Introducción a la Producción de Bioimágenes", "carrera", "3° cuatrimestre", 2, 1, cc=[R("bioim-02"), R("bioim-05")]),
    M("bioim-09", "09", "Bioestadística I", "carrera", "4° cuatrimestre", 2, 2, cc=[R("bioim-08")]),
    M("bioim-10", "10", "Introducción a la Radioterapia", "carrera", "4° cuatrimestre", 2, 2, cc=[R("bioim-05")]),
    M("bioim-11", "11", "Técnicas Radiológicas I", "carrera", "5° cuatrimestre", 3, 1, cc=[R("bioim-02"), R("bioim-05"), R("bioim-08")]),
    M("bioim-12", "12", "Nociones de Radiobiología y Radioprotección", "carrera", "5° cuatrimestre", 3, 1, cc=[R("bioim-03"), R("bioim-02"), R("bioim-05")]),
    M("bioim-13", "13", "Técnicas Radiológicas II", "carrera", "6° cuatrimestre", 3, 2, cc=[R("bioim-11"), R("bioim-06")]),
    M("bioim-14", "14", "Técnicas Radiológicas Pediátricas", "carrera", "6° cuatrimestre", 3, 2, cc=[R("bioim-08")]),
    M("bioim-15", "15", "Psicología y Ética del Ejercicio Profesional", "carrera", "6° cuatrimestre", 3, 2, cc=[R("bioim-11")]),
]
plan("fmed-tu-produccion-bioimagenes", FMED, "FMED", "Tecnicatura Universitaria en Producción de Bioimágenes", "Plan vigente", bioim_mats,
     fuente="Cuadros oficiales FMED – Bioimágenes (bioimag_plan_Captura2_5.JPG y Captura3_6.JPG).",
     notas="Las capturas oficiales indican 'CBC' como requisito de ingreso para 1° y 2° cuatrimestre sin enumerar las asignaturas individuales del CBC.")

# 4l. Licenciatura en Producción de Bioimágenes (CCC)
lbi_mats = [
    M("lbi-01", "01", "Salud Pública I", "carrera", "1° cuatrimestre", 1, 1),
    M("lbi-02", "02", "Fisiología", "carrera", "1° cuatrimestre", 1, 1),
    M("lbi-03", "03", "Didáctica en Producción de Bioimágenes", "carrera", "1° cuatrimestre", 1, 1),
    M("lbi-04", "04", "Bioinformática", "carrera", "2° cuatrimestre", 1, 2),
    M("lbi-05", "05", "Física Biomédica", "carrera", "2° cuatrimestre", 1, 2),
    M("lbi-06", "06", "Salud Pública II", "carrera", "2° cuatrimestre", 1, 2),
    M("lbi-07", "07", "Técnicas en Imágenes Computarizadas y Ecográficas", "carrera", "3° cuatrimestre", 2, 1),
    M("lbi-08", "08", "Radioterapia", "carrera", "3° cuatrimestre", 2, 1),
    M("lbi-09", "09", "Administración en Servicios de la Salud", "carrera", "3° cuatrimestre", 2, 1),
    M("lbi-10", "10", "Farmacología", "carrera", "3° cuatrimestre", 2, 1),
    M("lbi-11", "11", "Métodos Digitales y Procesamiento de Imágenes", "carrera", "4° cuatrimestre", 2, 2),
    M("lbi-12", "12", "Radiofísica Sanitaria y Control de Calidad", "carrera", "4° cuatrimestre", 2, 2),
    M("lbi-13", "13", "Metodología de la Investigación y Bioestadística II", "carrera", "4° cuatrimestre", 2, 2),
    M("lbi-14", "14", "Técnicas en Imágenes Radioisotópicas", "carrera", "4° cuatrimestre", 2, 2),
]
plan("fmed-lic-produccion-bioimagenes-ccc", FMED, "FMED", "Licenciatura en Producción de Bioimágenes (CCC)", "Plan vigente", lbi_mats,
     fuente="Cuadro oficial FMED – Bioimágenes (bioimag_plan_Captura4_5.JPG).",
     notas="Ciclo de Complementación Curricular (4 cuatrimestres). La tabla oficial no especifica cargas horarias ni correlatividades.")

# 4m. TU en Hemoterapia e Inmunohematología (2022)
hemo_base2 = [A("hemo-01"), A("hemo-02"), A("hemo-03"), A("hemo-06"), A("hemo-07"), A("hemo-09")]
hemo_mats = [
    M("hemo-01", "01", "Trabajo y Sociedad", "cbc", "1° año (CBC)", 1, horas=64),
    M("hemo-02", "02", "Química", "cbc", "1° año (CBC)", 1, horas=96),
    M("hemo-03", "03", "Biología e Introducción a la Biología Celular", "cbc", "1° año (CBC)", 1, horas=96),
    M("hemo-04", "04", "Salud Pública", "carrera", "1° año", 1, horas=64, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("hemo-05", "05", "Historia de la Medicina Transfusional", "carrera", "1° año", 1, horas=64, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("hemo-06", "06", "Anatomía", "carrera", "1° año", 1, horas=80, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("hemo-07", "07", "Histología", "carrera", "1° año", 1, horas=80, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("hemo-08", "08", "Fisiología General", "carrera", "1° año", 1, horas=80, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("hemo-09", "09", "Fisiología de la Sangre", "carrera", "1° año", 1, horas=80, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    # 2° Año
    M("hemo-10", "10", "Microbiología", "carrera", "2° año", 2, horas=64, cc=hemo_base2),
    M("hemo-11", "11", "Inmunología", "carrera", "2° año", 2, horas=64, cc=hemo_base2),
    M("hemo-12", "12", "Inmunohematología", "carrera", "2° año", 2, horas=80, cc=hemo_base2),
    M("hemo-13", "13", "Banco de Sangre", "carrera", "2° año", 2, horas=80, cc=hemo_base2),
    M("hemo-14", "14", "Inmunoserología", "carrera", "2° año", 2, horas=80, cc=hemo_base2),
    M("hemo-15", "15", "Patología Inmunohematológica", "carrera", "2° año", 2, horas=80, cc=hemo_base2 + [R("hemo-11"), R("hemo-12"), R("hemo-13"), R("hemo-14")]),
    M("hemo-16", "16", "Bioestadística y Epidemiología", "carrera", "2° año", 2, horas=80, cc=hemo_base2),
    M("hemo-17", "17", "Inglés Básico", "carrera", "2° año", 2, horas=64, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("hemo-18", "18", "Práctica Profesional 2° Año", "carrera", "2° año", 2, horas=368, cc=hemo_base2 + [R("hemo-12"), R("hemo-13"), R("hemo-14")]),
    # 3° Año
    M("hemo-19", "19", "Terapia Transfusional", "carrera", "3° año", 3, horas=80, cc=[A("hemo-14"), A("hemo-15"), R("hemo-18")]),
    M("hemo-20", "20", "Deontología del Ejercicio Profesional", "carrera", "3° año", 3, horas=80, cc=[R(f"hemo-{i:02d}") for i in range(10, 19)]),
    M("hemo-21", "21", "Inglés Técnico", "carrera", "3° año", 3, horas=64, cc=[A("hemo-17")]),
    M("hemo-22", "22", "Práctica Profesional 3° Año", "carrera", "3° año", 3, horas=512, cc=[A("hemo-10"), A("hemo-11"), A("hemo-12"), A("hemo-13"), A("hemo-14"), A("hemo-15"), A("hemo-18"), R("hemo-16"), R("hemo-17")]),
    # Electivas (elegir 1)
    M("hemo-23", "23", "Promoción de la Donación de Sangre", "carrera", "Electivas", horas=64, oblig=False, cc=hemo_base2 + [A("hemo-18")]),
    M("hemo-24", "24", "Banco de Sangre de Cordón Umbilical", "carrera", "Electivas", horas=64, oblig=False, cc=hemo_base2 + [A("hemo-18")]),
    M("hemo-25", "25", "Banco de Tejidos", "carrera", "Electivas", horas=64, oblig=False, cc=hemo_base2 + [A("hemo-18")]),
    M("hemo-26", "26", "Biología Molecular en Banco de Sangre", "carrera", "Electivas", horas=64, oblig=False, cc=hemo_base2 + [A("hemo-18")]),
]
plan("fmed-tu-hemoterapia-2022", FMED, "FMED", "Tecnicatura Universitaria en Hemoterapia e Inmunohematología", "Plan 2022", hemo_mats,
     anio_plan=2022,
     fuente="RESCS-2022-621-E-UBA-REC / ACS-2022-186-UBA-SG#REC (EX-2022-03335518--UBA-DMEA#FMED).",
     notas="Duración: 3 años (6 cuatrimestres). Carga horaria total: 2464 h (22 obligatorias + 1 electiva de 64 h). Correlativas según cuadro oficial del Anexo pp. 12–13.",
     req_comp={"optativas": {"requeridasCantidad": 1, "descripcion": "Cursar y aprobar 1 asignatura electiva (64 h) con 2° año aprobado."}})

# 4n. TU en Instrumentación Quirúrgica (2024)
iq_1 = [f"iq-{i:02d}" for i in range(1, 8)]
iq_2 = iq_1 + ["iq-08", "iq-11"]
iq_mats = [
    M("iq-01", "01", "Trabajo y Sociedad", "cbc", "1° año (CBC)", 1, 1),
    M("iq-02", "02", "Física e Introducción a la Biofísica", "cbc", "1° año (CBC)", 1, 1),
    M("iq-03", "03", "Química", "cbc", "1° año (CBC)", 1, 1),
    M("iq-04", "04", "Anatomía", "carrera", "1° año", 1, cc=[TC(tramo="cbc", label="CBC aprobado")], cf=[TC(tramo="cbc", label="CBC aprobado")]),
    M("iq-05", "05", "Fisiología", "carrera", "1° año", 1, cc=[TC(tramo="cbc", label="CBC aprobado")], cf=[TC(tramo="cbc", label="CBC aprobado")]),
    M("iq-06", "06", "Fundamentos de Instrumentación Quirúrgica", "carrera", "1° año", 1, desc="Anual.", cc=[TC(tramo="cbc", label="CBC aprobado")], cf=[TC(tramo="cbc", label="CBC aprobado")]),
    M("iq-07", "07", "Microbiología y Parasitología", "carrera", "1° año", 1, cc=[TC(tramo="cbc", label="CBC aprobado")], cf=[TC(tramo="cbc", label="CBC aprobado")]),
    M("iq-08", "08", "Procedimientos Quirúrgicos I", "carrera", "2° año", 2, desc="Anual.", cc=[A(i) for i in iq_1], cf=[A(i) for i in iq_1]),
    M("iq-09", "09", "Informática", "carrera", "2° año", 2, cc=[A(i) for i in iq_1], cf=[A(i) for i in iq_1]),
    M("iq-10", "10", "Psicología Social e Institucional", "carrera", "2° año", 2, cc=[A(i) for i in iq_1], cf=[A(i) for i in iq_1]),
    M("iq-11", "11", "Prácticas Quirúrgicas I", "carrera", "2° año", 2, desc="Anual.", cc=[A(i) for i in iq_1], cf=[A(i) for i in iq_1]),
    M("iq-12", "12", "Procedimientos Quirúrgicos II", "carrera", "3° año", 3, desc="Anual.", cc=[A(i) for i in iq_2], cf=[A(i) for i in iq_2]),
    M("iq-13", "13", "Inglés Técnico", "carrera", "3° año", 3, cc=[A(i) for i in iq_1], cf=[A(i) for i in iq_1]),
    M("iq-14", "14", "Ética y Deontología", "carrera", "3° año", 3, cc=[A(i) for i in iq_2 + ["iq-10"]], cf=[A(i) for i in iq_2 + ["iq-10"]]),
    M("iq-15", "15", "Organización y Gestión de Instituciones de Salud", "carrera", "3° año", 3, cc=[A(i) for i in iq_2 + ["iq-10"]], cf=[A(i) for i in iq_2 + ["iq-10"]]),
    M("iq-16", "16", "Prácticas Quirúrgicas II", "carrera", "3° año", 3, desc="Anual.", cc=[A(i) for i in iq_2], cf=[A(i) for i in iq_2]),
]
plan("fmed-tu-instrumentacion-quirurgica-2024", FMED, "FMED", "Tecnicatura Universitaria en Instrumentación Quirúrgica", "Plan 2024", iq_mats,
     anio_plan=2024, fuente="RESCS-2024-1383-E-UBA-REC (inst_2025_corr.pdf).",
     notas="Régimen de correlatividades oficial FMED. Todas las correlatividades exigidas son en condición de aprobada.")

# 4o. TU en Cosmetología Facial y Corporal (2022)
c4_8 = [f"cosm-{i:02d}" for i in range(4, 9)]
c9_14 = [f"cosm-{i:02d}" for i in range(9, 15)]
c15_18 = [f"cosm-{i:02d}" for i in range(15, 19)]
c20_23 = [f"cosm-{i:02d}" for i in range(20, 24)]
cosm_mats = [
    M("cosm-01", "01", "Trabajo y Sociedad", "cbc", "1° año · 1° cuatrimestre (CBC)", 1, 1, horas=64),
    M("cosm-02", "02", "Química", "cbc", "1° año · 1° cuatrimestre (CBC)", 1, 1, horas=96),
    M("cosm-03", "03", "Física e Introducción a la Biofísica", "cbc", "1° año · 1° cuatrimestre (CBC)", 1, 1, horas=96),
    M("cosm-04", "04", "Historia de la Cosmetología", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=60, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("cosm-05", "05", "Anatomía", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=75, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("cosm-06", "06", "Biología, Histología y Genética", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=75, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("cosm-07", "07", "Fisiología", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=60, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    M("cosm-08", "08", "Cosmetología Facial y Anexos", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=75, cc=[TC(tramo="cbc", label="1 a 3 aprobadas")]),
    # 2° Año
    M("cosm-09", "09", "Práctica Profesional 2° Año", "carrera", "2° año · anual", 2, horas=300, desc="Anual.", cc=[R(i) for i in c4_8]),
    M("cosm-10", "10", "Maquillaje Básico", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=60, cc=[R(i) for i in c4_8]),
    M("cosm-11", "11", "Psicología General y Aplicada", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=45, cc=[R(i) for i in c4_8]),
    M("cosm-12", "12", "Dermatología Básica", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=75, cc=[R(i) for i in c4_8]),
    M("cosm-13", "13", "Inglés Básico", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=45, cc=[R(i) for i in c4_8]),
    M("cosm-14", "14", "Cosmetología Corporal", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=75, cc=[R(i) for i in c4_8]),
    M("cosm-15", "15", "Microbiología", "carrera", "2° año · 2° cuatrimestre", 2, 2, horas=45, cc=[A(i) for i in c4_8] + [R(f"cosm-{i:02d}") for i in range(10, 15)]),
    M("cosm-16", "16", "Bioestadística y Epidemiología", "carrera", "2° año · 2° cuatrimestre", 2, 2, horas=60, cc=[A(i) for i in c4_8] + [R(f"cosm-{i:02d}") for i in range(10, 15)]),
    M("cosm-17", "17", "Química Cosmética", "carrera", "2° año · 2° cuatrimestre", 2, 2, horas=75, cc=[A(i) for i in c4_8] + [R(f"cosm-{i:02d}") for i in range(10, 15)]),
    M("cosm-18", "18", "Introducción a la Nutrición", "carrera", "2° año · 2° cuatrimestre", 2, 2, horas=45, cc=[A(i) for i in c4_8] + [R(f"cosm-{i:02d}") for i in range(10, 15)]),
    # 3° Año
    M("cosm-19", "19", "Práctica Profesional 3° Año", "carrera", "3° año · anual", 3, horas=150, desc="Anual.", cc=[A(i) for i in c9_14] + [R(i) for i in c15_18]),
    M("cosm-20", "20", "Dermatología y Semiología Cosmetológica", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=75, cc=[A(i) for i in c9_14] + [R(i) for i in c15_18]),
    M("cosm-21", "21", "Marketing Cosmetológico", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=45, cc=[A(i) for i in c9_14] + [R(i) for i in c15_18]),
    M("cosm-22", "22", "Maquillaje Terapéutico", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=60, cc=[A(i) for i in c9_14] + [R(i) for i in c15_18]),
    M("cosm-23", "23", "Salud Pública", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=45, cc=[A(i) for i in c9_14] + [R(i) for i in c15_18]),
    M("cosm-24", "24", "Bioética y Deontología Cosmetológica", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=45, cc=[A(i) for i in c15_18] + [R(i) for i in c20_23]),
    M("cosm-25", "25", "Tecnología Cosmetológica", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=75, cc=[A(i) for i in c15_18] + [R(i) for i in c20_23]),
    M("cosm-26", "26", "Inglés Técnico", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=45, cc=[A(i) for i in c15_18] + [R(i) for i in c20_23]),
    M("cosm-27", "27", "Informática", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=45, cc=[A(i) for i in c15_18] + [R(i) for i in c20_23]),
    # Electivas (elegir 1 = 60 h)
    M("cosm-e1", "E1", "Caracterización Teatral y Maquillaje Artístico", "carrera", "3° año · electivas", 3, horas=60, oblig=False, cc=[A(i) for i in c4_8] + [R(i) for i in c9_14]),
    M("cosm-e2", "E2", "Dermopigmentación", "carrera", "3° año · electivas", 3, horas=60, oblig=False, cc=[A(i) for i in c4_8] + [R(i) for i in c9_14]),
    M("cosm-e3", "E3", "Seminario: Manicuría Estética y Reparadora", "carrera", "3° año · electivas", 3, horas=60, oblig=False, cc=[A(i) for i in c4_8] + [R(i) for i in c9_14]),
    M("cosm-e4", "E4", "Seminario: Depilación y Epilación", "carrera", "3° año · electivas", 3, horas=60, oblig=False, cc=[A(i) for i in c4_8] + [R(i) for i in c9_14]),
]
plan("fmed-tu-cosmetologia-2022", FMED, "FMED", "Tecnicatura Universitaria en Cosmetología Facial y Corporal", "Plan 2022", cosm_mats,
     anio_plan=2022,
     fuente="RESCS-2022-620-E-UBA-REC / ACS-2022-187-UBA-SG#REC (EX-2022-03335487--UBA-DMEA#FMED).",
     notas="Duración: 3 años (6 cuatrimestres). Carga horaria total: 2071 h (3 CBC + 24 obligatorias + 1 electiva de 60 h).",
     req_comp={"optativas": {"requeridasCantidad": 1, "descripcion": "Elegir 1 asignatura electiva (60 h) en 3° año."}})

# 4p. TU en Anestesia (2021)
a1_5 = [f"anes-{i:02d}" for i in range(1, 6)]
a1_9 = [f"anes-{i:02d}" for i in range(1, 10)]
a1_15 = [f"anes-{i:02d}" for i in range(1, 16)]
a1_19 = [f"anes-{i:02d}" for i in range(1, 20)]
anes_mats = [
    M("anes-01", "01", "Trabajo y Sociedad", "cbc", "1° año (CBC)", 1),
    M("anes-02", "02", "Introducción al Pensamiento Científico", "cbc", "1° año (CBC)", 1),
    M("anes-03", "03", "Matemática", "cbc", "1° año (CBC)", 1),
    M("anes-04", "04", "Física e Introducción a la Biofísica", "cbc", "1° año (CBC)", 1),
    M("anes-05", "05", "Química", "cbc", "1° año (CBC)", 1),
    # 2° Año 1C
    M("anes-06", "06", "Introducción a las Ciencias Biológicas", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[A(i) for i in a1_5], cf=[A(i) for i in a1_5]),
    M("anes-07", "07", "Fisiología", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[A(i) for i in a1_5], cf=[A(i) for i in a1_5]),
    M("anes-08", "08", "Biofísica", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[A(i) for i in a1_5], cf=[A(i) for i in a1_5]),
    M("anes-09", "09", "Informática", "carrera", "2° año · 1° cuatrimestre", 2, 1, cc=[A(i) for i in a1_5], cf=[A(i) for i in a1_5]),
    # 2° Año 2C
    M("anes-10", "10", "Práctica Profesional de 2° Año", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[A(i) for i in a1_5] + [R(f"anes-{i:02d}") for i in range(6, 10)], cf=[A(i) for i in a1_9]),
    M("anes-11", "11", "Inglés Básico", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[A(i) for i in a1_5] + [R(f"anes-{i:02d}") for i in range(6, 10)], cf=[A(i) for i in a1_9]),
    M("anes-12", "12", "Diseño y Circulación de Quirófano", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[A(i) for i in a1_5] + [R(f"anes-{i:02d}") for i in range(6, 10)], cf=[A(i) for i in a1_9]),
    M("anes-13", "13", "Introducción a la Anestesia", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[A(i) for i in a1_5] + [R(f"anes-{i:02d}") for i in range(6, 10)], cf=[A(i) for i in a1_9]),
    M("anes-14", "14", "Bioseguridad", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[A(i) for i in a1_5] + [R(f"anes-{i:02d}") for i in range(6, 10)], cf=[A(i) for i in a1_9]),
    M("anes-15", "15", "Equipamiento y Suministros I", "carrera", "2° año · 2° cuatrimestre", 2, 2, cc=[A(i) for i in a1_5] + [R(f"anes-{i:02d}") for i in range(6, 10)], cf=[A(i) for i in a1_9]),
    # 3° Año 1C y Anuales
    M("anes-16", "16", "Instrumentación", "carrera", "3° año · 1° cuatrimestre", 3, 1, cc=[A(i) for i in a1_9] + [R(f"anes-{i:02d}") for i in range(10, 16)], cf=[A(i) for i in a1_15]),
    M("anes-17", "17", "Equipamiento y Suministros II", "carrera", "3° año · 1° cuatrimestre", 3, 1, cc=[A(i) for i in a1_9] + [R(f"anes-{i:02d}") for i in range(10, 16)], cf=[A(i) for i in a1_15]),
    M("anes-18", "18", "Simulación", "carrera", "3° año · 1° cuatrimestre", 3, 1, cc=[A(i) for i in a1_9] + [R(f"anes-{i:02d}") for i in range(10, 16)], cf=[A(i) for i in a1_15]),
    M("anes-19", "19", "Bases Farmacológicas de la Anestesiología", "carrera", "3° año · 1° cuatrimestre", 3, 1, cc=[A(i) for i in a1_9] + [R(f"anes-{i:02d}") for i in range(10, 16)], cf=[A(i) for i in a1_15]),
    M("anes-20", "20", "Práctica Profesional de 3° Año", "carrera", "3° año · anual", 3, desc="Anual.", cc=[A(i) for i in a1_15], cf=[A(i) for i in a1_19]),
    M("anes-21", "21", "Anestesiología de Alta Complejidad", "carrera", "3° año · anual", 3, desc="Anual.", cc=[A(i) for i in a1_15], cf=[A(i) for i in a1_19]),
    # 3° Año 2C
    M("anes-22", "22", "Inglés Técnico", "carrera", "3° año · 2° cuatrimestre", 3, 2, cc=[A(i) for i in a1_15] + [R(f"anes-{i:02d}") for i in range(16, 20)], cf=[A(i) for i in a1_19]),
    M("anes-23", "23", "Anestesiología para Técnicos", "carrera", "3° año · 2° cuatrimestre", 3, 2, cc=[A(i) for i in a1_15] + [R(f"anes-{i:02d}") for i in range(16, 20)], cf=[A(i) for i in a1_19]),
    M("anes-24", "24", "Riesgo Profesional", "carrera", "3° año · 2° cuatrimestre", 3, 2, cc=[A(i) for i in a1_15] + [R(f"anes-{i:02d}") for i in range(16, 20)], cf=[A(i) for i in a1_19]),
    M("anes-25", "25", "Ética y Aspectos Legales", "carrera", "3° año · 2° cuatrimestre", 3, 2, cc=[A(i) for i in a1_15] + [R(f"anes-{i:02d}") for i in range(16, 20)], cf=[A(i) for i in a1_19]),
]
plan("fmed-tu-anestesia-2021", FMED, "FMED", "Tecnicatura Universitaria en Anestesia", "Plan 2021 (vigencia 2022)", anes_mats,
     anio_plan=2021, fuente="RESCS-2021-866-E-UBA-REC (anes_2021_plan.pdf).")

# 4q. TU en Prácticas Cardiológicas (2013)
cd_1_3 = [f"card-{i:02d}" for i in range(1, 4)]
cd_1_8 = [f"card-{i:02d}" for i in range(1, 9)]
cd_1_13 = [f"card-{i:02d}" for i in range(1, 14)]
cd_1_16 = [f"card-{i:02d}" for i in range(1, 17)]
card_mats = [
    M("card-01", "01", "Trabajo y Sociedad", "cbc", "1° año (CBC)", 1, 1),
    M("card-02", "02", "Biología e Introducción a la Biología Celular", "cbc", "1° año (CBC)", 1, 1),
    M("card-03", "03", "Física e Introducción a la Biofísica", "cbc", "1° año (CBC)", 1, 1),
    M("card-04", "04", "Anatomía y Fisiología", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=64, cc=[A(i) for i in cd_1_3], cf=[A(i) for i in cd_1_3]),
    M("card-05", "05", "Práctica Profesional I", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=64, cc=[A(i) for i in cd_1_3], cf=[A(i) for i in cd_1_3]),
    M("card-06", "06", "Inglés Básico", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=32, cc=[A(i) for i in cd_1_3], cf=[A(i) for i in cd_1_3]),
    M("card-07", "07", "Cardiología Clínica I", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=96, cc=[A(i) for i in cd_1_3], cf=[A(i) for i in cd_1_3 + ["card-04"]]),
    M("card-08", "08", "Electrocardiografía", "carrera", "1° año · 2° cuatrimestre", 1, 2, horas=128, cc=[A(i) for i in cd_1_3], cf=[A(i) for i in cd_1_3 + ["card-04"]]),
    # 2° Año
    M("card-09", "09", "Práctica Profesional II", "carrera", "2° año · anual", 2, horas=256, desc="Anual.", cc=[A(i) for i in cd_1_3] + [R("card-05")], cf=[A(i) for i in cd_1_8]),
    M("card-10", "10", "Ergometría y Consumo de O2", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=96, cc=[A(i) for i in cd_1_3] + [R("card-07"), R("card-08")], cf=[A(i) for i in cd_1_8]),
    M("card-11", "11", "Electrofisiología No Invasiva", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=80, cc=[A(i) for i in cd_1_3] + [R("card-07"), R("card-08")], cf=[A(i) for i in cd_1_3 + ["card-07", "card-08"]]),
    M("card-12", "12", "Inglés Técnico", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=32, cc=[A(i) for i in cd_1_3] + [R("card-06")], cf=[A(i) for i in cd_1_3 + ["card-04", "card-06"]]),
    M("card-13", "13", "Cardiología Clínica II", "carrera", "2° año · 1° cuatrimestre", 2, 1, horas=96, cc=[A(i) for i in cd_1_3] + [R("card-07"), R("card-08")], cf=[A(i) for i in cd_1_3 + ["card-05", "card-07", "card-08"]]),
    M("card-14", "14", "Electrofisiología Invasiva", "carrera", "2° año · 2° cuatrimestre", 2, 2, horas=96, cc=[A(i) for i in cd_1_3] + [R("card-11"), R("card-13")], cf=[A(i) for i in cd_1_8 + ["card-11"]]),
    M("card-15", "15", "Ecocardiografía y Doppler Cardiovascular", "carrera", "2° año · 2° cuatrimestre", 2, 2, horas=112, cc=[A(i) for i in cd_1_8] + [R("card-13")], cf=[A(i) for i in cd_1_8]),
    M("card-16", "16", "Informática en Medicina", "carrera", "2° año · 2° cuatrimestre", 2, 2, horas=32, cc=[A(i) for i in cd_1_3] + [R("card-12")], cf=[A(i) for i in cd_1_8]),
    # 3° Año
    M("card-17", "17", "Práctica Profesional III", "carrera", "3° año · anual", 3, horas=256, desc="Anual.", cc=[A(i) for i in cd_1_13] + [R("card-09"), R("card-15")], cf=[A(i) for i in cd_1_13 + ["card-14", "card-15"]]),
    M("card-18", "18", "Cardiología Nuclear", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=80, cc=[A(i) for i in cd_1_3] + [R("card-15"), R("card-16")], cf=[A(i) for i in cd_1_16]),
    M("card-19", "19", "Cardiología Intervencionista", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=96, cc=[A(i) for i in cd_1_13] + [R("card-11")], cf=[A(i) for i in cd_1_13 + ["card-14", "card-15"]]),
    M("card-20", "20", "Estadística", "carrera", "3° año · 1° cuatrimestre", 3, 1, horas=32, cc=[A(i) for i in cd_1_13] + [R("card-09"), R("card-16")], cf=[A(i) for i in cd_1_16]),
    M("card-21", "21", "Cirugía Cardíaca, Recuperación y Rehabilitación", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=80, cc=[A(i) for i in cd_1_3] + [R("card-18"), R("card-19")], cf=[A(i) for i in cd_1_16]),
    M("card-22", "22", "Salud Pública", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=48, cc=[A(i) for i in cd_1_3] + [R("card-20")], cf=[A(i) for i in cd_1_16]),
    M("card-23", "23", "Bioética", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=48, cc=[A(i) for i in [f"card-{i:02d}" for i in range(1, 10)] + ["card-14"]], cf=[A(i) for i in cd_1_16]),
    M("card-24", "24", "Cardiología Clínica III", "carrera", "3° año · 2° cuatrimestre", 3, 2, horas=96, cc=[A(i) for i in [f"card-{i:02d}" for i in range(1, 10)] + ["card-13"]] + [R("card-18"), R("card-19")], cf=[A(i) for i in cd_1_16]),
]
plan("fmed-tu-practicas-cardiologicas-2013", FMED, "FMED", "Tecnicatura Universitaria en Prácticas Cardiológicas", "Plan 2013 (Res. CS 8070/13)", card_mats,
     anio_plan=2013, fuente="Res. CS 8070/13 (card_corr.pdf).")

print("STEP 3 COMPLETE!")
