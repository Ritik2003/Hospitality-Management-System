from enum import Enum


class SortField(str, Enum):
    height = "height"
    weight = "weight"
    bmi = "bmi"
    age = "age"


class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"
