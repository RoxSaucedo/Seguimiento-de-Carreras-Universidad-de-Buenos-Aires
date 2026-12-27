import { Download } from 'lucide-react';

export type ActiveTab = 'plan' | 'requisitos';

interface HeaderProps {
  activeTab: ActiveTab;
  onSelectTab: (tab: ActiveTab) => void;
  onExportBackup: () => void;
  canExport: boolean;
}

export function Header({
  activeTab,
  onSelectTab,
  onExportBackup,
  canExport,
}: HeaderProps) {
  const navItems: Array<{ id: ActiveTab; label: string }> = [
    { id: 'plan', label: 'Plan de estudios' },
    { id: 'requisitos', label: 'Optativas y requisitos' },
  ];

  return (
    <header className="bg-uba-navy dark:bg-[#0B182B] border-b border-uba-navy-deep dark:border-uba-night-border">
      {/* Subtle institutional celeste & gold accent hairline */}
      <div
        aria-hidden="true"
        className="h-[3px] w-full bg-gradient-to-r from-[#5A9FD4] via-[#C9A44C] to-[#5A9FD4]"
      />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-6">
        <a
          href="#top"
          onClick={(e) => {
            e.preventDefault();
            onSelectTab('plan');
          }}
          className="inline-flex items-center gap-2.5 font-display text-lg sm:text-[19px] font-semibold tracking-tight text-white whitespace-nowrap shrink-0 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-uba-gold-light rounded"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 64 64"
            className="w-7 h-7 shrink-0"
            aria-hidden="true"
          >
            <rect
              x="3"
              y="3"
              width="58"
              height="58"
              rx="13"
              fill="#002147"
              stroke="#C9A44C"
              strokeWidth="2.4"
            />
            <g stroke="#C9A44C" strokeWidth="2.6" strokeLinecap="round">
              <line x1="32" y1="10.5" x2="32" y2="15" />
              <line x1="23.5" y1="13" x2="25.6" y2="16.8" />
              <line x1="40.5" y1="13" x2="38.4" y2="16.8" />
            </g>
            <path d="M14.5 27.5 L32 18.5 L49.5 27.5 Z" fill="#F6F8FB" />
            <rect x="14.5" y="29" width="35" height="2.8" rx="1" fill="#F6F8FB" />
            <rect x="18.5" y="33.5" width="4.8" height="12.5" rx="1.2" fill="#F6F8FB" />
            <rect x="29.6" y="33.5" width="4.8" height="12.5" rx="1.2" fill="#F6F8FB" />
            <rect x="40.7" y="33.5" width="4.8" height="12.5" rx="1.2" fill="#F6F8FB" />
            <rect x="15" y="47.5" width="34" height="3" rx="1.2" fill="#6BB0E5" />
            <rect x="12.5" y="51.8" width="39" height="2.8" rx="1.2" fill="#F6F8FB" fillOpacity="0.92" />
          </svg>
          <span>UBA Curriculum Tracker</span>
        </a>

        <nav
          aria-label="Secciones principales"
          className="hidden md:flex items-center gap-7 text-sm font-medium"
        >
          {navItems.map((item) => {
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onSelectTab(item.id)}
                className={`py-1.5 transition-colors whitespace-nowrap shrink-0 cursor-pointer border-b-2 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-uba-gold-light ${
                  isActive
                    ? 'border-uba-gold-light text-white'
                    : 'border-transparent text-white/75 hover:text-white'
                }`}
              >
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="flex items-center shrink-0">
          <button
            type="button"
            onClick={onExportBackup}
            disabled={!canExport}
            className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-lg bg-white hover:bg-[#EAF0F8] disabled:opacity-50 disabled:cursor-not-allowed text-uba-navy transition-colors whitespace-nowrap shrink-0 cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-uba-gold-light"
          >
            <Download className="w-4 h-4 shrink-0" aria-hidden="true" />
            <span>Exportar respaldo</span>
          </button>
        </div>
      </div>

      {/* Mobile navigation strip */}
      <nav
        aria-label="Navegación móvil"
        className="md:hidden border-t border-white/12 px-4 py-2 flex items-center gap-2 overflow-x-auto"
      >
        {navItems.map((item) => {
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelectTab(item.id)}
              className={`px-3 py-1.5 text-xs font-medium rounded-md whitespace-nowrap shrink-0 transition-colors cursor-pointer ${
                isActive
                  ? 'bg-white/15 text-white border border-uba-gold-light/60'
                  : 'text-white/75 hover:bg-white/10 hover:text-white border border-transparent'
              }`}
            >
              {item.label}
            </button>
          );
        })}
      </nav>
    </header>
  );
}
