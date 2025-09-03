from fastapi import APIRouter
from app.db.mock_data import SUBNET_WEIGHTS, LIQUIDITY_DATA, VOTE_WEIGHTS, COLOR_PALETTE

from app.db.mongodb import subnet_collection, votes_collection


router = APIRouter()

@router.get("/votes_summary")
async def get_votes_summary():
    subnets_cursor = subnet_collection.find({})
    subnets = await subnets_cursor.to_list(length=None)
    
    # 2. Get all votes
    votes_cursor = votes_collection.find({})
    votes = await votes_cursor.to_list(length=None)

    # 3. Flatten weights
    all_weights = [w for v in votes for w in v.get("weights", [])]

    # 4. Total weight
    total_weight = sum(w.get("weight", 0) for w in all_weights)

    # 5. Build result with auto color if missing
    result = []
    for i, subnet in enumerate(subnets):
        subnet_id = subnet.get("netuid")
        subnet_name = subnet.get("name", f"Subnet {subnet_id}")
        subnet_color = subnet.get("color") or COLOR_PALETTE[i % len(COLOR_PALETTE)]

        subnet_total = sum(
            w.get("weight", 0) for w in all_weights if w.get("id") == subnet_id
        )

        value = round(subnet_total / total_weight, 6) if total_weight > 0 else 0
        result.append({
            "id": subnet_id,
            "name": subnet_name,
            "value": value,
            "color": subnet_color
        })

    # 6. Sort by percentage DESC, then by id ASC
    result.sort(key=lambda x: (-x["value"], x["id"]))

    # 7. Add "Others" if needed
    sum_values = sum(r["value"] for r in result)
    if sum_values < 1.0:
        result.append({
            "id": 0,
            "name": "Others",
            "value": round(1.0 - sum_values, 6),
            "color": "#9CA3AF"
        })

    return result

@router.get("/add_votes")
async def get_votes_summary():
    cursor = subnet_collection.find({}, {"_id": 0, "netuid": 1})
    result = [{"id": doc["netuid"]} async for doc in cursor]

    return result

@router.get("/liquidity_summary")
async def get_liquidity_summary():
    return LIQUIDITY_DATA
