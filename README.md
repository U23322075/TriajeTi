# TriajeTI

Sistema de priorización y análisis de incidencias de soporte TI aplicando programación **funcional**, **lógica** y **multiparadigma**.
Curso: Lenguajes de Programación
Equipo: 
Julio Gabriel Palacios Vives
Nicole Lisset Lopez Huamani
Juan Ramón Figueroa Rojas
Elizabeth Perez Ataypoma
Carlos Isaias Herrera Delgado
Daysi Galvez Perez


# Estructura

| `funcional/metricas.py` | Funcional | Funciones puras, inmutabilidad, map/filter/reduce, composición, orden superior |
| `logico/triaje.pl` | Lógico (Prolog) | Hechos, reglas, matriz ITIL impacto×urgencia, escalamiento, recursión, reincidencias |
| `multiparadigma/app.py` | Multiparadigma | OOP + funcional + lógico (llama a Prolog) + imperativo (CLI) |
| `data/tickets.json` | — | 12 tickets de ejemplo (datos simulados) |
| `tests/` | — | 10 pruebas unitarias |

# Requisitos
- Python 3.10+
- SWI-Prolog 

# Ejecución
```bash
python multiparadigma/app.py                 # reporte completo
python -m unittest discover -s tests -v      # pruebas
swipl -s logico/triaje.pl                    # consola Prolog: ?- prioridad(t001,P).
```

# Datos
Todos los tickets son simulados; no contienen información real de ninguna empresa.
