import {
  CorrelativeCondition,
  CorrelativeRule,
  CurriculumPlan,
  Subject,
  SubjectStatus,
  UserElectiveEntry,
  UserSubjectProgress,
} from '../types/curriculum';

export interface MissingCorrelative {
  materiaId: string;
  codigo: string;
  nombre: string;
  required: CorrelativeCondition;
  currentStatus: SubjectStatus;
  notFoundInPlan?: boolean;
  shortLabel?: string;
}

export interface EvaluatedRuleDetail {
  key: string;
  kind:
    | 'materia'
    | 'tramoCompleto'
    | 'anyOf'
    | 'cantidadMinima'
    | 'creditosMinimos';
  label: string;
  required: CorrelativeCondition;
  satisfied: boolean;
  statusText: string;
  linkedSubjects: Array<{
    subject: Subject;
    status: SubjectStatus;
    satisfied: boolean;
  }>;
}

export interface UnlockedSubjectInfo {
  materia: Subject;
  forCursar: boolean;
  forFinal: boolean;
  condicionCursar?: CorrelativeCondition;
  condicionFinal?: CorrelativeCondition;
}

export type SubjectAvailability =
  | 'aprobada'
  | 'regular'
  | 'cursando'
  | 'habilitada'
  | 'bloqueada';

export interface SubjectEvaluation {
  status: SubjectStatus;
  availability: SubjectAvailability;
  canEnroll: boolean;
  canTakeFinal: boolean;
  missingForEnroll: MissingCorrelative[];
  missingForFinal: MissingCorrelative[];
  hasInconsistency: boolean;
  inconsistencyReason: string | null;
}

const STATUS_SHORT_LABELS: Record<SubjectStatus, string> = {
  pendiente: 'Pendiente',
  cursando: 'Cursando',
  regular: 'Regularizada',
  aprobada: 'Aprobada',
  equivalencia: 'Equivalencia / CBC',
};

export function isSubjectApproved(status: SubjectStatus): boolean {
  return status === 'aprobada' || status === 'equivalencia';
}

export function isConditionSatisfied(
  currentStatus: SubjectStatus,
  required: CorrelativeCondition
): boolean {
  if (required === 'aprobada') {
    return currentStatus === 'aprobada' || currentStatus === 'equivalencia';
  }
  return (
    currentStatus === 'regular' ||
    currentStatus === 'aprobada' ||
    currentStatus === 'equivalencia'
  );
}

function getPoolForScope(
  plan: CurriculumPlan,
  subjectById: Map<string, Subject>,
  targetSubjectId: string,
  opts: {
    tramo?: 'cbc' | 'carrera';
    ciclo?: string;
    materiaIds?: string[];
    excludeIds?: string[];
  }
): Subject[] {
  const excluded = new Set<string>([targetSubjectId, ...(opts.excludeIds ?? [])]);

  if (Array.isArray(opts.materiaIds) && opts.materiaIds.length > 0) {
    const pool: Subject[] = [];
    for (const id of opts.materiaIds) {
      if (excluded.has(id)) continue;
      const found = subjectById.get(id);
      if (found) pool.push(found);
    }
    return pool;
  }

  return plan.materias.filter((m) => {
    if (excluded.has(m.id)) return false;
    if (opts.tramo && m.tramo !== opts.tramo) return false;
    if (opts.ciclo && (m.ciclo?.trim() ?? '') !== opts.ciclo.trim()) {
      return false;
    }
    return true;
  });
}

function doesSubjectMatchRuleScope(
  candidateSubjectId: string,
  targetSubject: Subject,
  rule: CorrelativeRule,
  plan: CurriculumPlan,
  subjectById: Map<string, Subject>,
  defaultCondition: CorrelativeCondition
): { matches: boolean; condicion: CorrelativeCondition } {
  if (typeof rule === 'string') {
    return {
      matches: rule === candidateSubjectId,
      condicion: defaultCondition,
    };
  }

  const cond = rule.condicion ?? defaultCondition;

  if (rule.tipo === 'anyOf') {
    return {
      matches: rule.opciones.includes(candidateSubjectId),
      condicion: cond,
    };
  }

  if (rule.tipo === 'tramoCompleto' || rule.tipo === 'cantidadMinima') {
    const pool = getPoolForScope(plan, subjectById, targetSubject.id, {
      tramo: rule.tramo,
      ciclo: rule.ciclo,
      materiaIds: rule.tipo === 'cantidadMinima' ? rule.materiaIds : undefined,
      excludeIds: rule.excludeIds,
    });
    return {
      matches: pool.some((m) => m.id === candidateSubjectId),
      condicion: cond,
    };
  }

  if (rule.tipo === 'creditosMinimos') {
    return {
      matches: false,
      condicion: cond,
    };
  }

  return {
    matches: rule.materiaId === candidateSubjectId,
    condicion: cond,
  };
}

