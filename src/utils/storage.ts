import {
  CurriculumPlan,
  ExportBackupPayload,
  SubjectStatus,
  UserElectiveEntry,
  UserPlanProgress,
  UserRequirementProgress,
  UserSubjectProgress,
} from '../types/curriculum';

const STORAGE_PREFIX = 'uba_curriculum_tracker:v1';
const PREFS_KEY = `${STORAGE_PREFIX}:prefs`;

const VALID_STATUSES: ReadonlySet<string> = new Set([
  'pendiente',
  'cursando',
  'regular',
  'aprobada',
  'equivalencia',
]);

const VALID_REQ_STATUSES: ReadonlySet<string> = new Set([
  'pendiente',
  'en_curso',
  'aprobado',
]);

export interface AppPreferences {
  lastPlanId?: string;
  theme?: 'light' | 'dark';
}

export function getPlanStorageKey(planId: string): string {
  return `${STORAGE_PREFIX}:plan:${planId}`;
}

export function createEmptyProgress(planId: string): UserPlanProgress {
  return {
    schemaVersion: 1,
    planId,
    updatedAt: new Date().toISOString(),
    materias: {},
    electivas: [],
    idiomas: {},
    otrosRequisitos: {},
  };
}

export function loadPreferences(): AppPreferences {
  try {
    const raw = localStorage.getItem(PREFS_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw) as unknown;
    if (!parsed || typeof parsed !== 'object') return {};
    const obj = parsed as Record<string, unknown>;
    return {
      lastPlanId: typeof obj.lastPlanId === 'string' ? obj.lastPlanId : undefined,
      theme: obj.theme === 'dark' || obj.theme === 'light' ? obj.theme : undefined,
    };
  } catch {
    return {};
  }
}

export function savePreferences(prefs: AppPreferences): void {
  try {
    localStorage.setItem(PREFS_KEY, JSON.stringify(prefs));
  } catch {
    // Ignore quota or private mode storage errors cleanly
  }
}

export function loadPlanProgress(planId: string): UserPlanProgress {
  try {
    const raw = localStorage.getItem(getPlanStorageKey(planId));
    if (!raw) return createEmptyProgress(planId);
    const parsed = JSON.parse(raw) as unknown;
    const sanitized = sanitizeUserProgress(parsed, planId);
    return sanitized ?? createEmptyProgress(planId);
  } catch {
    return createEmptyProgress(planId);
  }
}

export function savePlanProgress(progress: UserPlanProgress): void {
  try {
    const next: UserPlanProgress = {
      ...progress,
      updatedAt: new Date().toISOString(),
    };
    localStorage.setItem(getPlanStorageKey(progress.planId), JSON.stringify(next));
  } catch {
    // Ignore storage write errors cleanly
  }
}

export function resetPlanProgress(planId: string): UserPlanProgress {
  const empty = createEmptyProgress(planId);
  savePlanProgress(empty);
  return empty;
}

function sanitizeSubjectEntry(raw: unknown): UserSubjectProgress | null {
  if (!raw || typeof raw !== 'object') return null;
  const obj = raw as Record<string, unknown>;
  if (typeof obj.estado !== 'string' || !VALID_STATUSES.has(obj.estado)) {
    return null;
  }

  let nota: number | null = null;
  if (typeof obj.nota === 'number' && !Number.isNaN(obj.nota)) {
    if (obj.nota < 0 || obj.nota > 10) return null;
    nota = obj.nota;
  }

  return {
    estado: obj.estado as SubjectStatus,
    nota,
    cuatrimestre: typeof obj.cuatrimestre === 'string' ? obj.cuatrimestre : undefined,
    catedra: typeof obj.catedra === 'string' ? obj.catedra : undefined,
    observaciones:
      typeof obj.observaciones === 'string' ? obj.observaciones : undefined,
  };
}

