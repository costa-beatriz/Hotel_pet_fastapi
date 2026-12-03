from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel, EmailStr, Field
from database import executar_sql

router = APIRouter(tags=["Tutores"])

class TutorCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    telefone: str = Field(min_length=8, max_length=20)
    email: EmailStr

class TutorUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=100)
    telefone: str | None = Field(default=None, min_length=8, max_length=20)
    email: EmailStr | None = None

def representar_tutor(tutor):
    return {
        "id": tutor["id"],
        "nome": tutor["nome"],
        "telefone": tutor["telefone"],
        "email": tutor["email"],
    }

@router.get("/tutores")
def listartutores():
    sql = "SELECT id, nome, telefone, email FROM tutores ORDER BY id"
    tutores = executar_sql(sql)

    return {
        "dados": [representar_tutor(tutor) for tutor in tutores],
        "sintaxesql": {"sql": sql, "parametros": []},
    }

@router.get("/tutores/{tutor_id}")
def consultartutor(tutor_id: int = Path(gt=0)):
    sql = "SELECT * FROM tutores WHERE id = %s"
    parametros = (tutor_id,)
    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")
    
    return {
        "dados": representar_tutor(tutores[0]),
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }

@router.post("/tutores", status_code=201)
def criartutor(tutor: TutorCreate):
    sql = "INSERT INTO tutores (nome, telefone, email) VALUES (%s, %s, %s)"
    parametros = (tutor.nome, tutor.telefone, tutor.email)
    novo_id = executar_sql(sql, parametros, retornar_id=True)
    
    return {
        "mensagem": "Tutor cadastrado com sucesso!",
        "id": novo_id,
        "dados": tutor.model_dump()
    }

@router.put("/tutores/{tutor_id}")
def atualizatutor(tutor_id: int, tutor: TutorUpdate):
    sql_check = "SELECT * FROM tutores WHERE id = %s"
    if not executar_sql(sql_check, (tutor_id,)):
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    campos = []
    parametros = []
    
    if tutor.nome is not None:
        campos.append("nome = %s")
        parametros.append(tutor.nome)
    if tutor.telefone is not None:
        campos.append("telefone = %s")
        parametros.append(tutor.telefone)
    if tutor.email is not None:
        campos.append("email = %s")
        parametros.append(tutor.email)
        
    if not campos:
        raise HTTPException(status_code=400, detail="Nenhum campo para atualizar.")
        
    parametros.append(tutor_id)
    sql = f"UPDATE tutores SET {', '.join(campos)} WHERE id = %s"
    
    executar_sql(sql, tuple(parametros))
    return {"mensagem": "Tutor atualizado com sucesso!"}

@router.delete("/tutores/{tutor_id}")
def excluitutor(tutor_id: int):
    sql_check = "SELECT * FROM tutores WHERE id = %s"
    if not executar_sql(sql_check, (tutor_id,)):
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    sql = "DELETE FROM tutores WHERE id = %s"
    executar_sql(sql, (tutor_id,))
    return {"mensagem": "Tutor excluído com sucesso!"}