# Memora documentation bundle

This bundle runs separately from the Memora application and does not need its
database, credentials, source checkout, or embedding model.

1. Install Python 3.11 or newer and create a virtual environment.
2. Run `python -m pip install -r requirements.txt`.
3. Run `python create_password.py --user memora --output credentials.htpasswd`.
4. Run `python server.py --directory site --password-file credentials.htpasswd`.
5. Open http://127.0.0.1:8001/ and enter the new documentation credentials.

For remote hosting, use a TLS reverse proxy and keep the HTTP port private.
Use `--host 0.0.0.0 --port 8080` inside an appropriately isolated container.
The standalone server gates all content except its empty `/healthz` response.
Do not publish the static `site` folder on an unprotected public host if the
documentation must remain internal. Keep the credential file out of `site`.

To update, stop this documentation server and replace the bundle with the
artifact built from the desired source commit. Preserve your credential file
outside the replaced directory. The Memora application continues independently.
