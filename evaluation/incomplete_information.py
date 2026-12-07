"""RQ2: how missing facts change the answers of HermiT (OWL) and Nemo (Datalog).

Run from the repository root:
    pip install owlready2 rdflib nmo-python
    python evaluation/incomplete_information.py          # single removals
    python evaluation/incomplete_information.py random   # random removals, 50 runs per rate
"""
import contextlib, io, random, re, sys, tempfile
from pathlib import Path

import rdflib
from rdflib.namespace import OWL, RDF
from owlready2 import World, sync_reasoner
from nmo_python import NemoEngine, load_string

ROOT = Path(__file__).resolve().parent.parent
C = rdflib.Namespace("http://www.example.org/coffee#")
ONTOLOGY = rdflib.Graph().parse(ROOT / "ontology" / "coffee.ttl")
PROGRAM = (ROOT / "datalog" / "coffee.rls").read_text()

OWL_CLASSES = ["VeganDrink", "NonVeganDrink", "CaffeineFreeDrink", "SingleOriginBean", "BlendBean"]
DL_PREDICATES = ["veganDrink", "nonVeganDrink", "caffeineFree", "singleOrigin", "blend"]
CQ8_TEST_DRINK = "dairyVeganLatte"  # only in the Datalog program


def owl_answers(graph):
    """Classify with HermiT and return the instances of each class."""
    path = tempfile.mktemp(suffix=".owl")
    graph.serialize(path, format="xml")
    world = World()
    onto = world.get_ontology("file://" + path).load()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        with onto:
            sync_reasoner(world, infer_property_values=False, debug=0)
    return {c: {i.name for i in onto[c].instances()} for c in OWL_CLASSES}


def datalog_answers(program):
    """Run Nemo and return the drinks or beans in each predicate."""
    engine = NemoEngine(load_string(program))
    engine.reason()
    return {p: {str(r[0]).strip("<>") for r in engine.result(p)} - {CQ8_TEST_DRINK}
            for p in DL_PREDICATES}


def remove_facts(facts):
    """Remove the same (subject, property, object) facts from both knowledge bases."""
    graph, program = rdflib.Graph() + ONTOLOGY, PROGRAM
    for s, p, o in facts:
        graph.remove((C[s], C[p], C[o]))
        pattern = re.compile(r"^%s\(%s, %s\) \.\n" % (p, s, o), re.M)
        assert pattern.search(program), (s, p, o)
        program = pattern.sub("", program)
    return graph, program


def single_removals():
    cases = {
        "nothing removed": [],
        "cow milk of dairyLatte": [("dairyLatte", "hasMilk", "cowMilk1")],
        "Ethiopia of houseBlend": [("houseBlend", "hasOriginCountry", "Ethiopia")],
    }
    for name, facts in cases.items():
        graph, program = remove_facts(facts)
        owl, dl = owl_answers(graph), datalog_answers(program)
        print("==", name)
        for c, p in zip(OWL_CLASSES, DL_PREDICATES):
            print("  %-17s OWL %s | Datalog %s" % (c, sorted(owl[c]), sorted(dl[p])))
    # Closure axioms only exist in OWL, so only the ontology changes.
    for individual in ["oatLatteComplete", "eveningAmericano", "kenyaAABeans"]:
        graph = rdflib.Graph() + ONTOLOGY
        for o in list(graph.objects(C[individual], RDF.type)):
            if isinstance(o, rdflib.BNode):
                graph.remove((C[individual], RDF.type, o))
        owl = owl_answers(graph)
        print("== no closure on", individual, {c: sorted(owl[c]) for c in OWL_CLASSES})


def random_removals(runs=50):
    facts = sorted(tuple(str(x).split("#")[1] for x in (s, p, o)) for s, p, o in ONTOLOGY
                   if p in (C.hasMilk, C.hasIngredient, C.hasBean) and isinstance(o, rdflib.URIRef))
    full = owl_answers(ONTOLOGY)
    non_vegan = full["NonVeganDrink"]
    classified = full["VeganDrink"] | full["NonVeganDrink"]
    print(len(facts), "ingredient and bean facts; non-vegan drinks:", sorted(non_vegan))
    random.seed(7)
    for rate in [0.1, 0.2, 0.3, 0.5]:
        dl_wrong, owl_lost, owl_wrong = [], [], 0
        for _ in range(runs):
            graph, program = remove_facts(random.sample(facts, round(rate * len(facts))))
            owl, dl = owl_answers(graph), datalog_answers(program)
            dl_wrong.append(len(dl["veganDrink"] & non_vegan))
            owl_lost.append(len(classified - (owl["VeganDrink"] | owl["NonVeganDrink"])))
            owl_wrong += len(owl["VeganDrink"] & non_vegan)
        print("%2.0f%% removed: Datalog wrong in %d of %d runs, OWL wrong in %d, "
              "Datalog errors = OWL unclassified in %d runs"
              % (rate * 100, sum(x > 0 for x in dl_wrong), runs, owl_wrong,
                 sum(x == y for x, y in zip(dl_wrong, owl_lost))))


if __name__ == "__main__":
    random_removals() if sys.argv[1:] == ["random"] else single_removals()
