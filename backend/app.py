"""LogixPay-API - API REST de Liquidacion y Trazabilidad de Carga (FinLogix Austral SpA).

Las credenciales NUNCA viven en el codigo: se inyectan como variables de
entorno en tiempo de ejecucion desde AWS Secrets Manager.
"""
import hmac
import logging
import os
import time

import jwt
from flask import Flask, jsonify, request

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("logixpay")

app = Flask(__name__)

JWT_SECRET = os.environ["JWT_SECRET"]          # falla rapido si no esta inyectado
ADMIN_USER = os.environ["ADMIN_USER"]
ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]
TOKEN_TTL_SECONDS = int(os.environ.get("TOKEN_TTL_SECONDS", "900"))

LIQUIDACIONES = [
    {"id": "LQ-1001", "guia": "GDE-558201", "transportista": "Transportes Araucania Ltda.", "monto_clp": 1850000, "estado": "PAGADA"},
    {"id": "LQ-1002", "guia": "GDE-558244", "transportista": "Carga Sur SpA", "monto_clp": 920500, "estado": "AUTORIZADA"},
    {"id": "LQ-1003", "guia": "GDE-558310", "transportista": "Logistica Biobio SA", "monto_clp": 2410000, "estado": "PENDIENTE_VALIDACION"},
]


@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Cache-Control"] = "no-store"
    return resp


@app.get("/health")
def health():
    return jsonify(status="ok", service="logixpay-api"), 200


@app.post("/api/v1/auth/login")
def login():
    body = request.get_json(silent=True) or {}
    user = str(body.get("username", ""))
    password = str(body.get("password", ""))
    ok_user = hmac.compare_digest(user, ADMIN_USER)
    ok_pass = hmac.compare_digest(password, ADMIN_PASSWORD)
    if not (ok_user and ok_pass):
        log.warning("login fallido user=%s ip=%s", user[:32], request.remote_addr)
        return jsonify(error="credenciales invalidas"), 401
    now = int(time.time())
    token = jwt.encode({"sub": user, "iat": now, "exp": now + TOKEN_TTL_SECONDS}, JWT_SECRET, algorithm="HS256")
    log.info("login exitoso user=%s", user)
    return jsonify(access_token=token, token_type="Bearer", expires_in=TOKEN_TTL_SECONDS), 200


@app.get("/api/v1/liquidaciones")
def liquidaciones():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return jsonify(error="token requerido"), 401
    try:
        claims = jwt.decode(auth[7:], JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return jsonify(error="token invalido o expirado"), 401
    log.info("consulta liquidaciones sub=%s", claims.get("sub"))
    return jsonify(data=LIQUIDACIONES, total=len(LIQUIDACIONES)), 200
