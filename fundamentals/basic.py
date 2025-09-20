from fastapi import APIRouter, HTTPException
import yfinance as yf
import numpy as np

router = APIRouter(prefix="/fundamentals", tags=["Fundamentals"])
@router.get("/{symbol}/statements")
def get_income_statement(symbol: str):
    try:
        ticker = yf.Ticker(symbol)
        statements = ticker.financials

        if statements is None or statements.empty:
            raise HTTPException(
                status_code=404,
                detail=f"Income statement not available for {symbol} on Yahoo Finance"
            )

        statements = statements.replace([np.nan, np.inf, -np.inf], None)
        statements.index = statements.index.astype(str)
        result = statements.to_dict(orient="index")

        return {
            "symbol": symbol.upper(),
            "type": "Income Statement",
            "statements": result
        }

    except HTTPException:
        # ✅ Let FastAPI handle our custom 404
        raise
    except Exception as e:
        # ✅ Only unexpected errors become 500
        raise HTTPException(status_code=500, detail=f"Error fetching statements: {e}")

@router.get("/{symbol}/cashflow")
def get_cashflow(symbol: str):
    """
    Get Cash Flow Statement for a stock.
    """
    try:
        ticker = yf.Ticker(symbol)
        cashflow = ticker.cashflow

        if cashflow is None or cashflow.empty:
            raise HTTPException(
                status_code=404,
                detail=f"Cash flow statement not available for {symbol} on Yahoo Finance"
            )

        # Clean for JSON
        cashflow = cashflow.replace([np.nan, np.inf, -np.inf], None)
        cashflow.index = cashflow.index.astype(str)
        result = cashflow.to_dict(orient="index")

        return {
            "symbol": symbol.upper(),
            "type": "Cash Flow Statement",
            "statements": result
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching cash flow: {e}")
