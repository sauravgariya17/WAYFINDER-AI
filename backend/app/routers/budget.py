from decimal import Decimal, ROUND_HALF_UP

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.collaboration import TripCollaborator
from app.models.expense import Expense, ExpenseSplit
from app.models.itinerary import ItineraryDay, ItineraryItem
from app.models.trip import Trip
from app.models.user import User
from app.schemas.domain import (
    BudgetCategorySummary,
    BudgetSummaryResponse,
    ExpenseCreate,
    ExpenseResponse,
    ExpenseSplitResponse,
    ExpenseUpdate,
)
from app.services.trip_access import get_trip_with_role

router = APIRouter(prefix="/trips/{trip_id}/expenses", tags=["Budget & Expenses"])

CATEGORIES = [
    "Transportation",
    "Accommodation",
    "Food",
    "Activities",
    "Shopping",
    "Miscellaneous",
]


def _rebuild_equal_splits(expense: Expense, trip: Trip, db: Session) -> None:
    db.query(ExpenseSplit).filter(ExpenseSplit.expense_id == expense.id).delete()
    if not expense.split_equally:
        return

    member_ids = {trip.user_id}
    for c in db.query(TripCollaborator).filter(TripCollaborator.trip_id == trip.id).all():
        member_ids.add(c.user_id)
    members = sorted(member_ids)
    if not members:
        return

    total = Decimal(str(expense.amount)).quantize(Decimal("0.01"))
    count = Decimal(len(members))
    base_share = (total / count).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    remainder = total - (base_share * len(members))

    for idx, uid in enumerate(members):
        share = base_share + (remainder if idx == 0 else Decimal("0.00"))
        db.add(
            ExpenseSplit(
                expense_id=expense.id,
                user_id=uid,
                share_amount=share,
                is_settled=(uid == expense.paid_by_user_id),
            )
        )


def _serialize_expense(exp: Expense) -> ExpenseResponse:
    return ExpenseResponse(
        id=exp.id,
        trip_id=exp.trip_id,
        paid_by_user_id=exp.paid_by_user_id,
        paid_by_name=exp.paid_by.name if exp.paid_by else "Traveler",
        title=exp.title,
        category=exp.category,
        amount=Decimal(str(exp.amount)).quantize(Decimal("0.01")),
        currency_code=exp.currency_code,
        expense_date=exp.expense_date,
        notes=exp.notes,
        split_equally=exp.split_equally,
        splits=[
            ExpenseSplitResponse(
                id=s.id,
                user_id=s.user_id,
                user_name=s.user.name if s.user else "Member",
                share_amount=Decimal(str(s.share_amount)).quantize(Decimal("0.01")),
                is_settled=s.is_settled,
            )
            for s in (exp.splits or [])
        ],
        created_at=exp.created_at,
    )


