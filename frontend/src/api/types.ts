// Shapes of the backend's /api/v1 requests and responses (backend/app/schemas).

export type InputModel = 'TOPIC' | 'DOCUMENT'

export type SessionState =
  | 'PREPARING'
  | 'CONFIGURING'
  | 'READY'
  | 'IN_PROGRESS'
  | 'EVALUATING'
  | 'PAUSED'
  | 'COMPLETED'

export type QuestionType =
  | 'DIRECT'
  | 'CONCEPTUAL'
  | 'CASE_BASED'
  | 'SCENARIO_BASED'
  | 'APPLICATION'
  /** A problem from the coding bank, solved in the editor; never a configured style. */
  | 'CODING'
  | 'MIXED'

export type Difficulty = 'beginner' | 'intermediate' | 'advanced'

export type QuestionCount = 5 | 10 | 15

export interface InterviewContext {
  input_model: InputModel
  topic: string
  goal?: string | null
  level?: Difficulty | null
  subtopics: string[]
  document_id?: string | null
  selected_topic_ids?: string[]
}

export interface InterviewConfig {
  question_type: QuestionType
  difficulty: Difficulty
  question_count: QuestionCount
  adaptive: boolean
  feedback_timing: 'END'
  avatar_key?: string | null
  /** How many of the questions are coding problems (0 to 3), spread through the interview. */
  coding_questions?: number
}

export interface PlannedQuestion {
  sequence: number
  question_type: Exclude<QuestionType, 'MIXED'>
  competency: string
}

export interface SessionView {
  id: string
  input_model: InputModel
  state: SessionState
  context: InterviewContext | null
  config: InterviewConfig | null
  questions_asked: number
  questions_answered: number
  plan: PlannedQuestion[] | null
  created_at: string
  updated_at: string
}

export interface QuestionView {
  id: string
  sequence: number
  /** 0 for a planned question, 1 or more for the interviewer's follow-ups to it. */
  follow_up: number
  /** What the interviewer says just before the question: a reaction and a transition. */
  lead_in: string | null
  type: Exclude<QuestionType, 'MIXED'>
  competency: string
  difficulty: Difficulty
  prompt: string
  source_chunk_ids: string[]
  grounding_status: 'VERIFIED' | 'FLAGGED' | 'NOT_APPLICABLE'
  /** Planned coding questions only: the problem to solve in the editor. */
  coding?: CodingProblem | null
}

export type CodingLanguage = 'python' | 'javascript'

/** A coding problem as the client sees it: the hidden tests' inputs, never their expected outputs. */
export interface CodingProblem {
  id: string
  title: string
  difficulty: Difficulty
  tags: string[]
  statement: string
  constraints: string[]
  /** 'design': write a class; each test is [operations, arguments], like LeetCode's design problems. */
  kind: 'function' | 'design'
  params: string[]
  /** Per parameter: 'tree' or 'linked_list' (passed as TreeNode / ListNode), or null. */
  types: (string | null)[]
  returns: string | null
  compare: 'exact' | 'any_order' | 'any_order_nested'
  methods: { name: string; params: string[] }[]
  function: Record<CodingLanguage, string>
  starter: Record<CodingLanguage, string>
  examples: { args: unknown[]; expected: unknown; explanation: string | null }[]
  hidden_inputs: unknown[][]
  time_limit_ms: number
}

/** One test as the browser ran it: the function's return value as JSON, or the error. */
export interface TestRun {
  output: string | null
  error: string | null
  ms: number | null
}

export interface CodeSubmission {
  language: CodingLanguage
  source: string
  results: TestRun[]
}

export interface AnswerResult {
  state: SessionState
  /** Null after the last planned question: the wrap-up, until the interview is finished. */
  next_question: QuestionView | null
  completed: boolean
  /** What the interviewer says about the answer (also the start of the next question's lead_in). */
  reaction: string | null
}

/** How an answer was given, measured in the browser. Numbers only; never part of the score. */
export interface DeliverySignals {
  answer_seconds: number
  spoken: boolean
  tab_switches?: number
  seconds_away?: number
  fullscreen_exits?: number
  camera?: {
    looking_away_ratio: number
    look_aways: number
    face_missing_ratio: number
    multiple_faces_ratio: number
  }
}

export type ChatStage = 'warm_up' | 'closing'

/** The candidate's request, reply or skip; the planner's question or scope summary. */
export type PreparationKind = 'request' | 'reply' | 'skip' | 'question' | 'summary'

export interface PreparationMessage {
  role: 'user' | 'assistant'
  kind: PreparationKind
  content: string
}

/** The Model A clarification chat and the draft scope it has produced so far. */
export interface PreparationView {
  messages: PreparationMessage[]
  /** The draft scope; not confirmed until it is saved with setContext. */
  context: InterviewContext | null
  /** The planner's question waiting for a reply, if any. */
  question: string | null
  /** The scope has been summarised. */
  done: boolean
  questions_asked: number
  max_questions: number
}

