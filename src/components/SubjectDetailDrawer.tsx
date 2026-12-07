import { useEffect } from 'react';
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Lock,
  X,
} from 'lucide-react';
import {
  CurriculumPlan,
  Subject,
  SubjectStatus,
  UserElectiveEntry,
  UserSubjectProgress,
} from '../types/curriculum';
import {
  EvaluatedRuleDetail,
  evaluateCorrelativeRuleDetail,
  evaluateSubjectCorrelatives,
  getUnlockedSubjects,
} from '../utils/correlatives';

interface SubjectDetailDrawerProps {
  plan: CurriculumPlan;
  subject: Subject | null;
  progressMap: Record<string, UserSubjectProgress>;
  electivas?: UserElectiveEntry[];
  onClose: () => void;
  onSelectSubject: (subjectId: string) => void;
  onUpdateSubject: (subjectId: string, next: UserSubjectProgress) => void;
}

const STATUS_LABELS: Record<SubjectStatus, string> = {
  pendiente: 'Pendiente',
  cursando: 'Cursando',
  regular: 'Regularizada (debe final)',
  aprobada: 'Aprobada con final / promoción',
  equivalencia: 'Equivalencia / CBC aprobado',
};

export function SubjectDetailDrawer({
  plan,
  subject,
  progressMap,
  electivas = [],
  onClose,
  onSelectSubject,
  onUpdateSubject,
}: SubjectDetailDrawerProps) {
  useEffect(() => {
    if (!subject) return;
    const handleKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKey);
    return () => window.removeEventListener('keydown', handleKey);
  }, [subject, onClose]);

  if (!subject) return null;

  const entry: UserSubjectProgress = progressMap[subject.id] ?? {
    estado: 'pendiente',
    nota: null,
    cuatrimestre: '',
    catedra: '',
    observaciones: '',
  };

  const evalResult = evaluateSubjectCorrelatives(
    subject,
    plan,
    progressMap,
    electivas
  );
  const unlocks = getUnlockedSubjects(subject.id, plan);
  const subjectById = new Map(plan.materias.map((m) => [m.id, m]));
  const defaultCursar = plan.reglaCorrelativasPorDefecto?.paraCursar ?? 'regular';
  const defaultFinal = plan.reglaCorrelativasPorDefecto?.paraFinal ?? 'aprobada';

  const cursarRules: EvaluatedRuleDetail[] = (
    subject.correlativasCursar ?? []
  ).map(
    (r, idx) =>
      evaluateCorrelativeRuleDetail(
        r,
        idx,
        subject.id,
        plan,
        subjectById,
        progressMap,
        defaultCursar,
        electivas
      ).detail
  );

  const finalRules: EvaluatedRuleDetail[] = (
    subject.correlativasFinal ?? []
  ).map(
    (r, idx) =>
      evaluateCorrelativeRuleDetail(
        r,
        idx,
        subject.id,
        plan,
        subjectById,
        progressMap,
        defaultFinal,
        electivas
      ).detail
  );

  const handleFieldChange = (patch: Partial<UserSubjectProgress>) => {
    onUpdateSubject(subject.id, {
      ...entry,
      ...patch,
    });
  };

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end bg-slate-950/40 backdrop-blur-[1px]"
      role="dialog"
      aria-modal="true"
      aria-labelledby="drawer-subject-title"
      onClick={onClose}
    >
      <aside
        className="w-full max-w-lg h-full bg-white dark:bg-slate-900 border-l border-slate-200 dark:border-slate-800 overflow-y-auto p-5 sm:p-6 flex flex-col gap-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-4">
          <div className="min-w-0">
            <p className="text-xs font-mono text-slate-500 dark:text-slate-400">
              {subject.codigo} ·{' '}
              {subject.tramo === 'cbc' ? 'CBC / UBA XXI' : 'Tramo de Carrera'}
              {subject.ciclo ? ` · ${subject.ciclo}` : ''}
              {subject.esObligatoria === false ? ' · Electiva / Optativa' : ''}
            </p>
            <h2
              id="drawer-subject-title"
              className="mt-1 font-display text-lg font-bold text-slate-900 dark:text-slate-100"
            >
              {subject.nombre}
            </h2>
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Cerrar panel de materia"
            className="p-2 rounded-lg text-slate-500 hover:text-slate-900 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors cursor-pointer shrink-0"
          >
            <X className="w-5 h-5" aria-hidden="true" />
          </button>
        </div>

        {subject.descripcion && (
          <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
            {subject.descripcion}
          </p>
        )}

        <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-600 dark:text-slate-400 tabular-nums">
          {subject.anioSugerido && (
            <span>Año sugerido: {subject.anioSugerido}°</span>
          )}
          {subject.cuatrimestreSugerido && (
            <span>Cuatrimestre: {subject.cuatrimestreSugerido}</span>
          )}
          {typeof subject.cargaHoraria === 'number' && (
            <span>Carga horaria: {subject.cargaHoraria} hs/sem</span>
          )}
          {typeof subject.cargaHorariaTotal === 'number' && (
            <span>Total: {subject.cargaHorariaTotal} hs</span>
          )}
          {typeof subject.creditos === 'number' && (
            <span>Créditos: {subject.creditos}</span>
          )}
        </div>

        {subject.opciones && subject.opciones.length > 0 && (
          <section className="space-y-2 border border-slate-200 dark:border-slate-800 rounded-lg p-3.5 bg-slate-50/70 dark:bg-slate-950/40">
            <h3 className="text-xs font-semibold text-slate-800 dark:text-slate-200">
              Opciones oficiales habilitadas para este espacio
            </h3>
            <ul className="space-y-1 text-xs text-slate-600 dark:text-slate-400 list-disc list-inside">
              {subject.opciones.map((opt) => (
                <li key={opt}>{opt}</li>
              ))}
            </ul>
          </section>
        )}

        {evalResult.hasInconsistency && evalResult.inconsistencyReason && (
          <div className="p-3 rounded-lg border border-amber-300 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/40 text-xs text-amber-800 dark:text-amber-300 flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" aria-hidden="true" />
            <span>{evalResult.inconsistencyReason}</span>
          </div>
        )}

        {/* Editable Progress Fields */}
        <section className="space-y-4">
          <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
            Registro personal
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="sm:col-span-2">
              <label
                htmlFor="detail-estado"
                className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
              >
                Estado académico
              </label>
              <select
                id="detail-estado"
                value={entry.estado}
                onChange={(e) =>
                  handleFieldChange({ estado: e.target.value as SubjectStatus })
                }
                className="w-full h-10 px-3 text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
              >
                {(Object.keys(STATUS_LABELS) as SubjectStatus[]).map((key) => (
                  <option key={key} value={key}>
                    {STATUS_LABELS[key]}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="detail-nota"
                className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
              >
                Nota final (opcional, 0 a 10)
              </label>
              <input
                id="detail-nota"
                type="number"
                min={0}
                max={10}
                step={0.5}
                value={entry.nota ?? ''}
                onChange={(e) => {
                  const val = e.target.value;
                  if (val === '') {
                    handleFieldChange({ nota: null });
                    return;
                  }
                  const num = Number(val);
                  if (!Number.isNaN(num) && num >= 0 && num <= 10) {
                    handleFieldChange({ nota: num });
                  }
                }}
                placeholder="Ej: 8"
                className="w-full h-10 px-3 text-sm font-mono tabular-nums rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
              />
            </div>

            <div>
              <label
                htmlFor="detail-cuatrimestre"
                className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
              >
                Cuatrimestre / Período
              </label>
              <input
                id="detail-cuatrimestre"
                type="text"
                value={entry.cuatrimestre ?? ''}
                onChange={(e) =>
                  handleFieldChange({ cuatrimestre: e.target.value })
                }
                placeholder="Ej: 1C 2026"
                className="w-full h-10 px-3 text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
              />
            </div>

            <div className="sm:col-span-2">
              <label
                htmlFor="detail-catedra"
                className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
              >
                Cátedra / Turno / Materia elegida (opcional)
              </label>
              <input
                id="detail-catedra"
                type="text"
                value={entry.catedra ?? ''}
                onChange={(e) => handleFieldChange({ catedra: e.target.value })}
                placeholder="Ej: Cátedra Única · Noche"
                className="w-full h-10 px-3 text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
              />
            </div>

            <div className="sm:col-span-2">
              <label
                htmlFor="detail-observaciones"
                className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
              >
                Notas personales
              </label>
              <textarea
                id="detail-observaciones"
                rows={2}
                value={entry.observaciones ?? ''}
                onChange={(e) =>
                  handleFieldChange({ observaciones: e.target.value })
                }
                placeholder="Fechas de parciales, bibliografía o recordatorios..."
                className="w-full p-3 text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
              />
            </div>
          </div>
        </section>

        {/* Correlativas para cursar */}
        <section className="space-y-2.5 border-t border-slate-200 dark:border-slate-800 pt-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
              Correlativas para cursar
            </h3>
            <span
              className={`text-xs font-medium ${
                evalResult.canEnroll
                  ? 'text-emerald-700 dark:text-emerald-400'
                  : 'text-slate-500 dark:text-slate-400'
              }`}
            >
              {evalResult.canEnroll ? 'Habilitada' : 'Bloqueada'}
            </span>
          </div>

          {cursarRules.length === 0 ? (
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Sin correlativas requeridas para cursar.
            </p>
          ) : (
            <ul className="divide-y divide-slate-100 dark:divide-slate-800 border border-slate-200 dark:border-slate-800 rounded-lg">
              {cursarRules.map((rule) => (
                <RuleItemRow
                  key={rule.key}
                  rule={rule}
                  onSelectSubject={onSelectSubject}
                />
              ))}
            </ul>
          )}
        </section>

        {/* Correlativas para rendir final */}
        <section className="space-y-2.5 border-t border-slate-200 dark:border-slate-800 pt-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
              Correlativas para rendir final / aprobar
            </h3>
            <span
              className={`text-xs font-medium ${
                evalResult.canTakeFinal
                  ? 'text-emerald-700 dark:text-emerald-400'
                  : 'text-slate-500 dark:text-slate-400'
              }`}
            >
              {evalResult.canTakeFinal ? 'Habilitada para final' : 'Faltan finales'}
            </span>
          </div>

          {finalRules.length === 0 ? (
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Sin correlativas de final específicas cargadas en este plan.
            </p>
          ) : (
            <ul className="divide-y divide-slate-100 dark:divide-slate-800 border border-slate-200 dark:border-slate-800 rounded-lg">
              {finalRules.map((rule) => (
                <RuleItemRow
                  key={`final-${rule.key}`}
                  rule={rule}
                  onSelectSubject={onSelectSubject}
                />
              ))}
            </ul>
          )}
        </section>

        {/* Materias que desbloquea */}
        <section className="space-y-2.5 border-t border-slate-200 dark:border-slate-800 pt-4 pb-4">
          <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
            Materias que desbloquea ({unlocks.length})
          </h3>

          {unlocks.length === 0 ? (
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Ninguna materia posterior del plan declara a esta materia como correlativa.
            </p>
          ) : (
            <ul className="divide-y divide-slate-100 dark:divide-slate-800 border border-slate-200 dark:border-slate-800 rounded-lg">
              {unlocks.map((item) => (
                <li key={item.materia.id}>
                  <button
                    type="button"
                    onClick={() => onSelectSubject(item.materia.id)}
                    className="w-full px-3 py-2.5 text-left flex items-center justify-between gap-2 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors cursor-pointer"
                  >
                    <div className="min-w-0">
                      <p className="text-xs font-medium text-slate-800 dark:text-slate-200 truncate">
                        {item.materia.codigo} · {item.materia.nombre}
                      </p>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400">
                        {[
                          item.forCursar
                            ? `Para cursar (${
                                item.condicionCursar === 'aprobada'
                                  ? 'aprobada'
                                  : 'regular'
                              })`
                            : null,
                          item.forFinal
                            ? `Para rendir final (${
                                item.condicionFinal === 'aprobada'
                                  ? 'aprobada'
                                  : 'regular'
                              })`
                            : null,
                        ]
                          .filter(Boolean)
                          .join(' · ')}
                      </p>
                    </div>
                    <ArrowRight
                      className="w-4 h-4 text-slate-400 shrink-0"
                      aria-hidden="true"
                    />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>
      </aside>
    </div>
  );
}

function RuleItemRow({
  rule,
  onSelectSubject,
}: {
  rule: EvaluatedRuleDetail;
  onSelectSubject: (subjectId: string) => void;
}) {
  if (rule.kind === 'materia' && rule.linkedSubjects.length === 1) {
    const req = rule.linkedSubjects[0].subject;
    return (
      <li>
        <button
          type="button"
          onClick={() => onSelectSubject(req.id)}
          className="w-full px-3 py-2.5 text-left flex items-center justify-between gap-2 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors cursor-pointer"
        >
          <div className="min-w-0">
            <p className="text-xs font-medium text-slate-800 dark:text-slate-200 truncate">
              {rule.label}
            </p>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">
              {rule.statusText}
            </p>
          </div>
          {rule.satisfied ? (
            <CheckCircle2
              className="w-4 h-4 text-emerald-600 dark:text-emerald-400 shrink-0"
              aria-label="Cumplida"
            />
          ) : (
            <Lock
              className="w-4 h-4 text-slate-400 shrink-0"
              aria-label="Pendiente"
            />
          )}
        </button>
      </li>
    );
  }

  return (
    <li className="px-3 py-2.5 space-y-2">
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="text-xs font-medium text-slate-800 dark:text-slate-200">
            {rule.label}
          </p>
          <p className="text-[11px] text-slate-500 dark:text-slate-400 tabular-nums">
            {rule.statusText}
          </p>
        </div>
        {rule.satisfied ? (
          <CheckCircle2
            className="w-4 h-4 text-emerald-600 dark:text-emerald-400 shrink-0 mt-0.5"
            aria-label="Cumplida"
          />
        ) : (
          <Lock
            className="w-4 h-4 text-slate-400 shrink-0 mt-0.5"
            aria-label="Pendiente"
          />
        )}
      </div>

      {rule.linkedSubjects.length > 0 && (
        <div className="pl-2.5 border-l border-slate-200 dark:border-slate-700 space-y-1">
          {rule.linkedSubjects.map((item) => (
            <button
              key={item.subject.id}
              type="button"
              onClick={() => onSelectSubject(item.subject.id)}
              className="w-full text-left flex items-center justify-between gap-2 text-[11px] text-slate-600 dark:text-slate-400 hover:text-blue-700 dark:hover:text-blue-400 cursor-pointer"
            >
              <span className="truncate">
                {item.subject.codigo} · {item.subject.nombre}
              </span>
              <span
                className={
                  item.satisfied
                    ? 'text-emerald-700 dark:text-emerald-400 shrink-0'
                    : 'text-slate-400 shrink-0'
                }
              >
                {item.satisfied ? 'Cumplida' : 'Pendiente'}
              </span>
            </button>
          ))}
        </div>
      )}
    </li>
  );
}
