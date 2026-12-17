# Esqueleto de proyecto FastAPI

```
esqueleto_api/                   (Nest equivalente)
├── venv/                        ← node_modules/   (lo creas tú, no está aquí)
├── .env                         ← .env
├── .gitignore                   ← .gitignore
├── requirements.txt             ← package.json
├── config.py                    ← @nestjs/config
├── main.py                      ← main.ts + app.module.ts
└── routers/                     ← src/ con los módulos
    ├── __init__.py              ← (hace que 'routers' sea importable)
    ├── usuarios.py              ← usuarios.controller.ts + DTO
    └── productos.py             ← productos.controller.ts
```

## Arrancar

```bash
cd esqueleto_api
python3 -m venv venv              # crea la carpeta venv/  (≈ node_modules)
source venv/bin/activate          # actívalo
pip install -r requirements.txt   # ≈ npm install
fastapi dev main.py               # ≈ npm run start:dev
```

Abre http://127.0.0.1:8000/docs
