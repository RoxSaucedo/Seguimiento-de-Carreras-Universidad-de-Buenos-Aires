import { PlanMetrics } from '../utils/metrics';

interface ProgressSummaryProps {
  metrics: PlanMetrics;
}

export function ProgressSummary({ metrics }: ProgressSummaryProps) {
  return (
    <section aria-label="Resumen de avance académico" className="space-y-4">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 sm:p-5">
          <p className="text-xs font-medium text-slate-600 dark:text-slate-400">
            Avance general
          </p>
          <div className="mt-2 flex items-baseline justify-between gap-2">
            <span className="font-display text-2xl sm:text-3xl font-bold text-slate-900 dark:text-slate-100 tabular-nums">
              {metrics.percentage}%
            </span>
            <span className="text-xs font-mono text-slate-600 dark:text-slate-400 tabular-nums">
              {metrics.approvedCount} / {metrics.totalSubjects} aprobadas
            </span>
          </div>
          <div
            className="mt-3 h-2 w-full rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden"
            role="progressbar"
            aria-valuenow={metrics.percentage}
            aria-valuemin={0}
            aria-valuemax={100}
            aria-label="Porcentaje de materias aprobadas"
          >
            <div
              className="h-full bg-blue-700 dark:bg-blue-500 transition-all duration-200"
              style={{ width: `${Math.min(100, metrics.percentage)}%` }}
            />
          </div>
        </div>

        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 sm:p-5">
          <p className="text-xs font-medium text-slate-600 dark:text-slate-400">
            Materias restantes
          </p>
          <div className="mt-2 flex items-baseline justify-between gap-2">
            <span className="font-display text-2xl sm:text-3xl font-bold text-slate-900 dark:text-slate-100 tabular-nums">
              {metrics.remainingCount}
            </span>
            <span className="text-xs text-slate-600 dark:text-slate-400 tabular-nums">
              {metrics.cursandoCount + metrics.regularCount} en curso / reg.
            </span>
          </div>
          <p className="mt-3 text-xs text-slate-600 dark:text-slate-400 tabular-nums">
            {metrics.unlockedToEnrollCount} habilitadas · {metrics.blockedCount} bloqueadas
          </p>
        </div>

        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 sm:p-5">
          <p className="text-xs font-medium text-slate-600 dark:text-slate-400">
            Promedio académico
          </p>
          <div className="mt-2 flex items-baseline justify-between gap-2">
            <span className="font-display text-2xl sm:text-3xl font-bold text-slate-900 dark:text-slate-100 tabular-nums">
              {metrics.averageGrade !== null
                ? metrics.averageGrade.toFixed(2)
                : '—'}
            </span>
            <span className="text-xs text-slate-600 dark:text-slate-400 tabular-nums">
              {metrics.gradedSubjectsCount > 0
                ? `${metrics.gradedSubjectsCount} con nota`
                : 'Sin notas'}
            </span>
          </div>
          <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
            Calculado con notas opcionales en materias aprobadas
          </p>
        </div>

        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 sm:p-5">
          <p className="text-xs font-medium text-slate-600 dark:text-slate-400">
            Desglose por tramo
          </p>
          {metrics.tramos.length === 0 ? (
            <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
              Este plan aún no tiene materias cargadas.
            </p>
          ) : (
            <div className="mt-2.5 space-y-2.5">
              {metrics.tramos.map((t) => (
                <div key={t.tramo}>
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-slate-800 dark:text-slate-200">
                      {t.label}
                    </span>
                    <span className="font-mono text-slate-600 dark:text-slate-400 tabular-nums">
                      {t.approved}/{t.total} ({t.percentage}%)
                    </span>
                  </div>
                  <div className="mt-1 h-1.5 w-full rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                    <div
                      className={`h-full transition-all duration-200 ${
                        t.tramo === 'cbc'
                          ? 'bg-emerald-600 dark:bg-emerald-500'
                          : 'bg-blue-700 dark:bg-blue-500'
                      }`}
                      style={{ width: `${Math.min(100, t.percentage)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {metrics.cycles.length > 1 && (
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl px-4 py-3 flex flex-wrap items-center gap-x-6 gap-y-2 text-xs">
          <span className="font-medium text-slate-700 dark:text-slate-300">
            Por ciclo:
          </span>
          {metrics.cycles.map((c) => (
            <div
              key={c.ciclo}
              className="flex items-center gap-2 text-slate-600 dark:text-slate-400 tabular-nums"
            >
              <span className="text-slate-800 dark:text-slate-200">{c.ciclo}</span>
              <span aria-hidden="true">·</span>
              <span className="font-mono">
                {c.approved}/{c.total} ({c.percentage}%)
              </span>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
