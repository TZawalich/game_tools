from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth.deps import CurrentUser
from backend.db import get_db
from backend.models.cards import CardsBoard
from backend.schemas.cards import Board, CardsResponse, BoardSummary

router = APIRouter(prefix="/cards", tags=["cards"])


@router.get("/{board_id}", response_model=CardsResponse)
def get_cards(
    board_id: int, db: Annotated[Session, Depends(get_db)], user: CurrentUser
) -> CardsBoard:
    row = db.scalar(
        select(CardsBoard).where(
            CardsBoard.id == board_id, CardsBoard.user_id == user.id
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Board not found")
    return row


@router.post("", status_code=201, response_model=CardsResponse)
def new_board(
    body: Board, db: Annotated[Session, Depends(get_db)], user: CurrentUser
) -> CardsBoard:
    row = CardsBoard(user_id=user.id, data=body.model_dump(mode="json")["data"])
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.put("/{board_id}", response_model=CardsResponse)
def update_board(
    board_id: int,
    body: Board,
    db: Annotated[Session, Depends(get_db)],
    user: CurrentUser,
) -> CardsBoard:
    row = db.scalar(
        select(CardsBoard).where(
            CardsBoard.id == board_id, CardsBoard.user_id == user.id
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Board not found")
    row.data = body.model_dump(mode="json")["data"]
    db.commit()
    return row


@router.get("", response_model=list[BoardSummary])
def list_boards(
    user: CurrentUser, db: Annotated[Session, Depends(get_db)]
) -> list[CardsBoard]:
    return list(
        db.scalars(
            select(CardsBoard)
            .where(CardsBoard.user_id == user.id)
            .order_by(CardsBoard.id)
        ).all()
    )


@router.delete("/{board_id}", status_code=204)
def delete_board(board_id: int, db: Annotated[Session, Depends(get_db)], user: CurrentUser) -> None:
    row = db.scalar(
        select(CardsBoard).where(
            CardsBoard.id == board_id, CardsBoard.user_id == user.id
        )
    )
    if row is not None:
        db.delete(row)
        db.commit()
    else:
        raise HTTPException(status_code=404, detail="Board not found")
