import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import type {
  FilterConfig,
  Opportunity,
  OpportunityType,
  OpportunityTypeGroup
} from '../types/opportunity';

interface CrawlerOpportunityRecord {
  id: string;
  source_id: string;
  source_name: string;
  source_url: string;
  title_raw: string;
  description_raw: string | null;
  organization_raw: string | null;
  deadline_raw: string | null;
  deadline_at: string | null;
  deadline_type: 'fixed' | 'rolling' | 'multiple' | 'unknown';
  published_at_raw: string | null;
  country: string | null;
  location_raw: string | null;
  language: string | null;
  external_url?: string | null;
  categories_raw?: string[];
  content_hash: string;
  editorial_status: 'pending_review' | 'approved' | 'rejected';
  first_seen_at: string;
  last_seen_at: string;
  updated_at: string;
}

interface CrawlerDataset {
  schema_version: string;
  generated_at: string;
  count: number;
  opportunities: CrawlerOpportunityRecord[];
}

function slugify(value: string): string {
  return value
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 64);
}

function inferOpportunityClassification(
  record: CrawlerOpportunityRecord
): { type: OpportunityType; typeGroup: OpportunityTypeGroup } {
  const haystack = `${record.title_raw} ${(record.categories_raw ?? []).join(' ')}`.toLowerCase();

  if (/\b(residen|fellowship)\b/.test(haystack)) {
    return { type: 'Residencia', typeGroup: 'Residencias' };
  }
  if (/\b(prize|award|competition)\b/.test(haystack)) {
    return { type: 'Premio', typeGroup: 'Premios y Concursos' };
  }
  if (/\b(grant|fund|bursary|scholarship|stipend)\b/.test(haystack)) {
    return { type: 'Beca', typeGroup: 'Becas y Subsidios' };
  }
  if (/\b(commission)\b/.test(haystack)) {
    return { type: 'Comisión', typeGroup: 'Comisiones' };
  }
  if (
    /\b(mfa|ma programme|master|mphil|march|seminar|independent study|education)\b/.test(haystack)
  ) {
    return { type: 'Educación', typeGroup: 'Educación' };
  }
  return { type: 'Convocatoria abierta', typeGroup: 'Convocatorias Abiertas' };
}

function extractPublishedIso(record: CrawlerOpportunityRecord): string {
  if (record.published_at_raw) {
    const parsed = Date.parse(record.published_at_raw);
    if (!Number.isNaN(parsed)) {
      return new Date(parsed).toISOString().slice(0, 10);
    }
  }
  return record.first_seen_at.slice(0, 10);
}

function formatDeadlineDetail(record: CrawlerOpportunityRecord): string {
  if (record.deadline_raw) return record.deadline_raw;
  if (record.deadline_type === 'rolling') return 'Convocatoria continua (rolling)';
  return 'Consultar fecha en la fuente original';
}

function mapCrawlerRecord(record: CrawlerOpportunityRecord): Opportunity {
  const { type, typeGroup } = inferOpportunityClassification(record);
  const titleSlug = slugify(record.title_raw);
  const slug = titleSlug ? `${record.id}-${titleSlug}` : record.id;
  const categories = (record.categories_raw ?? []).filter(Boolean);

  return {
    slug,
    title: record.title_raw,
    organization: record.organization_raw ?? record.source_name,
    type,
    typeGroup,
    country: record.country ?? 'Sin especificar',
    location: record.location_raw ?? record.country ?? 'Sin especificar',
    deadline: record.deadline_at ?? '',
    deadlineDetail: formatDeadlineDetail(record),
    publishedAt: extractPublishedIso(record),
    feeType: 'unknown',
    feeBadge: 'VER BASES',
    feeDetail: 'Consultar arancel en la convocatoria oficial',
    forSummary: 'Consultar requisitos en la convocatoria',
    audiences: [],
    categories,
    description: record.description_raw ?? 'Consultar detalle completo en la fuente original.',
    whoCanApply: [],
    fundingAndCosts: [],
    programmeAndApplication: [],
    externalUrl: record.external_url ?? record.source_url,
    sourceUrl: record.source_url,
    sourceName: record.source_name
  };
}

function resolveDatasetPath(): string | null {
  const candidates = [
    path.resolve(process.cwd(), '../crawler/data/opportunities.json'),
    fileURLToPath(new URL('../../../crawler/data/opportunities.json', import.meta.url)),
    fileURLToPath(new URL('../../../../crawler/data/opportunities.json', import.meta.url))
  ];
  return candidates.find((candidate) => fs.existsSync(candidate)) ?? null;
}

function loadCrawledOpportunities(): Opportunity[] {
  const datasetPath = resolveDatasetPath();

  if (!datasetPath) {
    console.warn('[opportunities] Dataset crawler/data/opportunities.json not found; returning empty list.');
    return [];
  }

  const rawContent = fs.readFileSync(datasetPath, 'utf-8');
  const parsed = JSON.parse(rawContent) as CrawlerDataset | CrawlerOpportunityRecord[];
  const records = Array.isArray(parsed) ? parsed : (parsed.opportunities ?? []);

  return records
    .filter((record) => record.editorial_status !== 'rejected')
    .map(mapCrawlerRecord);
}

export const OPPORTUNITIES: Opportunity[] = loadCrawledOpportunities();

function uniqueSorted(values: string[]): string[] {
  return Array.from(new Set(values.filter(Boolean))).sort((a, b) => a.localeCompare(b, 'es'));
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
    options: uniqueSorted(OPPORTUNITIES.map((item) => item.typeGroup))
  },
  {
    id: 'fees',
    defaultLabel: 'Arancel',
    resetLabel: 'Arancel',
    options: uniqueSorted(OPPORTUNITIES.map((item) => getFeeFilterLabel(item.feeType)))
  },
  {
    id: 'locations',
    defaultLabel: 'Ubicaciones',
    resetLabel: 'Ubicaciones',
    options: uniqueSorted(
      OPPORTUNITIES.map((item) => item.country).filter((country) => country !== 'Sin especificar')
    )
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
  if (!isoDate) return 'Sin fecha';
  const [year, month, day] = isoDate.split('-').map(Number);
  if (!year || !month || !day) return isoDate;
  return `${day} ${MONTHS_ES_SHORT[month - 1]} ${year}`;
}

export function getFeeFilterLabel(feeType: Opportunity['feeType']): string {
  if (feeType === 'free') return 'Postulación gratuita';
  if (feeType === 'paid') return 'Postulación arancelada';
  return 'Sin especificar';
}
