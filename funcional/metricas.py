"TriajeTI - Paradigma funcional: funciones puras, inmutabilidad, map/filter/reduce, composicion."
import json
from dataclasses import dataclass
from datetime import datetime
from functools import reduce, partial
from collections import Counter

FMT = "%Y-%m-%dT%H:%M"

@dataclass(frozen=True)          # inmutable: un ticket nunca se modifica
class Ticket:
    id: str; area: str; categoria: str; sintoma: str
    usuarios: int; servicio: str; abierto: str; cerrado: str | None

def cargar(ruta: str) -> tuple:
    with open(ruta, encoding="utf-8") as f:
        return tuple(Ticket(**t) for t in json.load(f))

def horas(t: Ticket) -> float | None:
    if t.cerrado is None:
        return None
    d = datetime.strptime(t.cerrado, FMT) - datetime.strptime(t.abierto, FMT)
    return round(d.total_seconds() / 3600, 2)

def cerrado(t: Ticket) -> bool:
    return t.cerrado is not None

def cumple_sla(t: Ticket, prioridad_de, sla_de) -> bool:
    """prioridad_de y sla_de son funciones recibidas como parametro (orden superior)."""
    return horas(t) <= sla_de(prioridad_de(t))

def promedio(xs) -> float:
    xs = tuple(xs)
    return round(sum(xs) / len(xs), 2) if xs else 0.0

def componer(*fs):
    """componer(f, g, h)(x) = f(g(h(x)))"""
    return lambda x: reduce(lambda acc, f: f(acc), reversed(fs), x)

def por_area(tickets, area):
    return tuple(filter(lambda t: t.area == area, tickets))

def tiempo_promedio_por_area(tickets) -> dict:
    areas = sorted({t.area for t in tickets})
    return {a: promedio(map(horas, filter(cerrado, por_area(tickets, a)))) for a in areas}

def top_categorias(tickets, n=3):
    return Counter(map(lambda t: t.categoria, tickets)).most_common(n)

def tasa_sla(tickets, prioridad_de, sla_de) -> float:
    cerrados = tuple(filter(cerrado, tickets))
    ok = tuple(filter(partial(cumple_sla, prioridad_de=prioridad_de, sla_de=sla_de), cerrados))
    return round(100 * len(ok) / len(cerrados), 1) if cerrados else 0.0

def usuarios_afectados(tickets) -> int:
    return reduce(lambda acc, t: acc + t.usuarios, tickets, 0)
