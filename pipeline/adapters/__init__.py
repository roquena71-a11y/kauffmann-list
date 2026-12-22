"""Registro de adaptadores: el campo "adapter" de sources/<x>.json elige uno de estos."""
from . import generic_tabular, lamparas, overpass, stones, wikidata_sparql

ADAPTERS = {
    "stones": stones.fetch,
    "wikidata_sparql": wikidata_sparql.fetch,
    "overpass": overpass.fetch,
    "generic_tabular": generic_tabular.fetch,
    "lamparas": lamparas.fetch,
}
