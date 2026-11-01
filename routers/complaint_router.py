from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Complaint, User
from schemas import ComplaintCreate, ComplaintUpdate, ComplaintResponse
from dependencies import get_current_user

router = APIRouter(prefix="/complaints", tags=["User Complaints"])

@router.post("/", response_model=ComplaintResponse)
def create_complaint(data: ComplaintCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    complaint = Complaint(**data.model_dump(), user_id=current_user.id, status="Pending")
    db.add(complaint); db.commit(); db.refresh(complaint); return complaint

@router.get("/my", response_model=list[ComplaintResponse])
def my_complaints(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Complaint).filter(Complaint.user_id == current_user.id).order_by(Complaint.created_at.desc()).all()

@router.get("/", response_model=list[ComplaintResponse])
def get_my_complaints(search: Optional[str]=None, category: Optional[str]=None, status: Optional[str]=None, sort: str="newest", page: int=Query(1,ge=1), page_size: int=Query(10,ge=1,le=100), db: Session=Depends(get_db), current_user: User=Depends(get_current_user)):
    q=db.query(Complaint).filter(Complaint.user_id==current_user.id)
    if search: q=q.filter(Complaint.title.ilike(f"%{search}%"))
    if category: q=q.filter(Complaint.category==category)
    if status: q=q.filter(Complaint.status==status)
    q=q.order_by(Complaint.title.asc() if sort=="alphabetical" else Complaint.created_at.asc() if sort=="oldest" else Complaint.created_at.desc())
    return q.offset((page-1)*page_size).limit(page_size).all()

@router.get("/{complaint_id}", response_model=ComplaintResponse)
def get_complaint(complaint_id:int, db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):
    item=db.query(Complaint).filter(Complaint.id==complaint_id, Complaint.user_id==current_user.id).first()
    if not item: raise HTTPException(404,"Complaint not found")
    return item

@router.put("/{complaint_id}", response_model=ComplaintResponse)
def update_complaint(complaint_id:int, data:ComplaintUpdate, db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):
    item=db.query(Complaint).filter(Complaint.id==complaint_id, Complaint.user_id==current_user.id).first()
    if not item: raise HTTPException(404,"Complaint not found")
    if item.status=="Resolved": raise HTTPException(400,"Resolved complaint cannot be edited")
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(item,k,v)
    db.commit(); db.refresh(item); return item

@router.delete("/{complaint_id}")
def delete_complaint(complaint_id:int, db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):
    item=db.query(Complaint).filter(Complaint.id==complaint_id, Complaint.user_id==current_user.id).first()
    if not item: raise HTTPException(404,"Complaint not found")
    db.delete(item); db.commit(); return {"message":"Complaint deleted successfully"}
