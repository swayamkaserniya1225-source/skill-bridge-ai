from __future__ import annotations

from pydantic import BaseModel, Field


class ProfileManualIn(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    skills: list[str] = Field(default_factory=list)


class SkillsUpdateIn(BaseModel):
    skills: list[str]


class AnalyzeIn(BaseModel):
    profile_id: str
    company_id: int | None = None
    company: str | None = None
    role: str


class RecommendIn(BaseModel):
    profile_id: str
    company_id: int | None = None
    company: str | None = None
    role: str


class WhatIfIn(BaseModel):
    profile_id: str
    company_id: int | None = None
    company: str | None = None
    role: str
    add_skills: list[str]


class ChatIn(BaseModel):
    session_id: str | None = None
    profile_id: str | None = None
    company_id: int | None = None
    company: str | None = None
    role: str | None = None
    message: str = Field(min_length=1, max_length=4000)


class ReportIn(BaseModel):
    profile_id: str
    type: str = Field(pattern="^(skill-gap|roadmap|company)$")
    company_id: int | None = None
    company: str | None = None
    role: str | None = None
