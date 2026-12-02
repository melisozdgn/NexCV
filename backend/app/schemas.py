from pydantic import BaseModel, Field


class ExperienceItem(BaseModel):
    role: str
    company: str
    period: str
    highlights: list[str] = Field(default_factory=list)


class ProjectItem(BaseModel):
    name: str
    tech_stack: list[str] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)


class SkillGroup(BaseModel):
    category: str
    items: list[str] = Field(default_factory=list)


class TailoredCVData(BaseModel):
    full_name: str
    contact_line: str = ""
    headline: str
    summary: str
    education: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    skill_groups: list[SkillGroup] = Field(default_factory=list)
    experiences: list[ExperienceItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)


class ApplicationPackage(BaseModel):
    ats_match_score: int = Field(ge=0, le=100)
    missing_keywords: list[str] = Field(default_factory=list)
    alternative_headlines: list[str] = Field(default_factory=list)
    tailored_cv: TailoredCVData
    cover_letter: str
    cover_letter_tr: str
    cover_letter_en: str
    optimization_notes: list[str] = Field(default_factory=list)
