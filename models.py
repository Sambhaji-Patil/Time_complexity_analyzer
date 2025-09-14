"""Pydantic models for structured validation."""
from __future__ import annotations
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field

class ComplexityBreakdown(BaseModel):
    best_case: Optional[str] = None
    average_case: Optional[str] = None
    worst_case: Optional[str] = None

class AnalysisResult(BaseModel):
    success: bool
    service_used: Optional[str]
    time_complexity: str
    space_complexity: str
    explanation: str
    optimal_approach: str = Field(default="")
    complexity_breakdown: Optional[ComplexityBreakdown] = None

class PlotFigure(BaseModel):
    data: List[Dict[str, Any]]
    layout: Dict[str, Any]
