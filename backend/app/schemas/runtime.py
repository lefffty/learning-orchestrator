from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ProcessCreate(BaseModel):
    application_id: int
    type_process_id: int


class WorkflowActionCreate(BaseModel):
    decision_id: int
    parameters: dict[str, str | int | float | bool | None]


class ProcessStateResponse(BaseModel):
    process_state_id: int
    state_id: int
    name: str
    short_name: str
    beginning_flag: bool
    ending_flag: bool


class ProcessResponse(BaseModel):
    process_id: int
    type_process_id: int
    type_process_name: Optional[str] = None
    application_id: int
    created_at: datetime
    current_state: Optional[ProcessStateResponse] = None


class ProcessInstanceListItem(BaseModel):
    process_id: int
    type_process_id: int
    type_process_name: str
    application_id: int
    created_at: datetime
    current_state: ProcessStateResponse


class TrajectoryResponse(BaseModel):
    trajectory_id: int
    process_id: int
    process_state_id: int
    state_id: int
    state_name: str
    decision_id: int
    person_id: int
    position_number: int
    entered_at: datetime
    decision_time: datetime
    decision_name: Optional[str] = None
    person_name: Optional[str] = None


class AvailableWorkflowAction(BaseModel):
    decision_id: int
    decision_name: str
    required_parameters: list[str]
    parameter_options: dict[str, list[str]]


class WorkflowActionResponse(BaseModel):
    process_id: int
    previous_process_state_id: int
    current_state: ProcessStateResponse
    trajectory: TrajectoryResponse