export function evaluateCorrelativeRuleDetail(
  rawRule: CorrelativeRule,
  index: number,
  targetSubjectId: string,
  plan: CurriculumPlan,
  subjectById: Map<string, Subject>,
  progressMap: Record<string, UserSubjectProgress>,
  defaultCondition: CorrelativeCondition,
  electivas: UserElectiveEntry[] = []
): { detail: EvaluatedRuleDetail; missing: MissingCorrelative | null } {
  if (typeof rawRule === 'string' || 'materiaId' in rawRule) {
    const materiaId = typeof rawRule === 'string' ? rawRule : rawRule.materiaId;
    const condicion =
      typeof rawRule === 'string'
        ? defaultCondition
        : rawRule.condicion ?? defaultCondition;
    const reqSubject = subjectById.get(materiaId);
    const reqStatus: SubjectStatus =
      progressMap[materiaId]?.estado ?? 'pendiente';

    if (!reqSubject) {
      return {
        detail: {
          key: `mat-${materiaId}-${condicion}-${index}`,
          kind: 'materia',
          label: `Materia no encontrada (${materiaId})`,
          required: condicion,
          satisfied: false,
          statusText: 'No encontrada en el plan',
          linkedSubjects: [],
        },
        missing: {
          materiaId,
          codigo: materiaId,
          nombre: `Materia no encontrada (${materiaId})`,
          required: condicion,
          currentStatus: 'pendiente',
          notFoundInPlan: true,
        },
      };
    }

    const ok = isConditionSatisfied(reqStatus, condicion);
    return {
      detail: {
        key: `mat-${materiaId}-${condicion}-${index}`,
        kind: 'materia',
        label: `${reqSubject.codigo} · ${reqSubject.nombre}`,
        required: condicion,
        satisfied: ok,
        statusText: `Exige: ${
          condicion === 'aprobada' ? 'Aprobada' : 'Regularizada'
        } · Actual: ${STATUS_SHORT_LABELS[reqStatus]}`,
        linkedSubjects: [
          { subject: reqSubject, status: reqStatus, satisfied: ok },
        ],
      },
      missing: ok
        ? null
        : {
            materiaId,
            codigo: reqSubject.codigo,
            nombre: reqSubject.nombre,
            required: condicion,
            currentStatus: reqStatus,
          },
    };
  }

  if (rawRule.tipo === 'tramoCompleto') {
    const condicion = rawRule.condicion ?? defaultCondition;
    const pool = getPoolForScope(plan, subjectById, targetSubjectId, {
      tramo: rawRule.tramo,
      ciclo: rawRule.ciclo,
      excludeIds: rawRule.excludeIds,
    });
    const metCount = pool.filter((m) =>
      isConditionSatisfied(progressMap[m.id]?.estado ?? 'pendiente', condicion)
    ).length;
    const ok = pool.length > 0 && metCount === pool.length;
    const label =
      rawRule.label ??
      (rawRule.ciclo
        ? `${rawRule.ciclo} completo`
        : rawRule.tramo === 'cbc'
          ? 'CBC completo'
          : 'Tramo completo');
    const condText = condicion === 'aprobada' ? 'aprobadas' : 'regularizadas';

    return {
      detail: {
        key: `tramo-${label}-${condicion}-${index}`,
        kind: 'tramoCompleto',
        label,
        required: condicion,
        satisfied: ok,
        statusText: `${metCount} de ${pool.length} ${condText}`,
        linkedSubjects: [],
      },
      missing: ok
        ? null
        : {
            materiaId: `tramo:${label}`,
            codigo: label,
            nombre: `${label} (${metCount}/${pool.length})`,
            shortLabel: `${label} (${metCount}/${pool.length})`,
            required: condicion,
            currentStatus: 'pendiente',
          },
    };
  }

  if (rawRule.tipo === 'anyOf') {
    const condicion = rawRule.condicion ?? defaultCondition;
    const linked = rawRule.opciones
      .map((id) => subjectById.get(id))
      .filter((s): s is Subject => Boolean(s))
      .map((sub) => {
        const status = progressMap[sub.id]?.estado ?? 'pendiente';
        return {
          subject: sub,
          status,
          satisfied: isConditionSatisfied(status, condicion),
        };
      });

    const ok = linked.some((item) => item.satisfied);
    const defaultLabel =
      linked.length > 0
        ? linked.map((i) => i.subject.nombre).join(' o ')
        : rawRule.opciones.join(' o ');
    const label = rawRule.label ?? defaultLabel;
    const condText = condicion === 'aprobada' ? 'Aprobada' : 'Regularizada';

    return {
      detail: {
        key: `anyof-${rawRule.opciones.join('-')}-${index}`,
        kind: 'anyOf',
        label,
        required: condicion,
        satisfied: ok,
        statusText: ok
          ? `Cumplida (exige al menos 1 ${condText.toLowerCase()})`
          : `Exige al menos 1 ${condText.toLowerCase()}`,
        linkedSubjects: linked,
      },
      missing: ok
        ? null
        : {
            materiaId: `anyOf:${rawRule.opciones.join('|')}`,
            codigo: label,
            nombre: label,
            shortLabel: label,
            required: condicion,
            currentStatus: 'pendiente',
          },
    };
  }

  if (rawRule.tipo === 'creditosMinimos') {
    const condicion = rawRule.condicion ?? defaultCondition;
    const excluded = new Set<string>([
      targetSubjectId,
      ...(rawRule.excludeIds ?? []),
    ]);
    let earnedCredits = 0;

    for (const m of plan.materias) {
      if (excluded.has(m.id)) continue;
      if (rawRule.tramo && m.tramo !== rawRule.tramo) continue;
      const st = progressMap[m.id]?.estado ?? 'pendiente';
      if (isConditionSatisfied(st, condicion)) {
        earnedCredits += typeof m.creditos === 'number' ? m.creditos : 0;
      }
    }

    const shouldIncludeElectivas =
      rawRule.includeElectivas ?? rawRule.tramo !== 'cbc';
    if (shouldIncludeElectivas) {
      for (const el of electivas) {
        if (isConditionSatisfied(el.estado, condicion)) {
          earnedCredits += typeof el.creditos === 'number' ? el.creditos : 0;
        }
      }
    }

    const ok = earnedCredits >= rawRule.creditos;
    const condText = condicion === 'aprobada' ? 'aprobados' : 'regularizados';
    const label =
      rawRule.label ??
      `${rawRule.creditos} créditos ${condText}${
        rawRule.tramo === 'carrera'
          ? ' (Segundo Ciclo)'
          : rawRule.tramo === 'cbc'
            ? ' (CBC)'
            : ''
      }`;

    return {
      detail: {
        key: `credits-${rawRule.creditos}-${rawRule.tramo ?? 'all'}-${condicion}-${index}`,
        kind: 'creditosMinimos',
        label,
        required: condicion,
        satisfied: ok,
        statusText: `${earnedCredits} de ${rawRule.creditos} créditos ${condText}`,
        linkedSubjects: [],
      },
      missing: ok
        ? null
        : {
            materiaId: `creditos:${rawRule.creditos}`,
            codigo: `${rawRule.creditos} cr.`,
            nombre: label,
            shortLabel: `${rawRule.creditos} cr. (${earnedCredits}/${rawRule.creditos})`,
            required: condicion,
            currentStatus: 'pendiente',
          },
    };
  }

  // cantidadMinima
  const condicion = rawRule.condicion ?? defaultCondition;
  const pool = getPoolForScope(plan, subjectById, targetSubjectId, {
    tramo: rawRule.tramo,
    ciclo: rawRule.ciclo,
    materiaIds: rawRule.materiaIds,
    excludeIds: rawRule.excludeIds,
  });

  const linked = pool.map((sub) => {
    const status = progressMap[sub.id]?.estado ?? 'pendiente';
    return {
      subject: sub,
      status,
      satisfied: isConditionSatisfied(status, condicion),
    };
  });
  const metCount = linked.filter((i) => i.satisfied).length;
  const ok = metCount >= rawRule.cantidad;
  const condText = condicion === 'aprobada' ? 'aprobadas' : 'regularizadas';
  const label =
    rawRule.label ??
    `${rawRule.cantidad} ${
      rawRule.cantidad === 1 ? 'materia' : 'materias'
    } ${condText} (${rawRule.ciclo ?? 'del plan'})`;

  return {
    detail: {
      key: `min-${rawRule.cantidad}-${rawRule.ciclo ?? 'pool'}-${index}`,
      kind: 'cantidadMinima',
      label,
      required: condicion,
      satisfied: ok,
      statusText: `${metCount} de ${rawRule.cantidad} requeridas (${condText})`,
      linkedSubjects: linked.length <= 12 ? linked : [],
    },
    missing: ok
      ? null
      : {
          materiaId: `min:${label}`,
          codigo: label,
          nombre: `${label} (${metCount}/${rawRule.cantidad})`,
          shortLabel: `${label} (${metCount}/${rawRule.cantidad})`,
          required: condicion,
          currentStatus: 'pendiente',
        },
  };
}

