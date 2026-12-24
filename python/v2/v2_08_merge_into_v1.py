"""Step 8: merge the *_v2 Supabase tables into the v1 tables (2026-12-17).

    python v2_08_merge_into_v1.py backup   # CSV copy of every ff_ table + the view SQL
    python v2_08_merge_into_v1.py merge    # one transaction; rolls back on any check failure
    python v2_08_merge_into_v1.py drop     # drop the *_v2 tables once merge has been checked

After the merge every v1 table has a "DataVersion" column ('v1' or 'v2').
Columns that only one version has are kept and left empty for the other.
ff_round_fixed: v2's llm_status/llm_note become Round_Content_Resolved
(flag -> FALSE, ok -> NULL = not yet reviewed by Sam, as in v2's sheet) and notes.
ff_bullseye_v2 and ff_split_issues_v2 have no v1 table: renamed to
ff_bullseye and ff_split_issues, with DataVersion = 'v2'.
The ff_round_family view gains "Envelope" and "DataVersion" (from ff_game).

Run from python/ (credentials in python/.env).
"""
import os, sys, json
import pandas as pd, psycopg2
from dotenv import load_dotenv

HERE = os.path.dirname(os.path.abspath(__file__))
PY = os.path.dirname(HERE)
load_dotenv(os.path.join(PY, ".env"))
BACKUP = os.path.join(PY, "supabase_backup_2026-12-17")

PAIRS = ["ff_post", "ff_post_content", "ff_post_date", "ff_comment", "ff_comment_date",
         "ff_game", "ff_game_content", "ff_family", "ff_player", "ff_episode_guide",
         "ff_round_content", "ff_round_fixed", "ff_round_ff_parsed",
         "ff_round_fm_parsed", "ff_round_sd_parsed"]
RENAME = {"ff_bullseye_v2": "ff_bullseye", "ff_split_issues_v2": "ff_split_issues"}
V2_ONLY_VIEWTABLE = "ff_round_family_v2"   # replaced by the view


def connect():
    return psycopg2.connect(database=os.getenv("MUFL"), user=os.getenv("MUFL_USER"),
                            password=os.getenv("MUFL_PW"), host=os.getenv("MUFL_HOST"),
                            port=os.getenv("MUFL_PORT"))


def cols(cur, t):
    cur.execute("""select column_name, data_type from information_schema.columns
                   where table_schema='public' and table_name=%s order by ordinal_position""", (t,))
    return cur.fetchall()


def count(cur, t, where=""):
    cur.execute(f'select count(*) from public."{t}" {where}')
    return cur.fetchone()[0]


def q(n):
    return '"' + n.replace('"', '""') + '"'


def backup():
    os.makedirs(BACKUP, exist_ok=True)
    c = connect(); cur = c.cursor()
    tables = PAIRS + [t + "_v2" for t in PAIRS] + ["ff_round_family", V2_ONLY_VIEWTABLE] + list(RENAME)
    counts = {}
    for t in tables:
        df = pd.read_sql(f'select * from public."{t}"', c)
        df.to_csv(os.path.join(BACKUP, f"{t}.csv"), index=False)
        counts[t] = len(df)
        print(f"{t:28} {len(df):>7} rows")
    cur.execute("select pg_get_viewdef('public.ff_round_family'::regclass, true)")
    open(os.path.join(BACKUP, "ff_round_family_view.sql"), "w", encoding="utf-8").write(
        "CREATE OR REPLACE VIEW public.ff_round_family AS\n" + cur.fetchone()[0])
    json.dump(counts, open(os.path.join(BACKUP, "row_counts.json"), "w"), indent=1)
    print("backup ->", BACKUP)


