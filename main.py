from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from rotas_tutores import router as router_tutores
from rotas_pets import router as router_pets
from database import executar_sql

app = FastAPI(title="API de Hotel Pet — Desenvolvimento Web II")

@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )

@app.get("/")
def raiz():
    return {"mensagem": "API do Hotel Pet rodando com sucesso! Acesse /docs para ver a documentação."}

@app.get("/teste-conexao")
def testar_conexao():
    resultado = executar_sql("SELECT DATABASE() as banco, COUNT(*) as total_tutores FROM tutores")
    return {"status": "Conectado com sucesso!", "detalhes": resultado}

app.include_router(router_tutores)
app.include_router(router_pets)