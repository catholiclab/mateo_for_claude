#!/usr/bin/env python3
"""Valida el plugin Claude Code de Mateo Finance antes de publicar.

Comprueba .claude-plugin/plugin.json, marketplace.json, .mcp.json, skills (SKILL.md),
iconos opcionales y que no haya secretos. Solo usa la biblioteca estándar.

  python3 scripts/validate.py            # errores => exit 1; avisos => exit 0
  python3 scripts/validate.py --strict   # los avisos también fallan

Límites alineados con la documentación de Anthropic (revisada 2026-12-15):
- Plugin manifest: https://code.claude.com/docs/en/plugins/manifest-reference
- Marketplace: https://code.claude.com/docs/en/plugins/marketplace-reference
- MCP (.mcp.json): https://code.claude.com/docs/en/mcp
- Envío de conectores: https://claude.com/docs/connectors/building/submission
"""
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_JSON = ROOT / ".claude-plugin" / "plugin.json"
MARKETPLACE_JSON = ROOT / ".claude-plugin" / "marketplace.json"
MCP_JSON = ROOT / ".mcp.json"
SKILLS = ROOT / "skills"
errors, warnings = [], []

MCP_URL = "https://app.mateofinance.com/mcp"
OAUTH_RESOURCE = "https://app.mateofinance.com/.well-known/oauth-protected-resource"


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        err(f"falta {path.relative_to(ROOT)}")
    except json.JSONDecodeError as e:
        err(f"{path.relative_to(ROOT)}: JSON inválido ({e})")
    return None


def https_url(value, label, maxlen=2048):
    if not isinstance(value, str) or not value.startswith("https://"):
        err(f"{label}: debe ser una URL https:// (valor: {value!r})")
    elif len(value) > maxlen:
        err(f"{label}: más de {maxlen} caracteres")
    elif "@" in value.split("/")[2]:
        err(f"{label}: no puede llevar credenciales")


def need_str(obj, key, label, maxlen=None, required=True):
    v = obj.get(key)
    if v is None or v == "":
        if required:
            err(f"{label}.{key} es obligatorio")
        return None
    if not isinstance(v, str):
        err(f"{label}.{key} debe ser texto")
        return None
    if maxlen and len(v) > maxlen:
        err(f"{label}.{key}: {len(v)} caracteres (máximo {maxlen})")
    return v


