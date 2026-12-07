import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  ChevronRight,
  Clock,
  Lock,
  Unlock,
} from 'lucide-react';
import {
  CurriculumPlan,
  Subject,
  SubjectStatus,
  TramoTipo,
  UserElectiveEntry,
  UserSubjectProgress,
} from '../types/curriculum';
import {
  evaluateSubjectCorrelatives,
  getUnlockedSubjects,
} from '../utils/correlatives';

interface SubjectListProps {
  plan: CurriculumPlan;
  subjects: Subject[];
  progressMap: Record<string, UserSubjectProgress>;
  electivas?: UserElectiveEntry[];
  selectedSubjectId: string | null;
  onSelectSubject: (subjectId: string) => void;
  onChangeStatus: (subjectId: string, status: SubjectStatus) => void;
  onClearFilters: () => void;
}

const STATUS_OPTIONS: Array<{ value: SubjectStatus; label: string }> = [
  { value: 'pendiente', label: 'Pendiente' },
  { value: 'cursando', label: 'Cursando' },
  { value: 'regular', label: 'Regular (debe final)' },
  { value: 'aprobada', label: 'Aprobada' },
  { value: 'equivalencia', label: 'Equivalencia / CBC' },
];

export function SubjectList({
  plan,
  subjects,
  progressMap,
  electivas = [],
  selectedSubjectId,
  onSelectSubject,
  onChangeStatus,
  onClearFilters,
}: SubjectListProps) {
  if (plan.materias.length === 0) {
    return (
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-8 text-center">
        <BookOpen
          className="w-8 h-8 text-slate-400 mx-auto mb-3"
          aria-hidden="true"
        />
        <h3 className="font-display text-base font-semibold text-slate-900 dark:text-slate-100">
          Plan sin materias cargadas aún
        </h3>
        <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400 max-w-md mx-auto">
          Este plan de estudios aún no tiene materias cargadas para mostrar.
        </p>
      </div>
    );
  }

  if (subjects.length === 0) {
    return (
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-8 text-center">
        <h3 className="font-display text-base font-semibold text-slate-900 dark:text-slate-100">
          Ninguna materia coincide con los filtros actuales
        </h3>
        <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400">
          Probá limpiar la búsqueda o cambiar el filtro de estado y tramo.
        </p>
        <button
          type="button"
          onClick={onClearFilters}
          className="mt-4 px-4 py-2 text-xs font-medium rounded-lg bg-blue-700 hover:bg-blue-800 text-white transition-colors cursor-pointer"
        >
          Restablecer filtros
        </button>
      </div>
    );
  }

  const tramoOrder: TramoTipo[] = ['cbc', 'carrera'];
  const groupedByTramo = tramoOrder
    .map((tramo) => ({
      tramo,
      title:
        tramo === 'cbc'
          ? 'Ciclo Básico Común (CBC) / UBA XXI'
          : 'Tramo de Carrera / Facultad',
      items: subjects.filter((s) => (s.tramo === 'cbc' ? 'cbc' : 'carrera') === tramo),
    }))
    .filter((group) => group.items.length > 0);

  return (
    <div className="space-y-8">
      {groupedByTramo.map((tramoGroup) => {
        // Group subjects within tramo by ciclo / anio
        const cycleOrder: string[] = [];
        const byCycle = new Map<string, Subject[]>();

        for (const sub of tramoGroup.items) {
          const cycleLabel =
            sub.ciclo?.trim() ||
            (sub.anioSugerido ? `${sub.anioSugerido}° Año` : 'Materias del tramo');
          if (!byCycle.has(cycleLabel)) {
            byCycle.set(cycleLabel, []);
            cycleOrder.push(cycleLabel);
          }
          byCycle.get(cycleLabel)!.push(sub);
        }

        return (
          <section key={tramoGroup.tramo} className="space-y-4">
            <div className="flex items-baseline justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-2">
              <h2 className="font-display text-lg font-bold text-slate-900 dark:text-slate-100">
                {tramoGroup.title}
              </h2>
              <span className="text-xs font-mono text-slate-500 dark:text-slate-400 tabular-nums">
                {tramoGroup.items.length}{' '}
                {tramoGroup.items.length === 1 ? 'materia' : 'materias'}
              </span>
            </div>

            <div className="space-y-5">
              {cycleOrder.map((cycleName) => {
                const cycleSubjects = byCycle.get(cycleName)!;
                const showCycleSubheader =
                  cycleOrder.length > 1 || cycleName !== tramoGroup.title;

                return (
                  <div key={cycleName} className="space-y-2">
                    {showCycleSubheader && (
                      <h3 className="text-xs font-semibold text-slate-600 dark:text-slate-400 px-1">
                        {cycleName}
                      </h3>
                    )}

                    <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl divide-y divide-slate-100 dark:divide-slate-800 overflow-hidden">
                      {cycleSubjects.map((subject) => {
                        const evalResult = evaluateSubjectCorrelatives(
                          subject,
                          plan,
                          progressMap,
                          electivas
                        );
                        const unlocks = getUnlockedSubjects(subject.id, plan);
                        const userEntry = progressMap[subject.id];
                        const isSelected = selectedSubjectId === subject.id;

                        return (
                          <div
                            key={subject.id}
                            className={`px-4 py-3.5 transition-colors ${
                              isSelected
                                ? 'bg-blue-50/70 dark:bg-blue-950/30'
                                : 'hover:bg-slate-50/80 dark:hover:bg-slate-800/40'
                            }`}
                          >
                            <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
                              <div className="min-w-0 flex-1">
                                <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                                  <span className="font-mono text-xs font-medium text-slate-500 dark:text-slate-400 tabular-nums">
                                    {subject.codigo}
                                  </span>
                                  <span aria-hidden="true" className="text-slate-300 dark:text-slate-700">
                                    ·
                                  </span>
                                  <button
                                    type="button"
                                    onClick={() => onSelectSubject(subject.id)}
                                    className="text-left font-medium text-sm sm:text-[15px] text-slate-900 dark:text-slate-100 hover:text-blue-700 dark:hover:text-blue-400 transition-colors cursor-pointer"
                                  >
                                    {subject.nombre}
                                  </button>
                                </div>

                                <div className="mt-1.5 flex flex-wrap items-center gap-x-2.5 gap-y-1 text-xs text-slate-600 dark:text-slate-400">
                                  {/* Explicit Status with Icon + Label */}
                                  <StatusTextIndicator
                                    availability={evalResult.availability}
                                    status={evalResult.status}
                                    missingCount={evalResult.missingForEnroll.length}
                                    canTakeFinal={evalResult.canTakeFinal}
                                    missingFinalCount={evalResult.missingForFinal.length}
                                  />

                                  {typeof userEntry?.nota === 'number' && (
                                    <>
                                      <span aria-hidden="true">·</span>
                                      <span className="font-mono font-medium text-slate-800 dark:text-slate-200 tabular-nums">
                                        Nota: {userEntry.nota}
                                      </span>
                                    </>
                                  )}

                                  {subject.anioSugerido && (
                                    <>
                                      <span aria-hidden="true">·</span>
                                      <span className="tabular-nums">
                                        {subject.anioSugerido}° año
                                        {subject.cuatrimestreSugerido
                                          ? `, ${subject.cuatrimestreSugerido}° cuat.`
                                          : ''}
                                      </span>
                                    </>
                                  )}

                                  {typeof subject.cargaHoraria === 'number' && (
                                    <>
                                      <span aria-hidden="true">·</span>
                                      <span className="tabular-nums">
                                        {subject.cargaHoraria} hs/sem
                                      </span>
                                    </>
                                  )}

                                  {subject.esObligatoria === false && (
                                    <>
                                      <span aria-hidden="true">·</span>
                                      <span>Electiva / Optativa</span>
                                    </>
                                  )}

                                  {unlocks.length > 0 && (
                                    <>
                                      <span aria-hidden="true">·</span>
                                      <span className="tabular-nums">
                                        Desbloquea {unlocks.length}{' '}
                                        {unlocks.length === 1 ? 'materia' : 'materias'}
                                      </span>
                                    </>
                                  )}
                                </div>

                                {evalResult.availability === 'bloqueada' &&
                                  evalResult.missingForEnroll.length > 0 && (
                                    <p className="mt-1.5 text-xs text-slate-500 dark:text-slate-400">
                                      Requiere para cursar:{' '}
                                      {evalResult.missingForEnroll
                                        .map((m) =>
                                          m.shortLabel
                                            ? `${m.shortLabel} (${
                                                m.required === 'aprobada'
                                                  ? 'aprobada'
                                                  : 'regular'
                                              })`
                                            : `${m.codigo} (${
                                                m.required === 'aprobada'
                                                  ? 'aprobada'
                                                  : 'regular'
                                              })`
                                        )
                                        .join(', ')}
                                    </p>
                                  )}

                                {evalResult.hasInconsistency &&
                                  evalResult.inconsistencyReason && (
                                    <p className="mt-1.5 inline-flex items-center gap-1.5 text-xs text-amber-700 dark:text-amber-400">
                                      <AlertTriangle
                                        className="w-3.5 h-3.5 shrink-0"
                                        aria-hidden="true"
                                      />
                                      <span>{evalResult.inconsistencyReason}</span>
                                    </p>
                                  )}
                              </div>

                              <div className="flex items-center gap-2 shrink-0">
                                <select
                                  aria-label={`Estado de ${subject.nombre}`}
                                  value={evalResult.status}
                                  onChange={(e) =>
                                    onChangeStatus(
                                      subject.id,
                                      e.target.value as SubjectStatus
                                    )
                                  }
                                  className="h-9 px-2.5 text-xs font-medium rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-800 dark:text-slate-200 focus-visible:outline-2 focus-visible:outline-blue-600 cursor-pointer"
                                >
                                  {STATUS_OPTIONS.map((opt) => (
                                    <option key={opt.value} value={opt.value}>
                                      {opt.label}
                                    </option>
                                  ))}
                                </select>

                                <button
                                  type="button"
                                  onClick={() => onSelectSubject(subject.id)}
                                  aria-label={`Ver detalle de ${subject.nombre}`}
                                  className="inline-flex items-center gap-1 h-9 px-3 text-xs font-medium rounded-lg border border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
                                >
                                  <span>Detalle</span>
                                  <ChevronRight
                                    className="w-3.5 h-3.5"
                                    aria-hidden="true"
                                  />
                                </button>
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                );
              })}
            </div>
          </section>
        );
      })}
    </div>
  );
}

function StatusTextIndicator({
  availability,
  status,
  missingCount,
  canTakeFinal,
  missingFinalCount,
}: {
  availability: 'aprobada' | 'regular' | 'cursando' | 'habilitada' | 'bloqueada';
  status: SubjectStatus;
  missingCount: number;
  canTakeFinal: boolean;
  missingFinalCount: number;
}) {
  if (availability === 'aprobada') {
    return (
      <span className="inline-flex items-center gap-1 font-medium text-emerald-700 dark:text-emerald-400">
        <CheckCircle2 className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>
          {status === 'equivalencia' ? 'Equivalencia / CBC' : 'Aprobada'}
        </span>
      </span>
    );
  }

  if (availability === 'regular') {
    return (
      <span className="inline-flex items-center gap-1 font-medium text-amber-700 dark:text-amber-400">
        <Clock className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>
          Regular (debe final
          {!canTakeFinal && missingFinalCount > 0
            ? ` · faltan ${missingFinalCount} para final`
            : ' · habilitada para final'}
          )
        </span>
      </span>
    );
  }

  if (availability === 'cursando') {
    return (
      <span className="inline-flex items-center gap-1 font-medium text-blue-700 dark:text-blue-400">
        <BookOpen className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>En curso</span>
      </span>
    );
  }

  if (availability === 'habilitada') {
    return (
      <span className="inline-flex items-center gap-1 font-medium text-sky-700 dark:text-sky-400">
        <Unlock className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>Habilitada para cursar</span>
      </span>
    );
  }

  return (
    <span className="inline-flex items-center gap-1 font-medium text-slate-500 dark:text-slate-400">
      <Lock className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
      <span className="tabular-nums">
        Bloqueada ({missingCount}{' '}
        {missingCount === 1 ? 'correlativa' : 'correlativas'})
      </span>
    </span>
  );
}