def merge():
    c = connect(); c.autocommit = False; cur = c.cursor()
    before = {t: (count(cur, t), count(cur, t + "_v2")) for t in PAIRS}
    for t in PAIRS:
        v1, v2 = dict(cols(cur, t)), dict(cols(cur, t + "_v2"))
        if "DataVersion" in v1:
            raise SystemExit(f"{t} already has DataVersion; merge already ran?")
        cur.execute(f'alter table public.{q(t)} add column "DataVersion" text')
        cur.execute(f'update public.{q(t)} set "DataVersion" = \'v1\'')
        extra = [k for k in v2 if k not in v1]
        if t == "ff_round_fixed":
            extra = [k for k in extra if k not in ("llm_status", "llm_note")]
        for k in extra:
            cur.execute(f'alter table public.{q(t)} add column {q(k)} {v2[k]}')
        common = [k for k in v2 if k in v1 or k in extra]
        tgt = [q(k) for k in common]; src = [f"b.{q(k)}" for k in common]
        if t == "ff_round_fixed":
            tgt += ['"Round_Content_Resolved"', '"notes"']
            src += ["case when b.\"llm_status\" = 'flag' then false end", 'b."llm_note"']
        cur.execute(f'insert into public.{q(t)} ({", ".join(tgt)}, "DataVersion") '
                    f'select {", ".join(src)}, \'v2\' from public.{q(t + "_v2")} b')
        print(f"{t:22} +{len(extra)} cols {extra}")

    for old, new in RENAME.items():
        cur.execute(f'alter table public.{q(old)} rename to {q(new)}')
        cur.execute(f'alter table public.{q(new)} add column "DataVersion" text default \'v2\'')
        cur.execute(f'update public.{q(new)} set "DataVersion" = \'v2\'')
        cur.execute(f'alter table public.{q(new)} alter column "DataVersion" drop default')
        print("renamed", old, "->", new)

    view = open(os.path.join(BACKUP, "ff_round_family_view.sql"), encoding="utf-8").read().rstrip().rstrip(";")
    marker = 'fr."Round_Content_Resolved"\n'
    assert view.count(marker) == 1, "view text changed"
    view = view.replace(marker, 'fr."Round_Content_Resolved",\n    g."Envelope",\n    g."DataVersion"\n')
    view = view.replace("FROM with_roundid_only r\n",
                        "FROM with_roundid_only r\n     LEFT JOIN ff_game g ON g.\"GameID\" = r.\"GameID\"\n")
    assert 'LEFT JOIN ff_game g' in view
    cur.execute(view)

    # checks: every table has exactly v1 + v2 rows, labelled
    bad = []
    for t, (n1, n2) in before.items():
        a, b, z = (count(cur, t, "where \"DataVersion\"='v1'"), count(cur, t, "where \"DataVersion\"='v2'"),
                   count(cur, t, 'where "DataVersion" is null'))
        ok = (a, b, z) == (n1, n2, 0)
        print(f"check {t:22} v1 {a}/{n1} v2 {b}/{n2} null {z} {'ok' if ok else 'BAD'}")
        if not ok: bad.append(t)
    n_view2 = count(cur, "ff_round_family", "where \"DataVersion\"='v2'")
    n_tab2 = count(cur, V2_ONLY_VIEWTABLE)
    print(f"check ff_round_family view v2 rows {n_view2} vs ff_round_family_v2 {n_tab2}")
    if n_view2 != n_tab2: bad.append("ff_round_family")
    if bad:
        c.rollback(); raise SystemExit(f"rolled back, failed checks: {bad}")
    c.commit(); print("merge committed")
    # new families need standardized towns: rebuild ff_family_town (python/town_standardize.py)
    sys.path.insert(0, PY)
    import town_standardize
    town_standardize.main(write=True)


def drop():
    c = connect(); c.autocommit = False; cur = c.cursor()
    for t in PAIRS:
        n2 = count(cur, t + "_v2"); m = count(cur, t, "where \"DataVersion\"='v2'")
        if n2 != m: c.rollback(); raise SystemExit(f"{t}: v2 table {n2} rows but merged {m}; not dropping")
    for t in [x + "_v2" for x in PAIRS] + [V2_ONLY_VIEWTABLE]:
        cur.execute(f'drop table public.{q(t)}'); print("dropped", t)
    c.commit()


if __name__ == "__main__":
    {"backup": backup, "merge": merge, "drop": drop}[sys.argv[1]]()
