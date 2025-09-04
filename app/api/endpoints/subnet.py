from fastapi import APIRouter, HTTPException
from app.db.mongodb import subnet_collection, total_liquidity_collection
from app.models.votes import SubnetModel
import bittensor
from datetime import datetime

router = APIRouter()
# Connect to the subtensor chain (read-only, no wallet needed)
subtensor = bittensor.subtensor()
sub = bittensor.AsyncSubtensor()  # correct async class

@router.get("/fetch/subnets")
def fetch_and_save_subnets():
      # Fetch all subnet info from Bittensor
    subnets_info = bittensor.subtensor.get_all_subnets_info()

    saved_subnets = []
    for info in subnets_info:
        subnet_data = {
            "netuid": info.netuid,
            "name": info.name,
            "owner": info.owner_ss58,
            "modality": info.modality,
            "active": info.active,
            "block": info.block
        }

        # Upsert into MongoDB to avoid duplicates
        subnet_collection.update_one(
            {"netuid": info.netuid},
            {"$set": subnet_data},
            upsert=True
        )

        saved_subnets.append(subnet_data)

    return {"saved_subnets": saved_subnets}

# -----------------------
# Route: Get Subnets from MongoDB
# -----------------------
@router.get("/get/subnets")
def get_subnets(user_liquidity: bool = None):
    subnets = list(subnet_collection.find({}, {"_id": 0}))  # exclude MongoDB _id
    return {"subnets": subnets}

@router.get("/get/enabluesubnet")
async def say_hello():
    # subnets_info = subtensor.get_all_subnets_info()

    # return {"subnets": subnets_info}
    ELIGIBLE_SUBNETS: list[SubnetModel] = []

    for netuid in range(1, 129):
        try:
            hyperparams = subtensor.get_subnet_hyperparameters(netuid)
            
            # Access attribute directly
            if hyperparams.user_liquidity_enabled:
                liquidity = subtensor.get_subnet_liquidity(netuid)
                print(f"Error fetching subnet {liquidity}")
                subnet_obj = SubnetModel(
                    netuid=netuid,
                    user_liquidity_enabled=hyperparams.user_liquidity_enabled,
                )
                await subnet_collection.update_one(
                    {"netuid": subnet_obj.netuid},
                    {"$set": subnet_obj.dict()},
                    upsert=True
                )

                ELIGIBLE_SUBNETS.append(subnet_obj)

        except Exception as e:
            print(f"Error fetching subnet {netuid}: {e}")

    print(f"Eligible subnets: {ELIGIBLE_SUBNETS}")


@router.get("/liquidity/{subnetID}")
async def save_total_liquidity(subnetID: int):
    try:
        # 1. Get all enabled subnets
        # enabled_subnets = await subnet_collection.find({"user_liquidity_enabled": True}).to_list(None)
        # netuids = [subnet["netuid"] for subnet in enabled_subnets]
        # 2. Get metagraph for each subnet
        subnet_id = subnetID
        metagraph = subtensor.metagraph(subnet_id)
        subnet_info = await sub.subnet(netuid=subnet_id)
        total_tao = 0.0
        coldkey_updates = []

        # 3. Loop through all UIDs in the metagraph
        for uid in range(len(metagraph.hotkeys)):
            coldkey = metagraph.coldkeys[uid]
            stake = float(metagraph.stake[uid])

            # Convert alpha -> tao for this stake
            total_tao += stake


        # 4. Save total liquidity for this subnet
        await total_liquidity_collection.update_one(
            {"netuid": subnet_id},
            {
                "$set": {
                    "netuid": subnet_id,
                    "total_tao": round(float(subnet_info.alpha_to_tao(total_tao)), 8),
                    "updated_at": datetime.utcnow()
                }
            },
            upsert=True
        )

        return {"status": "success", "message": "Total liquidity saved for all subnets."}

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save total liquidity: {str(e)}")