function sanitizeRequirementEntry(raw: unknown): UserRequirementProgress | null {
  if (!raw || typeof raw !== 'object') return null;
  const obj = raw as Record<string, unknown>;
  if (typeof obj.estado !== 'string' || !VALID_REQ_STATUSES.has(obj.estado)) {
    return null;
  }
  return {
    estado: obj.estado as 'pendiente' | 'en_curso' | 'aprobado',
    valorActual: typeof obj.valorActual === 'number' ? obj.valorActual : null,
    nota: typeof obj.nota === 'number' ? obj.nota : null,
    observaciones:
      typeof obj.observaciones === 'string' ? obj.observaciones : undefined,
  };
}

function sanitizeElectiveEntry(raw: unknown): UserElectiveEntry | null {
  if (!raw || typeof raw !== 'object') return null;
  const obj = raw as Record<string, unknown>;
  if (typeof obj.id !== 'string' || typeof obj.nombre !== 'string') return null;
  if (obj.tipo !== 'optativa' && obj.tipo !== 'seminario') return null;
  if (typeof obj.estado !== 'string' || !VALID_STATUSES.has(obj.estado)) {
    return null;
  }
  return {
    id: obj.id,
    codigo: typeof obj.codigo === 'string' ? obj.codigo : undefined,
    nombre: obj.nombre,
    tipo: obj.tipo,
    estado: obj.estado as SubjectStatus,
    creditos: typeof obj.creditos === 'number' ? obj.creditos : undefined,
    nota: typeof obj.nota === 'number' ? obj.nota : null,
    cuatrimestre: typeof obj.cuatrimestre === 'string' ? obj.cuatrimestre : undefined,
  };
}

function sanitizeUserProgress(
  raw: unknown,
  fallbackPlanId: string
): UserPlanProgress | null {
  if (!raw || typeof raw !== 'object') return null;
  const obj = raw as Record<string, unknown>;

  const planId =
    typeof obj.planId === 'string' && obj.planId.trim()
      ? obj.planId
      : fallbackPlanId;

  const materias: Record<string, UserSubjectProgress> = {};
  if (obj.materias && typeof obj.materias === 'object') {
    for (const [id, entry] of Object.entries(
      obj.materias as Record<string, unknown>
    )) {
      const clean = sanitizeSubjectEntry(entry);
      if (clean) materias[id] = clean;
    }
  }

  const electivas: UserElectiveEntry[] = [];
  if (Array.isArray(obj.electivas)) {
    for (const item of obj.electivas) {
      const clean = sanitizeElectiveEntry(item);
      if (clean) electivas.push(clean);
    }
  }

  const idiomas: Record<string, UserRequirementProgress> = {};
  if (obj.idiomas && typeof obj.idiomas === 'object') {
    for (const [id, entry] of Object.entries(
      obj.idiomas as Record<string, unknown>
    )) {
      const clean = sanitizeRequirementEntry(entry);
      if (clean) idiomas[id] = clean;
    }
  }

  const otrosRequisitos: Record<string, UserRequirementProgress> = {};
  if (obj.otrosRequisitos && typeof obj.otrosRequisitos === 'object') {
    for (const [id, entry] of Object.entries(
      obj.otrosRequisitos as Record<string, unknown>
    )) {
      const clean = sanitizeRequirementEntry(entry);
      if (clean) otrosRequisitos[id] = clean;
    }
  }

  return {
    schemaVersion: typeof obj.schemaVersion === 'number' ? obj.schemaVersion : 1,
    planId,
    updatedAt:
      typeof obj.updatedAt === 'string'
        ? obj.updatedAt
        : new Date().toISOString(),
    materias,
    electivas,
    idiomas,
    otrosRequisitos,
  };
}

export function buildExportBackupJson(
  plan: CurriculumPlan,
  progress: UserPlanProgress
): string {
  const payload: ExportBackupPayload = {
    app: 'uba-curriculum-tracker',
    schemaVersion: 1,
    exportedAt: new Date().toISOString(),
    planId: plan.id,
    planNombre: plan.planNombre,
    carrera: plan.carrera,
    facultad: plan.facultad,
    progress,
  };
  return JSON.stringify(payload, null, 2);
}

