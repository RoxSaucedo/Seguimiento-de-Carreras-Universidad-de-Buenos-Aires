import {
  CurriculumPlan,
  TramoTipo,
  UserPlanProgress,
} from '../types/curriculum';
import {
  evaluateSubjectCorrelatives,
  isSubjectApproved,
} from './correlatives';

export interface TramoBreakdown {
  tramo: TramoTipo;
  label: string;
  total: number;
  approved: number;
  regular: number;
  cursando: number;
  pending: number;
  percentage: number;
}

export interface CycleBreakdown {
  ciclo: string;
  tramo: TramoTipo;
  total: number;
  approved: number;
  percentage: number;
}

export interface PlanMetrics {
  totalSubjects: number;
  approvedCount: number;
  regularCount: number;
  cursandoCount: number;
  pendingCount: number;
  remainingCount: number;
  unlockedToEnrollCount: number;
  blockedCount: number;
  percentage: number;
  averageGrade: number | null;
  gradedSubjectsCount: number;
  tramos: TramoBreakdown[];
  cycles: CycleBreakdown[];
  complementary: {
    optativasApproved: number;
    optativasRequired: number;
    optativasCreditsApproved: number;
    optativasCreditsRequired: number;
    seminariosApproved: number;
    seminariosRequired: number;
    idiomasApproved: number;
    idiomasTotal: number;
    otrosApproved: number;
    otrosTotal: number;
  };
}

export function computePlanMetrics(
  plan: CurriculumPlan,
  progress: UserPlanProgress
): PlanMetrics {
  const totalSubjects = plan.materias.length;
  let approvedCount = 0;
  let regularCount = 0;
  let cursandoCount = 0;
  let pendingCount = 0;
  let unlockedToEnrollCount = 0;
  let blockedCount = 0;

  let gradeSum = 0;
  let gradedSubjectsCount = 0;

  const tramoStats: Record<
    TramoTipo,
    { total: number; approved: number; regular: number; cursando: number; pending: number }
  > = {
    cbc: { total: 0, approved: 0, regular: 0, cursando: 0, pending: 0 },
    carrera: { total: 0, approved: 0, regular: 0, cursando: 0, pending: 0 },
  };

  const cycleMap = new Map<string, { tramo: TramoTipo; total: number; approved: number }>();

  for (const subject of plan.materias) {
    const evalResult = evaluateSubjectCorrelatives(
      subject,
      plan,
      progress.materias,
      progress.electivas
    );
    const status = evalResult.status;
    const tramo: TramoTipo = subject.tramo === 'cbc' ? 'cbc' : 'carrera';
    const cycleName =
      subject.ciclo?.trim() ||
      (tramo === 'cbc' ? 'CBC / UBA XXI' : 'Tramo de Carrera');

    tramoStats[tramo].total += 1;

    if (!cycleMap.has(cycleName)) {
      cycleMap.set(cycleName, { tramo, total: 0, approved: 0 });
    }
    const cycleEntry = cycleMap.get(cycleName)!;
    cycleEntry.total += 1;

    if (isSubjectApproved(status)) {
      approvedCount += 1;
      tramoStats[tramo].approved += 1;
      cycleEntry.approved += 1;

      const userNote = progress.materias[subject.id]?.nota;
      if (typeof userNote === 'number' && !Number.isNaN(userNote) && userNote >= 0) {
        gradeSum += userNote;
        gradedSubjectsCount += 1;
      }
    } else if (status === 'regular') {
      regularCount += 1;
      tramoStats[tramo].regular += 1;
    } else if (status === 'cursando') {
      cursandoCount += 1;
      tramoStats[tramo].cursando += 1;
    } else {
      pendingCount += 1;
      tramoStats[tramo].pending += 1;
      if (evalResult.canEnroll) {
        unlockedToEnrollCount += 1;
      } else {
        blockedCount += 1;
      }
    }
  }

  // Include graded approved electives in average if they have numeric grades
  for (const electiva of progress.electivas) {
    if (
      isSubjectApproved(electiva.estado) &&
      typeof electiva.nota === 'number' &&
      !Number.isNaN(electiva.nota) &&
      electiva.nota >= 0
    ) {
      gradeSum += electiva.nota;
      gradedSubjectsCount += 1;
    }
  }

  const remainingCount = Math.max(0, totalSubjects - approvedCount);
  const percentage =
    totalSubjects > 0 ? Math.round((approvedCount / totalSubjects) * 1000) / 10 : 0;
  const averageGrade =
    gradedSubjectsCount > 0
      ? Math.round((gradeSum / gradedSubjectsCount) * 100) / 100
      : null;

  const tramos: TramoBreakdown[] = (['cbc', 'carrera'] as TramoTipo[])
    .filter((key) => tramoStats[key].total > 0)
    .map((key) => {
      const s = tramoStats[key];
      return {
        tramo: key,
        label: key === 'cbc' ? 'CBC / UBA XXI' : 'Tramo de Carrera',
        total: s.total,
        approved: s.approved,
        regular: s.regular,
        cursando: s.cursando,
        pending: s.pending,
        percentage: s.total > 0 ? Math.round((s.approved / s.total) * 1000) / 10 : 0,
      };
    });

  const cycles: CycleBreakdown[] = Array.from(cycleMap.entries()).map(
    ([ciclo, data]) => ({
      ciclo,
      tramo: data.tramo,
      total: data.total,
      approved: data.approved,
      percentage:
        data.total > 0 ? Math.round((data.approved / data.total) * 1000) / 10 : 0,
    })
  );

  const comp = plan.requisitosComplementarios;
  const optativasApprovedList = progress.electivas.filter(
    (e) => e.tipo === 'optativa' && isSubjectApproved(e.estado)
  );
  const seminariosApprovedList = progress.electivas.filter(
    (e) => e.tipo === 'seminario' && isSubjectApproved(e.estado)
  );

  const optativasCreditsApproved = optativasApprovedList.reduce(
    (acc, item) => acc + (typeof item.creditos === 'number' ? item.creditos : 0),
    0
  );

  const idiomas = comp?.idiomas ?? [];
  const idiomasApproved = idiomas.filter(
    (lang) => progress.idiomas[lang.id]?.estado === 'aprobado'
  ).length;

  const otros = comp?.otrosRequisitos ?? [];
  const otrosApproved = otros.filter(
    (req) => progress.otrosRequisitos[req.id]?.estado === 'aprobado'
  ).length;

  return {
    totalSubjects,
    approvedCount,
    regularCount,
    cursandoCount,
    pendingCount,
    remainingCount,
    unlockedToEnrollCount,
    blockedCount,
    percentage,
    averageGrade,
    gradedSubjectsCount,
    tramos,
    cycles,
    complementary: {
      optativasApproved: optativasApprovedList.length,
      optativasRequired: comp?.optativas?.requeridasCantidad ?? 0,
      optativasCreditsApproved,
      optativasCreditsRequired: comp?.optativas?.requeridosCreditos ?? 0,
      seminariosApproved: seminariosApprovedList.length,
      seminariosRequired: comp?.seminarios?.requeridosCantidad ?? 0,
      idiomasApproved,
      idiomasTotal: idiomas.length,
      otrosApproved,
      otrosTotal: otros.length,
    },
  };
}
