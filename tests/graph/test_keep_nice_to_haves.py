"""Red tests for the graph keep nice-to-haves (Finding 25)."""

import filmkit.repository as repository
from filmkit.graph import keep, nodes, records


def test_retiring_a_table_that_dropped_an_edition_leaves_that_edition_s_records_in_the_list(
    table,
):
    # Finding 25: retired() walked only the codes the table still holds, so the records of an
    # edition the film's declaration deleted were never entered and stood until the code came
    # back to the table; retirement must walk every edition's folder that stands.
    deleted = records.place("assemble", "zh")
    repository.write(deleted, {"node": deleted.stem})
    dropped = nodes.load(table.nodes.values(), ("en",))
    assert deleted in keep.retired(dropped)
    assert records.place("assemble", "en") not in keep.retired(dropped)
