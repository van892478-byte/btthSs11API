from pydantic import BaseModel, Field

class ParkingSlotCreate(BaseModel):
    slot_code: str = Field(..., min_length=1, description="Mã vị trí đỗ")
    zone_name: str = Field(..., min_length=1, description="Tên khu vực")
    max_weight: int = Field(..., gt=0, description="Tải trọng tối đa (kg)")