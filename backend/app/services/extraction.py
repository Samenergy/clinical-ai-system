import re
from typing import Dict, List, Optional
from dataclasses import dataclass

@dataclass
class MedicalEntity:
    """Medical entity extracted from consultation text"""
    entity_type: str  # symptom, diagnosis, medication, etc.
    text: str
    confidence: float
    start_pos: int
    end_pos: int

class ExtractionService:
    def __init__(self):
        # Simple keyword-based extraction (can be replaced with NLP models)
        self.symptom_keywords = [
            "pain", "headache", "fever", "cough", "fatigue", "nausea",
            "vomiting", "dizziness", "chest pain", "shortness of breath",
            "abdominal pain", "sore throat", "runny nose"
        ]
        
        self.medication_keywords = [
            "aspirin", "ibuprofen", "acetaminophen", "antibiotics",
            "pain medication", "blood pressure medication", "insulin"
        ]
        
        self.diagnosis_keywords = [
            "diabetes", "hypertension", "asthma", "cancer", "heart disease",
            "stroke", "pneumonia", "bronchitis", "migraine"
        ]
    
    def extract_medical_entities(self, text: str) -> List[MedicalEntity]:
        """
        Extract medical entities from consultation text
        """
        entities = []
        
        # Extract symptoms
        for keyword in self.symptom_keywords:
            matches = re.finditer(rf'\b{re.escape(keyword)}\b', text, re.IGNORECASE)
            for match in matches:
                entities.append(MedicalEntity(
                    entity_type="symptom",
                    text=match.group(),
                    confidence=0.7,  # Simple confidence score
                    start_pos=match.start(),
                    end_pos=match.end()
                ))
        
        # Extract medications
        for keyword in self.medication_keywords:
            matches = re.finditer(rf'\b{re.escape(keyword)}\b', text, re.IGNORECASE)
            for match in matches:
                entities.append(MedicalEntity(
                    entity_type="medication",
                    text=match.group(),
                    confidence=0.8,
                    start_pos=match.start(),
                    end_pos=match.end()
                ))
        
        # Extract diagnoses
        for keyword in self.diagnosis_keywords:
            matches = re.finditer(rf'\b{re.escape(keyword)}\b', text, re.IGNORECASE)
            for match in matches:
                entities.append(MedicalEntity(
                    entity_type="diagnosis",
                    text=match.group(),
                    confidence=0.6,
                    start_pos=match.start(),
                    end_pos=match.end()
                ))
        
        return entities
    
    def extract_structured_data(self, text: str) -> Dict:
        """
        Extract structured consultation data
        """
        entities = self.extract_medical_entities(text)
        
        # Group entities by type
        structured_data = {
            "symptoms": [],
            "medications": [],
            "diagnoses": [],
            "other_entities": []
        }
        
        for entity in entities:
            if entity.entity_type == "symptom":
                structured_data["symptoms"].append(entity.text)
            elif entity.entity_type == "medication":
                structured_data["medications"].append(entity.text)
            elif entity.entity_type == "diagnosis":
                structured_data["diagnoses"].append(entity.text)
            else:
                structured_data["other_entities"].append(entity.text)
        
        # Remove duplicates while preserving order
        for key in structured_data:
            structured_data[key] = list(dict.fromkeys(structured_data[key]))
        
        return structured_data
    
    def extract_patient_info(self, text: str) -> Dict:
        """
        Extract basic patient information from text
        """
        patient_info = {}
        
        # Extract age patterns
        age_pattern = r'(\d+)\s*(?:years? old|year old|y/o)'
        age_match = re.search(age_pattern, text, re.IGNORECASE)
        if age_match:
            patient_info["age"] = int(age_match.group(1))
        
        # Extract gender
        if re.search(r'\b(male|man|he|him)\b', text, re.IGNORECASE):
            patient_info["gender"] = "male"
        elif re.search(r'\b(female|woman|she|her)\b', text, re.IGNORECASE):
            patient_info["gender"] = "female"
        
        return patient_info

extraction_service = ExtractionService()
