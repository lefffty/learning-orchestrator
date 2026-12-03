from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.constants import TypeDecisionConsts, TypeStateConsts


class TypeStateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=TypeStateConsts.NAME_LENGTH)
    short_name: str = Field(..., min_length=1, max_length=TypeStateConsts.SHORT_NAME_LENGTH)


class TypeStateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    state_id: int
    name: str
    short_name: str


class TypeDecisionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=TypeDecisionConsts.NAME_LENGTH)
    short_name: str = Field(..., min_length=1, max_length=TypeDecisionConsts.SHORT_NAME_LENGTH)


class TypeDecisionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    decision_id: int
    name: str
    short_name: str


class PredicateCondition(BaseModel):
    predicate_type: str = Field(default="parameter", max_length=20)
    parameter_code: str = Field(..., min_length=1, max_length=100)
    comparison_operator: Literal["=", "==", "!=", ">", "<", ">=", "<="]
    expected_value: str = Field(..., min_length=1)


Conjunction = Annotated[list[PredicateCondition], Field(min_length=1)]


class TransitionDefinition(BaseModel):
    decision_id: int
    target_state_id: int
    disjunctions: list[Conjunction] = Field(..., min_length=1)


class ProcessStateDefinition(BaseModel):
    state_id: int
    beginning_flag: bool = False
    ending_flag: bool = False
    role_ids: list[int] = Field(default_factory=list)
    decision_ids: list[int] = Field(default_factory=list)
    transitions: list[TransitionDefinition] = Field(default_factory=list)

    @model_validator(mode="after")
    def role_and_decision_ids_must_be_unique(self):
        if len(self.role_ids) != len(set(self.role_ids)):
            raise ValueError("Роли состояния не должны повторяться")
        if len(self.decision_ids) != len(set(self.decision_ids)):
            raise ValueError("Решения состояния не должны повторяться")
        return self


class TemplateDefinitionUpdate(BaseModel):
    process_states: list[ProcessStateDefinition] = Field(default_factory=list)

    @model_validator(mode="after")
    def state_ids_must_be_unique(self):
        state_ids = [state.state_id for state in self.process_states]
        if len(state_ids) != len(set(state_ids)):
            raise ValueError("Состояния шаблона не должны повторяться")

        for state in self.process_states:
            transition_keys = [
                (transition.decision_id, transition.target_state_id)
                for transition in state.transitions
            ]
            if len(transition_keys) != len(set(transition_keys)):
                raise ValueError("Переходы с одинаковыми решением и целевым состоянием не должны повторяться")
        return self


class ProcessStateDefinitionResponse(ProcessStateDefinition):
    process_state_id: int
    func_id: int


class TemplateDefinitionResponse(BaseModel):
    type_process_id: int
    process_states: list[ProcessStateDefinitionResponse]
