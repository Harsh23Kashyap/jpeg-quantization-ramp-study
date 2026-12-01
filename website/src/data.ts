// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Claim { id: string; text: string; label: string; display_values: string[] }

export interface Setting {
  id: string;
  label: string;
  role: string;
  n: number;
  top1_count: number;
  cr_aggregate: number;
  logp_mean?: number;
  table: number[];
  table_source: string;
  shown: { top1: string; n: string; rate: string; logp?: string };
  claims: string[];
}

export interface Comparison {
  a: string;
  b: string;
  claims: string[];
  logp: { diff: number; ci95: number[] };
  top1: { diff: number; ci95?: number[]; mcnemar: { a_only: number; b_only: number; p_two_sided: number } };
  shown: { logp_diff: string; logp_ci: string[]; top1_diff: string; top1_ci?: string[]; a_only: string; b_only: string; p: string };
}

export interface Mechanism { a: string; against: string[]; claims: string[]; diff: number; ci95: number[]; shown: { below: string; ci: string[] } }

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  settings: Setting[];
  comparisons: Comparison[];
  mechanism: Mechanism;
  verdict: { primary: string; top1: string; claims: string[] };
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.settings) || data.settings.some((s) => s.table?.length !== 64)) {
    throw new Error("unexpected data shape");
  }
  return data;
}
