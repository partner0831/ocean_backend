# app/routers/liquidity.py
from __future__ import annotations

import math
import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from fastapi import APIRouter, HTTPException, Query

import bittensor as bt
from bittensor.utils.balance import Balance, fixed_to_float
from bittensor.utils.liquidity import LiquidityPosition

from app.db.mongodb import subnet_collection, total_liquidity_collection
from app.models.votes import SubnetModel

router = APIRouter()

# --------------------------------------------------------------------------------------
# Helpers for price, position bounds, TAO valuation, and fast-path detection
# --------------------------------------------------------------------------------------

async def _fetch_price_P(st: bt.AsyncSubtensor, netuid: int, block_hash: Optional[str]) -> float:
    for module, storage_fn in [
        ("Swap", "AlphaSqrtPrice"),
        ("Swap", "SqrtPriceAlpha"),
        ("Swap", "SqrtPrice"),
        ("Amm",  "AlphaSqrtPrice"),
    ]:
        try:
            sp = await st.substrate.query(module, storage_fn, [netuid], block_hash=block_hash)
            if sp is None:
                continue
            sqrt_p = fixed_to_float(sp)
            P = float(sqrt_p) * float(sqrt_p)
            if P > 0.0 and math.isfinite(P):
                return P
        except Exception:
            continue
    return 0.0

def _pos_bounds(pos: LiquidityPosition | dict) -> Optional[Tuple[float, float]]:
    try:
        p_low = float(getattr(pos, "price_low", None) or (pos.get("price_low") if isinstance(pos, dict) else None))
        p_high = float(getattr(pos, "price_high", None) or (pos.get("price_high") if isinstance(pos, dict) else None))
    except Exception:
        try:
            s_low = float(getattr(pos, "sqrt_price_low", None) or (pos.get("sqrt_price_low") if isinstance(pos, dict) else None))
            s_high = float(getattr(pos, "sqrt_price_high", None) or (pos.get("sqrt_price_high") if isinstance(pos, dict) else None))
            p_low, p_high = s_low * s_low, s_high * s_high
        except Exception:
            return None
    if (not math.isfinite(p_low) or not math.isfinite(p_high)
        or p_low <= 0.0 or p_high <= 0.0 or p_high <= p_low):
        return None
    return p_low, p_high

def _bal_to_tao(b: Balance) -> float:
    try:
        return float(b)
    except Exception:
        for attr in ("tao", "rao"):
            try:
                v = float(getattr(b, attr))
                return v if attr == "tao" else v / 1e9
            except Exception:
                pass
        return 0.0

def _sum_active_inactive_tao(
    positions: List[LiquidityPosition] | List[dict],
    P: float,
    min_relative_width: float = 0.0,
) -> Tuple[float, float]:
    P_bal = Balance.from_tao(P)
    active = 0.0
    inactive = 0.0
    for pos in positions or []:
        bounds = _pos_bounds(pos)
        if not bounds:
            continue
        p_low, p_high = bounds
        if min_relative_width > 0.0:
            rel = (p_high - p_low) / P
            if rel < min_relative_width:
                continue
        try:
            if hasattr(pos, "to_token_amounts"):
                _, tao_amt = pos.to_token_amounts(P_bal)
                val = _bal_to_tao(tao_amt)
            else:
                continue
        except Exception:
            continue
        if p_low < P < p_high:
            active += val
        else:
            inactive += val
    return float(active), float(inactive)

async def _has_fast_path(st: bt.AsyncSubtensor) -> bool:
    try:
        md = await st.substrate.get_metadata()
        storage = md.storage_functions.get("Swap")
        return bool(storage and "LiquidityPositions" in {item.name for item in storage.values()})
    except Exception:
        return False

# --------------------------------------------------------------------------------------
# Wallet stubs (used only in fallback path)
# --------------------------------------------------------------------------------------

class _StubPublicKey:
    def __init__(self, ss58_address: str):
        self.ss58_address = ss58_address

class _StubWallet:
    def __init__(self, cold_ss58: str):
        self._cold_ss58 = cold_ss58
    @property
    def coldkeypub(self) -> _StubPublicKey:
        return _StubPublicKey(self._cold_ss58)

# --------------------------------------------------------------------------------------
# Existing routes (unchanged)
# --------------------------------------------------------------------------------------

@router.get("/fetch/subnets")
def fetch_and_save_subnets():
    subnets_info = bt.subtensor.get_all_subnets_info()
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
        subnet_collection.update_one(
            {"netuid": info.netuid},
            {"$set": subnet_data},
            upsert=True
        )
        saved_subnets.append(subnet_data)
    return {"saved_subnets": saved_subnets}

@router.get("/get/subnets")
def get_subnets(user_liquidity: bool = None):
    subnets = list(subnet_collection.find({}, {"_id": 0}))
    return {"subnets": subnets}

