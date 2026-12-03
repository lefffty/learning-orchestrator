from typing import Optional

from pydantic import BaseModel, Field

from app.core.constants import PredicatConsts


class PredicatCreate(BaseModel):
    predicate_type: str = Field(..., max_length=PredicatConsts.PREDICATE_TYPE_LENGTH)
    state_id: int
    decision_id: int
    parameter_code: str = Field(..., max_length=PredicatConsts.PARAMETER_CODE_LENGTH)
    comparison_operator: str = Field(..., max_length=PredicatConsts.COMPARISON_OPERATOR_LENGTH)
    expected_value: str

class PredicatUpdate(BaseModel):
    predicate_type: Optional[str] = Field(None, max_length=PredicatConsts.PREDICATE_TYPE_LENGTH)
    state_id: Optional[int] = None
    decision_id: Optional[int] = None
    parameter_code: Optional[str] = Field(None, max_length=PredicatConsts.PARAMETER_CODE_LENGTH)
    comparison_operator: Optional[str] = Field(None, max_length=PredicatConsts.COMPARISON_OPERATOR_LENGTH)
    expected_value: Optional[str] = None

class PredicatResponse(BaseModel):
    predicate_id: int
    predicate_type: str
    state_id: int
    decision_id: int
    parameter_code: str
    comparison_operator: str
    expected_value: str

    class Config:
        from_attributes = True
