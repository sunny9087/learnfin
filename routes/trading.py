# routes/trading.py

from fastapi import (
    APIRouter, Depends, Query, Path, HTTPException, status, Body
)
from sqlalchemy.orm import Session

from database import get_db
from models import TradingAccount, Asset, Transaction
from schemas import PositionOut, AccountSummaryOut, SellRequest
from service import (
    list_positions,
    get_account_summary,
    get_net_quantity_for_asset,
)

# -----------------------------
# Accounts router (trading)
# -----------------------------
router = APIRouter(prefix="/accounts", tags=["Trading"])


@router.get("/{account_id}/positions", response_model=list[PositionOut])
def get_positions(
    account_id: int = Path(..., ge=1, description="Trading account ID"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """Aggregated holdings per asset: net_quantity, avg_buy_price, invested_amount."""
    return list_positions(db, account_id=account_id, limit=limit, offset=offset)


@router.get("/{account_id}/summary", response_model=AccountSummaryOut)
def get_summary(
    account_id: int = Path(..., ge=1, description="Trading account ID"),
    db: Session = Depends(get_db),
):
    """Snapshot: cash_balance, invested_amount, (optionally) market_value & portfolio_value."""
    summary = get_account_summary(db, account_id=account_id)
    if summary is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return summary


@router.post("/{account_id}/sell")
def sell_asset(
    account_id: int = Path(..., ge=1, description="Trading account ID"),
    payload: SellRequest = ...,
    db: Session = Depends(get_db),
):
    """Sell quantity of a symbol at current Asset.last_price with holdings validation."""
    account = db.get(TradingAccount, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    symbol = payload.symbol.strip().upper()
    asset = db.query(Asset).filter(Asset.symbol == symbol).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    net_qty = get_net_quantity_for_asset(db, account_id=account.id, asset_id=asset.id)
    qty = int(payload.quantity)
    if qty > net_qty:
        raise HTTPException(
            status_code=400,
            detail=f"Not enough quantity to sell. You hold {net_qty} {symbol}.",
        )

    price = float(asset.last_price)
    proceeds = price * qty

    account.cash_balance += proceeds
    tx = Transaction(
        account_id=account.id,
        asset_id=asset.id,
        trade_type="SELL",
        quantity=qty,
        price_at_trade=price,
    )
    db.add(tx)
    db.commit()
    db.refresh(account)
    db.refresh(tx)

    return {
        "account_id": account.id,
        "symbol": asset.symbol,
        "quantity_sold": qty,
        "price": price,
        "proceeds": proceeds,
        "new_cash_balance": float(account.cash_balance),
        "transaction_id": tx.id,
    }


@router.get("/_ping", include_in_schema=False)
def ping():
    return {"ok": True, "area": "trading"}


# -----------------------------
# Assets router (price updates)
# -----------------------------
router_assets = APIRouter(prefix="/assets", tags=["Assets"])


@router_assets.post("/{symbol}/price")
def update_price(
    symbol: str = Path(..., min_length=1, max_length=10, description="Asset symbol, e.g., AAPL"),
    last_price: float = Body(..., embed=True, ge=0.01, description="New market price"),
    db: Session = Depends(get_db),
):
    """Update Asset.last_price for a given symbol (useful for demos/mock pricing)."""
    sym = symbol.strip().upper()
    asset = db.query(Asset).filter(Asset.symbol == sym).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    asset.last_price = float(last_price)
    db.commit()
    db.refresh(asset)
    return {"symbol": asset.symbol, "last_price": asset.last_price}
