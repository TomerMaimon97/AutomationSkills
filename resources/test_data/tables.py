"""Tables for testing how CSV files are read."""

from resources.messages import Failure
from resources.types.table import TableRow

HEADER = "name,amount,is_rental,tags,answer\n"
GOOD_TABLE = (
    HEADER + '"Pliers, large",3,true,new;sale,"{""status"": 404}"\n'
    "<empty>,,,,\n"
    'NA,-1,false,007,"""5"""\n'
)
GOOD_ROWS = (
    TableRow(
        name="Pliers, large",
        amount=3,
        is_rental=True,
        tags=("new", "sale"),
        answer={"status": 404},
    ),
    TableRow(name="", amount=None),
    TableRow(name="NA", amount=-1, tags=("007",), answer="5"),
)

# Each table has one mistake, with the start of the message that names it.
BAD_TABLES = {
    "no file content": ("", ""),
    "no rows": (HEADER, Failure.TABLE_EMPTY),
    "misspelled column": ("nam,amount,is_rental,tags,answer\na,1,,,\n", "expected the columns"),
    "missing column": ("name,amount,is_rental,tags\na,1,,\n", "expected the columns"),
    "repeated column": (HEADER.replace("tags", "name") + "a,1,,,\n", "expected the columns"),
    "one cell too many": (HEADER + "Pliers, large,1,,,\n", Failure.TABLE_CELLS),
    "one cell too many later": (HEADER + "a,1,,,\nPliers, large,1,,,\n", ""),
    "required cell left out": (HEADER + "a\n,1\n", "row 2: name"),
    "wrong value": (HEADER + "a,1,,,\nb,two,,,\n", "row 2: amount"),
    "blank name": (HEADER + ",1,,,\n", "row 1: name"),
    "broken JSON": (HEADER + "a,1,,,{\n", "row 1: answer"),
}