@router.get("/get/enabluesubnet")
async def say_hello():
    ELIGIBLE_SUBNETS: List[SubnetModel] = []
    for netuid in range(1, 129):
        try:
            hyperparams = bt.subtensor.get_subnet_hyperparameters(netuid)
            if hyperparams.user_liquidity_enabled:
                # optional: bt.subtensor.get_subnet_liquidity(netuid)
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
        subnet_id = subnetID
        metagraph = bt.subtensor.metagraph(subnet_id)
        total_tao = 0.0
        for uid in range(len(metagraph.hotkeys)):
            stake = float(metagraph.stake[uid])
            total_tao += stake
        sub_async = bt.AsyncSubtensor("finney")
        await sub_async.initialize()
        subnet_info = await sub_async.subnet(netuid=subnet_id)
        total_tao_converted = float(subnet_info.alpha_to_tao(total_tao))
        await sub_async.close()
        await total_liquidity_collection.update_one(
            {"netuid": subnet_id},
            {"$set": {"netuid": subnet_id, "total_tao": round(total_tao_converted, 8), "updated_at": datetime.utcnow()}},
            upsert=True
        )
        return {"status": "success", "message": f"Total liquidity saved for subnet {subnet_id}."}
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save total liquidity: {str(e)}")

# --------------------------------------------------------------------------------------
# NEW: /subnetLiquidity/total — return ONLY { subnet_id: total_tao }
# --------------------------------------------------------------------------------------

@router.get("/subnetLiquidity/total")
async def get_subnet_liquidity(min_relative_width: float = Query(0.0, ge=0.0)):
    """
    Compute TAO LP totals for all subnets (0..128) filtered to SN-66 owners.
    - Returns ONLY { subnet_id: total_tao } (rounded to 9 decimals)
    - Replaces DB snapshot with ONLY non-zero totals.
    """
    try:
        st = bt.AsyncSubtensor(network="finney")
        await st.initialize()

        # Pin block (coherent reads)
        try:
            head_block = await st.block
            block_hash = await st.determine_block_hash(block=head_block, block_hash=None, reuse_block=True)
        except Exception:
            head_block = None
            block_hash = None

        # SN-66 coldkeys
        mg66 = await st.metagraph(netuid=66, lite=True)
        ck_set = set(str(ck) for ck in (mg66.coldkeys or []))
        if not ck_set:
            await st.close()
            return {}

        # Priceable subnets
        all_subnets = list(range(0, 129))
        prices = await asyncio.gather(*(_fetch_price_P(st, u, block_hash) for u in all_subnets))
        price_map: Dict[int, float] = {u: P for u, P in zip(all_subnets, prices) if P > 0.0 and math.isfinite(P)}

        fast = await _has_fast_path(st)
        totals: Dict[int, float] = {uid: 0.0 for uid in all_subnets}  # initialize all to 0.0

        if price_map:
            if fast:
                async def _one(uid: int) -> Tuple[int, float]:
                    try:
                        all_positions = await st.substrate.query(
                            module="Swap",
                            storage_function="LiquidityPositions",
                            params=[uid],
                            block_hash=block_hash,
                        )
                    except Exception:
                        return uid, 0.0

                    owned = []
                    for p in all_positions or []:
                        owner = None
                        try:
                            owner = getattr(p, "owner", None)
                        except Exception:
                            pass
                        if owner is None and isinstance(p, dict):
                            owner = p.get("owner")
                        if owner and str(owner) in ck_set:
                            owned.append(p)

                    a, b = _sum_active_inactive_tao(owned, price_map[uid], min_relative_width)
                    return uid, a + b

                tasks = [asyncio.create_task(_one(uid)) for uid in price_map.keys()]
                for fut in asyncio.as_completed(tasks):
                    uid, tot = await fut
                    totals[uid] = tot

            else:
                sem = asyncio.Semaphore(256)

                async def _ck_uid(ck: str, uid: int) -> Tuple[int, float]:
                    async with sem:
                        try:
                            positions = await st.get_liquidity_list(
                                wallet=_StubWallet(ck),
                                netuid=uid,
                                block=head_block,
                                reuse_block=True,
                            )
                        except Exception:
                            positions = None
                        a, b = _sum_active_inactive_tao(positions or [], price_map[uid], min_relative_width)
                        return uid, a + b

                pairs = [(ck, uid) for uid in price_map for ck in ck_set]
                tasks = [asyncio.create_task(_ck_uid(ck, uid)) for ck, uid in pairs]
                for fut in asyncio.as_completed(tasks):
                    uid, tot = await fut
                    totals[uid] += tot

        await st.close()

        # Round & sort
        totals_sorted: Dict[int, float] = dict(
            sorted(((uid, round(float(totals.get(uid, 0.0)), 9)) for uid in all_subnets),
                   key=lambda x: -x[1])
        )

        # Keep ONLY non-zero totals for DB + API
        # (if you want a tiny epsilon instead, change to: if total > 1e-12)
        totals_nonzero: Dict[int, float] = {uid: total for uid, total in totals_sorted.items() if total > 0.0}

        # -------- SNAPSHOT WRITE: clear old docs, then insert current NON-ZERO snapshot --------
        now = datetime.utcnow()
        docs = [
            {"netuid": uid, "total_tao": round(total, 8), "updated_at": now}
            for uid, total in totals_nonzero.items()
        ]

        # Motor (async) vs PyMongo (sync) handling
        is_async = asyncio.iscoroutinefunction(total_liquidity_collection.delete_many)

        if is_async:
            # Motor
            await total_liquidity_collection.delete_many({})
            if docs:
                await total_liquidity_collection.insert_many(docs, ordered=False)
        else:
            # PyMongo
            total_liquidity_collection.delete_many({})
            if docs:
                total_liquidity_collection.insert_many(docs, ordered=False)

        # Return ONLY non-zero totals
        return totals_nonzero

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