export function evaluateSubjectCorrelatives(
  subject: Subject,
  plan: CurriculumPlan,
  progressMap: Record<string, UserSubjectProgress>,
  electivas: UserElectiveEntry[] = []
): SubjectEvaluation {
  const subjectById = new Map<string, Subject>();
  for (const m of plan.materias) {
    subjectById.set(m.id, m);
  }

  const defaultCursar = plan.reglaCorrelativasPorDefecto?.paraCursar ?? 'regular';
  const defaultFinal = plan.reglaCorrelativasPorDefecto?.paraFinal ?? 'aprobada';

  const currentStatus: SubjectStatus =
    progressMap[subject.id]?.estado ?? 'pendiente';

  const missingForEnroll: MissingCorrelative[] = [];
  (subject.correlativasCursar ?? []).forEach((rawRule, index) => {
    const { missing } = evaluateCorrelativeRuleDetail(
      rawRule,
      index,
      subject.id,
      plan,
      subjectById,
      progressMap,
      defaultCursar,
      electivas
    );
    if (missing) {
      missingForEnroll.push(missing);
    }
  });

  const missingForFinal: MissingCorrelative[] = [];
  (subject.correlativasFinal ?? []).forEach((rawRule, index) => {
    const { missing } = evaluateCorrelativeRuleDetail(
      rawRule,
      index,
      subject.id,
      plan,
      subjectById,
      progressMap,
      defaultFinal,
      electivas
    );
    if (missing) {
      missingForFinal.push(missing);
    }
  });

  const canEnroll = missingForEnroll.length === 0;
  const canTakeFinal = missingForFinal.length === 0;

  let availability: SubjectAvailability;
  if (isSubjectApproved(currentStatus)) {
    availability = 'aprobada';
  } else if (currentStatus === 'regular') {
    availability = 'regular';
  } else if (currentStatus === 'cursando') {
    availability = 'cursando';
  } else if (canEnroll) {
    availability = 'habilitada';
  } else {
    availability = 'bloqueada';
  }

  let hasInconsistency = false;
  let inconsistencyReason: string | null = null;

  if (
    (currentStatus === 'cursando' || currentStatus === 'regular') &&
    !canEnroll
  ) {
    hasInconsistency = true;
    inconsistencyReason =
      'Registrada como cursando o regular, pero faltan correlativas para cursar.';
  } else if (isSubjectApproved(currentStatus) && (!canEnroll || !canTakeFinal)) {
    hasInconsistency = true;
    inconsistencyReason =
      'Registrada como aprobada, pero tiene correlativas previas sin cumplir en el tracker.';
  }

  return {
    status: currentStatus,
    availability,
    canEnroll,
    canTakeFinal,
    missingForEnroll,
    missingForFinal,
    hasInconsistency,
    inconsistencyReason,
  };
}

