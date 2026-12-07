from fastapi import FastAPI, Body, Path, Query, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse, FILEResponse
from fastapi.security import HTTPBearer
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware

from user_jwt import createToken, validateToken
from bd.database import Session, engine, Base
from models.movie import Movie as ModelMovie

app = FastAPI(
    title='Aprendiendo FastApi',
    description='Una api en los primeros pasos',
    version='0.0.1'
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Crea las tablas en SQLite automáticamente al iniciar
Base.metadata.create_all(bind=engine)

# Clase para proteger rutas con Token
class BearerJWT(HTTPBearer):
    async def __call__(self, request: Request):
        auth = await super().__call__(request)
        data = validateToken(auth.credentials)
        if data['email'] != 'briandevita16@gmail.com':
            raise HTTPException(status_code=403, detail='Credenciales incorrectas')

# Esquemas de Pydantic
class User(BaseModel):
    email: str
    password: str

class Movie(BaseModel):
    id: Optional[int] = None
    title: str = Field(default='Titulo de la pelicula', min_length=5, max_length=60)
    overview: str = Field(default='Descripcion de la pelicula', min_length=15, max_length=100)
    year: int = Field(default=2023)
    rating: float = Field(ge=1, le=10)
    category: str = Field(min_length=3, max_length=15, default='Aqui va la categoria')

# --- RUTAS DE INICIO Y AUTENTICACIÓN ---

@app.get("/", tags=['inicio'])
def read_root():
    return FILEResponse("frontend/index.html")

@app.post('/login', tags=['authentication'])
def login(user: User):
    if user.email == 'briandevita16@gmail.com' and user.password == '123':
        token: str = createToken(user.dict())
        return JSONResponse(content=token)
    raise HTTPException(status_code=401, detail='Credenciales inválidas')

# --- RUTAS DE PELÍCULAS (CRUD CON BASE DE DATOS) ---

# 1. OBTENER TODAS LAS PELÍCULAS (Protegida con JWT)
@app.get('/movies', tags=['Movies'], dependencies=[Depends(BearerJWT())])
def get_movies():
    db = Session()
    data = db.query(ModelMovie).all()
    return JSONResponse(content=jsonable_encoder(data))

# 2. OBTENER UNA PELÍCULA POR ID
@app.get('/movies/{id}', tags=['Movies'], status_code=200)
def get_movie(id: int = Path(ge=1, le=100)):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        return JSONResponse(status_code=404, content={'message': 'Recurso no encontrado'})
    return JSONResponse(status_code=200, content=jsonable_encoder(data))

# 3. OBTENER PELÍCULAS POR CATEGORÍA (Query parameter)
@app.get('/movies/', tags=['Movies'])
def get_movies_by_category(category: str = Query(min_length=3, max_length=15)):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.category == category).all()
    return JSONResponse(status_code=200, content=jsonable_encoder(data))

# 4. CREAR UNA NUEVA PELÍCULA
@app.post('/movies', tags=['Movies'], status_code=201)
def create_movie(movie: Movie):
    db = Session()
    newMovie = ModelMovie(**movie.dict())
    db.add(newMovie)
    db.commit()
    return JSONResponse(status_code=201, content={'message': 'Se ha cargado una nueva pelicula'})

# 5. ACTUALIZAR UNA PELÍCULA (TAREA)
@app.put('/movies/{id}', tags=['Movies'], status_code=200)
def update_movie(id: int, movie: Movie):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        return JSONResponse(status_code=404, content={'message': 'No se encontró la película'})
    
    data.title = movie.title
    data.overview = movie.overview
    data.year = movie.year
    data.rating = movie.rating
    data.category = movie.category
    db.commit()
    return JSONResponse(status_code=200, content={'message': 'Se ha modificado la película'})

# 6. ELIMINAR UNA PELÍCULA (TAREA)
@app.delete('/movies/{id}', tags=['Movies'], status_code=200)
def delete_movie(id: int):
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        return JSONResponse(status_code=404, content={'message': 'No se encontró la película'})
    
    db.delete(data)
    db.commit()
    return JSONResponse(status_code=200, content={'message': 'Se ha eliminado la película'})