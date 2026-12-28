from enum import Enum
from typing import List, Literal
from pydantic import BaseModel, Field


class VerdictEnum(str, Enum):
    GO = "GO"
    CONDITIONAL_GO = "CONDITIONAL_GO"
    PIVOT = "PIVOT"
    NO_GO = "NO_GO"


class CompetitionLevel(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    CROWDED = "CROWDED"
    EXTREME = "EXTREME"


class DifferentiationLevel(str, Enum):
    NONE = "NONE"
    WEAK = "WEAK"
    CLEAR = "CLEAR"
    STRONG = "STRONG"


class DemandEvidenceLevel(str, Enum):
    NONE = "NONE"
    UNPROVEN = "UNPROVEN"
    MODERATE = "MODERATE"
    STRONG = "STRONG"


class SwitchingReasonLevel(str, Enum):
    WEAK = "WEAK"
    MODERATE = "MODERATE"
    STRONG = "STRONG"


class BudgetFeasibilityLevel(str, Enum):
    UNREALISTIC = "UNREALISTIC"
    TIGHT = "TIGHT"
    FEASIBLE = "FEASIBLE"


class CompetitionRating(BaseModel):
    rating: CompetitionLevel
    reason: str = Field(max_length=240, description="Evidence-based reason; note incumbent density.")


class DifferentiationRating(BaseModel):
    rating: DifferentiationLevel
    reason: str = Field(max_length=240, description="Why the edge is or is not defensible vs. incumbents.")


class DemandEvidenceRating(BaseModel):
    rating: DemandEvidenceLevel
    reason: str = Field(max_length=240, description="Treat founder claims as unverified unless externally supported.")


class SwitchingReasonRating(BaseModel):
    rating: SwitchingReasonLevel
    reason: str = Field(max_length=240, description="Why a user would or would not switch from existing tools/habits.")


class BudgetFeasibilityRating(BaseModel):
    rating: BudgetFeasibilityLevel
    reason: str = Field(max_length=240, description="Whether stated budget & funding match build and GTM reality.")


class CriticalRubric(BaseModel):
    competition: CompetitionRating
    differentiation: DifferentiationRating
    demand_evidence: DemandEvidenceRating
    switching_reason: SwitchingReasonRating
    budget_feasibility: BudgetFeasibilityRating


class ExecutiveVerdict(BaseModel):
    verdict: VerdictEnum = Field(description="Critical, unsoftened verdict grounded in evidence.")
    headline: str = Field(max_length=180, description="Blunt one-line investor takeaway.")
    confidence_note: str = Field(max_length=240, description="Brief note on unverified claims and evidence gaps.")
    summary: str = Field(max_length=650, description="Concise 2-3 sentence skeptical assessment; lead with risks.")
    failure_reasons: List[str] = Field(min_length=1, max_length=4, description="Strongest reasons this startup could fail, listed first.")
    top_reasons: List[str] = Field(min_length=2, max_length=4, description="Short bullet reasons backing the verdict.")
    immediate_actions: List[str] = Field(min_length=2, max_length=4, description="Top concrete de-risking tests to run next.")


class ProblemFit(BaseModel):
    summary: str = Field(max_length=320, description="Concise problem-solution fit assessment.")
    pain_points: List[str] = Field(min_length=2, max_length=4, description="Core customer pain points addressed.")
    value_prop: str = Field(max_length=180, description="Clear one-sentence value proposition.")


class AudiencePersona(BaseModel):
    primary_persona: str = Field(max_length=180, description="Primary target buyer persona.")
    buyer_segments: List[str] = Field(min_length=2, max_length=4, description="Specific target buyer segments.")
    acquisition_channels: List[str] = Field(min_length=2, max_length=4, description="Best initial acquisition channels.")
    willingness_to_pay: str = Field(max_length=120, description="Brief willingness-to-pay estimate.")


class MarketPotential(BaseModel):
    tam: str = Field(max_length=80, description="Unverified AI estimate for Total Addressable Market in the submission currency (state currency explicitly).")
    sam: str = Field(max_length=80, description="Unverified AI estimate for Serviceable Addressable Market in the same currency as TAM.")
    som: str = Field(max_length=80, description="Unverified AI estimate for 3-year Obtainable Market in the same currency as TAM.")
    growth_rate: str = Field(max_length=40, description="Unverified AI estimate for CAGR (e.g. '14% CAGR').")
    segmentation: List[str] = Field(min_length=2, max_length=4, description="Key market segments.")
    narrative: str = Field(max_length=360, description="Short country-specific market opportunity summary.")


class CompetitorItem(BaseModel):
    name: str = Field(max_length=80, description="Competitor name.")
    strength: str = Field(max_length=120, description="Key competitor strength.")
    weakness: str = Field(max_length=120, description="Key competitor weakness or gap.")
    differentiation: str = Field(max_length=140, description="How this startup can differentiate.")


class SwotAnalysis(BaseModel):
    strengths: List[str] = Field(min_length=2, max_length=4)
    weaknesses: List[str] = Field(min_length=2, max_length=4)
    opportunities: List[str] = Field(min_length=2, max_length=4)
    threats: List[str] = Field(min_length=2, max_length=4)


class RevenueModel(BaseModel):
    model_type: str = Field(max_length=60, description="e.g. B2B SaaS Subscription, Marketplace Fee.")
    pricing_tiers: List[str] = Field(min_length=2, max_length=4, description="Short pricing tier examples.")
    unit_economics: str = Field(max_length=180, description="Brief CAC/LTV/payback estimate.")
    margin_note: str = Field(max_length=120, description="Expected gross margin profile.")


class MvpStep(BaseModel):
    step: int = Field(ge=1, le=5)
    title: str = Field(max_length=70)
    detail: str = Field(max_length=180)
    est_weeks: int = Field(ge=1, le=24)


class BudgetAllocation(BaseModel):
    category: str = Field(max_length=50)
    percent: int = Field(ge=1, le=100)
    amount_note: str = Field(max_length=80)


class InvestmentPlan(BaseModel):
    year1_target: str = Field(max_length=100, description="Short Year 1 revenue/cost target.")
    year3_target: str = Field(max_length=100, description="Short Year 3 revenue/cost target.")
    runway_note: str = Field(max_length=160, description="Runway note scaled to budget & funding.")
    allocations: List[BudgetAllocation] = Field(min_length=3, max_length=5)


class MarketingPlan(BaseModel):
    launch_hook: str = Field(max_length=140)
    channels: List[str] = Field(min_length=2, max_length=4)
    seo_keywords: List[str] = Field(min_length=2, max_length=6)
    kpis: List[str] = Field(min_length=3, max_length=5)


class RiskItem(BaseModel):
    risk: str = Field(max_length=110)
    severity: Literal["LOW", "MEDIUM", "HIGH"]
    mitigation: str = Field(max_length=160)


class RisksAssessment(BaseModel):
    risk_score_out_of_10: int = Field(ge=1, le=10)
    regulations: List[str] = Field(min_length=1, max_length=4, description="Unverified AI estimates of relevant regulations.")
    items: List[RiskItem] = Field(min_length=2, max_length=4)


class TechStack(BaseModel):
    frontend: List[str] = Field(default_factory=list, max_length=4, description="Leave empty [] if not applicable (e.g. non-tech physical business).")
    backend: List[str] = Field(default_factory=list, max_length=4, description="Leave empty [] if not applicable (e.g. non-tech physical business).")
    database: List[str] = Field(default_factory=list, max_length=3, description="Leave empty [] if not applicable (e.g. non-tech physical business).")
    deployment: List[str] = Field(default_factory=list, max_length=3, description="Leave empty [] if not applicable; or list simple tools/POS if relevant.")


class RoadmapPhase(BaseModel):
    phase: str = Field(max_length=80)
    milestones: List[str] = Field(min_length=2, max_length=3)


class InvestorTarget(BaseModel):
    name: str = Field(max_length=80, description="Unverified AI suggestion of a relevant VC/accelerator.")
    focus: str = Field(max_length=100)
    stage: str = Field(max_length=40)


class PitchingGuide(BaseModel):
    ask_summary: str = Field(max_length=160)
    target_investors: List[InvestorTarget] = Field(min_length=2, max_length=4)
    deck_outline: List[str] = Field(min_length=5, max_length=10)


class StartupGeminiResponse(BaseModel):
    executive: ExecutiveVerdict
    rubric: CriticalRubric
    problem_fit: ProblemFit
    audience: AudiencePersona
    market_potential: MarketPotential
    competitor_analysis: List[CompetitorItem] = Field(min_length=2, max_length=4)
    swot_analysis: SwotAnalysis
    revenue: RevenueModel
    mvp_steps: List[MvpStep] = Field(min_length=3, max_length=5)
    investment: InvestmentPlan
    marketing: MarketingPlan
    business_names: List[str] = Field(min_length=3, max_length=5)
    taglines: List[str] = Field(min_length=3, max_length=5)
    future_scope: List[str] = Field(min_length=2, max_length=4)
    risks: RisksAssessment
    tech_stack: TechStack
    investor_pitch: str = Field(max_length=600)
    elevator_pitch: str = Field(max_length=240)
    growth_roadmap: List[RoadmapPhase] = Field(min_length=4, max_length=4)
    pitching: PitchingGuide
    modification_suggestions: List[str] = Field(min_length=2, max_length=4)
