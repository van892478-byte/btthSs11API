from fastapi import FastAPI, Depends, Request, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from datetime import datetime

from database import engine, Base, get_db
from models import ParkingSlotModel
from schemas import ParkingSlotCreate

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    error_name = "Not Found" if exc.status_code == 404 else "Bad Request"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "message": exc.detail,
            "error": error_name,
            "data": None,
            "path": request.url.path,
            "timestamp": datetime.now().isoformat() + "Z"
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={
            "statusCode": 400,
            "message": "Dữ liệu đầu vào không hợp lệ (Ví dụ: để trống hoặc tải trọng âm)",
            "error": "Validation Error",
            "data": None,
            "path": request.url.path,
            "timestamp": datetime.now().isoformat() + "Z"
        }
    )

@app.post("/parking-slots", status_code=status.HTTP_201_CREATED)
def create_parking_slot(request: Request, data: ParkingSlotCreate, db: Session = Depends(get_db)):
    existing_slot = db.query(ParkingSlotModel).filter(ParkingSlotModel.slot_code == data.slot_code).first()
    
    if existing_slot:
        raise HTTPException(status_code=400, detail="Mã vị trí đỗ này đã tồn tại")
        
    try:
        new_slot = ParkingSlotModel(
            slot_code=data.slot_code,
            zone_name=data.zone_name,
            max_weight=data.max_weight
        )
        
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)
        
        return {
            "statusCode": 201,
            "message": "Thêm vị trí đỗ xe thành công",
            "error": None,
            "data": new_slot,
            "path": request.url.path,
            "timestamp": datetime.now().isoformat() + "Z"
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Lỗi hệ thống: {str(e)}")


@app.get("/parking-slots", status_code=status.HTTP_200_OK)
def get_all_parking_slots(request: Request, db: Session = Depends(get_db)):
    slots = db.query(ParkingSlotModel).all()
    
    return {
        "statusCode": 200,
        "message": "Lấy danh sách vị trí đỗ xe thành công",
        "error": None,
        "data": slots,
        "path": request.url.path,
        "timestamp": datetime.now().isoformat() + "Z"
    }


@app.get("/parking-slots/{slot_id}", status_code=status.HTTP_200_OK)
def get_parking_slot_detail(request: Request, slot_id: int, db: Session = Depends(get_db)):
    slot = db.query(ParkingSlotModel).filter(ParkingSlotModel.id == slot_id).first()
    
    if not slot:
        raise HTTPException(status_code=404, detail="Parking slot not found")
        
    return {
        "statusCode": 200,
        "message": "Lấy thông tin chi tiết thành công",
        "error": None,
        "data": slot,
        "path": request.url.path,
        "timestamp": datetime.now().isoformat() + "Z"
    }