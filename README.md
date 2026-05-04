# Configurar o alembic

no terminal: python -m alembic init migrations

Agora edite o arquivo alembic.init

linha 89:
apague o link e deixa assim
sqlalchemy.url =

# Para rodar o alembic

# Gerar a migration
python -m alembic revision --autogenerate -m "Criar tabela usuarios"

# Aplicar a migration no banco
python -m alembic upgrade head