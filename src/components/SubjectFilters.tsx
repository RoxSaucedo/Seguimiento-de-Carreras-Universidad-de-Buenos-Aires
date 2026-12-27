import { Search, X } from 'lucide-react';

export type StatusFilter =
  | 'todas'
  | 'habilitada'
  | 'bloqueada'
  | 'en_curso'
  | 'aprobada';

interface SubjectFiltersProps {
  searchQuery: string;
  onSearchChange: (value: string) => void;
  statusFilter: StatusFilter;
  onStatusFilterChange: (status: StatusFilter) => void;
  cycleFilter: string;
  onCycleFilterChange: (cycle: string) => void;
  availableCycles: string[];
  onlyUnlockedToggle: boolean;
  onToggleOnlyUnlocked: () => void;
  totalFiltered: number;
  totalSubjects: number;
}

export function SubjectFilters({
  searchQuery,
  onSearchChange,
  statusFilter,
  onStatusFilterChange,
  cycleFilter,
  onCycleFilterChange,
  availableCycles,
  onlyUnlockedToggle,
  onToggleOnlyUnlocked,
  totalFiltered,
  totalSubjects,
}: SubjectFiltersProps) {
  const filterTabs: Array<{ id: StatusFilter; label: string }> = [
    { id: 'todas', label: 'Todas' },
    { id: 'habilitada', label: 'Habilitadas' },
    { id: 'bloqueada', label: 'Bloqueadas' },
    { id: 'en_curso', label: 'En curso / Regular' },
    { id: 'aprobada', label: 'Aprobadas' },
  ];

  return (
    <section
      aria-label="Filtros y búsqueda de materias"
      className="bg-uba-surface dark:bg-uba-night-surface border border-uba-border dark:border-uba-night-border rounded-xl p-4 space-y-3"
    >
      <div className="flex flex-col md:flex-row md:items-center gap-3">
        <div className="relative flex-1">
          <Search
            className="w-4 h-4 text-uba-ink-subtle dark:text-uba-night-ink-subtle absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
            aria-hidden="true"
          />
          <input
            type="search"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Buscar por nombre o código de materia..."
            aria-label="Buscar por nombre o código de materia"
            className="w-full h-10 pl-9 pr-9 text-sm rounded-lg border border-uba-border-strong dark:border-uba-night-border-strong bg-uba-surface dark:bg-uba-night-input text-uba-ink dark:text-uba-night-ink placeholder:text-uba-ink-subtle dark:placeholder:text-uba-night-ink-subtle focus-visible:outline-2 focus-visible:outline-uba-navy dark:focus-visible:outline-uba-celeste-light"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => onSearchChange('')}
              aria-label="Limpiar búsqueda"
              className="absolute right-2.5 top-1/2 -translate-y-1/2 p-1 text-uba-ink-subtle hover:text-uba-navy dark:text-uba-night-ink-subtle dark:hover:text-uba-night-ink cursor-pointer"
            >
              <X className="w-4 h-4" aria-hidden="true" />
            </button>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <select
            value={cycleFilter}
            onChange={(e) => onCycleFilterChange(e.target.value)}
            aria-label="Filtrar por tramo o ciclo"
            className="h-10 px-3 text-sm rounded-lg border border-uba-border-strong dark:border-uba-night-border-strong bg-uba-surface dark:bg-uba-night-input text-uba-ink dark:text-uba-night-ink focus-visible:outline-2 focus-visible:outline-uba-navy dark:focus-visible:outline-uba-celeste-light"
          >
            <option value="todos">Todos los tramos y ciclos</option>
            <option value="tramo:cbc">Solo CBC / UBA XXI</option>
            <option value="tramo:carrera">Solo Tramo de Carrera</option>
            {availableCycles.map((c) => (
              <option key={c} value={`ciclo:${c}`}>
                Ciclo: {c}
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={onToggleOnlyUnlocked}
            aria-pressed={onlyUnlockedToggle}
            className={`h-10 px-3.5 text-xs font-medium rounded-lg border transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
              onlyUnlockedToggle
                ? 'border-uba-navy bg-[#EBF1F8] dark:border-uba-celeste-light dark:bg-uba-night-muted text-uba-navy dark:text-uba-celeste-light'
                : 'border-uba-border-strong dark:border-uba-night-border-strong bg-uba-surface dark:bg-uba-night-input text-uba-ink-muted dark:text-uba-night-ink-muted hover:bg-uba-surface-muted dark:hover:bg-uba-night-muted'
            }`}
          >
            Solo habilitadas para cursar
          </button>
        </div>
      </div>

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-1">
        <div
          role="group"
          aria-label="Filtrar por estado"
          className="flex flex-wrap items-center gap-1 p-1 bg-uba-surface-muted dark:bg-uba-night-input rounded-lg border border-uba-border/60 dark:border-uba-night-border"
        >
          {filterTabs.map((tab) => {
            const active = statusFilter === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => onStatusFilterChange(tab.id)}
                className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                  active
                    ? 'bg-uba-navy text-white dark:bg-uba-navy-dark-btn dark:text-white shadow-xs'
                    : 'text-uba-ink-muted dark:text-uba-night-ink-muted hover:text-uba-navy dark:hover:text-uba-night-ink'
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>

        <p className="text-xs text-uba-ink-subtle dark:text-uba-night-ink-muted tabular-nums shrink-0">
          Mostrando {totalFiltered} de {totalSubjects} materias
        </p>
      </div>
    </section>
  );
}
