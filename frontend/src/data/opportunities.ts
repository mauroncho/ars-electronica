import type { FilterConfig, Opportunity } from '../types/opportunity';

export const OPPORTUNITIES: Opportunity[] = [
  {
    slug: 'residencia-arte-sonoro-cas-buenos-aires-2027',
    title: 'Residencia de Investigación en Arte Sonoro y Electrónica 2027',
    organization: 'CENTRO DE ARTE SONORO — CAS',
    type: 'Residencia',
    typeGroup: 'Residencias',
    country: 'Argentina',
    location: 'Buenos Aires, Argentina',
    deadline: '2026-12-22',
    deadlineDetail: '22 de diciembre de 2026, 23:59 (America/Argentina/Buenos_Aires)',
    publishedAt: '2026-11-10',
    feeType: 'free',
    feeBadge: 'POSTULACIÓN GRATUITA',
    feeDetail: 'Sin costo de postulación',
    forSummary: 'Artistas sonoros, músicos experimentales e investigadores de América Latina.',
    audiences: ['Artistas individuales', 'Artistas sonoros', 'Investigadores'],
    categories: ['Arte Sonoro', 'Argentina', 'Investigación', 'Financiamiento Completo', 'Espacio de Taller'],
    description:
      'Programa intensivo de seis semanas orientado a la producción de obra sonora multicanal, síntesis experimental y escucha situada. Incluye acceso al laboratorio electroacústico, tutorías curatoriales y una presentación abierta al finalizar el ciclo.',
    whoCanApply: [
      'Artistas, compositores e investigadores mayores de 18 años residentes en países de América Latina.',
      'Se aceptan postulaciones individuales o dúos que trabajen con sonido como eje central.'
    ],
    fundingAndCosts: [
      'Alojamiento, acceso a estudio multicanal y estipendio mensual para manutención y materiales.',
      'Pasaje aéreo regional cubierto para participantes que residan fuera del Área Metropolitana de Buenos Aires.'
    ],
    programmeAndApplication: [
      'Presentar memoria conceptual del proyecto (máx. 800 palabras), portafolio con hasta 3 obras sonoras y CV actualizado.',
      'La residencia se desarrollará entre abril y mayo de 2027 con instancia pública de escucha.'
    ],
    externalUrl: 'https://example.org/cas-residencia-sonora-2027',
    sourceUrl: 'https://example.org/cas-convocatorias'
  },
  {
    slug: 'premio-latinoamericano-artes-mediales-2027',
    title: 'Premio Latinoamericano de Artes Mediales y Nuevas Tecnologías',
    organization: 'FUNDACIÓN TELEFÓNICA × BIENAL DE ARTES MEDIALES',
    type: 'Premio',
    typeGroup: 'Premios y Concursos',
    country: 'Chile',
    location: 'Santiago, Chile',
    deadline: '2026-12-28',
    deadlineDetail: '28 de diciembre de 2026, 23:59 (America/Santiago)',
    publishedAt: '2026-11-05',
    feeType: 'free',
    feeBadge: 'POSTULACIÓN GRATUITA',
    feeDetail: 'Sin costo de postulación',
    forSummary: 'Artistas y colectivos latinoamericanos que trabajen con medios digitales, robótica o IA.',
    audiences: ['Artistas individuales', 'Colectivos / grupos', 'Prácticas interdisciplinarias'],
    categories: ['Inteligencia Artificial', 'Instalación', 'Robótica', 'Chile', 'Premios'],
    description:
      'Distinción anual dedicada a producciones contemporáneas que cruzan arte, ciencia y cultura digital desde una perspectiva crítica latinoamericana. Las obras seleccionadas integrarán la exhibición central en Santiago durante el segundo semestre de 2027.',
    whoCanApply: [
      'Artistas visuales, tecnólogos y colectivos con nacionalidad o residencia mínima de dos años en América Latina.',
      'Las obras pueden estar finalizadas o en fase avanzada de prototipo exhibible.'
    ],
    fundingAndCosts: [
      'Primer premio de USD 10.000 y dos menciones de producción de USD 3.500 cada una.',
      'Traslado de obra, montaje técnico y catálogo bilingüe cubiertos por la organización.'
    ],
    programmeAndApplication: [
      'Completar el formulario en línea con dossier técnico, requerimientos de montaje y registro audiovisual de hasta 3 minutos.',
      'El jurado internacional anunciará los resultados en febrero de 2027.'
    ],
    externalUrl: 'https://example.org/premio-artes-mediales-2027',
    sourceUrl: 'https://example.org/bienal-artes-mediales'
  },
  {
    slug: 'prix-ars-electronica-new-media-open-call-2027',
    title: 'Prix Ars Electronica — Convocatoria Internacional 2027',
    organization: 'ARS ELECTRONICA LINZ',
    type: 'Premio',
    typeGroup: 'Premios y Concursos',
    country: 'Austria',
    location: 'Linz, Austria',
    deadline: '2027-01-12',
    deadlineDetail: '12 de enero de 2027, 23:59 (Europe/Vienna)',
    publishedAt: '2026-11-18',
    feeType: 'free',
    feeBadge: 'POSTULACIÓN GRATUITA',
    feeDetail: 'Sin costo de postulación',
    forSummary: 'Artistas, investigadores y estudios internacionales de todas las disciplinas digitales.',
    audiences: ['Artistas individuales', 'Colectivos / grupos', 'Investigadores', 'Prácticas interdisciplinarias'],
    categories: ['Arte Generativo', 'Inteligencia Artificial', 'Arte Sonoro', 'Austria', 'Internacional'],
    description:
      'Uno de los certámenes internacionales de mayor trayectoria en arte electrónico, animación digital, música digital, arte sonoro e inteligencia artificial aplicada a prácticas artísticas. Los proyectos ganadores se exhiben en el festival anual en Linz.',
    whoCanApply: [
      'Creadores de cualquier nacionalidad y edad; postulaciones individuales, colectivas o institucionales.',
      'Categorías abiertas: Arte Interactivo+, Arte Digital y Animación, Arte Sonoro y Vida Artificial.'
    ],
    fundingAndCosts: [
      'Golden Nica con dotación de EUR 10.000 por categoría y Awards of Distinction de EUR 5.000.',
      'Invitación al festival en Linz con alojamiento y acreditación profesional incluidos.'
    ],
    programmeAndApplication: [
      'Subir documentación audiovisual en alta resolución, sinopsis curatorial y ficha técnica completa.',
      'No hay límite de proyectos enviados por participante siempre que correspondan a categorías distintas.'
    ],
    externalUrl: 'https://example.org/prix-ars-electronica-2027',
    sourceUrl: 'https://example.org/prix-ars-electronica'
  },
  {
    slug: 'residencia-bioarte-laboratorio-cdmx-2027',
    title: 'Laboratorio de Bioarte y Prácticas Postdigitales',
    organization: 'LABORATORIO ARTE ALAMEDA × UNAM',
    type: 'Residencia',
    typeGroup: 'Residencias',
    country: 'México',
    location: 'Ciudad de México, México',
    deadline: '2027-01-18',
    deadlineDetail: '18 de enero de 2027, 23:59 (America/Mexico_City)',
    publishedAt: '2026-11-22',
    feeType: 'paid',
    feeBadge: 'USD 15 ARANCEL',
    feeDetail: 'USD 15 por gestión de plataforma',
    forSummary: 'Artistas interdisciplinarios y biólogos experimentales interesados en ecologías sintéticas.',
    audiences: ['Artistas individuales', 'Investigadores', 'Prácticas interdisciplinarias'],
    categories: ['Bioarte', 'Investigación', 'Instalación', 'México', 'Espacio de Taller'],
    description:
      'Residencia de ocho semanas que combina trabajo en laboratorio húmedo con seminarios sobre materialidades vivas, ética biotecnológica y conservación de arte medial en América Latina.',
    whoCanApply: [
      'Artistas, diseñadores especulativos e investigadores mayores de 21 años con experiencia previa en proyectos experimentales.',
      'Se valorará la disposición a colaborar con equipos científicos locales.'
    ],
    fundingAndCosts: [
      'Beca parcial de materiales de laboratorio, acceso a equipos ópticos y espacio de trabajo compartido.',
      'Arancel administrativo de USD 15 al enviar la postulación; exención disponible para artistas emergentes.'
    ],
    programmeAndApplication: [
      'Enviar anteproyecto de investigación, plan de bioseguridad básico y portafolio en PDF (máx. 15 MB).',
      'Incluye muestra de procesos abiertos y publicación digital colectiva.'
    ],
    externalUrl: 'https://example.org/laboratorio-bioarte-cdmx-2027',
    sourceUrl: 'https://example.org/arte-alameda'
  },
  {
    slug: 'beca-produccion-videoarte-sao-paulo-2027',
    title: 'Beca de Producción en Videoarte y Cine Expandido',
    organization: 'INSTITUTO VIDEOBRASIL',
    type: 'Beca',
    typeGroup: 'Becas y Subsidios',
    country: 'Brasil',
    location: 'São Paulo, Brasil',
    deadline: '2027-01-25',
    deadlineDetail: '25 de enero de 2027, 18:00 (America/Sao_Paulo)',
    publishedAt: '2026-11-25',
    feeType: 'free',
    feeBadge: 'POSTULACIÓN GRATUITA',
    feeDetail: 'Sin costo de postulación',
    forSummary: 'Artistas del Sur Global trabajando con imagen en movimiento, ensayo audiovisual y archivo.',
    audiences: ['Artistas individuales', 'Artistas emergentes', 'Colectivos / grupos'],
    categories: ['Videoarte', 'Brasil', 'Financiamiento Completo', 'Investigación'],
    description:
      'Subsidio de producción destinado a impulsar proyectos inéditos de videoarte, cine expandido e instalaciones audiovisuales que dialoguen con memorias territoriales y tecnología en el Sur Global.',
    whoCanApply: [
      'Artistas nacidos o residentes en países de América Latina, África, Medio Oriente o Sudeste Asiático.',
      'Proyectos inéditos en etapa de preproducción o desarrollo avanzado.'
    ],
    fundingAndCosts: [
      'Se otorgarán cinco becas de USD 6.000 para producción, equipamiento y postproducción.',
      'Acompañamiento curatorial remoto durante seis meses sin costo para los seleccionados.'
    ],
    programmeAndApplication: [
      'Presentar guion o tratamiento visual, presupuesto estimado, cronograma de 6 meses y enlaces a 2 trabajos previos.',
      'Las obras terminadas se estrenarán en la programación anual de São Paulo.'
    ],
    externalUrl: 'https://example.org/beca-videobrasil-2027',
    sourceUrl: 'https://example.org/videobrasil'
  },
  {
    slug: 'convocatoria-curatorial-plataformas-hibridas-montevideo',
    title: 'Convocatoria Curatorial — Plataformas Híbridas y Archivo',
    organization: 'ESPACIO DE ARTE CONTEMPORÁNEO — EAC',
    type: 'Convocatoria abierta',
    typeGroup: 'Convocatorias Abiertas',
    country: 'Uruguay',
    location: 'Montevideo, Uruguay',
    deadline: '2027-02-02',
    deadlineDetail: '2 de febrero de 2027, 23:59 (America/Montevideo)',
    publishedAt: '2026-12-01',
    feeType: 'free',
    feeBadge: 'POSTULACIÓN GRATUITA',
    feeDetail: 'Sin costo de postulación',
    forSummary: 'Curadores e investigadores enfocados en arte digital, net art y preservación de medios.',
    audiences: ['Curadores', 'Investigadores', 'Colectivos / grupos'],
    categories: ['Curaduría', 'Net Art', 'Uruguay', 'Investigación'],
    description:
      'Llamado abierto para propuestas curatoriales que articulen exhibición física en sala y dispositivo web experimental en torno a la memoria del arte digital rioplatense y latinoamericano.',
    whoCanApply: [
      'Curadores independientes, investigadores culturales y equipos curatoriales de cualquier nacionalidad.',
      'Se priorizan propuestas que incluyan instancias de mediación pública y documentación abierta.'
    ],
    fundingAndCosts: [
      'Honorarios curatoriales de USD 2.500 y presupuesto de producción expositiva asignado por el espacio.',
      'Soporte técnico de montaje, proyección y servidores web provisto por el equipo del EAC.'
    ],
    programmeAndApplication: [
      'Adjuntar texto curatorial, lista tentativa de artistas, diseño espacial preliminar y biografía profesional.',
      'La temporada expositiva se inaugura en agosto de 2027.'
    ],
    externalUrl: 'https://example.org/eac-plataformas-hibridas',
    sourceUrl: 'https://example.org/eac-montevideo'
  },
  {
    slug: 'residencia-zkm-inteligencia-artificial-karlsruhe-2027',
    title: 'ZKM Fellowship en Interfaces Críticas y Arte Generativo',
    organization: 'ZKM | CENTER FOR ART AND MEDIA',
    type: 'Residencia',
    typeGroup: 'Residencias',
    country: 'Alemania',
    location: 'Karlsruhe, Alemania',
    deadline: '2027-02-10',
    deadlineDetail: '10 de febrero de 2027, 23:59 (Europe/Berlin)',
    publishedAt: '2026-12-03',
    feeType: 'free',
    feeBadge: 'POSTULACIÓN GRATUITA',
    feeDetail: 'Sin costo de postulación',
    forSummary: 'Artistas de nuevos medios y programadores creativos de todo el mundo.',
    audiences: ['Artistas individuales', 'Investigadores', 'Prácticas interdisciplinarias'],
    categories: ['Arte Generativo', 'Inteligencia Artificial', 'Alemania', 'Financiamiento Completo', 'Internacional'],
    description:
      'Programa de residencia de tres meses en Karlsruhe orientado a investigar sistemas generativos, software libre para las artes y nuevas formas de interacción humano-máquina.',
    whoCanApply: [
      'Artistas, diseñadores de interacción y desarrolladores creativos con portafolio demostrable.',
      'Dominio funcional de inglés para participar en coloquios y talleres internos.'
    ],
    fundingAndCosts: [
      'Estipendio de EUR 2.000 mensuales, departamento amoblado y pasaje ida y vuelta.',
      'Acceso a talleres de electrónica, impresión 3D y servidores GPU dedicados.'
    ],
    programmeAndApplication: [
      'Subir propuesta de proyecto (máx. 2 páginas), repositorio o enlaces a código/obra y carta de motivación.',
      'Las entrevistas finales se realizarán de manera virtual en marzo de 2027.'
    ],
    externalUrl: 'https://example.org/zkm-fellowship-2027',
    sourceUrl: 'https://example.org/zkm-open-calls'
  },
  {
    slug: 'comision-instalacion-interactiva-bogota-2027',
    title: 'Comisión de Instalación Interactiva para Espacio Público',
    organization: 'PLATAFORMA BOGOTÁ — IDARTES',
    type: 'Comisión',
    typeGroup: 'Comisiones',
    country: 'Colombia',
    location: 'Bogotá, Colombia',
    deadline: '2027-02-15',
    deadlineDetail: '15 de febrero de 2027, 17:00 (America/Bogota)',
    publishedAt: '2026-12-04',
    feeType: 'free',
    feeBadge: 'POSTULACIÓN GRATUITA',
    feeDetail: 'Sin costo de postulación',
    forSummary: 'Colectivos de arte, arquitectura y tecnología con experiencia en instalaciones urbanas.',
    audiences: ['Colectivos / grupos', 'Prácticas interdisciplinarias', 'Artistas individuales'],
    categories: ['Instalación', 'Robótica', 'Colombia', 'Espacio Público'],
    description:
      'Comisión para diseñar y producir una instalación lumínica o sonora interactiva de gran formato emplazada en espacio público, promoviendo la participación ciudadana mediante sensores y datos abiertos.',
    whoCanApply: [
      'Artistas y colectivos colombianos o latinoamericanos asociados con un referente técnico en Bogotá.',
      'Es requisito contar con al menos una experiencia previa de montaje en exteriores.'
    ],
    fundingAndCosts: [
      'Presupuesto integral de USD 14.000 para honorarios, fabricación, electrónica y mantenimiento.',
      'Permisos municipales, logística eléctrica y seguridad nocturna a cargo de la entidad convocante.'
    ],
    programmeAndApplication: [
      'Presentar planos conceptuales, diagrama de sensores/consumo eléctrico y desglose presupuestario.',
      'La obra permanecerá instalada durante cuatro semanas en el circuito cultural del centro.'
    ],
    externalUrl: 'https://example.org/plataforma-bogota-comision-2027',
    sourceUrl: 'https://example.org/idartes-convocatorias'
  },
  {
    slug: 'exhibicion-medialab-matadero-madrid-2027',
    title: 'Convocatoria de Exhibición — Ecologías de la Red',
    organization: 'MEDIALAB MATADERO',
    type: 'Exhibición',
    typeGroup: 'Exhibiciones',
    country: 'España',
    location: 'Madrid, España',
    deadline: '2027-02-24',
    deadlineDetail: '24 de febrero de 2027, 23:59 (Europe/Madrid)',
    publishedAt: '2026-12-06',
    feeType: 'paid',
    feeBadge: 'EUR 12 ARANCEL',
    feeDetail: 'EUR 12 cuota de revisión técnica',
    forSummary: 'Artistas digitales y colectivos iberoamericanos explorando infraestructura y ecología digital.',
    audiences: ['Artistas individuales', 'Colectivos / grupos', 'Artistas emergentes'],
    categories: ['Net Art', 'Videoarte', 'Instalación', 'España'],
    description:
      'Muestra colectiva internacional sobre infraestructura de internet, consumo energético de modelos de IA, soberanía de datos y prácticas artísticas basadas en redes comunitarias.',
    whoCanApply: [
      'Artistas y colectivos de España, Portugal y América Latina sin límite de edad.',
      'Se aceptan piezas web, instalaciones audiovisuales, publicaciones y piezas performáticas.'
    ],
    fundingAndCosts: [
      'Honorarios de exhibición de EUR 1.200 por obra seleccionada y cobertura de envío/montaje.',
      'La cuota de EUR 12 cubre la revisión técnica y es reembolsable para proyectos seleccionados.'
    ],
    programmeAndApplication: [
      'Enviar ficha técnica, 5 imágenes o video de la obra y breve nota sobre necesidades de hardware.',
      'La exhibición se desarrollará entre junio y septiembre de 2027.'
    ],
    externalUrl: 'https://example.org/medialab-ecologias-red-2027',
    sourceUrl: 'https://example.org/medialab-matadero'
  },
  {
    slug: 'programa-educativo-codigo-creativo-remoto-2027',
    title: 'Escuela de Código Creativo y Performance Audiovisual',
    organization: 'NODO SUR × LIVE CODING LATAM',
    type: 'Educación',
    typeGroup: 'Educación',
    country: 'Online',
    location: 'Online (Latinoamérica)',
    deadline: '2027-03-05',
    deadlineDetail: '5 de marzo de 2027, 23:59 (UTC-3)',
    publishedAt: '2026-12-09',
    feeType: 'free',
    feeBadge: 'POSTULACIÓN GRATUITA',
    feeDetail: 'Programa 100% becado',
    forSummary: 'Artistas emergentes y estudiantes interesados en live coding, shaders y visuales en vivo.',
    audiences: ['Artistas emergentes', 'Artistas sonoros', 'Artistas individuales'],
    categories: ['Arte Generativo', 'Performance', 'Arte Sonoro', 'Online', 'Financiamiento Completo'],
    description:
      'Ciclo formativo virtual de 10 semanas con clases sincrónicas en español sobre live coding sonoro y visual (Hydra, TidalCycles, GLSL), culminando en una transmisión colaborativa en vivo.',
    whoCanApply: [
      'Personas de cualquier nivel de experiencia en programación creativa residentes en Latinoamérica.',
      'Se requiere conexión estable a internet y disponibilidad de 4 horas semanales.'
    ],
    fundingAndCosts: [
      '40 becas completas sin costo de matrícula ni inscripción.',
      'Acceso abierto a materiales, repositorios y comunidad de mentoría posterior al curso.'
    ],
    programmeAndApplication: [
      'Completar el formulario de interés contando qué proyecto o práctica te gustaría explorar.',
      'No se exige portafolio previo para el tramo inicial.'
    ],
    externalUrl: 'https://example.org/escuela-codigo-creativo-2027',
    sourceUrl: 'https://example.org/nodo-sur'
  },
  {
    slug: 'residencia-performance-multimedia-new-york-2027',
    title: 'Residencia Internacional de Performance y Medios Escénicos',
    organization: 'HARVESTWORKS DIGITAL MEDIA ARTS',
    type: 'Residencia',
    typeGroup: 'Residencias',
    country: 'Estados Unidos',
    location: 'Nueva York, Estados Unidos',
    deadline: '2027-03-14',
    deadlineDetail: '14 de marzo de 2027, 23:59 (America/New_York)',
    publishedAt: '2026-12-12',
    feeType: 'paid',
    feeBadge: 'USD 20 SLIDEROOM',
    feeDetail: 'USD 20 tarifa de plataforma SlideRoom',
    forSummary: 'Artistas internacionales mayores de 18 años trabajando en performance, sonido y sensores.',
    audiences: ['Artistas individuales', 'Artistas sonoros', 'Prácticas interdisciplinarias'],
    categories: ['Performance', 'Arte Sonoro', 'Estados Unidos', 'Espacio de Taller', 'Internacional'],
    description:
      'Residencia orientada a la creación de obras escénicas que integren sensores corporales, audio espacializado y video en tiempo real con asistencia de ingenieros residentes en Nueva York.',
    whoCanApply: [
      'Artistas internacionales mayores de 18 años con práctica consolidada o en desarrollo en artes electrónicas.',
      'Disponibilidad presencial en Nueva York durante cuatro semanas en otoño de 2027.'
    ],
    fundingAndCosts: [
      'Estudio técnico equipado, 40 horas de asistencia en ingeniería y honorarios de USD 2.500.',
      'El pasaje internacional y el alojamiento corren por cuenta del artista; se emite carta para gestionar becas de movilidad.'
    ],
    programmeAndApplication: [
      'Enviar propuesta de obra, plan de trabajo en estudio y hasta 3 registros de trabajos recientes vía SlideRoom.',
      'Las notificaciones se enviarán a fines de abril de 2027.'
    ],
    externalUrl: 'https://example.org/harvestworks-residency-2027',
    sourceUrl: 'https://example.org/harvestworks'
  },
  {
    slug: 'beca-investigacion-critica-tecnologia-cordoba-2027',
    title: 'Beca de Investigación en Arte, Ciencia y Territorio',
    organization: 'CEPIA — UNIVERSIDAD NACIONAL DE CÓRDOBA',
    type: 'Beca',
    typeGroup: 'Becas y Subsidios',
    country: 'Argentina',
    location: 'Córdoba, Argentina',
    deadline: '2027-03-22',
    deadlineDetail: '22 de marzo de 2027, 23:59 (America/Argentina/Cordoba)',
    publishedAt: '2026-12-15',
    feeType: 'free',
    feeBadge: 'POSTULACIÓN GRATUITA',
    feeDetail: 'Sin costo de postulación',
    forSummary: 'Investigadores, artistas emergentes y colectivos del Cono Sur en arte y tecnología.',
    audiences: ['Investigadores', 'Artistas emergentes', 'Colectivos / grupos'],
    categories: ['Investigación', 'Bioarte', 'Argentina', 'Financiamiento Completo'],
    description:
      'Convocatoria para proyectos de investigación-creación que vinculen tecnologías abiertas, ecología local y prácticas artísticas experimentales con formato híbrido presencial y remoto.',
    whoCanApply: [
      'Artistas, docentes e investigadores residentes en Argentina, Uruguay, Chile, Paraguay o Bolivia.',
      'Se alienta la participación de equipos interdisciplinarios.'
    ],
    fundingAndCosts: [
      'Estímulo económico de USD 2.000, tutorías metodológicas y publicación en revista digital indexada.',
      'Acceso a talleres de prototipado y laboratorios de sonido durante las instancias presenciales.'
    ],
    programmeAndApplication: [
      'Presentar proyecto de investigación (máx. 1.500 palabras), bibliografía inicial y CV abreviado.',
      'Duración estimada del ciclo: mayo a octubre de 2027.'
    ],
    externalUrl: 'https://example.org/cepia-beca-investigacion-2027',
    sourceUrl: 'https://example.org/cepia-unc'
  }
];

