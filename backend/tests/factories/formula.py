import factory

from app.models.formula import Formula


class FormulaFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = Formula


    func = factory.SubFactory("tests.factories.funct.FunctFactory")
    num_dis = factory.Sequence(lambda n: n)
    num_con = factory.Sequence(lambda n: n + 1)
    predicate = factory.SubFactory("tests.factories.predicat.PredicatFactory")
