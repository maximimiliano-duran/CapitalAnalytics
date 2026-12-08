# Fundamentos financieros

## VAN

\[ VAN(r)=\sum_{t=0}^n FC_t(1+r)^{-t},\quad FC_0=-I_0 \\]

VAN positivo crea valor presente según la tasa mínima exigida. La tolerancia numérica es 1e-8 multiplicada por una escala basada en flujos.

## TIR y multiplicidad

Cada r > −1 que hace VAN(r)=0 es una TIR admisible. Con x=1/(1+r), la ecuación se convierte en un polinomio. Flujos con varios cambios de signo pueden producir más de una TIR. La comprobación por sustitución y el análisis de derivadas rescatan soluciones repetidas, aunque precisión finita y condicionamiento limitan la certeza numérica.

## Decisión

Se prioriza VAN evaluado a la tasa y periodicidad ingresadas cuando la TIR es ambigua o no existe. Todas las conclusiones dependen de los supuestos suministrados.

## Indicadores complementarios

La TIRM se calcula con la tasa ingresada como tasa de financiamiento de egresos y reinversión de ingresos. La razón beneficio/costo es el valor presente de flujos positivos dividido por el valor presente absoluto de los flujos negativos. La recuperación simple y descontada se interpola entre períodos y sólo se presenta si el saldo recuperado se mantiene no negativo hasta el horizonte. Son indicadores de apoyo: no reemplazan el criterio del VAN.
