from fastapi import APIRouter, HTTPException
from datetime import datetime
from app.models.votes import VoteCreateRequest, VoteResponse, Weight, VerifyRequest, VerifyResponse
from app.db.mongodb import votes_collection, coldkeys_user_collection, total_liquidity_collection
from app.db.mock_data import MOCK_MINERS
from typing import List
from binascii import unhexlify
from substrateinterface import Keypair
import bittensor
from bittensor import async_subtensor
import asyncio

subtensor = bittensor.subtensor()


router = APIRouter()
votes_list_router = APIRouter()
subnet_id = 66  # adjust this if needed
sub = bittensor.AsyncSubtensor()  # correct async class

# ✅ Get DynamicInfo for the subnet

def is_miner(coldkey: str) -> bool:
    return any(["coldkey"] == coldkey for miner in MOCK_MINERS)

def get_miner_info(coldkey: str):
    for miner in MOCK_MINERS:
        if miner["coldkey"] == coldkey:
            return miner
    return None

async def get_next_uid():
    last_vote = await votes_collection.find_one(sort=[("uid", -1)])
    return int(last_vote["uid"]) + 1 if last_vote and "uid" in last_vote else 1

@router.post("/", response_model=VoteResponse)
async def submit_vote(vote: VoteCreateRequest):
    # ❌ Prevent miners from voting
    if is_miner(vote.coldkey):
        raise HTTPException(status_code=403, detail="Miner can't vote")

    metagraph = bittensor.subtensor.metagraph(subnet_id)
    stake_value = 0.0
    try:
        stake_value = float(metagraph.stake[vote.coldkey])
    except (KeyError, IndexError):
        print(f"Coldkey {vote.coldkey} not found in metagraph stake data")
        stake_value = 0.0
    role = "miner" if is_miner(vote.coldkey) else "holder"

    # ✅ Ensure weights sum to 1.0
    total_weight = sum(w.weight for w in vote.weights)
    if abs(total_weight - 1.0) > 1e-8:
        raise HTTPException(status_code=400, detail="Weights must sum to 1.0")

    # 🧠 Get miner info if needed
    miner_info = get_miner_info(vote.coldkey) if role == "miner" else None
    liquidity = miner_info["liquidity"] if miner_info else 0
    apy = miner_info["apy"] if miner_info else 0
    uid = await get_next_uid()

    # 🧹 Clear previous vote
    await votes_collection.delete_one({"coldkey": vote.coldkey})

    doc = {
        "coldkey": vote.coldkey,
        "role": role,
        "sign": vote.signature,
        "weights": [w.dict() for w in vote.weights],
        "liquidity": liquidity,
        "stake": stake,
        "apy": apy,
        "date": datetime.utcnow(),
        "uid": uid,
    }

    result = await votes_collection.insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    return VoteResponse(**doc)

@router.get("/all/votes")
async def list_votes():
    cursor = votes_collection.find()
    votes = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        votes.append(doc)
    return votes

@router.get("/{subnet_id}")
async def get_votes_for_subnet(subnet_id: int):
    cursor = votes_collection.find({"weights.id": subnet_id})
    miners = []
    holders = []
    async for doc in cursor:
        matching_weights = [w for w in doc.get("weights", []) if w.get("id") == subnet_id]
        out = {
            "id": str(doc["_id"]),
            "uid": doc.get("uid"),
            "date": doc.get("date"),
            "coldkey": doc.get("coldkey"),
            "sign": doc.get("sign"),
            "role": doc.get("role"),
            "liquidity": doc.get("liquidity"),
            "apy": doc.get("apy"),
            "weights": matching_weights
        }
        (miners if doc.get("role") == "miner" else holders).append(out)
    return {
        "miners": miners,
        "holders": holders,
    }

@router.post("/verify", response_model=VerifyResponse)
async def verify_signature(request: VerifyRequest):
    try:
        # Create keypair from the SS58 address
        keypair = Keypair(ss58_address=request.coldkey, ss58_format=42)
        
        # Convert hex signature to bytes (remove 0x prefix if present)
        try:
            signature_hex = request.signature
            if signature_hex.startswith("0x"):
                signature_hex = signature_hex[2:]
            signature_bytes = unhexlify(signature_hex.encode())
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid hex signature format")
        
        # Try verification with different message formats
        wrapped_message = f"<Bytes>{request.message}</Bytes>"
        
        # Try verifying with wrapped message first
        is_valid = keypair.verify(data=wrapped_message, signature=signature_bytes)
        
        # If that fails, try with original message
        if not is_valid:
            is_valid = keypair.verify(data=request.message, signature=signature_bytes)
        
        if is_valid:
            return VerifyResponse(
                verified=True,
                coldkey=request.coldkey,
                message="Signature verified successfully"
            )
        else:
            return VerifyResponse(
                verified=False,
                coldkey=request.coldkey,
                message="Invalid signature"
            )
            
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Verification failed: {str(e)}")

