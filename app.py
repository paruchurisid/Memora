"""FastAPI entrypoint detected by Vercel."""

from memora.vercel_app import create_vercel_app

app = create_vercel_app()
