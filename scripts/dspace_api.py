"""Client REST minimal pour l'API DSpace 10 (authentification JWT + CSRF)."""
import os
import requests


class DSpaceClient:
    def __init__(self, base_url=None, email=None, password=None):
        self.base = (base_url or os.getenv("DSPACE_URL", "http://localhost:8081/server/api")).rstrip("/")
        self.email = email or os.getenv("DSPACE_ADMIN_EMAIL", "admin@esi.ac.ma")
        self.password = password or os.getenv("DSPACE_ADMIN_PASSWORD", "Esidspace2026!")
        self.session = requests.Session()
        self._login()

    def _login(self):
        r = self.session.get(self.base, timeout=30)
        r.raise_for_status()
        xsrf = r.headers.get("DSPACE-XSRF-TOKEN")
        if not xsrf:
            raise RuntimeError("Jeton CSRF absent de la reponse GET /api")
        self.session.headers.update({
            "X-XSRF-TOKEN": xsrf,
            "Cookie": f"DSPACE-XSRF-COOKIE={xsrf}",
        })
        r = self.session.post(
            self.base + "/authn/login",
            data={"user": self.email, "password": self.password},
            timeout=30,
        )
        r.raise_for_status()
        token = r.headers.get("Authorization")
        if not token:
            raise RuntimeError("Jeton JWT absent de la reponse de connexion")
        self.session.headers.update({"Authorization": token})

    def get(self, path, **params):
        r = self.session.get(self.base + path, params=params, timeout=60)
        r.raise_for_status()
        return r.json()

    def post(self, path, payload, params=None):
        r = self.session.post(self.base + path, json=payload, params=params, timeout=60)
        if not r.ok:
            raise RuntimeError(f"POST {path} -> {r.status_code}: {r.text[:500]}")
        return r.json()

    def put(self, path, payload):
        r = self.session.put(self.base + path, json=payload, timeout=60)
        if not r.ok:
            raise RuntimeError(f"PUT {path} -> {r.status_code}: {r.text[:500]}")
        return r.json()

    def paginate(self, path, embedded_key, **params):
        params.setdefault("size", 100)
        page = 0
        results = []
        while True:
            params["page"] = page
            data = self.get(path, **params)
            results.extend(data.get("_embedded", {}).get(embedded_key, []))
            pg = data.get("page", {})
            if page + 1 >= pg.get("totalPages", 1):
                break
            page += 1
        return results
