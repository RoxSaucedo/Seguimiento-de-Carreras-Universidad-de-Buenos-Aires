import {
  CurriculumPlan,
  PlanCatalog,
  PlanCatalogEntry,
  Subject,
} from '../types/curriculum';

export function validatePlanSchema(
  raw: unknown
): { ok: true; plan: CurriculumPlan } | { ok: false; error: string } {
  if (!raw || typeof raw !== 'object') {
    return { ok: false, error: 'El JSON del plan debe ser un objeto válido.' };
  }

  const obj = raw as Record<string, unknown>;
  const requiredStrings = ['id', 'facultad', 'carrera', 'planNombre'] as const;
  for (const field of requiredStrings) {
    if (typeof obj[field] !== 'string' || !String(obj[field]).trim()) {
      return {
        ok: false,
        error: `Falta el campo obligatorio "${field}" o está vacío.`,
      };
    }
  }

  if (!Array.isArray(obj.materias)) {
    return {
      ok: false,
      error: 'El plan debe incluir un arreglo "materias" (puede estar vacío si está en construcción).',
    };
  }

  const seenIds = new Set<string>();
  for (let i = 0; i < obj.materias.length; i += 1) {
    const item = obj.materias[i];
    if (!item || typeof item !== 'object') {
      return {
        ok: false,
        error: `La materia en posición ${i} no es un objeto válido.`,
      };
    }
    const sub = item as Partial<Subject>;
    if (typeof sub.id !== 'string' || !sub.id.trim()) {
      return {
        ok: false,
        error: `La materia en posición ${i} debe tener un "id" único.`,
      };
    }
    if (seenIds.has(sub.id)) {
      return {
        ok: false,
        error: `El ID de materia "${sub.id}" está duplicado.`,
      };
    }
    seenIds.add(sub.id);

    if (typeof sub.nombre !== 'string' || !sub.nombre.trim()) {
      return {
        ok: false,
        error: `La materia "${sub.id}" debe tener un "nombre".`,
      };
    }

    for (const field of ['correlativasCursar', 'correlativasFinal'] as const) {
      const list = sub[field];
      if (list !== undefined && !Array.isArray(list)) {
        return {
          ok: false,
          error: `El campo "${field}" de la materia "${sub.id}" debe ser un arreglo.`,
        };
      }
    }
  }

  const normalized: CurriculumPlan = {
    ...(obj as unknown as CurriculumPlan),
    schemaVersion: typeof obj.schemaVersion === 'number' ? obj.schemaVersion : 1,
    facultadSigla:
      typeof obj.facultadSigla === 'string' && obj.facultadSigla.trim()
        ? obj.facultadSigla
        : String(obj.facultad).slice(0, 6).toUpperCase(),
    materias: (obj.materias as Subject[]).map((m) => ({
      ...m,
      codigo: m.codigo ?? m.id,
      tramo: m.tramo === 'cbc' ? 'cbc' : 'carrera',
      correlativasCursar: Array.isArray(m.correlativasCursar)
        ? m.correlativasCursar
        : [],
      correlativasFinal: Array.isArray(m.correlativasFinal)
        ? m.correlativasFinal
        : [],
    })),
  };

  return { ok: true, plan: normalized };
}

export async function fetchPlanCatalog(): Promise<PlanCatalogEntry[]> {
  const response = await fetch('./data/planes/index.json', {
    cache: 'no-cache',
  });
  if (!response.ok) {
    throw new Error(
      `No se pudo cargar el catálogo de planes (HTTP ${response.status}).`
    );
  }
  const json = (await response.json()) as PlanCatalog;
  if (!json || !Array.isArray(json.planes)) {
    throw new Error('El archivo ./data/planes/index.json no tiene el formato esperado.');
  }
  return json.planes;
}

export async function fetchCurriculumPlan(
  archivo: string
): Promise<CurriculumPlan> {
  const cleanPath = archivo.replace(/^\/+/, '');
  const response = await fetch(`./data/planes/${cleanPath}`, {
    cache: 'no-cache',
  });
  if (!response.ok) {
    throw new Error(
      `No se pudo cargar el archivo del plan "${cleanPath}" (HTTP ${response.status}).`
    );
  }
  const raw = (await response.json()) as unknown;
  const validated = validatePlanSchema(raw);
  if (!validated.ok) {
    throw new Error(`Plan inválido (${cleanPath}): ${validated.error}`);
  }
  return validated.plan;
}
