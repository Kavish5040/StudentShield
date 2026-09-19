export interface VerifyRequestPayload {
  input_text?: string | null;
  company_name?: string | null;
  website?: string | null;
  email?: string | null;
  phone?: string | null;
  upi?: string | null;
  gstin?: string | null;
}

export interface MatchedRuleSnippet {
  rule_id: string;
  description: string;
  weight: number;
  match_count: number;
  matched_snippets: string[];
}

export interface CheckDetails {
  normalized?: string | null;
  format_valid?: boolean | null;
  checksum_valid?: boolean | null;
  registry_lookup?: string;
  state_code?: string;
  state_code_known?: boolean;
  pan_portion?: string;
  provided_check_digit?: string;
  expected_check_digit?: string;
  check_digit?: string;
  text_length?: number;
  rules_matched?: MatchedRuleSnippet[];
  rules_evaluated?: number;
  total_weight?: number;
  strong_signal_count?: number;
  roadmap_phase?: string;
  disclaimer?: string;
  note?: string;
}

export interface CheckResult {
  check_type: string;
  status: "pass" | "fail" | "warning" | "inconclusive" | "error" | "not_implemented";
  score_or_signal: string;
  evidence: string;
  source: string;
  details: CheckDetails;
}

export interface VerifySummary {
  signals_detected: number;
  checks_run: number;
  checks_not_implemented: number;
  note: string;
}

export interface VerifyResponse {
  request: {
    input_text_length?: number;
    input_text_preview?: string;
    company_name?: string;
    website?: string;
    email?: string;
    phone?: string;
    upi?: string;
    gstin?: string;
  };
  checks: CheckResult[];
  summary: VerifySummary;
}