# Create separate router for subnet-specific endpoints
subnet_router = APIRouter()

@subnet_router.get("/{subnet_id}/votes")
async def get_subnet_votes(subnet_id: int):
    """Get all votes for the subnet_id and fetch total_tao for the subnet."""
    
    # 1. Fetch votes from votes_collection
    cursor = votes_collection.find({"weights.id": subnet_id})
    votes = []
    async for doc in cursor:
        filtered_weights = [w for w in doc.get("weights", []) if w.get("id") == subnet_id]

        vote_data = {
            "id": str(doc["_id"]),
            "date": doc.get("date"),
            "coldkey": doc.get("coldkey"),
            "role": doc.get("role"),
            "weights": filtered_weights,
            "liquidity": doc.get("liquidity"),
            "apy": doc.get("apy"),
            "uid": doc.get("uid"),
            "message": doc.get("message", doc.get("sign", "")),  # Support old & new fields
            "signature": doc.get("signature", "")
        }
        votes.append(vote_data)
    
    # 2. Fetch total_tao for this subnet_id from total_liquidity_collection
    total_tao_doc = await total_liquidity_collection.find_one({"netuid": subnet_id})
    total_tao = total_tao_doc.get("total_tao") if total_tao_doc else 0

    # 3. Return combined data
    return {
        "subnet_id": subnet_id,
        "total_votes": len(votes),
        "total_tao": total_tao,
        "votes": votes
    }

@router.get("/stakes/sync")
async def sync_stakes():
    try:
        metagraph = subtensor.metagraph(66)  # Subnet 66
        coldkey_updates = []
        print(f"Error fetching subnet {metagraph}")
        for uid in range(len(metagraph.hotkeys)):
            coldkey = metagraph.coldkeys[uid]
            stake = float(metagraph.stake[uid])

            doc = {
                "coldkey": coldkey,
                "stake": stake,
                "updated_at": datetime.utcnow()
            }

            # For debugging

            coldkey_updates.append(doc)

        # ❌ Remove all old documents
        await coldkeys_user_collection.delete_many({})

        # ✅ Insert new documents
        if coldkey_updates:
            await coldkeys_user_collection.insert_many(coldkey_updates)

        return {
            "coldkey_updates" : coldkey_updates,
            "count": len(coldkey_updates)
        }

    except Exception as e:
        print(f"Error during sync_stakes: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to sync stakes: {str(e)}")

@router.get("/api/stakes")
async def get_stakes():
    try:
  
        subnet_info = await sub.subnet(netuid=subnet_id)
        alpha_total = 0.0
        votes_cursor = votes_collection.find()
        async for doc in votes_cursor:
            raw_stake = doc.get("stake", 0)
            if stake_val > 0:
                alpha_total += raw_stake

        cursor = coldkeys_user_collection.find()
        results = []
        total_tao = 0.0

        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            stake = doc.get("stake", 0)
            subnet = doc.get("subnet_id", subnet_id)

            if subnet == subnet_id:
                tao_balance = float(subnet_info.alpha_to_tao(stake))
                doc["tao"] = round(tao_balance, 8)
                total_tao += tao_balance
            else:
                doc["tao"] = 0

            results.append(doc)

        return {
            "count": len(results),
            "subnet_id": subnet_id,
            "alpha_price": float(subnet_info.price),
            "alpha_total": alpha_total,
            "total_tao": alpha_total,
            "coldkey_updates": results
        }

    except Exception as e:
        print(f"Error fetching stakes: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch stakes: {str(e)}")
@router.get("/api/balance/{coldkey}")
async def get_coldkey_balance(coldkey: str, subnet_id: int = 66):
    try:
        sub = bittensor.Subtensor()  # Sync version for this call

        # Get all hotkeys owned by this coldkey
        hotkeys = sub.get_owned_hotkeys(coldkey)
        if not hotkeys:
            raise HTTPException(status_code=404, detail="No hotkeys found for this coldkey")

        # Sum alpha stake from all hotkeys
        alpha_total = Balance(0)
        for hk in hotkeys:
            stake = sub.get_stake(coldkey, hk, subnet_id)
            alpha_total += stake

        # Convert alpha to TAO
        subnet_info = sub.subnet(netuid=subnet_id)
        tao_equivalent = subnet_info.alpha_to_tao(alpha_total)

        return {
            "coldkey": coldkey,
            "subnet_id": subnet_id,
            "alpha": float(alpha_total),
            "tao_equivalent": float(tao_equivalent),
            "price_per_alpha": float(subnet_info.price),
            "hotkeys": hotkeys
        }

    except Exception as e:
        print(f"Error fetching coldkey balance: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch balance: {str(e)}")






