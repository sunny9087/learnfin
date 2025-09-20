# models.py
from datetime import datetime
import enum

from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


# ----------------------------
# Users
# ----------------------------
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    accounts = relationship(
        "TradingAccount",
        back_populates="user",
        cascade="all, delete-orphan"
    )


# ----------------------------
# Trading Accounts
# ----------------------------
class TradingAccount(Base):
    __tablename__ = "trading_accounts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    cash_balance: Mapped[float] = mapped_column(default=100000.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="accounts")
    transactions = relationship(
        "Transaction",
        back_populates="account",
        cascade="all, delete-orphan"
    )


# ----------------------------
# Assets
# ----------------------------
class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    symbol: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    last_price: Mapped[float] = mapped_column(default=100.0)

    transactions = relationship(
        "Transaction",
        back_populates="asset",
        cascade="all, delete-orphan"
    )


# ----------------------------
# Enum (app-level only)
# ----------------------------
class TradeType(str, enum.Enum):
    BUY = "BUY"
    SELL = "SELL"


# ----------------------------
# Transactions
# ----------------------------
class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("trading_accounts.id"), index=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), index=True)

    trade_type: Mapped[str] = mapped_column(String(4), nullable=False)  # "BUY" or "SELL"
    quantity: Mapped[int] = mapped_column(nullable=False)
    price_at_trade: Mapped[float] = mapped_column(nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        "traded_at",              # keep existing DB column name
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    account = relationship("TradingAccount", back_populates="transactions")
    asset = relationship("Asset", back_populates="transactions")
