"TriajeTI - Multiparadigma: OOP (clases) + funcional (pipeline) + logico (Prolog via swipl) + imperativo (CLI)."
import json, os, subprocess, sys
from dataclasses import dataclass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "funcional"))
import metricas as fn 

RAIZ = os.path.join(os.path.dirname(__file__), "..")
PL = os.path.join(RAIZ, "logico", "triaje.pl")
DATOS = os.path.join(RAIZ, "data", "tickets.json")
SLA = {"p1": 2, "p2": 4, "p3": 8, "p4": 24}


class MotorLogico:
    """OOP: encapsula la comunicacion con el motor Prolog (adaptador)."""
    def __init__(self, archivo: str = PL):
        self.archivo = archivo

    def consultar(self, objetivo: str) -> str:
        r = subprocess.run(
            ["swipl", "-q", "-s", self.archivo, "-g", objetivo, "-t", "halt"],
            capture_output=True, text=True, timeout=20)
        if r.returncode != 0 and not r.stdout:
            raise RuntimeError(r.stderr.strip() or "Fallo al consultar Prolog")
        return r.stdout.strip()

    def prioridad(self, id_: str) -> str:
        return self.consultar(f"prioridad({id_.lower()},P), write(P)")

    def escalamiento(self, id_: str) -> str:
        return self.consultar(f"escalar({id_.lower()},N), write(N)")

    def accion(self, id_: str) -> str:
        return self.consultar(f"accion({id_.lower()},A), write(A)")

    def reincidencias(self) -> list:
        salida = self.consultar("forall(reincidente(A,C,N), (write(A-C-N), nl))")
        return [l for l in salida.splitlines() if l]

    def cascada(self, servicio: str) -> list:
        salida = self.consultar(f"findall(C, afectado({servicio},C), L), write(L)")
        return salida.strip("[]").split(",") if salida else []


@dataclass
class Triaje:
    """OOP: resultado de procesar un ticket."""
    ticket: fn.Ticket
    prioridad: str
    escalamiento: str
    accion: str


class GestorTriaje:
    def __init__(self, motor: MotorLogico):
        self.motor = motor
        self.tickets = fn.cargar(DATOS)

    def triar(self, t: fn.Ticket) -> Triaje:
        return Triaje(t, self.motor.prioridad(t.id), self.motor.escalamiento(t.id), self.motor.accion(t.id))

    def reporte(self):
        resultados = list(map(self.triar, self.tickets))         
        prio = {r.ticket.id: r.prioridad for r in resultados}
        return resultados, {
            "tiempo_promedio_h_por_area": fn.tiempo_promedio_por_area(self.tickets),
            "top_categorias": fn.top_categorias(self.tickets),
            "cumplimiento_sla_%": fn.tasa_sla(self.tickets, lambda t: prio[t.id], lambda p: SLA[p]),
            "usuarios_afectados": fn.usuarios_afectados(self.tickets),
            "reincidencias": self.motor.reincidencias(),
            "cascada_erp": self.motor.cascada("erp"),
        }


def main():                                   
    gestor = GestorTriaje(MotorLogico())
    resultados, resumen = gestor.reporte()
    print(f"{'ID':5} {'Area':12} {'Categoria':10} {'Prio':4} {'Escalamiento':18} Accion sugerida")
    for r in sorted(resultados, key=lambda x: x.prioridad):
        t = r.ticket
        print(f"{t.id:5} {t.area:12} {t.categoria:10} {r.prioridad:4} {r.escalamiento:18} {r.accion}")
    print("\n== Indicadores ==")
    print(json.dumps(resumen, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
