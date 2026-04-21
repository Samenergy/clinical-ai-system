from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class MedicalEntity(BaseModel):
    """Medical entity model"""
    entity_type: str
    text: str
    confidence: float
    start_pos: int
    end_pos: int

class PatientInfo(BaseModel):
    """Patient information model"""
    age: Optional[int] = None
    gender: Optional[str] = None

class EvaluationMetrics(BaseModel):
    """Evaluation metrics model"""
    overall_score: float
    transcription_quality: float
    extraction_completeness: float
    clinical_relevance: float
    confidence_score: float
    recommendations: List[str]

class QualityGateResult(BaseModel):
    """Quality gate result model"""
    passed: bool
    rejection_reasons: List[str]
    can_retry: bool

class ConsultationRequest(BaseModel):
    """Consultation request model"""
    patient_id: Optional[str] = None
    consultation_type: Optional[str] = None
    notes: Optional[str] = None

class ConsultationResponse(BaseModel):
    """Consultation response model"""
    consultation_id: str
    status: str  # processing, completed, failed, failed_quality_gate
    task_id: Optional[str] = None
    created_at: datetime = datetime.now()

class ConsultationResult(BaseModel):
    """Complete consultation result model"""
    consultation_id: str
    status: str
    transcription: str
    entities: List[MedicalEntity]
    structured_data: Dict[str, List[str]]
    patient_info: PatientInfo
    evaluation: EvaluationMetrics
    quality_gate: QualityGateResult
    created_at: datetime
    completed_at: Optional[datetime] = None

class ConsultationStatus(BaseModel):
    """Consultation status model"""
    consultation_id: str
    status: str
    message: Optional[str] = None
    progress_percentage: Optional[float] = None
    updated_at: datetime = datetime.now()

class ConsultationList(BaseModel):
    """List of consultations model"""
    consultations: List[ConsultationStatus]
    total: int
    page: int
    page_size: int
