from collections import defaultdict

from sqlalchemy import delete, exists, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.decision_process_state import DecisionProcessState
from app.models.formula import Formula
from app.models.funct import Funct
from app.models.predicat import Predicat
from app.models.process_state import ProcessState
from app.models.role_process_state import RoleProcessState
from app.schemas.template_definition import (
    PredicateCondition,
    ProcessStateDefinitionResponse,
    TemplateDefinitionResponse,
    TemplateDefinitionUpdate,
    TransitionDefinition,
)


class TemplateDefinitionRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get(self, type_process_id: int) -> TemplateDefinitionResponse:
        result = await self._db.execute(
            select(ProcessState)
            .options(
                selectinload(ProcessState.role_process_states),
                selectinload(ProcessState.decision_process_states),
            )
            .where(ProcessState.type_process_id == type_process_id)
            .order_by(ProcessState.process_state_id)
        )
        states = list(result.scalars().all())
        definitions = []

        for state in states:
            formula_result = await self._db.execute(
                select(Formula, Predicat)
                .join(Predicat, Predicat.predicate_id == Formula.predicate_id)
                .where(Formula.func_id == state.func_id)
                .order_by(Formula.num_dis, Formula.num_con)
            )
            transitions = defaultdict(lambda: defaultdict(list))
            for formula, predicate in formula_result.all():
                transitions[
                    (predicate.decision_id, predicate.state_id)
                ][formula.num_dis].append(
                    (
                        formula.num_con,
                        PredicateCondition(
                            predicate_type=predicate.predicate_type,
                            parameter_code=predicate.parameter_code,
                            comparison_operator=predicate.comparison_operator,
                            expected_value=predicate.expected_value,
                        ),
                    )
                )

            transition_definitions = []
            for (decision_id, target_state_id), disjunctions in sorted(transitions.items()):
                clauses = [
                    [
                        condition
                        for _, condition in sorted(conjunction, key=lambda item: item[0])
                    ]
                    for _, conjunction in sorted(disjunctions.items())
                ]
                transition_definitions.append(
                    TransitionDefinition(
                        decision_id=decision_id,
                        target_state_id=target_state_id,
                        disjunctions=clauses,
                    )
                )

            definitions.append(
                ProcessStateDefinitionResponse(
                    process_state_id=state.process_state_id,
                    func_id=state.func_id,
                    state_id=state.state_id,
                    beginning_flag=state.beginning_flag,
                    ending_flag=state.ending_flag,
                    role_ids=sorted(
                        association.role_id for association in state.role_process_states
                    ),
                    decision_ids=sorted(
                        association.decision_id
                        for association in state.decision_process_states
                    ),
                    transitions=transition_definitions,
                )
            )

        return TemplateDefinitionResponse(
            type_process_id=type_process_id,
            process_states=definitions,
        )

    async def replace(
        self,
        type_process_id: int,
        template_short_name: str,
        data: TemplateDefinitionUpdate,
    ) -> TemplateDefinitionResponse:
        existing_result = await self._db.execute(
            select(ProcessState).where(ProcessState.type_process_id == type_process_id)
        )
        existing_states = list(existing_result.scalars().all())
        old_function_ids = {state.func_id for state in existing_states}

        for state in existing_states:
            await self._db.delete(state)
        await self._db.flush()

        if old_function_ids:
            referenced_result = await self._db.execute(
                select(ProcessState.func_id).where(
                    ProcessState.func_id.in_(old_function_ids)
                )
            )
            referenced_function_ids = set(referenced_result.scalars().all())
            orphan_function_ids = old_function_ids - referenced_function_ids

            for function_id in orphan_function_ids:
                predicate_result = await self._db.execute(
                    select(Formula.predicate_id).where(Formula.func_id == function_id)
                )
                predicate_ids = set(predicate_result.scalars().all())
                await self._db.execute(
                    delete(Formula).where(Formula.func_id == function_id)
                )
                await self._db.flush()

                for predicate_id in predicate_ids:
                    is_referenced = await self._db.scalar(
                        select(
                            exists().where(Formula.predicate_id == predicate_id)
                        )
                    )
                    if not is_referenced:
                        predicate = await self._db.get(Predicat, predicate_id)
                        if predicate is not None:
                            await self._db.delete(predicate)

                function = await self._db.get(Funct, function_id)
                if function is not None:
                    await self._db.delete(function)

            await self._db.flush()

        for state_definition in data.process_states:
            function = Funct(
                name=f"{template_short_name}:{state_definition.state_id}"
            )
            self._db.add(function)
            await self._db.flush()

            process_state = ProcessState(
                type_process_id=type_process_id,
                state_id=state_definition.state_id,
                func_id=function.func_id,
                beginning_flag=state_definition.beginning_flag,
                ending_flag=state_definition.ending_flag,
            )
            self._db.add(process_state)
            await self._db.flush()

            self._db.add_all(
                RoleProcessState(
                    process_state_id=process_state.process_state_id,
                    role_id=role_id,
                )
                for role_id in state_definition.role_ids
            )
            self._db.add_all(
                DecisionProcessState(
                    process_state_id=process_state.process_state_id,
                    decision_id=decision_id,
                )
                for decision_id in state_definition.decision_ids
            )

            for transition in state_definition.transitions:
                for disjunction_number, conjunction in enumerate(
                    transition.disjunctions, start=1
                ):
                    for conjunction_number, condition in enumerate(
                        conjunction, start=1
                    ):
                        predicate = Predicat(
                            predicate_type=condition.predicate_type,
                            state_id=transition.target_state_id,
                            decision_id=transition.decision_id,
                            parameter_code=condition.parameter_code,
                            comparison_operator=condition.comparison_operator,
                            expected_value=condition.expected_value,
                        )
                        self._db.add(predicate)
                        await self._db.flush()
                        self._db.add(
                            Formula(
                                func_id=function.func_id,
                                num_dis=disjunction_number,
                                num_con=conjunction_number,
                                predicate_id=predicate.predicate_id,
                            )
                        )

        await self._db.flush()
        return await self.get(type_process_id)
