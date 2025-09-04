# backend/routers/watchlist.py

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Any, Dict
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
import math

from ..database import get_db
from ..models import WatchListItem
from ..schemas import WatchItemCreate, WatchItem, WatchItemWithData
# from ..services.bloomberg import fetch_watchlist_data

router = APIRouter(prefix="/api/watchlist", tags=["WatchList"])


@router.post("", response_model=WatchItem)
def add_to_watch(
    payload: WatchItemCreate,
    db: Session = Depends(get_db),
):
    """
    Add a new CUSIP to the watch list.
    """
    existing = db.query(WatchListItem).filter_by(cusip=payload.cusip).first()
    if existing:
        raise HTTPException(400, f"{payload.cusip} is already on your watch list")
    item = WatchListItem(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
def remove_from_watch(
    item_id: int,
    db: Session = Depends(get_db),
):
    """
    Remove a CUSIP from the watch list.
    """
    item = db.get(WatchListItem, item_id)
    if not item:
        raise HTTPException(404, "Watch list item not found")
    db.delete(item)
    db.commit()
    return


# @router.get("")
# async def list_watch(db: Session = Depends(get_db)):
#     """
#     List all watch list entries, merging in Bloomberg data.
#     Rows whose Bloomberg fetch fails will appear in the `errors` list.
#     """
#     items = db.query(WatchListItem).all()
#     results: List[Dict[str, Any]] = []

#     for itm in items:
#         try:
#             data = fetch_watchlist_data(itm.cusip, itm.asset_type.value)
#         except Exception as e:
#             # Skip this row but include an inline error message
#             results.append({
#                 "id": itm.id,
#                 "cusip": itm.cusip,
#                 "asset_type": itm.asset_type.value,
#                 "error": f"Fetch failed: {e}"
#             })
#             continue

#         # Merge static DB fields and dynamic Bloomberg data
#         merged = {**jsonable_encoder(itm), **data}

#         # Coerce any NaN floats to None so JSON serialization won't fail
#         for key, val in merged.items():
#             if isinstance(val, float) and math.isnan(val):
#                 merged[key] = None

#         results.append(merged)

#     # Return raw JSON so we can include the custom "error" field
#     return JSONResponse(content=jsonable_encoder(results))
