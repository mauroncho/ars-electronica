export type OpportunityType =
  | 'Residencia'
  | 'Premio'
  | 'Beca'
  | 'Convocatoria abierta'
  | 'Exhibición'
  | 'Comisión'
  | 'Educación';

export type OpportunityTypeGroup =
  | 'Residencias'
  | 'Premios y Concursos'
  | 'Becas y Subsidios'
  | 'Convocatorias Abiertas'
  | 'Exhibiciones'
  | 'Comisiones'
  | 'Educación';

export type ApplicationFeeType = 'free' | 'paid' | 'unknown';

export type FilterCategoryId = 'tags' | 'types' | 'fees' | 'locations' | 'for';

export interface Opportunity {
  slug: string;
  title: string;
  organization: string;
  type: OpportunityType;
  typeGroup: OpportunityTypeGroup;
  country: string;
  location: string;
  deadline: string; // ISO YYYY-MM-DD
  deadlineDetail: string;
  publishedAt: string; // ISO YYYY-MM-DD
  feeType: ApplicationFeeType;
  feeBadge: string;
  feeDetail: string;
  forSummary: string;
  audiences: string[];
  categories: string[];
  description: string;
  whoCanApply: string[];
  fundingAndCosts: string[];
  programmeAndApplication: string[];
  externalUrl: string;
  sourceUrl: string;
  sourceName?: string;
}

export interface FilterConfig {
  id: FilterCategoryId;
  defaultLabel: string;
  resetLabel: string;
  options: string[];
}
