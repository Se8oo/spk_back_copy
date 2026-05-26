# spk-back

Strona Prace Kół - Backend

## Docker

Do jakiejkolwiek pracy przy Backendzie, będzie potrzebny Docker. Na Linuxie działa natywnie, ale na Windowsie jest większy problem. Najłatwiej pobrać Docker Desktop (mowa o Windowsie).

Żeby sprawdzić, czy nasz Docker działa, wpisujemy komendę:

`docker --version` - jeżeli nie ma błędu, idziemy dalej.

### Pierwsze uruchomienie całego projektu

Uruchomienie bazy danych:

`docker compose up -d db`

Żeby uruchomić backend, należy utworzyć venv (Virtual ENVironment) - czyli takie narzędzie do izolowania środowiska Pythona

`python -m venv .venv`

Następnie trzeba uruchomić tego venva (najprościej w Visualu odpalić nowy terminal). Ewentualnie komendą

`source .venv/bin/activate`

lub na Windowsie

`& cala_sciezka_do_repo\.venv\Scripts\Activate.ps1 ` - tutaj przykład `& D:\Nauka\Repozytoria\spk-back\.venv\Scripts\Activate.ps1 `

WAŻNE!! W terminalu z boku musi być napisane (.venv). Bez tego nie należy wykonywać dalszych kroków, bo mogą coś popsuć w systemie. Przykład:

**(.venv) norbee@norbert-laptop:~/Repositories/spk-back$**

Teraz instalujemy zależności:

`pip install -r requirements.txt`

Połączenie z bazą:

`export DATABASE_URL=postgresql://user:password@localhost:5439/app_db` - Linux

`setx DATABASE_URL "postgresql://user:password@localhost:5439/app_db"` - Windows - nie trzeba wpisywać za każdym razem (trzeba uruchomić nowy terminal)

Zaapliowanie migracji:

`alembic upgrade head`

---

**Uwaga** - jeżeli chcemy mieć to na stałe (Linux), trzeba wpisać:
`echo 'export DATABASE_URL=postgresql://user:password@localhost:5439/app_db' >> ~/.bashrc`

`source ~/.bashrc`

---

Uruchomienie całego serwera:

`uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

Aby przerzucić się na wersję protokołu https należy wygenerować certyfikat, zrobiłem to komendą:
`openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -sha256 -days 365 -nodes -subj "/CN=localhost"`

Następnie wszystko robi się tak samo, tylko trzeba zmienić komendę odpalającą cały serwer na:
`uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --ssl-keyfile=key.pem --ssl-certfile=cert.pem`

WAŻNE!! Przy jakichkolwiek zmianach przy bazie danych, modelach (encjach, tabelach, dodawaniu czegoś na sztywno) należy przeprowadzić migrację (update bazy) oraz scommitowanie pliku migracji - bez niego będzie problem.

Robi się to następująco:

1. `alembic revision --autogenerate -m "opis zmian"`
2. `alembic upgrade head`
3. `alembic current` - pozwala zobaczyć czy zmiana nastąpiła

Jeżeli migracja coś popsuła, to są jeszcze takie komendy:

1. `alembic history` - historia zmian
2. `alembic downgrade -1` - cofnięcie migracji

Gdy będzie dodawany nowy moduł, zaktualizujcie `requirements.txt` - bez tego innym nie ruszy.

Na sam koniec: **Docker działa nawet jak wyłączycie Visuala**, dlatego nie zapominajcie wyłączyć kontenerów.

`docker compose stop`

`docker compose down` zatrzyma i usunie kontenery, ale wtedy trzeba je wybudować od nowa.

# Normalne uruchomienie

0. pobranie zmian z brancha
1. `docker compose up -d db`
2. Uruchamiamy venv
3. `pip install -r requirements.txt`
4. Jeżeli Linux: `export DATABASE_URL=postgresql://user:password@localhost:5439/app_db`, jeżeli Windows to pomiń
5. `alembic upgrade head`
6. `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

Możemy działać. Można poprosić czata o wygenerowanie skryptu do uruchomienia jedną komendą.

# Komendy do Keycloak

`docker compose exec keycloak -u root /opt/keycloak/bin/kc.sh export --realm CAS_IdP --file /opt/keycloak/data/import/CAS_IdP-realm.json`

Wyeksportowanie ustawień do JSON-a, który automatycznie jest importowany przy starcie.
