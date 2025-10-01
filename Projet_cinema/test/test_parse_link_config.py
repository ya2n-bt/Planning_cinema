import pytest
from cinim.classifieur import parse_link_config
import pandas as pd

def test_parse_link_config():
    assert parse_link_config("") == {}
    assert parse_link_config("  ") == {}
    assert parse_link_config(pd.NA) == {}

    assert parse_link_config("A:5") == {"A": 5}
    assert parse_link_config("a:5") == {"A": 5}
    assert parse_link_config("A:5,B:10") == {"A": 5, "B": 10}
    assert parse_link_config("A:5, B: 10 , C:0") == {"A": 5, "B": 10, "C": 0}

    assert parse_link_config("A:5, B:notanint, C:7") == {"A": 5, "C": 7}
    assert parse_link_config("X:3,Y:2,Z") == {"X": 3, "Y": 2}
