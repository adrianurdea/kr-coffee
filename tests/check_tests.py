"""Add each test file to the ontology, run HermiT and check that the result is inconsistent.

Run from the repository root (HermiT needs Java):
    pip install owlready2 rdflib
    python tests/check_tests.py
"""
import contextlib, io, tempfile
from pathlib import Path

import rdflib
from owlready2 import OwlReadyInconsistentOntologyError, World, sync_reasoner

ROOT = Path(__file__).resolve().parent.parent
ONTOLOGY = ROOT / "ontology" / "coffee.ttl"


def is_consistent(*files):
    graph = rdflib.Graph()
    for f in files:
        graph.parse(f, format="turtle")
    path = tempfile.mktemp(suffix=".owl")
    graph.serialize(path, format="xml")
    world = World()
    onto = world.get_ontology("file://" + path).load()
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            with onto:
                sync_reasoner(world, debug=0)
        return True
    except OwlReadyInconsistentOntologyError:
        return False


print("%-32s %s" % ("coffee.ttl alone", "consistent" if is_consistent(ONTOLOGY) else "INCONSISTENT (should be consistent!)"))
for test in sorted((ROOT / "tests").glob("*.ttl")):
    ok = not is_consistent(ONTOLOGY, test)
    print("%-32s %s" % (test.name, "inconsistent, as expected" if ok else "CONSISTENT (test failed!)"))
