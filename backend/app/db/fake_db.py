from typing import Dict, Any, Optional
from datetime import datetime
import threading

# In-memory database for development (can be replaced with PostgreSQL later)
class FakeDatabase:
    def __init__(self):
        self._consultations = {}
        self._consultation_results = {}
        self._lock = threading.Lock()
    
    def save_consultation(self, consultation_id: str, data: Dict[str, Any]):
        """Save consultation data"""
        with self._lock:
            self._consultations[consultation_id] = {
                **data,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
    
    def get_consultation(self, consultation_id: str) -> Optional[Dict[str, Any]]:
        """Get consultation data"""
        with self._lock:
            return self._consultations.get(consultation_id)
    
    def save_consultation_result(self, consultation_id: str, result: Dict[str, Any]):
        """Save consultation processing result"""
        with self._lock:
            self._consultation_results[consultation_id] = {
                **result,
                "completed_at": datetime.now().isoformat()
            }
    
    def get_consultation_result(self, consultation_id: str) -> Optional[Dict[str, Any]]:
        """Get consultation processing result"""
        with self._lock:
            return self._consultation_results.get(consultation_id)
    
    def save_consultation_status(self, consultation_id: str, status: str, message: str = ""):
        """Save consultation status"""
        with self._lock:
            if consultation_id not in self._consultations:
                self._consultations[consultation_id] = {}
            
            self._consultations[consultation_id].update({
                "status": status,
                "message": message,
                "updated_at": datetime.now().isoformat()
            })
    
    def get_consultation_status(self, consultation_id: str) -> Optional[Dict[str, Any]]:
        """Get consultation status"""
        with self._lock:
            return self._consultations.get(consultation_id)
    
    def list_consultations(self, limit: int = 50, offset: int = 0) -> Dict[str, Any]:
        """List consultations with pagination"""
        with self._lock:
            consultations = list(self._consultations.values())
            consultations.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            
            total = len(consultations)
            paginated = consultations[offset:offset + limit]
            
            return {
                "consultations": paginated,
                "total": total,
                "offset": offset,
                "limit": limit
            }
    
    def delete_consultation(self, consultation_id: str) -> bool:
        """Delete consultation and its result"""
        with self._lock:
            deleted = False
            if consultation_id in self._consultations:
                del self._consultations[consultation_id]
                deleted = True
            if consultation_id in self._consultation_results:
                del self._consultation_results[consultation_id]
                deleted = True
            return deleted
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        with self._lock:
            total_consultations = len(self._consultations)
            completed_consultations = len(self._consultation_results)
            
            status_counts = {}
            for consultation in self._consultations.values():
                status = consultation.get("status", "unknown")
                status_counts[status] = status_counts.get(status, 0) + 1
            
            return {
                "total_consultations": total_consultations,
                "completed_consultations": completed_consultations,
                "pending_consultations": total_consultations - completed_consultations,
                "status_counts": status_counts
            }

# Global database instance
db = FakeDatabase()

# Convenience functions
def save_consultation(consultation_id: str, data: Dict[str, Any]):
    """Save consultation data"""
    return db.save_consultation(consultation_id, data)

def get_consultation(consultation_id: str) -> Optional[Dict[str, Any]]:
    """Get consultation data"""
    return db.get_consultation(consultation_id)

def save_consultation_result(consultation_id: str, result: Dict[str, Any]):
    """Save consultation processing result"""
    return db.save_consultation_result(consultation_id, result)

def get_consultation_result(consultation_id: str) -> Optional[Dict[str, Any]]:
    """Get consultation processing result"""
    return db.get_consultation_result(consultation_id)

def save_consultation_status(consultation_id: str, status: str, message: str = ""):
    """Save consultation status"""
    return db.save_consultation_status(consultation_id, status, message)

def get_consultation_status(consultation_id: str) -> Optional[Dict[str, Any]]:
    """Get consultation status"""
    return db.get_consultation_status(consultation_id)

def list_consultations(limit: int = 50, offset: int = 0) -> Dict[str, Any]:
    """List consultations with pagination"""
    return db.list_consultations(limit, offset)

def delete_consultation(consultation_id: str) -> bool:
    """Delete consultation and its result"""
    return db.delete_consultation(consultation_id)

def get_statistics() -> Dict[str, Any]:
    """Get database statistics"""
    return db.get_statistics()
