TOKENS_DEMO = {
    "Bearer admin123": "admin",
    "Bearer editor123": "editor"
}


def obtener_rol(authorization):
    return TOKENS_DEMO.get(authorization.strip(), "")