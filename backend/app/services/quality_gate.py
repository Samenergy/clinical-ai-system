from typing import Dict, Any, Optional
from dataclasses import dataclass
from app.services.evaluation import EvaluationResult, EvaluationService
from app.services.asr import ASRService
from app.core.config import settings

@dataclass
class QualityGateResult:
    """Quality gate result"""
    passed: bool
    evaluation_result: EvaluationResult
    rejection_reasons: list[str]
    can_retry: bool

class QualityGateService:
    def __init__(self):
        self.evaluation_service = EvaluationService()
        self.asr_service = ASRService()
        
        # Quality thresholds
        self.min_overall_score = 0.7
        self.min_transcription_quality = 0.8
        self.min_extraction_completeness = 0.6
        self.min_clinical_relevance = 0.5
        self.min_confidence_score = 0.6
    
    def check_audio_quality(self, audio_file_path: str) -> tuple[bool, list[str]]:
        """
        Check audio quality before processing
        """
        rejection_reasons = []
        
        if not self.asr_service.validate_audio_file(audio_file_path):
            rejection_reasons.append("Audio file validation failed")
            return False, rejection_reasons
        
        return True, rejection_reasons
    
    def check_transcription_quality(self, transcription: str) -> tuple[bool, list[str]]:
        """
        Check transcription quality
        """
        rejection_reasons = []
        
        if not transcription or len(transcription.strip()) < 10:
            rejection_reasons.append("Transcription too short or empty")
            return False, rejection_reasons
        
        if len(transcription) < 50:
            rejection_reasons.append("Transcription may be incomplete")
        
        # Check for common ASR errors
        if transcription.count("[unintelligible]") > 3:
            rejection_reasons.append("Too many unintelligible segments")
        
        # Check for repetitive content
        words = transcription.split()
        if len(words) > 10:
            unique_words = set(words)
            repetition_ratio = len(unique_words) / len(words)
            if repetition_ratio < 0.3:
                rejection_reasons.append("High repetition detected in transcription")
        
        return len(rejection_reasons) == 0, rejection_reasons
    
    def check_extraction_quality(self, entities: list, structured_data: Dict) -> tuple[bool, list[str]]:
        """
        Check extraction quality
        """
        rejection_reasons = []
        
        if not entities:
            rejection_reasons.append("No medical entities extracted")
            return False, rejection_reasons
        
        # Check for minimum clinical information
        symptoms = structured_data.get("symptoms", [])
        diagnoses = structured_data.get("diagnoses", [])
        medications = structured_data.get("medications", [])
        
        if not symptoms and not diagnoses:
            rejection_reasons.append("No symptoms or diagnoses found")
        
        # Check entity confidence
        low_confidence_entities = [e for e in entities if getattr(e, 'confidence', 1.0) < 0.5]
        if len(low_confidence_entities) > len(entities) * 0.5:
            rejection_reasons.append("Too many low-confidence entities")
        
        return len(rejection_reasons) == 0, rejection_reasons
    
    def check_evaluation_scores(self, evaluation_result: EvaluationResult) -> tuple[bool, list[str]]:
        """
        Check if evaluation scores meet quality thresholds
        """
        rejection_reasons = []
        
        if evaluation_result.overall_score < self.min_overall_score:
            rejection_reasons.append(f"Overall score {evaluation_result.overall_score:.2f} below threshold {self.min_overall_score}")
        
        if evaluation_result.transcription_quality < self.min_transcription_quality:
            rejection_reasons.append(f"Transcription quality {evaluation_result.transcription_quality:.2f} below threshold {self.min_transcription_quality}")
        
        if evaluation_result.extraction_completeness < self.min_extraction_completeness:
            rejection_reasons.append(f"Extraction completeness {evaluation_result.extraction_completeness:.2f} below threshold {self.min_extraction_completeness}")
        
        if evaluation_result.clinical_relevance < self.min_clinical_relevance:
            rejection_reasons.append(f"Clinical relevance {evaluation_result.clinical_relevance:.2f} below threshold {self.min_clinical_relevance}")
        
        if evaluation_result.confidence_score < self.min_confidence_score:
            rejection_reasons.append(f"Confidence score {evaluation_result.confidence_score:.2f} below threshold {self.min_confidence_score}")
        
        return len(rejection_reasons) == 0, rejection_reasons
    
    def determine_retry_possibility(self, rejection_reasons: list[str]) -> bool:
        """
        Determine if the consultation can be retried based on rejection reasons
        """
        retryable_reasons = [
            "Audio file validation failed",
            "Transcription too short or empty",
            "Transcription may be incomplete",
            "Too many unintelligible segments",
            "No medical entities extracted"
        ]
        
        non_retryable_reasons = [
            "Audio too long",
            "Audio format not supported",
            "High repetition detected in transcription"
        ]
        
        # If any non-retryable reason exists, cannot retry
        if any(reason in rejection_reasons for reason in non_retryable_reasons):
            return False
        
        # If all reasons are retryable, can retry
        return all(any(reason in retryable_reasons for reason in retryable_reasons) 
                  for reason in rejection_reasons)
    
    def evaluate_quality_gate(self, audio_file_path: str, transcription: str, 
                            entities: list, structured_data: Dict) -> QualityGateResult:
        """
        Run complete quality gate evaluation
        """
        rejection_reasons = []
        
        # Check audio quality
        audio_passed, audio_reasons = self.check_audio_quality(audio_file_path)
        rejection_reasons.extend(audio_reasons)
        
        # Check transcription quality
        transcription_passed, transcription_reasons = self.check_transcription_quality(transcription)
        rejection_reasons.extend(transcription_reasons)
        
        # Check extraction quality
        extraction_passed, extraction_reasons = self.check_extraction_quality(entities, structured_data)
        rejection_reasons.extend(extraction_reasons)
        
        # Run comprehensive evaluation
        evaluation_result = self.evaluation_service.evaluate_consultation(
            transcription, entities, structured_data
        )
        
        # Check evaluation scores
        scores_passed, score_reasons = self.check_evaluation_scores(evaluation_result)
        rejection_reasons.extend(score_reasons)
        
        # Determine if quality gate passed
        passed = (audio_passed and transcription_passed and 
                 extraction_passed and scores_passed)
        
        # Determine if retry is possible
        can_retry = self.determine_retry_possibility(rejection_reasons)
        
        return QualityGateResult(
            passed=passed,
            evaluation_result=evaluation_result,
            rejection_reasons=rejection_reasons,
            can_retry=can_retry
        )
    
    def get_quality_summary(self, quality_result: QualityGateResult) -> Dict[str, Any]:
        """
        Get quality summary for reporting
        """
        return {
            "status": "passed" if quality_result.passed else "failed",
            "can_retry": quality_result.can_retry,
            "rejection_reasons": quality_result.rejection_reasons,
            "scores": {
                "overall": quality_result.evaluation_result.overall_score,
                "transcription_quality": quality_result.evaluation_result.transcription_quality,
                "extraction_completeness": quality_result.evaluation_result.extraction_completeness,
                "clinical_relevance": quality_result.evaluation_result.clinical_relevance,
                "confidence_score": quality_result.evaluation_result.confidence_score
            },
            "recommendations": quality_result.evaluation_result.recommendations
        }

quality_gate_service = QualityGateService()