export function getUnlockedSubjects(
  subjectId: string,
  plan: CurriculumPlan
): UnlockedSubjectInfo[] {
  const defaultCursar = plan.reglaCorrelativasPorDefecto?.paraCursar ?? 'regular';
  const defaultFinal = plan.reglaCorrelativasPorDefecto?.paraFinal ?? 'aprobada';

  const subjectById = new Map<string, Subject>();
  for (const m of plan.materias) {
    subjectById.set(m.id, m);
  }

  const result: UnlockedSubjectInfo[] = [];

  for (const candidate of plan.materias) {
    if (candidate.id === subjectId) continue;

    let forCursar = false;
    let forFinal = false;
    let condicionCursar: CorrelativeCondition | undefined;
    let condicionFinal: CorrelativeCondition | undefined;

    for (const raw of candidate.correlativasCursar ?? []) {
      const check = doesSubjectMatchRuleScope(
        subjectId,
        candidate,
        raw,
        plan,
        subjectById,
        defaultCursar
      );
      if (check.matches) {
        forCursar = true;
        condicionCursar = check.condicion;
      }
    }

    for (const raw of candidate.correlativasFinal ?? []) {
      const check = doesSubjectMatchRuleScope(
        subjectId,
        candidate,
        raw,
        plan,
        subjectById,
        defaultFinal
      );
      if (check.matches) {
        forFinal = true;
        condicionFinal = check.condicion;
      }
    }

    if (forCursar || forFinal) {
      result.push({
        materia: candidate,
        forCursar,
        forFinal,
        condicionCursar,
        condicionFinal,
      });
    }
  }

  return result;
}
