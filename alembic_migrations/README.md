# Database Migrations

Run the following to set up the database:

```sql
-- Enable pgvector extension (run once as superuser)
CREATE EXTENSION IF NOT EXISTS vector;
```

Then use Alembic or the provided SQL to create tables:

```bash
alembic upgrade head
```
