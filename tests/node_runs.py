"""A node's run over the files a fixture put at its places of today, as the node's run writes
them: each output but a store goes into the run's key folder, where its record states it (design
decision 1 of key-outputs-by-their-inputs)."""

import shutil

from filmkit.graph import places, records, runs
from filmkit.production import Edition


def ran_over(*named):
    """Record a run of each node, by its name and edition, that writes the files standing at its
    places of today."""
    for name, code in named:
        with runs.run(code, name):
            node = runs.table()[name]
            with places.today():
                today = node.outputs(code and Edition(code))
            for output, place in today.items():
                source = records.file_of(place)
                target = places.resolve(source)
                if output not in node.stores and source.exists() and not target.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(source, target)
