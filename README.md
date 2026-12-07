# Coffee Knowledge Base: OWL vs. Datalog

Knowledge Representation 2026 (VU Amsterdam), Group 19:
Andreea Miruna Ranete, Adrian Urdea, Miruna Manole.

We modelled specialty coffee (drinks, ingredients, beans and where they come from) twice: once as an OWL ontology and once as a Datalog program. Both use the same drinks, beans and regions, so we can compare their answers to our nine competency questions directly.

## What's in here

- `ontology/coffee.ttl`: our ontology. Open it in Protégé and start HermiT.
- `datalog/coffee.rls`: our Datalog program. Paste it into https://tools.iccl.inf.tu-dresden.de/nemo and press Run. Nemo only shows exported predicates, so we export everything we use in the report. The test drink `dairyVeganLatte` (CQ8) is in there on purpose and gives a `violation` fact.
- `tests/`: drinks and beans that should make the ontology inconsistent. Either add one to `coffee.ttl` in Protégé and start HermiT, or run `python tests/check_tests.py` to check all of them at once.
  - `espresso_and_latte.ttl`: a drink that is both an espresso and a latte
  - `vegan_latte_with_cow_milk.ttl`: a vegan latte with cow milk (CQ8)
  - `single_origin_and_blend.ttl`: a single-origin bean from two countries (CQ7)
  - `mocha_with_microfoam.ttl`: a mocha that HermiT also classifies as a latte
- `evaluation/incomplete_information.py`: our experiment for RQ2. It removes the same facts from both knowledge bases and compares what HermiT and Nemo answer. Run it from the main folder; add `random` to remove facts at random.
- `data/`: shared data.

For the Python scripts: `pip install owlready2 rdflib nmo-python` (HermiT also needs Java).

Pull before you start, commit and push when you stop. Protégé rewrites the whole file on save.
