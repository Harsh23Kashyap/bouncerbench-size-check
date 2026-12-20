// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Claim { id: string; text: string; display_values: string[]; label: string }

export interface FileStat { path: string; added: number; removed: number; hunks: number }

export interface Case {
  id: string;
  repo: string;
  agent: string;
  url: string;
  incorrect: number;
  tests: { f2p_pass: number; f2p_fail: number; p2p_pass: number; p2p_fail: number };
  decisions: Record<string, number>;
  forced: boolean;
  chars: number;
  files: FileStat[];
  touches_tests: number;
  ticket_words: number;
  log_chars: number;
  control_a_score: number;
  control_a_rate: number;
  length_rate: number;
}

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  cohort: { tasks: number; incorrect: number; correct: number; repos: number; codex_false_bounce_rate: number;
    control_a_incorrect_at_rate: number; length_incorrect_at_rate: number; redactions: number };
  bouncers: Record<string, string>;
  curves: { control_a: [number, number][]; length: [number, number][] };
  cases: Case[];
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`the server answered HTTP ${res.status}`);
  let data: StudyData;
  try {
    data = (await res.json()) as StudyData;
  } catch {
    throw new Error("the file is not valid JSON");
  }
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.cases) || !data.cohort || !data.curves) {
    throw new Error("the file does not have the expected fields");
  }
  return data;
}
