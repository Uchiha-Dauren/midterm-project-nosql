# Smart Home IoT Telemetry: MongoDB

Advanced Databases (NoSQL), Assignment 3 (data model) and Midterm (working database).

**Team:** Alnur Kulan, Serikbay Dauren
**Group:** SE-2524
**Topic:** 5. Smart home IoT telemetry

Sensors and smart plugs send one value per minute. Residents see the last values, charts and alerts in an app.

## Tools

| Tool | Version used for testing |
|---|---|
| MongoDB Community Server (8.x or newer) | 9.0.9 |
| mongosh | 2.14.4 |
| MongoDB Database Tools (`mongoimport`) | 100.13.0 |
| Python | 3.10 or newer |
| pymongo | 4.6 or newer |

On macOS with Homebrew:

```bash
brew tap mongodb/brew
brew install mongodb-community@8.0
brew services start mongodb-community@8.0
```

## Rebuild the database

Run all commands in the root folder of the repository, in this order.

**1. Set the connection string**

```bash
export MONGODB_URI="mongodb://localhost:27017"
```

**2. Start from an empty database** (this deletes the old `smart_home` database)

```bash
mongosh "$MONGODB_URI" --eval 'db.getSiblingDB("smart_home").dropDatabase()'
```

**3. Create the collections with validators**

```bash
mongosh "$MONGODB_URI" schema/create_collections.js
```

**4. Load the data** (`mongoimport` for four collections, `insertMany` for alerts)

```bash
mongoimport --uri "$MONGODB_URI" --db smart_home --collection users --file data/users.json --jsonArray
mongoimport --uri "$MONGODB_URI" --db smart_home --collection homes --file data/homes.json --jsonArray
mongoimport --uri "$MONGODB_URI" --db smart_home --collection devices --file data/devices.json --jsonArray
mongoimport --uri "$MONGODB_URI" --db smart_home --collection readings --file data/readings.json --jsonArray
mongosh "$MONGODB_URI" data/load_alerts.js
```

Expected: users 100, homes 40, devices 310, readings 1380, alerts 610.

The data files are made by `python3 data/generate_data.py` (fixed random seed, same files every time). You do not need to run it, the files are already in `data/`.

**5. Check the references and the validator**

```bash
mongosh "$MONGODB_URI" data/check_references.js
mongosh "$MONGODB_URI" schema/rejected_insert.js
```

All orphan counts are 0. The second script shows a rejected insert.

**6. Run the queries, in order** (some of them change the data)

```bash
for f in queries/midterm/q*.js; do echo "== $f"; mongosh --quiet "$MONGODB_URI" "$f"; done
```

One query alone:

```bash
mongosh --quiet "$MONGODB_URI" queries/midterm/q02_home_dashboard.js
```

**7. Start the application scripts**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r app/requirements.txt
python3 app/dashboard.py
python3 app/save_reading.py 27.0
```

`.env.example` shows the variable. The scripts read `MONGODB_URI` from the environment.

## Repository structure

```text
docs/a3/          ERD, CRD and queries from Assignment 3
docs/midterm/     report, slides, UML diagrams, final CRD
data/             generator, JSON files, loading and checking scripts, samples/
schema/           create_collections.js (validators), rejected_insert.js
queries/midterm/  q01 ... q13
app/              Python driver scripts
```

## AI usage

We used Claude (Anthropic) to help write the code, the generator, the diagrams, the report, the slides and this README. Details are in the "AI usage" section of the report.
# midterm-project-nosql