@router.get("/", response_model=list[ExpenseResponse])
def list_expenses(
    trip_id: int,
    category: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    query = (
        db.query(Expense)
        .options(
            joinedload(Expense.paid_by),
            joinedload(Expense.splits).joinedload(ExpenseSplit.user),
        )
        .filter(Expense.trip_id == trip_id)
    )
    if category:
        query = query.filter(Expense.category == category)
    return [
        _serialize_expense(e)
        for e in query.order_by(Expense.expense_date.desc(), Expense.id.desc()).all()
    ]


@router.get("/summary", response_model=BudgetSummaryResponse)
def get_budget_summary(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, _ = get_trip_with_role(trip_id, current_user, db, min_role="viewer")
    trip_budget = Decimal(str(trip.budget)).quantize(Decimal("0.01"))

    est = (
        db.query(func.coalesce(func.sum(ItineraryItem.estimated_cost), 0))
        .join(ItineraryDay, ItineraryItem.day_id == ItineraryDay.id)
        .filter(ItineraryDay.trip_id == trip_id)
        .scalar()
    )
    est_cost = Decimal(str(est)).quantize(Decimal("0.01"))

    expenses = db.query(Expense).filter(Expense.trip_id == trip_id).all()
    total_spent = sum((Decimal(str(e.amount)) for e in expenses), Decimal("0.00")).quantize(
        Decimal("0.01")
    )

    cat_totals = {c: Decimal("0.00") for c in CATEGORIES}
    for e in expenses:
        cat_totals[e.category] = cat_totals.get(e.category, Decimal("0.00")) + Decimal(
            str(e.amount)
        )

    by_category = []
    for c in CATEGORIES:
        amt = cat_totals[c].quantize(Decimal("0.01"))
        pct = float((amt / total_spent) * 100) if total_spent > 0 else 0.0
        by_category.append(
            BudgetCategorySummary(category=c, actual=amt, percentage=round(pct, 1))
        )

    remaining = (trip_budget - total_spent).quantize(Decimal("0.01"))
    used_pct = float((total_spent / trip_budget) * 100) if trip_budget > 0 else 0.0

    return BudgetSummaryResponse(
        trip_id=trip.id,
        currency_code=trip.currency_code,
        trip_budget=trip_budget,
        estimated_itinerary_cost=est_cost,
        total_actual_spent=total_spent,
        remaining_budget=remaining,
        budget_used_percent=round(used_pct, 1),
        is_over_budget=total_spent > trip_budget and trip_budget > 0,
        by_category=by_category,
        expenses_count=len(expenses),
    )


@router.post("/", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def add_expense(
    trip_id: int,
    data: ExpenseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, _ = get_trip_with_role(trip_id, current_user, db, min_role="editor")
    exp = Expense(
        trip_id=trip_id,
        paid_by_user_id=current_user.id,
        title=data.title.strip(),
        category=data.category,
        amount=data.amount.quantize(Decimal("0.01")),
        currency_code=data.currency_code.upper(),
        expense_date=data.expense_date,
        notes=data.notes,
        split_equally=data.split_equally,
    )
    db.add(exp)
    db.flush()
    _rebuild_equal_splits(exp, trip, db)
    db.commit()
    exp = (
        db.query(Expense)
        .options(
            joinedload(Expense.paid_by),
            joinedload(Expense.splits).joinedload(ExpenseSplit.user),
        )
        .filter(Expense.id == exp.id)
        .first()
    )
    return _serialize_expense(exp)


@router.put("/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    trip_id: int,
    expense_id: int,
    updates: ExpenseUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip, _ = get_trip_with_role(trip_id, current_user, db, min_role="editor")
    exp = (
        db.query(Expense)
        .filter(Expense.id == expense_id, Expense.trip_id == trip_id)
        .first()
    )
    if not exp:
        raise HTTPException(status_code=404, detail="Expense not found")
    payload = updates.model_dump(exclude_unset=True)
    for field, value in payload.items():
        setattr(exp, field, value)
    if "amount" in payload or "split_equally" in payload:
        _rebuild_equal_splits(exp, trip, db)
    db.commit()
    exp = (
        db.query(Expense)
        .options(
            joinedload(Expense.paid_by),
            joinedload(Expense.splits).joinedload(ExpenseSplit.user),
        )
        .filter(Expense.id == expense_id)
        .first()
    )
    return _serialize_expense(exp)


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    trip_id: int,
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="editor")
    exp = (
        db.query(Expense)
        .filter(Expense.id == expense_id, Expense.trip_id == trip_id)
        .first()
    )
    if not exp:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(exp)
    db.commit()
    return None


@router.post("/{expense_id}/splits/{split_id}/settle")
def toggle_split_settled(
    trip_id: int,
    expense_id: int,
    split_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_trip_with_role(trip_id, current_user, db, min_role="editor")
    split = (
        db.query(ExpenseSplit)
        .join(Expense, ExpenseSplit.expense_id == Expense.id)
        .filter(
            ExpenseSplit.id == split_id,
            ExpenseSplit.expense_id == expense_id,
            Expense.trip_id == trip_id,
        )
        .first()
    )
    if not split:
        raise HTTPException(status_code=404, detail="Expense split not found")
    split.is_settled = not split.is_settled
    db.commit()
    return {"id": split.id, "is_settled": split.is_settled}
