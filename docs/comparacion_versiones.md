# Comparación de versiones

## Resumen

La entrega de Benja es una aplicación de escritorio C# WinForms para Windows. El proyecto de este repositorio ya era una aplicación web Streamlit; es la base elegida para llegar a navegadores de escritorio y móviles sin conservar una ventana dependiente de Windows.

| Área | Aplicación de Benja (C#) | Aplicación web (Streamlit) |
|---|---|---|
| Interfaz y alcance | Escritorio Windows, HUD y gráfico integrado | Navegador, interfaz en español y diseño adaptable |
| Indicadores | VAN, TIR, TIRM, B/C, recupero simple y descontado | VAN y TIR; ahora también TIRM, B/C y ambos recuperos |
| Casos de ejemplo | 7 presets y demostración de dos tasas | 8 ejemplos académicos cargables, incluida la comparación de escala |
| Simulación | Variaciones de inversión, flujos y tasa | Simulador equivalente sin alterar el flujo base |
| Escenarios | Comparación y escenarios guardados localmente en JSON | Base, optimista, pesimista y personalizado con tabla/gráfico |
| Entrada y salida | Edición de flujos y exportación de informe | Edición e importación CSV; descarga CSV, PDF y gráfico HTML |
| Persistencia | Escenarios personalizados en archivo local | Los cambios de la sesión no se guardan como proyecto |
| Motor y pruebas | Motor dentro de un archivo C# de más de 1.100 líneas; 9 casos automatizados | Motor en módulos `core/` separados de Streamlit; 26 pruebas aprobadas |
| Dispositivos | Ventana de escritorio probada a 1380×860 | Vista web revisada a 390 px; falta verificar teléfonos físicos |

## Qué versión tiene más funciones

La aplicación de Benja tenía más indicadores complementarios y presets de demostración. La web ya tenía entrada CSV, descargas CSV/PDF/HTML, gráficos interactivos, escenarios editables y el motor separado. La web incorpora ahora TIRM, B/C, recuperación, ejemplos de Benja y simulación. Su ventaja de producto es que se abre en un navegador y puede adaptarse a pantallas móviles.

## Qué versión ofrece mayor confianza técnica

En esta revisión, las nueve pruebas de cálculo de Benja y los dos smoke tests gráficos pasaron cuando se ejecutaron con Windows PowerShell. Cubren TIR convencional, varias TIR, raíz repetida, ausencia de raíz, TIR negativa y simulación. No prueban entrada inválida ni el límite completo de las raíces.

El motor de Benja busca raíces en un intervalo acotado de (x=1/(1+r)), de (10^{-6}) a 1000, así que puede omitir raíces fuera de ese intervalo. Además, su rutina de pulido de Newton actualiza la tasa antes de calcular la diferencia de convergencia; por eso se detiene tras una sola corrección. La bisección previa resolvió los casos probados, pero conviene corregir y ampliar esos límites antes de usarlo como motor principal. Su interfaz acepta inversión inicial cero o negativa en el cambio de valores base, aunque incluye un ejemplo explícito de financiamiento.

La web valida inversión inicial estrictamente positiva y tasas mayores que −100 %, y decide con el VAN cuando hay TIR múltiples. Sus raíces polinómicas también pueden perder precisión con coeficientes mal condicionados o tasas extremas; esas limitaciones están documentadas. Las 26 pruebas actuales cubren las reglas del motor y las métricas añadidas.

## Decisión de migración

Conservar el motor Python por su separación de la interfaz, validaciones y pruebas; integrar en la web los indicadores útiles de Benja. Evitar copiar el motor C# sin cambios. La aplicación queda ejecutándose localmente en navegador; publicarla en Internet requiere elegir infraestructura y revisar autenticación, privacidad y despliegue. El repositorio no agrega servicios ni bases de datos externos.
