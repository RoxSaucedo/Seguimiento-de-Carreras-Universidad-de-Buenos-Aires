import { useState } from 'react';
import { ChevronDown, ChevronUp, GraduationCap } from 'lucide-react';
import { PlanMetrics } from '../utils/metrics';

interface FloatingProgressProps {
  metrics: PlanMetrics;
  planLabel: string;
}

export function FloatingProgress({ metrics, planLabel }: FloatingProgressProps) {
  const [open, setOpen] = useState(false);
  const pct = Math.min(100, metrics.percentage);

  return (
    <div className="fixed bottom-4 right-4 z-40 w-[min(20rem,calc(100vw-2rem))]">
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl shadow-lg overflow-hidden">
        <button
          type="button"
          onClick={() => setOpen((prev) => !prev)}
          aria-expanded={open}
          aria-controls="floating-progress-body"
          className="w-full px-4 py-3 flex items-center gap-3 text-left cursor-pointer"
        >
          <GraduationCap
            className="w-4 h-4 text-blue-700 dark:text-blue-400 shrink-0"
            aria-hidden="true"
          />
          <div className="min-w-0 flex-1">
            <p className="text-xs text-slate-600 dark:text-slate-400 truncate">
              Tu avance
            </p>
            <p className="font-display text-sm font-bold text-slate-900 dark:text-slate-100 tabular-nums">
              {pct}% · {metrics.approvedCount}/{metrics.totalSubjects} aprobadas
            </p>
          </div>
          {open ? (
            <ChevronDown className="w-4 h-4 text-slate-500 shrink-0" aria-hidden="true" />
          ) : (
            <ChevronUp className="w-4 h-4 text-slate-500 shrink-0" aria-hidden="true" />
          )}
        </button>

        <div
          className="h-1.5 w-full bg-slate-100 dark:bg-slate-800"
          role="progressbar"
          aria-valuenow={pct}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label="Avance general del plan"
        >
          <div
            className="h-full bg-blue-700 dark:bg-blue-500 transition-all duration-200"
            style={{ width: `${pct}%` }}
          />
        </div>

        {open && (
          <div
            id="floating-progress-body"
            className="px-4 py-3 space-y-3 text-xs text-slate-600 dark:text-slate-400 max-h-[60vh] overflow-y-auto"
          >
            <p className="text-slate-800 dark:text-slate-200 font-medium">{planLabel}</p>

            <dl className="grid grid-cols-2 gap-2 tabular-nums">
              <div>
                <dt>Restantes</dt>
                <dd className="font-semibold text-slate-900 dark:text-slate-100">
                  {metrics.remainingCount}
                </dd>
              </div>
              <div>
                <dt>En curso / reg.</dt>
                <dd className="font-semibold text-slate-900 dark:text-slate-100">
                  {metrics.cursandoCount + metrics.regularCount}
                </dd>
              </div>
              <div>
                <dt>Habilitadas</dt>
                <dd className="font-semibold text-slate-900 dark:text-slate-100">
                  {metrics.unlockedToEnrollCount}
                </dd>
              </div>
              <div>
                <dt>Promedio</dt>
                <dd className="font-semibold text-slate-900 dark:text-slate-100">
                  {metrics.averageGrade !== null ? metrics.averageGrade.toFixed(2) : '—'}
                </dd>
              </div>
            </dl>

            {metrics.tramos.length > 0 && (
              <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                {metrics.tramos.map((t) => (
                  <div key={t.tramo}>
                    <div className="flex justify-between tabular-nums">
                      <span>{t.label}</span>
                      <span className="font-mono">
                        {t.approved}/{t.total} ({t.percentage}%)
                      </span>
                    </div>
                    <div className="mt-1 h-1 w-full rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                      <div
                        className={`h-full ${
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
        )}
      </div>
    </div>
  );
}