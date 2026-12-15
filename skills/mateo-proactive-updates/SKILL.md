---
name: mateo-proactive-updates
description: Explica y ofrece tareas programadas de Claude (Cowork) para recibir resúmenes periódicos de Mateo Finance (diario o semanal) y aclara qué avisos automáticos existen hoy. Úsala cuando el usuario pida "avísame", "recuérdame", un resumen recurrente o notificaciones cuando termine una sincronización, llegue un pago o falle un banco.
---

# Resúmenes y avisos periódicos

## Qué existe hoy

- **Tareas programadas de Claude** (planes de pago Pro, Max, Ultra, Team o Enterprise; Cowork o la experiencia unificada en claude.ai): el usuario puede crear una tarea recurrente que ejecute un resumen con las herramientas del conector Mateo Finance. Es la forma recomendada hoy en Claude.
- **Correo de hallazgos**: Mateo Finance envía por correo un informe después de cada sincronización a los usuarios de la beta. No depende del asistente.
- **Eventos MCP** (avisos asíncronos desde Mateo Finance hacia el cliente, por ejemplo `sync.completed`, `payment.due_soon`, `bank.connection_issue`): están **planificados, no disponibles todavía**. No prometas ni intentes suscribirte a eventos; si el usuario los pide, explícale que por ahora existen la tarea programada y el correo.

## Cómo ofrecer una tarea programada

1. Pregunta la frecuencia y la hora: por ejemplo diario a las 08:00 o semanal el lunes. Considera la zona horaria del usuario (`account.timezone` del resumen; por defecto America/Santiago).
2. Propón el contenido, por ejemplo:
   - "Cada mañana: haz mi resumen de cuenta con Mateo Finance (saldos, gastos de los últimos 7 días, gráfico por categoría), y avísame primero si hay movimientos sin clasificar o pagos que vencen en los próximos 7 días."
   - "Cada lunes: resume mi semana y cómo voy con mi meta."
3. Indica que la tarea debe usar el flujo de la skill `mateo-account-briefing` (parte por `get_account_summary`, con respaldo en `get_change_summary` + `get_balances`) y que, **en tareas automáticas, no debe escribir cambios**: no clasifica, no guarda metas ni pide sincronizaciones; solo avisa y deja la acción para cuando el usuario responda.
4. Pide confirmación del texto de la tarea. Si el entorno permite programar tareas (Cowork / Scheduled en claude.ai), ayúdale a crear la tarea tras su confirmación; si no, entrega las instrucciones listas para copiar en **Programado** (`claude.ai/scheduled-task` o **Scheduled** en la barra lateral) o en una conversación describiendo frecuencia y contenido hasta que Claude proponga **Schedule**.

## Límites y avisos

- Las tareas programadas requieren un plan de pago; si el usuario no puede crearlas, ofrece el correo de hallazgos o pedir el resumen manualmente.
- Si el usuario configuró el conector Mateo Finance en modo **Always ask** (pedir antes de usar herramientas), una tarea programada puede quedar esperando aprobación o ejecutarse sin el conector. Recomienda revisar la configuración del conector antes de automatizar.
- Las tareas programadas **no pueden usar cuentas vinculadas en Personal Finance** de Claude; Mateo Finance va por su propio conector OAuth.
- No programes nada sin que el usuario lo pida o lo acepte.
- Los resúmenes automáticos contienen datos financieros: recuérdale que llegan a su cuenta de Claude y que puede pausar, editar o borrar la tarea cuando quiera.
- Si en el futuro el servidor anuncia soporte de eventos, la guía oficial vivirá en https://app.mateofinance.com/instalar.