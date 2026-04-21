from typing import Dict, List, Optional
from dataclasses import dataclass
from app.services.extraction import MedicalEntity

@dataclass
class EvaluationResult:
    """Evaluation result for consultation processing"""
    overall_score: float  # 0.0 to 1.0
    transcription_quality: float
    extraction_completeness: float
    clinical_relevance: float
    confidence_score: float
    recommendations: List[str]

class EvaluationService:
    def __init__(self):
        self.min_overall_score = 0.7
        self.min_transcription_quality = 0.8
        self.min_extraction_completeness = 0.6
        self.min_clinical_relevance = 0.5
    
    def evaluate_transcription(self, transcription: str) -> float:
        """
        Evaluate transcription quality
        """
        if not transcription:
            return 0.0
        
        score = 1.0
        
        # Check length (should be reasonable for a consultation)
        if len(transcription) < 50:
            score *= 0.5  # Too short
        elif len(transcription) > 10000:
            score *= 0.8  # Too long, might include noise
        
        # Check for medical terminology
        medical_terms = ["patient", "symptoms", "pain", "fever", "diagnosis", "treatment"]
        medical_term_count = sum(1 for term in medical_terms if term.lower() in transcription.lower())
        if medical_term_count == 0:
            score *= 0.7  # No medical terms found
        
        # Check for coherent sentences (basic check)
        sentences = transcription.split('.')
        if len(sentences) < 3:
            score *= 0.6  # Too few sentences
        
        return min(score, 1.0)
    
    def evaluate_extraction(self, entities: List[MedicalEntity], transcription: str) -> float:
        """
        Evaluate extraction completeness
        """
        if not entities:
            return 0.0
        
        score = 1.0
        
        # Check entity diversity
        entity_types = set(entity.entity_type for entity in entities)
        if len(entity_types) < 2:
            score *= 0.6  # Limited entity types
        
        # Check entity coverage relative to text length
        entity_coverage = sum(entity.end_pos - entity.start_pos for entity in entities)
        text_length = len(transcription)
        if text_length > 0:
            coverage_ratio = entity_coverage / text_length
            if coverage_ratio < 0.05:  # Less than 5% coverage
                score *= 0.7
        
        # Check confidence scores
        avg_confidence = sum(entity.confidence for entity in entities) / len(entities)
        if avg_confidence < 0.6:
            score *= avg_confidence
        
        return min(score, 1.0)
    
    def evaluate_clinical_relevance(self, structured_data: Dict) -> float:
        """
        Evaluate clinical relevance of extracted data
        """
        score = 1.0
        
        # Check for essential clinical information
        has_symptoms = len(structured_data.get("symptoms", [])) > 0
        has_diagnoses = len(structured_data.get("diagnoses", [])) > 0
        has_medications = len(structured_data.get("medications", [])) > 0
        
        if not has_symptoms:
            score *= 0.5  # No symptoms found
        
        # Bonus points for having multiple types of clinical data
        clinical_data_types = sum([has_symptoms, has_diagnoses, has_medications])
        if clinical_data_types >= 2:
            score *= 1.2  # Bonus for comprehensive data
        
        return min(score, 1.0)
    
    def generate_recommendations(self, evaluation_result: EvaluationResult) -> List[str]:
        """
        Generate improvement recommendations based on evaluation
        """
        recommendations = []
        
        if evaluation_result.transcription_quality < self.min_transcription_quality:
            recommendations.append("Improve audio quality or use better ASR model")
        
        if evaluation_result.extraction_completeness < self.min_extraction_completeness:
            recommendations.append("Enhance extraction model or add more medical terms")
        
        if evaluation_result.clinical_relevance < self.min_clinical_relevance:
            recommendations.append("Ensure consultation contains relevant clinical information")
        
        if evaluation_result.confidence_score < 0.7:
            recommendations.append("Review results manually due to low confidence")
        
        return recommendations
    
    def evaluate_consultation(self, transcription: str, entities: List[MedicalEntity], 
                            structured_data: Dict) -> EvaluationResult:
        """
        Comprehensive evaluation of consultation processing
        """
        transcription_quality = self.evaluate_transcription(transcription)
        extraction_completeness = self.evaluate_extraction(entities, transcription)
        clinical_relevance = self.evaluate_clinical_relevance(structured_data)
        
        # Calculate overall score (weighted average)
        overall_score = (
            transcription_quality * 0.4 +
            extraction_completeness * 0.3 +
            clinical_relevance * 0.3
        )
        
        # Calculate confidence score
        confidence_score = min(transcription_quality, extraction_completeness, clinical_relevance)
        
        result = EvaluationResult(
            overall_score=overall_score,
            transcription_quality=transcription_quality,
            extraction_completeness=extraction_completeness,
            clinical_relevance=clinical_relevance,
            confidence_score=confidence_score,
            recommendations=[]
        )
        
        result.recommendations = self.generate_recommendations(result)
        
        return result

evaluation_service = EvaluationService()
