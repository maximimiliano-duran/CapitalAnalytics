# Plan y resultados de pruebas

Ejecución efectuada en Windows con Python 3.11: `python -m pytest -q`. Resultado observado el 7 de diciembre de 2026: **30 passed** (0 fallidas), incluidos los cuatro casos nuevos de normalización empresarial. También se ejecutó `python -m compileall -q app.py core components services` sin errores. La aplicación Streamlit permanece abierta localmente en `http://127.0.0.1:8502/` para revisión. La vista se responde por HTTP; la revisión funcional del flujo nuevo se cubre con pruebas unitarias del normalizador.

| ID | Escenario y datos/pasos | Resultado esperado | Resultado obtenido |
|---|---|---|---|
| CP-001 | VAN `[-100,120]`, r=10 % | Positivo | Aprobado por `test_van_positivo` |
| CP-002 | VAN `[-100,90]`, r=10 % | Negativo | Aprobado por `test_van_negativo` |
| CP-003 | VAN `[-100,110]`, r=10 % | Cero dentro de tolerancia | Aprobado por `test_van_cero` |
| CP-004 | `[-100,110]` | Una TIR de 10 % | Aprobado por `test_tir_convencional` |
| CP-005 | `[-100,230,-132]` | Dos TIR: 10 % y 20 % | Aprobado por `test_dos_tir` |
| CP-006 | ` [100,10]` | Sin raíz admisible | Aprobado por `test_sin_tir_admisible` |
| CP-007 | `[-100,90]` | TIR negativa de −10 % | Aprobado por `test_tir_negativa` |
| CP-008 | Inversión inicial cero | Error de validación | Aprobado por `test_inversion_invalida` |
| CP-009 | Tasa igual a −100 % | Error de validación | Aprobado por `test_tasa_menor_igual_menos_cien` |
| CP-010 | Nombre vacío, flujo NaN y periodicidad inválida | Errores de validación | Aprobado por `test_campos_invalidos` |
| CP-011 | Flujos `[0,0]` | Caso degenerado | Aprobado por `test_ceros_degenerado` |
| CP-012 | Aplicar optimista a ingresos positivos | VAN mejora frente a base | Aprobado por `test_optimista_mejora_van` |
| CP-013 | Aplicar pesimista a ingresos positivos | VAN empeora frente a base | Aprobado por `test_pesimista_reduce_van` |
| CP-014 | Prueba obligatoria con dos TIR | Recomendar con advertencia y priorizar VAN | Aprobado por `test_discrepancia_multiples_tir` |
| CP-015 | Personalizar y reconstruir flujo original | Datos base se pueden restaurar | Aprobado por `test_personalizacion_y_restauracion_base` |
| CP-016 | `[-100,200,-100]` | TIR repetida en 0 %, sin cambio de signo de VAN | Aprobado por `test_raiz_repetida_sin_cambio_signo` |
| CP-017 | Sustituir cada raíz de la prueba obligatoria en VAN | Residuo bajo 1e-6 | Aprobado por `test_verificar_van_en_raices` |
| CP-018 | Entrada válida con unidad mensual; incoherencia en periodicidad | Rechazar opciones distintas de mensual/anual | Aprobado por `test_consistencia_periodicidad` y `test_campos_invalidos` |
| CP-019 | VAN negativo y VAN positivo con TIR múltiples | Rechazar y aceptar según VAN | Aprobado por `test_recomendacion_rechazar` y `test_discrepancia_multiples_tir` |
| CP-020 | TIRM y razón B/C en `[-100,60,60]`, r=10 % | Valores por valor presente/futuro | Aprobado por `test_metricas_con_recuperacion_total` |
| CP-021 | Recuperación temporal que vuelve a saldo negativo | No reportar recupero final y advertir | Aprobado por `test_recuperacion_temporal_que_vuelve_a_negativo_se_descarta` |
| CP-022 | Flujos sólo negativos | No inventar TIRM ni recuperación | Aprobado por `test_metricas_sin_ingresos_o_egresos_no_inventa_ratios` |
| CP-023 | Variar inversión y flujos futuros | Simulación proporcional sin mutar datos | Aprobado por `test_simulacion_varia_inversion_y_todos_los_flujos_futuros` |
| CP-024 | Variación no finita | Rechazar entrada inválida | Aprobado por `test_simulacion_rechaza_entradas_no_finitas` |
| CP-025 | Tabla de flujo descontado | Acumulado nominal y descontado coinciden con VAN | Aprobado por `test_tabla_incluye_acumulado_nominal_y_descontado` |
| CP-026 | Sugerencia de columnas con alias conocidos | Detectar equivalencias normalizadas exactas | Aprobado por `test_sugerencias_normalizan_acentos_y_espacios` |
| CP-027 | Monto chileno `1.234,50`, gasto y fuente original | Normalizar signo y conservar trazabilidad | Aprobado por `test_normaliza_formato_chileno_y_preserva_trazabilidad` |
| CP-028 | Fecha/monto inválido y registro repetido | Informar filas y excluirlas del resumen | Aprobado por `test_invalidas_y_duplicadas_se_marcan_y_no_se_resumen` |
| CP-029 | Tipo no reconocido y monto de gasto | Señalar ambigüedad, sin incluir tipo desconocido | Aprobado por `test_tipo_gasto_define_signo_y_tipo_no_reconocido_se_alerta` |

Para comparar el trabajo de Benja también se ejecutó `run_tests.ps1` con Windows PowerShell en su carpeta: **9 aprobadas, 0 fallidas**, junto con renderizado de formulario y arranque/cierre de ventana a 1380×860. Su script requiere Windows PowerShell/.NET Framework; al invocarlo desde PowerShell 7 falló al compilar por referencias de WinForms, antes de iniciar sus casos. La revisión móvil de Streamlit fue manual y confirma disposición vertical de controles y desplazamiento de pestañas; no equivale a una prueba en teléfonos físicos.
