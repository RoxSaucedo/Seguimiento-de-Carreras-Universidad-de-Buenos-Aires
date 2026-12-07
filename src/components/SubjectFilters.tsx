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
      className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 space-y-3"
    >
      <div className="flex flex-col md:flex-row md:items-center gap-3">
        <div className="relative flex-1">
          <Search
            className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
            aria-hidden="true"
          />
          <input
            type="search"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Buscar por nombre o código de materia..."
            aria-label="Buscar por nombre o código de materia"
            className="w-full h-10 pl-9 pr-9 text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus-visible:outline-2 focus-visible:outline-blue-600"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => onSearchChange('')}
              aria-label="Limpiar búsqueda"
              className="absolute right-2.5 top-1/2 -translate-y-1/2 p-1 text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 cursor-pointer"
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
            className="h-10 px-3 text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 focus-visible:outline-2 focus-visible:outline-blue-600"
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
                ? 'border-blue-700 bg-blue-50 dark:bg-blue-950/60 text-blue-800 dark:text-blue-300'
                : 'border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800'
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
          className="flex flex-wrap items-center gap-1 p-1 bg-slate-100 dark:bg-slate-800/80 rounded-lg"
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
                    ? 'bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 shadow-xs'
                    : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200'
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>

        <p className="text-xs text-slate-500 dark:text-slate-400 tabular-nums shrink-0">
          Mostrando {totalFiltered} de {totalSubjects} materias
        </p>
      </div>
    </section>
  );
}
