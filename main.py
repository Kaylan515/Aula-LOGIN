from fastapi import FastAPI, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db, Usuario

#Rodar o código:
#python -m uvicorn main:app --reload

app = FastAPI(title="Sistema de Login")

templates = Jinja2Templates(directory="templates")

# Sistema SSR
# Rotas (GET, POST)
@app.get("/cadastro")
def tela_cadastro(request: Request):
    return templates.TemplateResponse(
        request,
        "cadastro.html",
        {"request": request}
    )

@app.get("/login")
def tela_login(request: Request):
    return templates.TemplateResponse(
        request,
        "login.html",
        {"request": request}
    )

# Rota para cadastrar - criar usuário
@app.post("/cadastro")
def cadastrar_usuario(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db)
):
    user_existente = db.query(Usuario).filter_by(email=email).first()

    if user_existente:
        return templates.TemplateResponse(
            request,
            "cadastro.html",
            { "request": request, "erro": "Email já cadastrado" }
        )
    novo_usuario = Usuario(email=email, senha=senha)
    db.add(novo_usuario)
    db.commit()

    return RedirectResponse(url="/login", status_code=303)

# Rota fazer login
@app.post("/login")
def fazer_login(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db)
):
    #Verificar usuario
    user_exitente = db.query(Usuario).filter(Usuario.email == email).filter(Usuario.senha == senha).first()

    if user_exitente is None:
        return templates.TemplateResponse(
            request,
            "login.html",
            { "request": request, "erro": "Email ou senha inválidos." }
        )
    
    response = RedirectResponse(url="/home", status_code=303)
    #Criar um cookie simples
    response.set_cookie(
        key="usuario_id",
        value=str(user_exitente.id)
    )

    return response

#Criar a rota protegida
@app.get("/home")
def home(
    request: Request,
    db: Session = Depends(get_db)
):
    usuario_id = request.cookies.get("usuario_id")

    if usuario_id is None:
        return RedirectResponse(url="/login", status_code=303)
    
    usuario = db.query(Usuario).get(int(usuario_id))

    return templates.TemplateResponse(
        request,
        "home.html",
        {"request": request, "usuario": usuario}
    )

# Logout - deletar o Cookie
@app.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key="usuario_id")

    return response

# tela principal
@app.get("/")
def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"request": request}
    )