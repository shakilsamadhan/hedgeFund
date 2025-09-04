"""
Router for Asset endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend import crud, schemas, database
# from backend.bloomberg import BloombergClient
from ..database import get_db


router = APIRouter()

@router.get("/", response_model=list[schemas.Asset])
def read_assets(db: Session = Depends(database.get_db)):
    return crud.get_assets(db)

# @router.post("/fetch", response_model=schemas.Asset)
# def fetch_asset(data: schemas.AssetFetch, client: BloombergClient = Depends()):
#     # wrap bloomberg fetch by CUSIP/type
#     fetched = client.bulk_fetch([data.cusip], data.fields)
#     if not fetched:
#         raise HTTPException(404, "Asset not found")
#     return schemas.Asset(**{**fetched[data.cusip], "cusip": data.cusip})

@router.post("/", response_model=schemas.Asset)
def create_asset(asset: schemas.AssetCreate, db: Session = Depends(database.get_db)):
    return crud.create_asset(db, asset)

@router.put("/{asset_id}/", response_model=schemas.Asset)
def update_asset(asset_id: int, asset: schemas.AssetCreate, db: Session = Depends(get_db)):
    return crud.update_asset(db, asset_id, asset)

@router.delete("/{asset_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    return crud.delete_asset(db, asset_id)