export function downloadJsonFile(filename: string, content: string): void {
  const blob = new Blob([content], { type: 'application/json;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export type ImportValidationResult =
  | {
      ok: true;
      data: UserPlanProgress;
      importedSubjectsCount: number;
      warning?: string;
    }
  | {
      ok: false;
      error: string;
    };

export function validateAndParseImport(
  rawText: string,
  activePlan: CurriculumPlan
): ImportValidationResult {
  let parsed: unknown;
  try {
    parsed = JSON.parse(rawText);
  } catch {
    return {
      ok: false,
      error: 'El archivo no contiene JSON válido. Verificá que no esté dañado.',
    };
  }

  if (!parsed || typeof parsed !== 'object') {
    return {
      ok: false,
      error: 'La estructura del respaldo es inválida (se esperaba un objeto JSON).',
    };
  }

  const root = parsed as Record<string, unknown>;

  // Support both wrapped ExportBackupPayload and direct UserPlanProgress objects
  let candidateProgress: unknown = root;
  if (root.progress && typeof root.progress === 'object') {
    if (
      root.app !== undefined &&
      root.app !== 'uba-curriculum-tracker'
    ) {
      return {
        ok: false,
        error: 'El archivo pertenece a otra aplicación y no es compatible.',
      };
    }
    candidateProgress = root.progress;
  }

  if (!candidateProgress || typeof candidateProgress !== 'object') {
    return {
      ok: false,
      error: 'No se encontró el bloque "progress" dentro del respaldo.',
    };
  }

  const progObj = candidateProgress as Record<string, unknown>;
  if (!progObj.materias || typeof progObj.materias !== 'object') {
    return {
      ok: false,
      error:
        'El archivo no contiene el registro de "materias". Asegurate de subir un respaldo exportado del tracker.',
    };
  }

  const sourcePlanId =
    typeof progObj.planId === 'string'
      ? progObj.planId
      : typeof root.planId === 'string'
      ? root.planId
      : null;

  if (sourcePlanId && sourcePlanId !== activePlan.id) {
    return {
      ok: false,
      error: `Este respaldo corresponde al plan "${sourcePlanId}", pero actualmente tenés seleccionado "${activePlan.id}". Cambiá primero al plan correspondiente antes de importar.`,
    };
  }

  // Validate individual subject entries strictly
  const validSubjectIds = new Set(activePlan.materias.map((m) => m.id));
  const rawMaterias = progObj.materias as Record<string, unknown>;
  let ignoredSubjects = 0;

  for (const [id, entry] of Object.entries(rawMaterias)) {
    const clean = sanitizeSubjectEntry(entry);
    if (!clean) {
      return {
        ok: false,
        error: `La materia "${id}" tiene un estado o nota inválida (las notas deben ser entre 0 y 10).`,
      };
    }
    if (!validSubjectIds.has(id)) {
      ignoredSubjects += 1;
    }
  }

  const sanitized = sanitizeUserProgress(progObj, activePlan.id);
  if (!sanitized) {
    return {
      ok: false,
      error: 'No se pudo normalizar el contenido del respaldo.',
    };
  }

  // Filter out unknown subject IDs safely so stale keys don't pollute storage
  const filteredMaterias: Record<string, UserSubjectProgress> = {};
  for (const [id, entry] of Object.entries(sanitized.materias)) {
    if (validSubjectIds.has(id)) {
      filteredMaterias[id] = entry;
    }
  }

  const finalProgress: UserPlanProgress = {
    ...sanitized,
    planId: activePlan.id,
    materias: filteredMaterias,
  };

  return {
    ok: true,
    data: finalProgress,
    importedSubjectsCount: Object.keys(filteredMaterias).length,
    warning:
      ignoredSubjects > 0
        ? `Se omitieron ${ignoredSubjects} materia(s) del respaldo porque no figuran en el plan actual.`
        : undefined,
  };
}
