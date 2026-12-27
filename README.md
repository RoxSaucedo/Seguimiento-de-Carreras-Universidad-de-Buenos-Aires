<div align="center">
  <img src="./public/favicon.svg" alt="Emblema de UBA Curriculum Tracker" width="76" height="76" />
  <h1>UBA Curriculum Tracker</h1>
  <p>
    Plataforma web modular para el seguimiento de avance académico, correlatividades, optativas y requisitos de graduación en carreras de la Universidad de Buenos Aires.
  </p>
  <p>
    <strong>13 facultades</strong> · <strong>126 planes de estudio</strong> · <strong>Costo de infraestructura mínimo</strong> · <strong>Licencia comercial</strong>
  </p>
</div>

---

## Por qué este producto

- **Cobertura única**: las 13 facultades de la UBA y 126 planes de grado, profesorado y tecnicatura ya estructurados y validados en JSON.
- **Arquitectura sin backend obligatorio**: funciona como aplicación web estática (hosting gratuito o de muy bajo costo), con carga bajo demanda de cada plan para una experiencia rápida.
- **Diseño institucional y moderno**: identidad visual cuidada en modo claro y oscuro, pensada para uso diario en escritorio y dispositivos móviles.
- **Fácil de mantener y escalar**: agregar un nuevo plan o actualizar una correlatividad solo requiere editar un archivo JSON, sin tocar el código fuente.
- **Privacidad por defecto**: el progreso del estudiante se almacena localmente en su navegador, con exportación e importación de respaldos `.json` (ideal como base lista para comercializar o extender con cuentas en la nube).

---

## Funcionalidades incluidas

- **Motor de correlatividades compuestas** para cursar y rendir final:
  - Materia puntual (`regular` o `aprobada`)
  - Tramo o ciclo completo (`tramoCompleto`)
  - Opciones alternativas (`anyOf`)
  - Cantidad mínima de materias (`cantidadMinima`)
  - Créditos mínimos (`creditosMinimos`)
- **Registro académico detallado por materia**: estados (`pendiente`, `cursando`, `regular`, `aprobada`, `equivalencia`), nota opcional (0 a 10), cuatrimestre, cátedra/turno y notas personales.
- **Panel de métricas e indicador flotante**: porcentaje de avance, materias restantes, promedio académico, desglose por tramo (CBC / Carrera) y por ciclo.
- **Búsqueda y filtros instantáneos** por nombre o código, estado, tramo/ciclo y filtro rápido *Solo habilitadas para cursar*.
- **Requisitos complementarios**: gestión de optativas, seminarios (sugeridos o personalizados), idiomas exigidos, tesis, prácticas profesionales y créditos adicionales.
- **Respaldo portable**: exportación e importación de progreso en `.json` y reinicio independiente por plan.
- **Tema claro y oscuro** persistente.

---

## Facultades y planes incluidos

| Sigla | Facultad | Planes cargados |
| :--- | :--- | :---: |
| **FADU** | Facultad de Arquitectura, Diseño y Urbanismo | 6 |
| **FAUBA** | Facultad de Agronomía | 10 |
| **FCE** | Facultad de Ciencias Económicas | 6 |
| **FCEN** | Facultad de Ciencias Exactas y Naturales | 22 |
| **FD** | Facultad de Derecho | 4 |
| **FFyB** | Facultad de Farmacia y Bioquímica | 8 |
| **FFyL** | Facultad de Filosofía y Letras | 23 |
| **FIUBA** | Facultad de Ingeniería | 13 |
| **FMED** | Facultad de Medicina | 17 |
| **FODO** | Facultad de Odontología | 1 |
| **FSOC** | Facultad de Ciencias Sociales | 10 |
| **FVET** | Facultad de Ciencias Veterinarias | 2 |
| **PSI** | Facultad de Psicología | 4 |
| **Total** | **13 facultades** | **126 planes** |

