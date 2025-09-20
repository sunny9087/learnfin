# service.py
from datetime import datetime
from typing import List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select, delete, func, case
from sqlalchemy.orm import Session
from models import TradingAccount
from models import User
from schemas import UserCreate, UserUpdate
from models import Transaction, Asset

# CREATE
def create_user(db: Session, payload: UserCreate) -> User:
    user = User(
        name=payload.name,          # already validated/trimmed by schema
        email=payload.email,        # already normalized to lowercase by schema
        # created_at is handled by model default; you can pass it explicitly if you prefer
        # created_at=datetime.utcnow(),
    )
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already exists",
        )


# READ (single)
def get_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


# READ (list)
def list_users(db: Session) -> List[User]:
    return db.scalars(select(User).order_by(User.id.asc())).all()


# UPDATE (partial-safe)
def update_user(db: Session, user_id: int, payload: UserUpdate) -> User:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Only update fields that are provided (not None)
    if payload.name is not None:
        user.name = payload.name  # already trimmed & length-checked by schema

    if payload.email is not None:
        new_email = payload.email  # already lowercase by schema
        # Pre-check uniqueness against other users
        conflict = db.scalar(
            select(User).where(User.email == new_email, User.id != user_id)
        )
        if conflict:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already exists",
            )
        user.email = new_email

    try:
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError:
        db.rollback()
        # Safety net for rare race conditions
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already exists",
        )


# DELETE (single)
def delete_user(db: Session, user_id: int) -> None:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    db.delete(user)
    db.commit()


# DELETE ALL (for dev/testing)
def clear_users(db: Session) -> None:
    db.execute(delete(User))
    db.commit()



def list_positions(db: Session, account_id: int, limit: int = 50, offset: int = 0):
    # Sum BUY as +qty, SELL as -qty
    signed_qty = func.sum(
        case(
            (Transaction.trade_type == "BUY", Transaction.quantity),
            (Transaction.trade_type == "SELL", -Transaction.quantity),
            else_=0
        )
    ).label("net_quantity")

    # For avg buy price: sum(price * qty) only for BUYs / sum(qty) only for BUYs
    buy_qty_sum = func.sum(
        case((Transaction.trade_type == "BUY", Transaction.quantity), else_=0)
    )
    buy_cost_sum = func.sum(
        case(
            (Transaction.trade_type == "BUY", Transaction.quantity * Transaction.price_at_trade),
            else_=0.0
        )
    )
    avg_buy_price = (buy_cost_sum / func.nullif(buy_qty_sum, 0)).label("avg_buy_price")

    stmt = (
        select(
            Asset.id.label("asset_id"),
            Asset.symbol,
            Asset.name,
            signed_qty,
            avg_buy_price,
        )
        .join(Asset, Asset.id == Transaction.asset_id)
        .where(Transaction.account_id == account_id)
        .group_by(Asset.id, Asset.symbol, Asset.name)
        .offset(offset).limit(limit)
    )

    rows = db.execute(stmt).all()

    # Compute invested_amount safely in Python (net_qty * avg_buy_price), handle None
    positions = []
    for r in rows:
        net_q = int(r.net_quantity or 0)
        avg_p = float(r.avg_buy_price) if r.avg_buy_price is not None else None
        invested = float(net_q * avg_p) if (avg_p is not None) else 0.0
        positions.append({
            "asset_id": r.asset_id,
            "symbol": r.symbol,
            "name": r.name,
            "net_quantity": net_q,
            "avg_buy_price": avg_p,
            "invested_amount": invested
        })
    # Filter out fully closed positions (net_quantity == 0) for a cleaner view
    return [p for p in positions if p["net_quantity"] != 0]
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import TradingAccount, Asset
from service import list_positions  # if this is same file, remove this import

from sqlalchemy import select
from sqlalchemy.orm import Session
from models import TradingAccount, Asset

def get_account_summary(db: Session, account_id: int):
    account = db.get(TradingAccount, account_id)
    if not account:
        return None

    # reuse your existing aggregation
    positions = list_positions(db, account_id=account_id, limit=500, offset=0)

    invested_amount = 0.0
    qty_by_asset: dict[int, int] = {}
    asset_ids: list[int] = []
    for p in positions:
        invested_amount += float(p.get("invested_amount", 0.0))
        aid = int(p["asset_id"])
        qty_by_asset[aid] = int(p["net_quantity"])
        asset_ids.append(aid)

    market_value = 0.0
    if asset_ids:
        for aid, last_price in db.execute(
            select(Asset.id, Asset.last_price).where(Asset.id.in_(asset_ids))
        ).all():
            market_value += float(last_price) * qty_by_asset.get(aid, 0)

    cash_balance = float(account.cash_balance)
    unrealized_pnl = market_value - invested_amount
    portfolio_value = cash_balance + market_value

    return {
        "account_id": account_id,
        "cash_balance": round(cash_balance, 2),
        "invested_amount": round(invested_amount, 2),
        "market_value": round(market_value, 2),
        "unrealized_pnl": round(unrealized_pnl, 2),
        "portfolio_value": round(portfolio_value, 2),
        "positions_count": len(positions),
    }

def get_net_quantity_for_asset(db: Session, account_id: int, asset_id: int) -> int:
    signed_sum = func.sum(
        case(
            (Transaction.trade_type == "BUY", Transaction.quantity),
            (Transaction.trade_type == "SELL", -Transaction.quantity),
            else_=0
        )
    )
    stmt = select(signed_sum).where(
        Transaction.account_id == account_id,
        Transaction.asset_id == asset_id
    )
    return int(db.scalar(stmt) or 0)