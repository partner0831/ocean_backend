from fastapi import APIRouter
from app.db.mock_data import SUBNET_WEIGHTS, LIQUIDITY_DATA

router = APIRouter()

@router.get("/votes_summary")
async def get_votes_summary():
    total_weight = sum(subnet["value"] for subnet in SUBNET_WEIGHTS)
    result = SUBNET_WEIGHTS.copy()

    # Add "Others" if total is less than 1
    if total_weight < 1.0:
        others_value = round(1.0 - total_weight, 6)  # round to avoid float precision issues
        others_subnet = {
            "id": 0,
            "name": "Others",
            "value": others_value,
            "color": "#9CA3AF"  # gray color
        }
        result.append(others_subnet)

    return result

@router.get("/liquidity_summary")
async def get_liquidity_summary():
    return LIQUIDITY_DATA
