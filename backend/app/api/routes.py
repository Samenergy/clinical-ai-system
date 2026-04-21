from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from app.tasks.process_consultation import process_consultation_task
from app.models.consultation import ConsultationRequest, ConsultationResponse
import uuid

router = APIRouter()

@router.post("/consultation", response_model=ConsultationResponse)
async def create_consultation(audio_file: UploadFile = File(...)):
    """
    Upload audio file and start consultation processing
    """
    if not audio_file.content_type.startswith('audio/'):
        raise HTTPException(status_code=400, detail="File must be an audio file")
    
    consultation_id = str(uuid.uuid4())
    
    # Start async processing
    task = process_consultation_task.delay(consultation_id, audio_file.filename)
    
    return ConsultationResponse(
        consultation_id=consultation_id,
        status="processing",
        task_id=task.id
    )

@router.get("/consultation/{consultation_id}", response_model=ConsultationResponse)
async def get_consultation_status(consultation_id: str):
    """
    Get consultation processing status
    """
    # TODO: Implement status retrieval from database
    return ConsultationResponse(
        consultation_id=consultation_id,
        status="processing",
        task_id="placeholder"
    )

@router.get("/consultation/{consultation_id}/result")
async def get_consultation_result(consultation_id: str):
    """
    Get processed consultation result
    """
    # TODO: Implement result retrieval from database
    return {"consultation_id": consultation_id, "result": "placeholder"}

@router.get("/consultations")
async def list_consultations():
    """
    List all consultations
    """
    # TODO: Implement consultation listing
    return {"consultations": []}
