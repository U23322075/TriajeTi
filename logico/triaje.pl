% TriajeTI - Base de conocimiento (paradigma logico) - SWI-Prolog / SWISH
% Prioridad ITIL = matriz Impacto x Urgencia. Regla -> consulta -> respuesta.

:- dynamic ticket/6.   % ticket(Id, Area, Categoria, Sintoma, Usuarios, Servicio)

% ---- Hechos: servicios criticos y dependencias entre servicios ----
servicio_critico(erp).
servicio_critico(red).
servicio_critico(vpn).

depende(erp, red).
depende(correo, red).
depende(vpn, red).
depende(impresion, red).

% ---- Impacto (reglas con alternativas = backtracking) ----
impacto(Id, alto)  :- ticket(Id,_,_,_,U,S), ( U >= 10 ; servicio_critico(S), U >= 5 ), !.
impacto(Id, medio) :- ticket(Id,_,_,_,U,_), U >= 3, !.
impacto(_,  bajo).

% ---- Urgencia segun sintoma ----
urgencia(Id, alta)  :- ticket(Id,_,_,sin_servicio,_,_), !.
urgencia(Id, media) :- ticket(Id,_,_,intermitente,_,_), !.
urgencia(_,  baja).

% ---- Matriz ITIL: matriz(Impacto, Urgencia, Prioridad) ----
matriz(alto,  alta,  p1).
matriz(alto,  media, p2).
matriz(alto,  baja,  p3).
matriz(medio, alta,  p2).
matriz(medio, media, p3).
matriz(medio, baja,  p4).
matriz(bajo,  alta,  p3).
matriz(bajo,  media, p4).
matriz(bajo,  baja,  p4).

% ticket/6 enlaza Id primero: asi los cortes (!) no fijan el primer ticket cuando Id llega sin valor
prioridad(Id, P) :- ticket(Id,_,_,_,_,_), impacto(Id, I), urgencia(Id, U), matriz(I, U, P).

% ---- SLA de resolucion en horas ----
sla_horas(p1, 2).
sla_horas(p2, 4).
sla_horas(p3, 8).
sla_horas(p4, 24).

% ---- Escalamiento ----
escalar(Id, Nivel) :-
    prioridad(Id, P),
    (   P == p1 -> Nivel = nivel3_y_jefatura
    ;   P == p2 -> Nivel = nivel2
    ;   Nivel = nivel1
    ).

% ---- Falla en cascada (recursion): un servicio esta afectado si falla o depende de uno afectado ----
afectado(S, S).
afectado(S, Causa) :- depende(S, D), afectado(D, Causa).

% ---- Reincidencia -> gestion de problemas (ITIL): 3 o mas tickets misma area+categoria ----
reincidente(Area, Cat, N) :-
    setof(A-C, I^Si^U^Sv^ticket(I,A,C,Si,U,Sv), Pares),
    member(Area-Cat, Pares),
    findall(I, ticket(I,Area,Cat,_,_,_), Ids),
    length(Ids, N),
    N >= 3.

% ---- Diagnostico guiado (base de conocimiento) ----
diagnostico(red,       sin_servicio, 'Revisar switch/enlace y gateway; confirmar si cae el ERP/VPN asociado').
diagnostico(red,       lento,        'Medir ancho de banda y buscar trafico anomalo').
diagnostico(impresora, sin_servicio, 'Reiniciar cola de impresion y verificar toner/atasco').
diagnostico(impresora, lento,        'Actualizar driver y revisar cola').
diagnostico(vpn,       intermitente, 'Revisar licencias/sesiones del concentrador VPN').
diagnostico(vpn,       sin_servicio, 'Verificar certificado y estado del concentrador VPN').
diagnostico(correo,    intermitente, 'Revisar cuota de buzon y estado del servicio de correo').
diagnostico(erp,       sin_servicio, 'Validar base de datos y servicio de aplicacion del ERP').
diagnostico(acceso,    sin_servicio, 'Reiniciar clave y revisar bloqueo de cuenta').

accion(Id, Texto) :-
    ticket(Id,_,Cat,Sin,_,_),
    (   diagnostico(Cat, Sin, T0) -> Texto = T0
    ;   Texto = 'Sin regla especifica: derivar a analista para diagnostico manual'
    ).

% ---- Datos de ejemplo (alineados con data/tickets.json) ----
ticket(t001, comercial,   red,       sin_servicio,  25, erp).
ticket(t002, repuestos,   impresora, lento,          1, impresion).
ticket(t003, comercial,   correo,    intermitente,   6, correo).
ticket(t004, finanzas,    erp,       sin_servicio,  12, erp).
ticket(t005, repuestos,   impresora, sin_servicio,   2, impresion).
ticket(t006, operaciones, vpn,       intermitente,   8, vpn).
ticket(t007, comercial,   red,       lento,         10, red).
ticket(t008, repuestos,   impresora, sin_servicio,   1, impresion).
ticket(t009, finanzas,    acceso,    sin_servicio,   1, erp).
ticket(t010, operaciones, vpn,       sin_servicio,  15, vpn).
ticket(t011, repuestos,   impresora, lento,          1, impresion).
ticket(t012, comercial,   correo,    lento,          3, correo).

% Consultas de ejemplo (SWISH):
% ?- prioridad(t001, P).            P = p1
% ?- escalar(t004, N).
% ?- findall(Id, prioridad(Id,p1), L).
% ?- reincidente(A, C, N).          repuestos-impresora (4)
% ?- afectado(erp, Causa).          erp, red
