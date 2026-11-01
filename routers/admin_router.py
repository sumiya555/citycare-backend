from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Complaint, User
from schemas import ComplaintResponse, ComplaintStatusUpdate
from dependencies import get_admin_user

router=APIRouter(prefix="/admin",tags=["Admin"])

@router.get("/complaints",response_model=list[ComplaintResponse])
def get_all_complaints(search:Optional[str]=None,category:Optional[str]=None,status:Optional[str]=None,priority:Optional[str]=None,sort:str="newest",page:int=Query(1,ge=1),page_size:int=Query(10,ge=1,le=100),db:Session=Depends(get_db),admin:User=Depends(get_admin_user)):
    q=db.query(Complaint)
    if search:q=q.filter(Complaint.title.ilike(f"%{search}%"))
    if category:q=q.filter(Complaint.category==category)
    if status:q=q.filter(Complaint.status==status)
    if priority:q=q.filter(Complaint.priority==priority)
    q=q.order_by(Complaint.title.asc() if sort=="alphabetical" else Complaint.created_at.asc() if sort=="oldest" else Complaint.created_at.desc())
    return q.offset((page-1)*page_size).limit(page_size).all()

@router.get("/stats")
def stats(db:Session=Depends(get_db),admin:User=Depends(get_admin_user)):
    items=db.query(Complaint).all()
    return {"total":len(items),"pending":sum(x.status=="Pending" for x in items),"in_progress":sum(x.status=="In Progress" for x in items),"resolved":sum(x.status=="Resolved" for x in items),"rejected":sum(x.status=="Rejected" for x in items)}

@router.get("/complaints/{complaint_id}",response_model=ComplaintResponse)
def get_any_complaint(complaint_id:int,db:Session=Depends(get_db),admin:User=Depends(get_admin_user)):
    item=db.query(Complaint).filter(Complaint.id==complaint_id).first()
    if not item:raise HTTPException(404,"Complaint not found")
    return item

@router.put("/complaints/{complaint_id}/status",response_model=ComplaintResponse)
def update_status(complaint_id:int,data:ComplaintStatusUpdate,db:Session=Depends(get_db),admin:User=Depends(get_admin_user)):
    if data.status not in ["Pending","In Progress","Resolved","Rejected"]:raise HTTPException(400,"Invalid status")
    item=db.query(Complaint).filter(Complaint.id==complaint_id).first()
    if not item:raise HTTPException(404,"Complaint not found")
    item.status=data.status;db.commit();db.refresh(item);return item

@router.delete("/complaints/{complaint_id}")
def delete_any(complaint_id:int,db:Session=Depends(get_db),admin:User=Depends(get_admin_user)):
    item=db.query(Complaint).filter(Complaint.id==complaint_id).first()
    if not item:raise HTTPException(404,"Complaint not found")
    db.delete(item);db.commit();return {"message":"Complaint deleted by admin"}
