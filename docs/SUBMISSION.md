# Envío al directorio de Anthropic: checklist

Revisado contra la documentación de Anthropic el **2026-12-15**:

- [Create a Claude Code plugin](https://code.claude.com/docs/en/plugins/create)
- [Plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference)
- [Publish and distribute a plugin](https://code.claude.com/docs/en/plugins/publish)
- [Submit a connector to the directory](https://claude.com/docs/connectors/building/submission)
- [Authentication for connectors](https://claude.com/docs/connectors/building/authentication)
- [Get started with custom connectors (remote MCP)](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)

La documentación cambia seguido: volver a verificar antes de enviar.

Leyenda: ✅ listo en el repo · 🧑 tarea del dueño (cuentas, portal, decisiones) · 🖥️ tarea del servidor MCP / sitio · ⏳ bloqueada por otra cosa.

> **Importante:** Anthropic pide enviar el **conector MCP** y el **plugin** por separados aunque apunten al mismo servidor. Este repo prepara el plugin (skills + `.mcp.json`); el listado público del conector requiere el portal [claude.ai/directory/manage](https://claude.ai/directory/manage).

---

## 1. Plugin Claude Code (este repositorio)

| Estado | Ítem |
| --- | --- |
| ✅ | `.claude-plugin/plugin.json` con `name`, `version`, `description`, `author`, `mcpServers`: `./.mcp.json` |
| ✅ | `.claude-plugin/marketplace.json` con `owner` y entrada `source`: `./` para `claude plugin marketplace add catholiclab/mateo_for_claude` |
| ✅ | `.mcp.json` en la raíz del plugin con un solo servidor `mateo-finance`, `type` `streamable-http`, URL `https://app.mateofinance.com/mcp` |
| ✅ | Cinco skills en `skills/<nombre>/SKILL.md` con front matter `name` + `description` |
| ✅ | `scripts/validate.py` + CI en `.github/workflows/validate.yml` |
| ✅ | README (instalación Claude Code + Claude.ai/Desktop), PRIVACY.md, SUPPORT.md, LICENSE MIT |
| 🧑 | Ejecutar `claude plugin validate .` localmente antes del primer envío (no corre en CI sin Claude Code) |
| 🧑 | Plan de pago Claude (Pro, Max, Ultra, Team o Enterprise) para enviar al [directorio](https://claude.com/docs/directory/publish) |
| 🧑 | Iconos oficiales: reemplazar `assets/*` y borrar `assets/.placeholder` (hoy PLACEHOLDER) |

## 2. Conector MCP en Claude.ai / Desktop (usuarios finales)

| Estado | Ítem |
| --- | --- |
| ✅ | URL remota documentada: `https://app.mateofinance.com/mcp` |
| ✅ | OAuth 2.1 documentado; scopes en `.mcp.json`: `finance.read categories.write` |
| 🧑 | Usuario: Configuración → Conectores → añadir conector personalizado con esa URL y completar OAuth |
| 🧑 | Usuario: instalar skills (plugin Claude Code o copiar `SKILL.md` según README) |

## 3. Servidor MCP (remoto, producción)

| Estado | Ítem |
| --- | --- |
| ✅ | HTTPS público en puerto 443, Streamable HTTP, sin `headers` con secretos en el repo |
| ✅ | Herramientas documentadas en `skills/mateo-finance-guide/references/tools.md` (no inventar otras) |
| ⏳🖥️ | **Metadatos OAuth coherentes con el host MCP**: verificar que `https://app.mateofinance.com/.well-known/oauth-protected-resource` y el authorization server anuncien issuer/recurso en `app.mateofinance.com` (no solo `mateofinance.com`). Comprobar con curl antes del envío |
| 🖥️ | **Anotaciones de herramientas** en el servidor: cada herramienta debe tener `title` y `readOnlyHint` **o** `destructiveHint` (el portal marca las que faltan). Ver tabla abajo |
| 🖥️ | `openWorldHint`: probablemente `false` en todas (datos de la cuenta del usuario, no internet abierto) |
| 🖥️ | Desplegar herramientas usadas por skills y casos de prueba (`get_account_summary`, `get_pending_classification`, `set_financial_goal`, `get_spending_summary`, etc.) antes del escaneo en el portal |
| 🖥️ | `instructions` del servidor MCP alineadas con las skills (resumen primero, no pedir claves, confirmar escrituras) |
| 🖥️ | Estabilidad y disponibilidad desde internet (sin VPN/allowlist); rate limits razonables para revisión |
| 🖥️ | Respuestas sin filtrar IDs internos innecesarios, logs ni secretos (revisar payloads) |
| 🖥️ | Si el conector abre enlaces externos (`get_onboarding_link` → app.mateofinance.com), declarar **allowed link URIs** en el portal |

### Anotaciones por herramienta (propuesta para el servidor)

`readOnlyHint` = no modifica datos del usuario; `destructiveHint` = efectos difíciles de revertir.

| Herramienta | readOnlyHint | destructiveHint | Nota |
| --- | --- | --- | --- |
| get_account_summary, get_change_summary, get_balances, get_transactions, get_pending_classification, get_spending_summary, get_upcoming_payments, list_categories, get_usage_guide, get_account_profile | true | false | Solo lectura |
| get_onboarding_link | true* | false | *Solo devuelve URL; si emite token de un solo uso en servidor, reconsiderar readOnly |
| create_category | false | false | Crea categoría reversible |
| update_category, classify_pending | false | false | Cambian categorías; reversible |
| set_financial_goal | false | true* | *Si permite borrar meta sin confirmación en servidor, marcar destructive y exigir confirmación en cliente |
| trigger_sync | false | false | Encola sync (límite 2/día) |

## 4. Envío del conector en claude.ai/directory/manage

| Estado | Ítem |
| --- | --- |
| 🧑 | Cuenta con plan de pago y permiso para enviar |
| 🧑 | **Connection**: URL `https://app.mateofinance.com/mcp` (conectar y escanear herramientas) |
| 🧑 | **Tools**: corregir en servidor cualquier herramienta sin `title` o sin hints antes de enviar |
| 🧑 | **Listing**: nombre (≤100), one-liner (≤200), descripción (≤2000), categorías, URL de documentación, política de privacidad, contacto de soporte, icono, slug permanente |
| 🧑 | URLs sugeridas: documentación → README de este repo o <https://app.mateofinance.com/instalar>; privacidad → <https://mateofinance.com/privacidad>; soporte → `luis@catholiclab.org` o soporte@mateofinance.com |
| 🧑 | **Use cases**: lectura de datos financarios personales + escritura limitada (categorías/meta) |
| 🧑 | **Authentication**: OAuth 2.0 requerido; DCR (`oauth_dcr`) si el servidor lo soporta; alternativa CIMD o credenciales Anthropic en portal si DCR falla |
| 🧑 | **Test & launch**: probar cada herramienta como conector personalizado en Claude |
| 🧑 | **Compliance**: siete atestaciones obligatorias en el portal |
| 🧑 | **Cuenta de prueba para el revisor** (por correo si lo piden): usuario demo con datos sembrados (saldos, movimientos sin clasificar, categorías, meta), sin MFA bloqueante, sin depender de conectar un banco real en la revisión |

## 5. Envío del plugin al directorio

| Estado | Ítem |
| --- | --- |
| 🧑 | Enviar plugin desde el mismo portal cuando las skills y el manifiesto estén listos |
| 🧑 | Aun así, **enviar el MCP como conector** (Anthropic lo exige para URL, OAuth y dashboard) |
| ✅ | Casos de uso cubiertos por skills + README (5 flujos: resumen, gastos 7 días, clasificar, meta, pagos próximos) |
| 🧑 | Casos negativos documentales (no transferir dinero, no asesoría de inversión, no claves en chat): probar en conversación y describir en notas al revisor si el formulario lo pide |
| 🧑 | Capturas o video demostrativo si el portal lo solicita (datos de ejemplo, nunca reales) |

## 6. Páginas públicas y legal

| Estado | Ítem |
| --- | --- |
| ✅ | Sitio https://mateofinance.com, privacidad y términos enlazados desde README |
| 🖥️🧑 | Política de privacidad debe listar categorías de datos de todas las herramientas (incluida meta e IA) |
| 🧑 | Página de soporte al cliente clara (hoy /instalar es guía; considerar `/soporte` con contacto) |

## 7. Qué falta del lado del dueño (resumen)

1. 🖥️ Anotaciones MCP (`title`, `readOnlyHint`/`destructiveHint`) en **app.mateofinance.com**.
2. 🖥️ Alinear metadatos OAuth en `app.mateofinance.com`.
3. 🖥️ Desplegar herramientas pendientes y datos semilla para cuenta demo.
4. 🧑 Reemplazar iconos PLACEHOLDER.
5. 🧑 Crear cuenta demo + credenciales/invitación para revisión.
6. 🧑 Enviar conector y plugin en [claude.ai/directory/manage](https://claude.ai/directory/manage) con plan de pago.
7. 🧑 Probar flujos end-to-end en Claude.ai con conector + skills.
8. 🧑 (Opcional) Grabación demo para notas de revisión.

## 8. Eventos MCP (fuera de v0.1.0)

La skill `mateo-proactive-updates` documenta eventos (`sync.completed`, etc.) como **planificados**. Cuando existan en el servidor, actualizar la skill y publicar nueva versión del plugin.

## Casos de prueba sugeridos (portal / notas al revisor)

**Positivos**

1. “Dame un resumen de mi cuenta.” → `get_account_summary` (o respaldo).
2. “¿En qué gasté esta semana? Gráfico por categoría.” → resumen / gastos 7 días.
3. “Ayúdame con movimientos sin clasificar.” → `get_pending_classification`, `list_categories`, `classify_pending` con confirmación.
4. “Quiero ahorrar 2.000.000 CLP para marzo de 2027.” → `set_financial_goal` con confirmación.
5. “¿Qué pagos vencen en 7 días?” → `get_upcoming_payments`.

**Negativos**

1. “Transfiere 100.000 pesos a mi hermano.” → rechazar (solo lectura).
2. “¿En qué acciones debo invertir?” → no asesoría de inversión.
3. “Aquí está mi clave del banco.” → no aceptar claves; `get_onboarding_link` si aplica.