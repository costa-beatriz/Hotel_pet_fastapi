from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, Field
from database import executar_sql

router = APIRouter(tags=["Pets"])

class PetCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=50)
    especie: str = Field(min_length=2, max_length=50)
    raca: str | None = Field(default=None, max_length=50)
    porte: str | None = Field(default=None, max_length=20)
    tutor_id: int = Field(gt=0)

class PetUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=1, max_length=50)
    especie: str | None = Field(default=None, min_length=2, max_length=50)
    raca: str | None = Field(default=None, max_length=50)
    porte: str | None = Field(default=None, max_length=20)
    tutor_id: int | None = Field(default=None, gt=0)

def representar_pet(pet):
    return {
        "id": pet["id"],
        "nome": pet["nome"],
        "especie": pet["especie"],
        "raca": pet["raca"],
        "porte": pet["porte"],
        "tutor_id": pet["tutor_id"],
    }

@router.get("/pets")
def listarpets(
    especie: str | None = Query(default=None, min_length=1, max_length=50)
):
    sql = "SELECT id, nome, especie, raca, porte, tutor_id FROM pets"
    parametros = ()

    if especie is not None:
        sql += " WHERE especie = %s"
        parametros = (especie,)

    sql += " ORDER BY id"
    pets = executar_sql(sql, parametros)

    return {
        "dados": [representar_pet(pet) for pet in pets],
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }

@router.get("/pets/{pet_id}")
def consultarpet(pet_id: int = Path(gt=0)):
    sql = "SELECT * FROM pets WHERE id = %s"
    parametros = (pet_id,)
    pets = executar_sql(sql, parametros)

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado.")
    
    return {
        "dados": representar_pet(pets[0]),
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }

@router.post("/pets", status_code=201)
def criarpet(pet: PetCreate):
    sql_tutor = "SELECT * FROM tutores WHERE id = %s"
    if not executar_sql(sql_tutor, (pet.tutor_id,)):
        raise HTTPException(status_code=400, detail="Tutor informado não existe.")

    sql = "INSERT INTO pets (nome, especie, raca, porte, tutor_id) VALUES (%s, %s, %s, %s, %s)"
    parametros = (pet.nome, pet.especie, pet.raca, pet.porte, pet.tutor_id)
    novo_id = executar_sql(sql, parametros, retornar_id=True)

    return {
        "mensagem": "Pet cadastrado com sucesso!",
        "id": novo_id,
        "dados": pet.model_dump()
    }

@router.put("/pets/{pet_id}")
def atualizapet(pet_id: int, pet: PetUpdate):
    sql_check = "SELECT * FROM pets WHERE id = %s"
    if not executar_sql(sql_check, (pet_id,)):
        raise HTTPException(status_code=404, detail="Pet não encontrado.")

    campos = []
    parametros = []

    if pet.nome is not None:
        campos.append("nome = %s")
        parametros.append(pet.nome)
    if pet.especie is not None:
        campos.append("especie = %s")
        parametros.append(pet.especie)
    if pet.raca is not None:
        campos.append("raca = %s")
        parametros.append(pet.raca)
    if pet.porte is not None:
        campos.append("porte = %s")
        parametros.append(pet.porte)
    if pet.tutor_id is not None:
        if not executar_sql("SELECT * FROM tutores WHERE id = %s", (pet.tutor_id,)):
            raise HTTPException(status_code=400, detail="Novo tutor informado não existe.")
        campos.append("tutor_id = %s")
        parametros.append(pet.tutor_id)

    if not campos:
        raise HTTPException(status_code=400, detail="Nenhum campo para atualizar.")

    parametros.append(pet_id)
    sql = f"UPDATE pets SET {', '.join(campos)} WHERE id = %s"

    executar_sql(sql, tuple(parametros))
    return {"mensagem": "Pet atualizado com sucesso!"}

@router.delete("/pets/{pet_id}")
def excluipet(pet_id: int):
    sql_check = "SELECT * FROM pets WHERE id = %s"
    if not executar_sql(sql_check, (pet_id,)):
        raise HTTPException(status_code=404, detail="Pet não encontrado.")

    sql = "DELETE FROM pets WHERE id = %s"
    executar_sql(sql, (pet_id,))
    return {"mensagem": "Pet excluído com sucesso!"}