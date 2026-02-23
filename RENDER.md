# Deploy no Render (Flask)

## Build Command

```bash
pip install -r requirements.txt
```

## Start Command

```bash
gunicorn wsgi:app
```

## Environment Variables (Render > Environment)

- `SECRET_KEY` (obrigatória)
- `DATABASE_URL` (se usar Postgres do Render)
- `ADMIN_EMAIL` e `ADMIN_PASSWORD` (opcional, para criar admin via CLI/bootstrapping)
- `IP_HASH_SALT` (recomendado, para anonimização consistente do IP)

## Banco / Migrações

Após subir o serviço e conectar o banco, execute (via Shell do Render):

```bash
flask db upgrade
```

Se quiser criar admin via CLI:

```bash
flask create-admin
```
