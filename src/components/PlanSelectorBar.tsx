import { FileUp, Moon, RotateCcw, Sun } from 'lucide-react';
import { CurriculumPlan, PlanCatalogEntry } from '../types/curriculum';

interface PlanSelectorBarProps {
  catalog: PlanCatalogEntry[];
  selectedPlanId: string;
  activePlan: CurriculumPlan | null;
  onSelectPlan: (planId: string) => void;
  onOpenImportModal: () => void;
  onOpenResetModal: () => void;
  theme: 'light' | 'dark';
  onToggleTheme: () => void;
}

export function PlanSelectorBar({
  catalog,
  selectedPlanId,
  activePlan,
  onSelectPlan,
  onOpenImportModal,
  onOpenResetModal,
  theme,
  onToggleTheme,
}: PlanSelectorBarProps) {
  const faculties = Array.from(new Set(catalog.map((c) => c.facultad)));
  const currentEntry = catalog.find((c) => c.id === selectedPlanId);
  const currentFaculty = currentEntry?.facultad ?? faculties[0] ?? '';

  const plansInFaculty = catalog.filter((c) => c.facultad === currentFaculty);

  const handleFacultyChange = (facultad: string) => {
    const firstInFaculty = catalog.find((c) => c.facultad === facultad);
    if (firstInFaculty) {
      onSelectPlan(firstInFaculty.id);
    }
  };

  return (
    <section
      aria-label="Selección de carrera y herramientas de respaldo"
      className="bg-uba-surface dark:bg-uba-night-surface border border-uba-border dark:border-uba-night-border rounded-xl p-4 sm:p-5"
    >
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 flex-1">
          <div>
            <label
              htmlFor="select-facultad"
              className="block text-xs font-medium text-uba-ink-muted dark:text-uba-night-ink-muted mb-1.5"
            >
              Facultad
            </label>
            <select
              id="select-facultad"
              value={currentFaculty}
              onChange={(e) => handleFacultyChange(e.target.value)}
              disabled={faculties.length === 0}
              className="w-full h-10 px-3 text-sm rounded-lg border border-uba-border-strong dark:border-uba-night-border-strong bg-uba-surface dark:bg-uba-night-input text-uba-ink dark:text-uba-night-ink focus-visible:outline-2 focus-visible:outline-uba-navy dark:focus-visible:outline-uba-celeste-light"
            >
              {faculties.length === 0 ? (
                <option value="">Sin facultades disponibles</option>
              ) : (
                faculties.map((fac) => (
                  <option key={fac} value={fac}>
                    {fac}
                  </option>
                ))
              )}
            </select>
          </div>

          <div>
            <label
              htmlFor="select-plan"
              className="block text-xs font-medium text-uba-ink-muted dark:text-uba-night-ink-muted mb-1.5"
            >
              Carrera y plan de estudios
            </label>
            <select
              id="select-plan"
              value={selectedPlanId}
              onChange={(e) => onSelectPlan(e.target.value)}
              disabled={plansInFaculty.length === 0}
              className="w-full h-10 px-3 text-sm rounded-lg border border-uba-border-strong dark:border-uba-night-border-strong bg-uba-surface dark:bg-uba-night-input text-uba-ink dark:text-uba-night-ink focus-visible:outline-2 focus-visible:outline-uba-navy dark:focus-visible:outline-uba-celeste-light"
            >
              {plansInFaculty.length === 0 ? (
                <option value="">Sin planes disponibles</option>
              ) : (
                plansInFaculty.map((entry) => (
                  <option key={entry.id} value={entry.id}>
                    {entry.carrera} — {entry.planNombre}
                  </option>
                ))
              )}
            </select>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={onOpenImportModal}
            disabled={!activePlan}
            className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium rounded-lg border border-uba-border-strong dark:border-uba-night-border-strong bg-uba-surface dark:bg-uba-night-surface text-uba-navy dark:text-uba-night-ink hover:bg-uba-surface-muted dark:hover:bg-uba-night-muted disabled:opacity-50 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            <FileUp className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
            <span>Importar avance</span>
          </button>

          <button
            type="button"
            onClick={onOpenResetModal}
            disabled={!activePlan}
            className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium rounded-lg border border-uba-border-strong dark:border-uba-night-border-strong bg-uba-surface dark:bg-uba-night-surface text-rose-700 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/40 disabled:opacity-50 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            <RotateCcw className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
            <span>Reiniciar</span>
          </button>

          <button
            type="button"
            onClick={onToggleTheme}
            aria-label={
              theme === 'dark' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'
            }
            title={theme === 'dark' ? 'Modo claro' : 'Modo oscuro'}
            className="inline-flex items-center justify-center w-9 h-9 rounded-lg border border-uba-border-strong dark:border-uba-night-border-strong bg-uba-surface dark:bg-uba-night-surface text-uba-navy dark:text-uba-celeste-light hover:bg-uba-surface-muted dark:hover:bg-uba-night-muted transition-colors shrink-0 cursor-pointer"
          >
            {theme === 'dark' ? (
              <Sun className="w-4 h-4" aria-hidden="true" />
            ) : (
              <Moon className="w-4 h-4" aria-hidden="true" />
            )}
          </button>
        </div>
      </div>

      {activePlan && (
        <div className="mt-4 pt-3.5 border-t border-uba-border/70 dark:border-uba-night-border flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs text-uba-ink-muted dark:text-uba-night-ink-muted">
          <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
            <span className="font-semibold text-uba-navy dark:text-uba-celeste-light">
              {activePlan.facultadSigla}
            </span>
            <span aria-hidden="true">·</span>
            <span className="font-medium text-uba-ink dark:text-uba-night-ink">
              {activePlan.carrera}
            </span>
            <span aria-hidden="true">·</span>
            <span>{activePlan.planNombre}</span>
            {activePlan.anioPlan && (
              <>
                <span aria-hidden="true">·</span>
                <span className="tabular-nums">Año {activePlan.anioPlan}</span>
              </>
            )}
          </div>

          {activePlan.esEjemplo && (
            <span className="text-amber-700 dark:text-amber-400 font-medium">
              Plan de ejemplo ilustrativo (reemplazable con JSON oficial)
            </span>
          )}
        </div>
      )}

      {activePlan?.notasPlan && (
        <p className="mt-2 text-xs text-uba-ink-subtle dark:text-uba-night-ink-muted leading-relaxed">
          {activePlan.notasPlan}
        </p>
      )}
    </section>
  );
}
