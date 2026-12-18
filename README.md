# mateo_for_claude

Plugin de **Mateo Finance** para **Claude Code**, **Claude.ai** y **Claude Desktop**: instala las **skills** y la configuración del **conector MCP** remoto de Mateo Finance, para que el asistente del usuario revise sus finanzas personales en Chile.

> Estado: v0.1.0, listo para preparar el envío al directorio de conectores de Anthropic. Beta cerrada por invitación. Ver [docs/SUBMISSION.md](docs/SUBMISSION.md).

## Qué es

[Mateo Finance](https://mateofinance.com) es un servicio de finanzas personales “AI-first”: el usuario conecta sus bancos (acceso **solo lectura**) y usa su propio asistente de IA. Este repositorio contiene el plugin Claude que empaqueta:

- **Conector MCP remoto** en `https://app.mateofinance.com/mcp` (Streamable HTTP, OAuth 2.1 con registro dinámico de clientes; metadatos del recurso en `https://app.mateofinance.com/.well-known/oauth-protected-resource`).
- **5 skills** en español de Chile:

| Skill | Para qué |
| --- | --- |
| `mateo-finance-guide` | Onboarding: qué se puede hacer y cómo están ordenados los datos |
| `mateo-account-briefing` | **Siempre primero**: contexto de la cuenta, saldos, gastos de 7 días y gráfico por categoría |
| `mateo-classify-movements` | Prioridad uno: clasificar movimientos sin categoría con el usuario |
| `mateo-financial-goal` | Pedir y guardar la meta de dinero del usuario |
| `mateo-proactive-updates` | Resúmenes periódicos con tareas programadas de Claude |

## Qué puedo preguntar (ejemplos para copiar y pegar)

Mateo es **solo lectura e informativo**: resume **tus** saldos y movimientos, no mueve plata, no paga cuentas y **no** recomienda inversiones ni créditos. Los gastos e ingresos “reales” excluyen traspasos entre tus cuentas y giros de línea.

Guía completa en la skill `mateo-finance-guide`: [`skills/mateo-finance-guide/references/que-puedo-preguntar.md`](skills/mateo-finance-guide/references/que-puedo-preguntar.md).

| Caso de uso | Ejemplo (copia y pega) |
| --- | --- |
| Resumen del mes e ingreso real | `¿Cuánto llevo de ingreso real y de gastos este mes en CLP, sin contar traspasos entre mis cuentas ni giros de línea?` |
| Gastos por categoría y comercios | `Muéstrame en qué gasté este mes por categoría y compáralo con el mes pasado.` |
| Tarjetas de crédito | `¿Cuánto debo en mis tarjetas hoy y cuánto cupo me queda, por tarjeta y moneda?` |
| Presupuesto y próximos pagos | `¿Qué pagos vencen en los próximos 7 días?` |
| Movimientos y alertas | `Busca cobros duplicados o muy parecidos en los últimos 30 días y muéstrame suscripciones recurrentes.` |

## Instalación

### Claude Code (plugin + MCP)

1. Añade el marketplace del repositorio (una vez):

   ```bash
   claude plugin marketplace add catholiclab/mateo_for_claude
   ```

   También puedes usar la URL del repositorio o un clon local, según [Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace).

2. Instala el plugin:

   ```bash
   claude plugin install mateo-finance@mateo-finance
   ```

   Dentro de una sesión: `/plugin marketplace add catholiclab/mateo_for_claude` y luego instalar `mateo-finance`.

3. Autoriza el servidor MCP `mateo-finance` cuando Claude lo pida (OAuth en el navegador).

4. Valida localmente (opcional, requiere [Claude Code](https://code.claude.com/docs/en/plugins/create)):

   ```bash
   claude plugin validate .
   ```

### Claude.ai y Claude Desktop (conector personalizado + skills)

Las skills del repositorio **no se sincronizan solas** desde el directorio público hasta que publiques el plugin; mientras tanto:

1. **Conector MCP**
   - Abre **Configuración** → **Conectores** (o **Integrations** / **Custom connectors**, según la versión).
   - **Añadir conector personalizado** / **Add custom connector**.
   - URL del servidor: `https://app.mateofinance.com/mcp`
   - Completa el inicio de sesión OAuth cuando Claude lo solicite (Dynamic Client Registration si el servidor lo soporta).

   Guía paso a paso (todos los asistentes): <https://app.mateofinance.com/instalar>

2. **Skills**
   - Opción A (Claude Code): instala el plugin como arriba; las skills viven en `skills/` del repo.
   - Opción B (manual): en Claude.ai, sube o crea skills a partir de cada `skills/<nombre>/SKILL.md` (formato Agent Skills con front matter `name` y `description`). Mantén las referencias de `mateo-finance-guide/references/` accesibles si el producto lo permite, o incorpora el contenido esencial en el cuerpo de la skill.

3. Prueba con un prompt como: *“Dame mi resumen de cuentas con Mateo Finance.”* o cualquiera de la tabla [Qué puedo preguntar](#qué-puedo-preguntar-ejemplos-para-copiar-y-pegar).

Mateo Finance está en **beta cerrada**: se necesita invitación para crear cuenta.

## Qué datos expone

Tras autorizar OAuth (alcances `finance.read` y `categories.write`), el asistente puede leer saldos, movimientos, pagos próximos, categorías, reportes de sincronización y análisis de IA. Puede escribir categorías (clasificar, crear categorías) y, cuando el servidor lo habilite, la meta financiera. **Nunca** mueve dinero ni pide claves bancarias en el chat. Detalle en [PRIVACY.md](PRIVACY.md) y en <https://mateofinance.com/privacidad>.

## Desarrollo

```bash
python3 scripts/validate.py          # valida manifiesto, marketplace, .mcp.json, skills, docs
python3 scripts/validate.py --strict # falla también con avisos (pre-envío)
python3 scripts/make_placeholder_icons.py  # iconos provisorios (reemplazar antes del directorio)
```

Estructura:

```
.claude-plugin/
  plugin.json          manifiesto del plugin Claude Code
  marketplace.json     marketplace para `claude plugin marketplace add`
.mcp.json              servidor MCP remoto (Streamable HTTP + OAuth scopes)
skills/<skill>/SKILL.md (+ mateo-finance-guide/references/)
assets/                iconos para listado (PLACEHOLDER)
docs/SUBMISSION.md     checklist del directorio de conectores y plugin
scripts/validate.py
.github/workflows/validate.yml
```

Licencia: [MIT](LICENSE). Soporte plugin: <luis@catholiclab.org> ([SUPPORT.md](SUPPORT.md)).

## English

**Mateo Finance for Claude** bundles five Spanish (Chile) skills and remote MCP config for [Mateo Finance](https://mateofinance.com). Install via Claude Code marketplace `catholiclab/mateo_for_claude`, or add custom connector URL `https://app.mateofinance.com/mcp` in Claude.ai/Desktop and upload the skills. Read-only bank access, OAuth, closed beta. Submission checklist: [docs/SUBMISSION.md](docs/SUBMISSION.md).