> El detalle de cada carrera, plan, año de vigencia y observaciones particulares se encuentra en [`public/data/planes/index.json`](./public/data/planes/index.json).

---

## Tecnologías

- **React 19** + **TypeScript**
- **Vite 8** (configurado con `base: './'` para despliegue estático portable)
- **Tailwind CSS v4**
- **Lucide React** (iconografía)
- **GitHub Actions** para publicación automática en GitHub Pages

---

## Uso local

### Requisitos previos
- Node.js **20 o superior** (el workflow de despliegue usa Node 22)
- npm

### Comandos

```bash
# 1. Instalar dependencias
npm install

# 2. Levantar el servidor de desarrollo (puerto 3000)
npm run dev

# 3. Verificar tipos de TypeScript
npm run lint

# 4. Compilar para producción (genera ./dist)
npm run build

# 5. Previsualizar la compilación localmente
npm run preview
```

---

## Despliegue

La aplicación está configurada con `base: './'` en [`vite.config.ts`](./vite.config.ts) y un workflow listo en [`.github/workflows/deploy.yml`](./.github/workflows/deploy.yml), por lo que puede publicarse fácilmente en **GitHub Pages**, **Vercel**, **Netlify**, **Cloudflare Pages** o cualquier servidor de archivos estáticos.

---

## Estructura del proyecto

```text
├── .github/workflows/deploy.yml   # Despliegue automatizado opcional
├── public/
│   ├── favicon.svg                # Emblema original inspirado en la UBA
│   └── data/planes/
│       ├── index.json             # Catálogo maestro de facultades y planes
│       └── *.json                 # Un archivo JSON por cada plan de estudios
├── src/
│   ├── components/                # Interfaz modular (header, métricas, filtros, drawer, modales)
│   ├── types/curriculum.ts        # Esquema TypeScript de planes y progreso
│   ├── utils/                     # Motor de correlatividades, métricas, carga y respaldos
│   ├── App.tsx
│   └── index.css                  # Tokens de paleta institucional y estilos base
├── index.html
├── package.json
└── vite.config.ts
```

---

## Posibles extensiones comerciales

La base de código está preparada para escalar según el modelo de negocio:

- **Versión SaaS / freemium**: sincronización en la nube con cuentas de usuario y acceso multidispositivo.
- **Personalización institucional**: adaptación de marca blanca para centros de estudiantes, academias o institutos de apoyo universitario.
- **Planificación inteligente**: armado sugerido de cuatrimestres, calendario de parciales/finales y alertas de correlatividades críticas.
- **Expansión a otras universidades**: la estructura JSON permite incorporar nuevas instituciones reutilizando el mismo motor.

---

## Privacidad y respaldo de datos

- Sin backend obligatorio ni envío de datos personales a terceros en la versión actual.
- El avance del usuario se persiste en `localStorage`.
- Incluye **Exportar respaldo** e **Importar avance** en formato `.json` para conservar o migrar los datos entre dispositivos.

---

## Aviso

Este es un producto independiente y no oficial. No está afiliado, patrocinado ni avalado por la Universidad de Buenos Aires. Algunos planes incluidos pueden requerir revisión o actualización frente a reformas curriculares; se recomienda contrastar siempre con la normativa oficial vigente de cada facultad.

---

## Licencia y contacto comercial

**Copyright © 2026 [Roxana Saucedo]. Todos los derechos reservados.**

Este software y su base de datos de planes de estudio se distribuyen bajo **licencia comercial / propietario**. No se permite su copia, redistribución, reventa, publicación ni uso comercial sin autorización previa y por escrito del titular.

Para licencias, adquisición del proyecto, demostraciones o desarrollo a medida:

- **Email:** `[roxanan.saucedo@gmail.com]`
- **Sitio / Portfolio:** `[https://[(https://github.com/RoxSaucedo)]`
- **Contacto directo:** `[+54 9 11 3007-6915]`
