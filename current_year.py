import datetime
import decimal
import pathlib

import pydantic

_HERE = pathlib.Path(__file__).resolve().parent


class _ForbidExtra(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(
        extra="forbid", validate_by_name=True, validate_by_alias=True
    )


class DivisionWinLoss(_ForbidExtra):
    division: str
    record: str


class WeighIn(_ForbidExtra):
    event_date: datetime.date
    weight: decimal.Decimal | None


class WeightClassEntry(_ForbidExtra):
    name: str
    club_name: str
    ikwf_age: int
    sectional: str
    projected_weight: decimal.Decimal
    weigh_ins: list[WeighIn]
    primary: bool
    win: int
    loss: int
    age_below_division: bool
    weight_threshold: int
    winloss_by_division: list[DivisionWinLoss]
    record_weighted_score: decimal.Decimal
    previous_year_result: str | None


class WeightClass(_ForbidExtra):
    weight: int
    primary_count: int
    primary_bar_width: decimal.Decimal
    eligible_count: int
    athletes: list[WeightClassEntry]


class WeightClassSummary(_ForbidExtra):
    division: str
    division_slug: str
    weight_classes: list[WeightClass]


class _WeightClassSummaries(pydantic.RootModel[list[WeightClassSummary]]):
    pass


def load_weight_classes_for_site() -> list[WeightClassSummary]:
    filename = _HERE / "raw-data" / "2027" / "classes-for-site.json"
    with open(filename, "rb") as file_obj:
        as_json = file_obj.read()

    validated = _WeightClassSummaries.model_validate_json(as_json)
    return validated.root
