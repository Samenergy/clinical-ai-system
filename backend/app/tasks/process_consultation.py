from celery import Task
from app.core.celery_app import celery_app
from app.services.asr import asr_service
from app.services.extraction import extraction_service
from app.services.evaluation import evaluation_service
from app.services.quality_gate import quality_gate_service
from app.db.fake_db import save_consultation_result, get_consultation_status
from typing import Dict, Any
import os
import logging

logger = logging.getLogger(__name__)

class ProcessConsultationTask(Task):
    """
    Celery task for processing consultation audio
    """
    
    def on_success(self, retval, task_id, args, kwargs):
        """
        Handle task success
        """
        consultation_id = args[0]
        logger.info(f"Consultation {consultation_id} processed successfully")
        
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """
        Handle task failure
        """
        consultation_id = args[0]
        logger.error(f"Consultation {consultation_id} processing failed: {exc}")
        
        # Save failure status
        save_consultation_status(consultation_id, "failed", str(exc))

@celery_app.task(base=ProcessConsultationTask, bind=True)
def process_consultation_task(self, consultation_id: str, audio_filename: str) -> Dict[str, Any]:
    """
    Process consultation audio through the complete pipeline
    """
    try:
        logger.info(f"Starting consultation processing for {consultation_id}")
        
        # Update status
        save_consultation_status(consultation_id, "processing", "Starting audio processing")
        
        # Step 1: Audio processing (assuming audio file is saved)
        audio_file_path = f"uploads/{audio_filename}"
        
        if not os.path.exists(audio_file_path):
            raise FileNotFoundError(f"Audio file not found: {audio_file_path}")
        
        # Step 2: ASR transcription
        save_consultation_status(consultation_id, "transcribing", "Converting audio to text")
        transcription = asr_service.transcribe_audio(audio_file_path)
        
        if not transcription:
            raise ValueError("ASR transcription failed")
        
        # Step 3: Entity extraction
        save_consultation_status(consultation_id, "extracting", "Extracting medical entities")
        entities = extraction_service.extract_medical_entities(transcription)
        structured_data = extraction_service.extract_structured_data(transcription)
        patient_info = extraction_service.extract_patient_info(transcription)
        
        # Step 4: Quality gate evaluation
        save_consultation_status(consultation_id, "evaluating", "Running quality assessment")
        quality_result = quality_gate_service.evaluate_quality_gate(
            audio_file_path, transcription, entities, structured_data
        )
        
        # Step 5: Final evaluation
        evaluation_result = quality_result.evaluation_result
        
        # Prepare result
        result = {
            "consultation_id": consultation_id,
            "status": "completed" if quality_result.passed else "failed_quality_gate",
            "transcription": transcription,
            "entities": [
                {
                    "type": entity.entity_type,
                    "text": entity.text,
                    "confidence": entity.confidence,
                    "start_pos": entity.start_pos,
                    "end_pos": entity.end_pos
                }
                for entity in entities
            ],
            "structured_data": structured_data,
            "patient_info": patient_info,
            "evaluation": {
                "overall_score": evaluation_result.overall_score,
                "transcription_quality": evaluation_result.transcription_quality,
                "extraction_completeness": evaluation_result.extraction_completeness,
                "clinical_relevance": evaluation_result.clinical_relevance,
                "confidence_score": evaluation_result.confidence_score,
                "recommendations": evaluation_result.recommendations
            },
            "quality_gate": {
                "passed": quality_result.passed,
                "rejection_reasons": quality_result.rejection_reasons,
                "can_retry": quality_result.can_retry
            }
        }
        
        # Save result
        save_consultation_result(consultation_id, result)
        save_consultation_status(consultation_id, result["status"], "Processing completed")
        
        logger.info(f"Consultation {consultation_id} processing completed")
        return result
        
    except Exception as e:
        logger.error(f"Error processing consultation {consultation_id}: {str(e)}")
        save_consultation_status(consultation_id, "failed", str(e))
        raise

@celery_app.task
def retry_consultation_task(consultation_id: str) -> Dict[str, Any]:
    """
    Retry consultation processing if quality gate failed but retry is possible
    """
    try:
        # Get previous result to extract audio filename
        previous_result = get_consultation_status(consultation_id)
        if not previous_result:
            raise ValueError(f"No previous result found for consultation {consultation_id}")
        
        # Reset status and retry processing
        save_consultation_status(consultation_id, "retrying", "Retrying consultation processing")
        
        # Extract audio filename from previous result (would need to be stored)
        audio_filename = f"{consultation_id}.wav"  # This should come from previous result
        
        return process_consultation_task(consultation_id, audio_filename)
        
    except Exception as e:
        logger.error(f"Error retrying consultation {consultation_id}: {str(e)}")
        save_consultation_status(consultation_id, "failed", f"Retry failed: {str(e)}")
        raise

def save_consultation_status(consultation_id: str, status: str, message: str = ""):
    """
    Helper function to save consultation status
    """
    from app.db.fake_db import save_consultation_status as db_save_status
    db_save_status(consultation_id, status, message)