function uniqueSorted(values: string[]): string[] {
  return Array.from(new Set(values)).sort((a, b) => a.localeCompare(b, 'es'));
}

export const FILTER_CONFIGS: FilterConfig[] = [
  {
    id: 'tags',
    defaultLabel: 'Etiquetas',
    resetLabel: 'Etiquetas',
    options: uniqueSorted(OPPORTUNITIES.flatMap((item) => item.categories))
  },
  {
    id: 'types',
    defaultLabel: 'Tipos',
    resetLabel: 'Tipos',
    options: [
      'Residencias',
      'Premios y Concursos',
      'Becas y Subsidios',
      'Convocatorias Abiertas',
      'Exhibiciones',
      'Comisiones',
      'Educación'
    ]
  },
  {
    id: 'fees',
    defaultLabel: 'Arancel',
    resetLabel: 'Arancel',
    options: ['Postulación gratuita', 'Postulación arancelada']
  },
  {
    id: 'locations',
    defaultLabel: 'Ubicaciones',
    resetLabel: 'Ubicaciones',
    options: uniqueSorted(OPPORTUNITIES.map((item) => item.country))
  },
  {
    id: 'for',
    defaultLabel: 'Dirigido a',
    resetLabel: 'Cualquier perfil',
    options: uniqueSorted(OPPORTUNITIES.flatMap((item) => item.audiences))
  }
];

const MONTHS_ES_SHORT = [
  'ene',
  'feb',
  'mar',
  'abr',
  'may',
  'jun',
  'jul',
  'ago',
  'sep',
  'oct',
  'nov',
  'dic'
];

export function formatDeadlineShort(isoDate: string): string {
  const [year, month, day] = isoDate.split('-').map(Number);
  if (!year || !month || !day) return isoDate;
  return `${day} ${MONTHS_ES_SHORT[month - 1]} ${year}`;
}

export function getFeeFilterLabel(feeType: Opportunity['feeType']): string {
  return feeType === 'free' ? 'Postulación gratuita' : 'Postulación arancelada';
}