/** The candidate's next turn: a reply, skipping the question, or asking for no more questions. */
export interface PrepareTurn {
  text?: string
  skip?: boolean
  enough?: boolean
}

export interface ChatReply {
  reply: string
  /** True when the closing conversation is over. */
  done: boolean
}

export interface CriterionResult {
  name: string
  score: number
  max_score: number
  evidence_quote: string | null
  reason: string
}

export interface QuestionReport {
  sequence: number
  type: Exclude<QuestionType, 'MIXED'>
  competency: string
  difficulty: Difficulty
  prompt: string
  answer: string | null
  /** The interviewer's follow-up questions and the candidate's replies, scored with the answer. */
  follow_ups: { prompt: string; answer: string | null }[]
  evaluation: {
    score: number
    max_score: number
    percent: number | null
    criteria: CriterionResult[]
    missing_concepts: string[]
    insufficient_evidence: boolean
    insufficient_reason: string | null
  } | null
  better_answer_outline: string[]
  answer_key: { key_points: string[] } | null
  /** Document interviews: where the question comes from and whether that was verified. */
  grounding?: {
    status: 'VERIFIED' | 'FLAGGED'
    note: string | null
    sources: { page: number | null; page_end: number | null }[]
    supporting_quote: string | null
  }
  /** Document interviews: the candidate's points the document supports, and those beyond it. */
  document_points?: { supported: SourcedPoint[]; outside: SourcedPoint[] }
  /** Coding problems: the code, its hidden-test result and similar problems to practise. */
  coding?: {
    problem: { id: string; title: string; tags: string[] }
    language: CodingLanguage | null
    source: string | null
    tests_passed: number
    tests_total: number
    practice: { name: string; rating: number; url: string }[]
  }
}

export interface SourcedPoint {
  point: string
  /** The candidate's own words. */
  quote: string
}

export interface CompetencyScore {
  score: number
  max_score: number
  questions: number
  percent: number | null
}

export interface ReportSummary {
  label: string
  score: number
  max_score: number
  percent: number | null
  planned_questions: number | null
  answered_questions: number
  ended_early: boolean
  duration_seconds: number
  configuration: InterviewConfig
  topic: string | null
  competencies: Record<string, CompetencyScore>
  coverage: { planned: string[]; covered: string[]; not_covered: string[]; percent: number | null }
  missing_concepts: string[]
  areas_to_revise: string[]
  notices: string[]
  questions: QuestionReport[]
  /** How the answers were given; null when nothing was measured. Never part of the score. */
  delivery: DeliverySummary | null
  /** Document interviews: how many questions were verified against the document. */
  grounding?: { questions: number; verified: number; flagged: number; pass_rate: number | null } | null
}

export interface DeliverySummary {
  answers_measured: number
  speaking_seconds: number
  words_per_minute: number | null
  filler_words: number
  fillers_per_100_words: number | null
  tab_switches: number
  seconds_away: number
  fullscreen_exits: number
  camera: {
    answers: number
    looking_away_ratio: number | null
    look_aways: number
    face_missing_ratio: number | null
    multiple_faces_ratio: number | null
  } | null
  note: string
}

export interface ReportView {
  session_id: string
  generated_at: string
  summary: ReportSummary
}

export type SignInProvider = 'google' | 'github'

export interface Me {
  id: string
  provider: SignInProvider | 'dev'
  email: string | null
  display_name: string | null
  default_avatar_key: string | null
}

export interface SignInOptions {
  providers: SignInProvider[]
  dev_login: boolean
}

export type DocumentStatus = 'UPLOADED' | 'PROCESSING' | 'READY' | 'FAILED'

export interface DocumentView {
  id: string
  filename: string
  status: DocumentStatus
  /** When READY: the summary and counts; when FAILED: { error }. */
  summary: { summary?: string; pages?: number | null; chunks?: number; error?: string } | null
  created_at: string
  expires_at: string
  job_id: string | null
}

export interface DocumentTopicView {
  id: string
  name: string
  summary: string | null
  pages: number[]
  chunks: number
}

export interface DocumentSummary {
  document: DocumentView
  topics: DocumentTopicView[]
}

export interface JobView {
  id: string
  kind: string
  status: 'QUEUED' | 'PROCESSING' | 'COMPLETED' | 'FAILED'
  document_id: string | null
  result: Record<string, unknown> | null
  error: string | null
}

/** Practice outside an interview: the coding bank by topic and level. */
export interface PracticeTopic {
  topic: string
  name: string
  counts: Record<Difficulty, number>
}

export interface PracticeProblemSummary {
  id: string
  title: string
  topic: string
  difficulty: Difficulty
  tags: string[]
}

export interface PracticeCheck {
  passed: number
  total: number
  results: { passed: boolean; error: string | null; ms: number | null }[]
}
