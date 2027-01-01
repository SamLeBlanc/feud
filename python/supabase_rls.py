"""Row-level security for every table in the feud Supabase project (approved by Sam 2026-12-27).
  supabase_rls.py          prints what it would change
  supabase_rls.py --write  applies it in one transaction, after saving the old settings to archive/supabase_rls/
Public (anon) and signed-in (authenticated) keys can read but not write. Tables in PRIVATE hold emails: signed-in users only.
Tables that already had row-level security and no read policy stay hidden. The service_role key and the direct database login
bypass all of this, so the notebooks and scripts still work. Rerun after anything drops and recreates a table."""
import json, os, sys, time
import psycopg2
from dotenv import dotenv_values
HERE = os.path.dirname(os.path.abspath(__file__))
PRIVATE = {"js_owner_info", "js_pods"}
WRITES = "insert, update, delete, truncate, references, trigger"


def state(cur):
    cur.execute("""select k.relname, k.relkind::text, k.relrowsecurity,
        array(select distinct a.grantee::regrole::text || ':' || a.privilege_type from aclexplode(k.relacl) a
              where a.grantee in ('anon'::regrole, 'authenticated'::regrole) order by 1),
        array(select polname || ':' || polcmd::text from pg_policy where polrelid = k.oid order by 1)
        from pg_class k where relnamespace = 'public'::regnamespace and relkind in ('r','p','v','m') order by 1""")
    return {n: dict(kind=k, rls=r, grants=g, policies=p) for n, k, r, g, p in cur.fetchall()}


def main(write):
    e = dotenv_values(os.path.join(HERE, ".env"))
    con = psycopg2.connect(host=e["MUFL_HOST"], port=e["MUFL_PORT"], dbname=e["MUFL"], user=e["MUFL_USER"], password=e["MUFL_PW"], connect_timeout=15)
    with con, con.cursor() as cur:
        cur.execute("set local lock_timeout = '5s'")
        before = state(cur); todo = []
        for t, s in before.items():
            q = f'public."{t}"'
            if any(g.split(":")[1] != "SELECT" for g in s["grants"]):
                todo.append(f"revoke {WRITES} on {q} from anon, authenticated")
            if s["kind"] in "vm": continue   # row-level security applies to tables, not views
            if t in PRIVATE and "anon:SELECT" in s["grants"]: todo.append(f"revoke select on {q} from anon")
            if not s["rls"]:
                todo.append(f"alter table {q} enable row level security")
                if not s["policies"]:
                    todo.append(f"create policy read_only on {q} for select to {'authenticated' if t in PRIVATE else 'anon, authenticated'} using (true)")
        for x in todo: print(x)
        print(len(todo), "changes;", sum(not s["rls"] and s["kind"] in "rp" for s in before.values()), "tables without row-level security")
        if write and todo:
            d = os.path.join(HERE, "..", "archive", "supabase_rls"); os.makedirs(d, exist_ok=True)
            f = os.path.join(d, time.strftime("rls_before_%Y%m%d_%H%M%S.json"))
            json.dump(before, open(f, "w"), indent=1); print("old settings saved to", f)
            for x in todo: cur.execute(x)
            after = state(cur)
            assert all(s["rls"] for s in after.values() if s["kind"] in "rp") and not any(g.split(":")[1] != "SELECT" for s in after.values() for g in s["grants"])
            print("written")
    con.close()


main("--write" in sys.argv)
