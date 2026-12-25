export interface UploadResponse {
  contract_id: string;
  filename: string;
  page_count: number;
  chunk_count: number;
  empty_pages: number[];
}

export interface Citation {
  clause_text: string;
  page_number: number;
  section_title: string | null;
}

export interface QueryResponse {
  question: string;
  answer: string;
  is_not_found: boolean;
  citations: Citation[];
  latency_ms: number | null;
}

export interface CoreQuestion {
  topic: string;
  question: string;
}