def png_size(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


PLUGIN_NAME_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")


def check_plugin_json():
    p = load(PLUGIN_JSON)
    if not p:
        return None
    name = p.get("name", "")
    if not PLUGIN_NAME_RE.fullmatch(name) or len(name) > 64:
        err(".claude-plugin/plugin.json: name debe ser kebab-case (letra/dígito inicial), máx. 64")
    if not re.fullmatch(r"\d+\.\d+\.\d+([-+][0-9A-Za-z.-]+)?", p.get("version", "")):
        err(".claude-plugin/plugin.json: version debe ser semver (por ejemplo 0.1.0)")
    need_str(p, "description", "plugin.json")
    if p.get("license") != "MIT":
        warn("plugin.json: se espera license MIT")
    author = p.get("author") or {}
    need_str(author, "name", "author", required=True)
    if author.get("url"):
        https_url(author["url"], "author.url")
    repo = p.get("repository")
    if isinstance(repo, str) and "mateo_for_claude" not in repo:
        warn(f"repository apunta fuera de mateo_for_claude: {repo}")
    mcp = p.get("mcpServers")
    if mcp is not None and mcp != "./.mcp.json":
        warn(f"plugin.json mcpServers debería ser './.mcp.json' (valor: {mcp!r})")
    if (ROOT / "commands").is_dir() or p.get("commands"):
        warn("plugin con commands/: para plugins nuevos Anthropic recomienda skills/")
    if (ROOT / "bin").is_dir():
        err("no debe existir bin/ (claude.ai rechaza plugins con bin/)")
    if (ROOT / "CLAUDE.md").is_file():
        warn("CLAUDE.md en la raíz: claude plugin validate avisa; usa skills para instrucciones")
    return p


def check_marketplace(plugin_name):
    m = load(MARKETPLACE_JSON)
    if not m:
        return
    need_str(m, "name", "marketplace.json")
    owner = m.get("owner") or {}
    need_str(owner, "name", "marketplace.owner")
    if not owner.get("email"):
        warn("marketplace.owner.email recomendado")
    plugins = m.get("plugins", [])
    if not plugins:
        err("marketplace.json: plugins[] vacío")
        return
    found = False
    for e in plugins:
        if e.get("name") != plugin_name:
            continue
        found = True
        src = e.get("source")
        if src != "./":
            err(f"marketplace.json: source debe ser './' (raíz del repo); valor: {src!r}")
        if not (ROOT / ".claude-plugin" / "plugin.json").is_file():
            err("marketplace.json: falta .claude-plugin/plugin.json en la raíz")
    if not found:
        err(f"marketplace.json: no lista el plugin {plugin_name}")


def check_mcp_json():
    m = load(MCP_JSON)
    if not m:
        return None
    servers = m.get("mcpServers", {})
    if len(servers) != 1:
        err(f".mcp.json: debe declarar exactamente 1 servidor MCP (hay {len(servers)})")
    for name, s in servers.items():
        L = f".mcp.json[{name}]"
        typ = s.get("type")
        if typ not in ("http", "streamable-http", "sse"):
            err(f"{L}: type debe ser http, streamable-http o sse (valor: {typ!r})")
        url = s.get("url")
        https_url(url, f"{L}.url")
        if url and url.rstrip("/") != MCP_URL:
            warn(f"{L}.url esperada {MCP_URL}")
        if s.get("headers"):
            err(f"{L}: no declares headers con secretos en el repo; usa OAuth")
        if s.get("command") or s.get("args"):
            err(f"{L}: servidor remoto no debe llevar command/args")
        if any(h in (url or "") for h in ("localhost", "127.0.0.1", "ngrok")):
            err(f"{L}: la URL no puede ser local ni de pruebas")
        oauth = s.get("oauth")
        if oauth is None:
            warn(f"{L}: sin bloque oauth; el servidor Mateo usa OAuth 2.1 (DCR)")
        elif oauth.get("clientSecret") or oauth.get("client_secret"):
            err(f"{L}.oauth: no incluyas clientSecret en el repositorio")
    return m


KNOWN_TOOLS = {
    "get_account_summary", "get_change_summary", "get_balances", "get_transactions",
    "get_pending_classification", "get_spending_summary", "get_upcoming_payments",
    "list_categories", "get_usage_guide", "get_account_profile", "create_category",
    "update_category", "classify_pending", "set_financial_goal", "trigger_sync",
    "get_onboarding_link",
}


def parse_front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


EXPECTED_SKILLS = {
    "mateo-account-briefing",
    "mateo-classify-movements",
    "mateo-finance-guide",
    "mateo-financial-goal",
    "mateo-proactive-updates",
}


def check_skills():
    if not SKILLS.is_dir():
        err("falta el directorio skills/")
        return []
    dirs = sorted(d.name for d in SKILLS.iterdir() if d.is_dir())
    missing = EXPECTED_SKILLS - set(dirs)
    extra = set(dirs) - EXPECTED_SKILLS
    for s in sorted(missing):
        err(f"falta skill {s}")
    for s in sorted(extra):
        warn(f"skill extra (no en el set de 5): {s}")
    for dname in dirs:
        d = SKILLS / dname
        f = d / "SKILL.md"
        L = f"skills/{dname}"
        if not f.is_file():
            err(f"{L}: falta SKILL.md")
            continue
        text = f.read_text(encoding="utf-8")
        fm = parse_front_matter(text)
        if fm is None:
            err(f"{L}/SKILL.md: falta el front matter YAML (--- ... ---)")
            continue
        if fm.get("name") != dname:
            err(f"{L}/SKILL.md: name ({fm.get('name')!r}) debe coincidir con la carpeta ({dname})")
        if not fm.get("description"):
            err(f"{L}/SKILL.md: falta description")
        elif len(fm["description"]) < 60:
            warn(f"{L}/SKILL.md: description muy corta; debe decir cuándo usarla")
        body = text.split("---\n", 2)[-1]
        if len(body.strip()) < 200:
            err(f"{L}/SKILL.md: cuerpo demasiado corto")
        for ref in re.findall(r"`(references/[A-Za-z0-9_./-]+)`", text):
            guide_ref = SKILLS / "mateo-finance-guide" / ref
            if not (d / ref).is_file() and not guide_ref.is_file():
                err(f"{L}/SKILL.md: referencia a archivo inexistente {ref}")
        for t in re.findall(r"`([a-z]+(?:_[a-z]+)+)`", text):
            if t.split("_")[0] in ("get", "set", "list", "create", "update", "classify", "trigger") and t not in KNOWN_TOOLS:
                warn(f"{L}/SKILL.md: herramienta desconocida {t}")
    return dirs


def check_docs():
    for rel in ("README.md", "PRIVACY.md", "SUPPORT.md", "LICENSE", "docs/SUBMISSION.md"):
        if not (ROOT / rel).is_file():
            err(f"falta {rel}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if MCP_URL not in readme:
        err("README.md debe mencionar la URL del MCP remoto")
    if "app.mateofinance.com/mcp" not in readme and MCP_URL not in readme:
        err("README.md debe explicar cómo agregar el conector en Claude.ai / Desktop")
    sub = (ROOT / "docs/SUBMISSION.md").read_text(encoding="utf-8")
    for token in ("readOnlyHint", "destructiveHint", "oauth-protected-resource"):
        if token not in sub:
            warn(f"docs/SUBMISSION.md debería mencionar {token}")


def check_assets():
    assets = ROOT / "assets"
    if not assets.is_dir():
        warn("sin assets/ (icono opcional para el directorio de conectores)")
        return
    if (assets / ".placeholder").exists():
        warn("iconos PLACEHOLDER (assets/.placeholder): reemplazar antes del envío al directorio")
    for name in ("icon.png", "logo.png"):
        p = assets / name
        if p.is_file() and p.suffix.lower() == ".png":
            size = png_size(p)
            if size:
                w, h = size
                if w != h:
                    err(f"assets/{name}: debe ser cuadrado ({w}x{h})")


SECRET_PATTERNS = [
    r"sk-[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}", r"ghp_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{30,}",
    r"xox[abp]-[A-Za-z0-9-]{10,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"whsec_[A-Za-z0-9+/=]{20,}",
    r"(?i)bearer\s+[A-Za-z0-9._-]{25,}", r"(?i)(client_secret|api[_-]?key|password)\s*[:=]\s*['\"][^'\"]{8,}",
]


def check_secrets():
    skip_dirs = {".git", "release", "__pycache__"}
    for f in ROOT.rglob("*"):
        if not f.is_file() or any(part in skip_dirs for part in f.relative_to(ROOT).parts):
            continue
        if f.suffix.lower() in (".png", ".jpg", ".zip") or f.name == "validate.py":
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat in SECRET_PATTERNS:
            if re.search(pat, text):
                err(f"posible secreto en {f.relative_to(ROOT)} (patrón {pat[:20]}...)")


def main():
    strict = "--strict" in sys.argv
    p = check_plugin_json()
    check_mcp_json()
    skills = check_skills()
    if p:
        check_marketplace(p.get("name"))
    check_docs()
    check_assets()
    check_secrets()
    for w in warnings:
        print("AVISO:", w)
    for e in errors:
        print("ERROR:", e)
    print(f"skills: {', '.join(skills)}")
    print(f"metadatos OAuth recurso (verificar en servidor): {OAUTH_RESOURCE}")
    print(f"resultado: {len(errors)} errores, {len(warnings)} avisos")
    if errors or (strict and warnings):
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()