"""Families whose town differs between Bobby and the captions -> Supabase ff_family_town_conflict (Sam, 2026-12-29).
  town_conflicts.py          prints what is in towns/town_conflicts.csv
  town_conflicts.py --write  creates the table if missing and adds or updates its rows; Sam_Decision is never overwritten
Bobby's town stays in use (ff_family_town) whatever is listed here. Others can read the table but not change it."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "towns", "town_conflicts.csv"), encoding="utf-8")))
print(len(rows), "conflicts")
if "--write" in sys.argv:
    import psycopg2
    from psycopg2.extras import execute_values
    from dotenv import dotenv_values
    e = dotenv_values(os.path.join(HERE, ".env"))
    con = psycopg2.connect(host=e["MUFL_HOST"], port=e["MUFL_PORT"], dbname=e["MUFL"], user=e["MUFL_USER"], password=e["MUFL_PW"])
    T, cols = "ff_family_town_conflict", list(rows[0])
    with con, con.cursor() as cur:
        cur.execute(f"create table if not exists {T} (" + ", ".join(f'"{c}" ' + ("double precision" if c == "FamilyID" else "text") for c in cols)
                    + ', primary key ("FamilyID", "DataVersion"))')
        cur.execute(f"alter table {T} enable row level security")
        cur.execute(f"revoke all on {T} from anon, authenticated")
        cur.execute(f"grant select on {T} to anon, authenticated")
        cur.execute(f"drop policy if exists read_only on {T}")
        cur.execute(f"create policy read_only on {T} for select to anon, authenticated using (true)")
        keep = [c for c in cols if c not in ("FamilyID", "DataVersion", "Sam_Decision")]
        execute_values(cur, f"insert into {T} (" + ", ".join(f'"{c}"' for c in cols) + ') values %s on conflict ("FamilyID", "DataVersion") do update set '
                       + ", ".join(f'"{c}"=excluded."{c}"' for c in keep), [[r[c] or None for c in cols] for r in rows])
        cur.execute(f"select count(*) from {T}")
        print(T, "rows:", cur.fetchone()[0])
    con.close()
