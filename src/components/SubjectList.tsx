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
      <div className="bg-uba-surface dark:bg-uba-night-surface border border-uba-border dark:border-uba-night-border rounded-xl p-8 text-center">
        <BookOpen
          className="w-8 h-8 text-uba-ink-subtle dark:text-uba-night-ink-subtle mx-auto mb-3"
          aria-hidden="true"
        />
        <h3 className="font-display text-base font-semibold text-uba-navy dark:text-uba-night-ink">
          Plan sin materias cargadas aún
        </h3>
        <p className="mt-1.5 text-sm text-uba-ink-muted dark:text-uba-night-ink-muted max-w-md mx-auto">
          Este plan de estudios aún no tiene materias cargadas para mostrar.
        </p>
      </div>
    );
  }

  if (subjects.length === 0) {
    return (
      <div className="bg-uba-surface dark:bg-uba-night-surface border border-uba-border dark:border-uba-night-border rounded-xl p-8 text-center">
        <h3 className="font-display text-base font-semibold text-uba-navy dark:text-uba-night-ink">
          Ninguna materia coincide con los filtros actuales
        </h3>
        <p className="mt-1.5 text-sm text-uba-ink-muted dark:text-uba-night-ink-muted">
          Probá limpiar la búsqueda o cambiar el filtro de estado y tramo.
        </p>
        <button
          type="button"
          onClick={onClearFilters}
          className="mt-4 px-4 py-2 text-xs font-medium rounded-lg bg-uba-navy hover:bg-uba-navy-deep dark:bg-uba-navy-dark-btn dark:hover:bg-uba-navy-dark-btn-hover text-white transition-colors cursor-pointer"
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
            <div className="flex items-baseline justify-between gap-4 border-b border-uba-border-strong dark:border-uba-night-border-strong pb-2">
              <h2 className="font-display text-xl font-semibold text-uba-navy dark:text-uba-night-ink">
                {tramoGroup.title}
              </h2>
              <span className="text-xs font-mono text-uba-ink-subtle dark:text-uba-night-ink-muted tabular-nums">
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
                      <h3 className="text-xs font-semibold text-uba-navy/80 dark:text-uba-celeste-light px-1">
                        {cycleName}
                      </h3>
                    )}

                    <div className="bg-uba-surface dark:bg-uba-night-surface border border-uba-border dark:border-uba-night-border rounded-xl divide-y divide-uba-border/70 dark:divide-uba-night-border overflow-hidden">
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
                                ? 'bg-[#EBF1F8] dark:bg-uba-night-muted'
                                : 'hover:bg-uba-surface-muted/60 dark:hover:bg-uba-night-muted/50'
                            }`}
                          >
                            <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
                              <div className="min-w-0 flex-1">
                                <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                                  <span className="font-mono text-xs font-medium text-uba-ink-subtle dark:text-uba-night-ink-muted tabular-nums">
                                    {subject.codigo}
                                  </span>
                                  <span aria-hidden="true" className="text-uba-border-strong dark:text-uba-night-border-strong">
                                    ·
                                  </span>
                                  <button
                                    type="button"
                                    onClick={() => onSelectSubject(subject.id)}
                                    className="text-left font-medium text-sm sm:text-[15px] text-uba-ink dark:text-uba-night-ink hover:text-uba-navy dark:hover:text-uba-celeste-light transition-colors cursor-pointer"
                                  >
                                    {subject.nombre}
                                  </button>
                                </div>

                                <div className="mt-1.5 flex flex-wrap items-center gap-x-2.5 gap-y-1 text-xs text-uba-ink-muted dark:text-uba-night-ink-muted">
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
                                      <span className="font-mono font-medium text-uba-navy dark:text-uba-night-ink tabular-nums">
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
                                    <p className="mt-1.5 text-xs text-uba-ink-subtle dark:text-uba-night-ink-muted">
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
                                  className="h-9 px-2.5 text-xs font-medium rounded-lg border border-uba-border-strong dark:border-uba-night-border-strong bg-uba-surface dark:bg-uba-night-input text-uba-ink dark:text-uba-night-ink focus-visible:outline-2 focus-visible:outline-uba-navy dark:focus-visible:outline-uba-celeste-light cursor-pointer"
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
                                  className="inline-flex items-center gap-1 h-9 px-3 text-xs font-medium rounded-lg border border-uba-border-strong dark:border-uba-night-border-strong text-uba-navy dark:text-uba-night-ink hover:bg-uba-surface-muted dark:hover:bg-uba-night-muted transition-colors whitespace-nowrap shrink-0 cursor-pointer"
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
      <span className="inline-flex items-center gap-1 font-medium text-uba-navy dark:text-uba-celeste-light">
        <BookOpen className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>En curso</span>
      </span>
    );
  }

  if (availability === 'habilitada') {
    return (
      <span className="inline-flex items-center gap-1 font-medium text-[#1D6BA0] dark:text-[#78BCEB]">
        <Unlock className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>Habilitada para cursar</span>
      </span>
    );
  }

  return (
    <span className="inline-flex items-center gap-1 font-medium text-uba-ink-subtle dark:text-uba-night-ink-subtle">
      <Lock className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
      <span className="tabular-nums">
        Bloqueada ({missingCount}{' '}
        {missingCount === 1 ? 'correlativa' : 'correlativas'})
      </span>
    </span>
  );
}
