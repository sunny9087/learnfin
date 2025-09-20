# schemas.py  (Pydantic v2)

from datetime import datetime
from typing import Optional
import enum
from enum import Enum

from pydantic import BaseModel, EmailStr, field_validator, Field


# --------------------------
# Enums (API-level validation)
# --------------------------
class TradeType(str, enum.Enum):
    BUY = "BUY"
    SELL = "SELL"


# --------------------------
# Users
# --------------------------
class UserCreate(BaseModel):
    name: str
    email: EmailStr

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2 or len(v) > 100:
            raise ValueError("Name must be 2–100 chars")
        return v

    @field_validator("email")
    @classmethod
    def _email(cls, v: EmailStr) -> str:
        return str(v).lower()  # normalize to lowercase


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None

    @field_validator("name")
    @classmethod
    def _name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if len(v) < 2 or len(v) > 100:
            raise ValueError("Name must be 2–100 chars")
        return v

    @field_validator("email")
    @classmethod
    def _email(cls, v: Optional[EmailStr]) -> Optional[str]:
        return str(v).lower() if v is not None else None


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}  # Pydantic v2


# --------------------------
# Trading Accounts
# --------------------------
class TradingAccountOut(BaseModel):
    id: int
    user_id: int
    cash_balance: float        # <-- changed from int to float
    created_at: datetime

    model_config = {"from_attributes": True}


class DepositRequest(BaseModel):
    amount: int = Field(..., ge=1, description="Amount to deposit")


class WithdrawRequest(BaseModel):
    amount: int = Field(..., ge=1, description="Amount to withdraw")


# --------------------------
# Assets
# --------------------------
class AssetOut(BaseModel):
    id: int
    symbol: str
    name: str
    last_price: float

    model_config = {"from_attributes": True}


# --------------------------
# Trading Requests
# --------------------------
class BuyRequest(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=10, description="Asset symbol, e.g., AAPL")
    quantity: int = Field(..., ge=1, description="Whole shares to buy")


class SellRequest(BaseModel):
    symbol: str
    quantity: int

    @field_validator("quantity")
    @classmethod
    def qty_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("quantity must be > 0")
        return v


# --------------------------
# Trading Responses
# --------------------------
class TransactionOut(BaseModel):
    id: int
    account_id: int
    asset_id: int
    trade_type: TradeType  # ✅ enum validation at API layer (no DB change)
    quantity: int
    price_at_trade: float
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PositionOut(BaseModel):
    asset_id: int
    symbol: str
    name: str
    net_quantity: int
    avg_buy_price: Optional[float]  # None when no BUYs exist
    invested_amount: float

    model_config = {"from_attributes": True}


# add to AccountSummaryOut in schemas.py
class AccountSummaryOut(BaseModel):
    account_id: int
    cash_balance: float                # <-- float for fractional amounts
    invested_amount: float             # from buys only (avg * qty)
    market_value: float                # sum(net_qty * Asset.last_price)
    unrealized_pnl: float              # market_value - invested_amount
    portfolio_value: float             # cash_balance + market_value
    positions_count: int

    model_config = {"from_attributes": True}
