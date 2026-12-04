#!/usr/bin/env python3
"""
Move a development-mode (UNVERSIONED) Supply Chain 360 install onto a registered version.

A dev-mode app (created from a stage with `snow app run`) cannot be switched to a version in place, so this
script registers V2 from the staged artifacts, points the DEFAULT release channel at it, then drops and
recreates the app from V2 and re-runs version_init(). The package's bundled data (SHARED_DATA) is untouched.
The app URL changes, because the endpoint belongs to the app.

Usage:
  python migrate_dev_to_version.py --target dfreriks_eu_demo
"""
import argparse
import json
import time

from deploy_native_app import APP, PKG, connect

VERSION = "V2"
GRANTS = [
    f"GRANT DATABASE ROLE SNOWFLAKE.CORTEX_USER TO APPLICATION {APP}",
    f"GRANT CREATE COMPUTE POOL ON ACCOUNT TO APPLICATION {APP}",
    f"GRANT CREATE WAREHOUSE ON ACCOUNT TO APPLICATION {APP}",
    f"GRANT BIND SERVICE ENDPOINT ON ACCOUNT TO APPLICATION {APP}",
]


def describe(cur):
    cur.execute(f"DESCRIBE APPLICATION {APP}")
    return dict((r[0], r[1]) for r in cur.fetchall())


def migrate(target, wh):
    conn = connect(target, warehouse=wh)
    cur = conn.cursor()
    cur.execute(f"USE WAREHOUSE {wh}")

    if describe(cur).get("version") != "UNVERSIONED":
        print(f"{target}: {APP} is already versioned; nothing to do")
        return

    cur.execute(f"SHOW VERSIONS IN APPLICATION PACKAGE {PKG}")
    cols = [d[0] for d in cur.description]
    if VERSION not in {dict(zip(cols, r))["version"] for r in cur.fetchall()}:
        cur.execute(f"ALTER APPLICATION PACKAGE {PKG} REGISTER VERSION {VERSION} "
                    f"USING '@{PKG}.PUBLIC.APP_STAGE' LABEL = 'Nav: Ask Cortex first, Executive Dashboard'")
        cur.execute(f"ALTER APPLICATION PACKAGE {PKG} MODIFY RELEASE CHANNEL DEFAULT ADD VERSION {VERSION}")
        print(f"{target}: version {VERSION} registered and added to the DEFAULT channel")
    cur.execute(f"ALTER APPLICATION PACKAGE {PKG} MODIFY RELEASE CHANNEL DEFAULT "
                f"SET DEFAULT RELEASE DIRECTIVE VERSION={VERSION} PATCH=0")
    print(f"{target}: DEFAULT release directive -> {VERSION}.0")

    cur.execute(f"DROP APPLICATION {APP} CASCADE")
    print(f"{target}: dev-mode {APP} dropped (with the compute pool and warehouse it owned)")
    cur.execute(f"CREATE APPLICATION {APP} FROM APPLICATION PACKAGE {PKG} USING VERSION {VERSION}")
    for g in GRANTS:
        cur.execute(g)
    print(f"{target}: {APP} created from {VERSION} and privileges granted")

    cur.execute(f"CALL {APP}.CORE.VERSION_INIT()")
    print(f"{target}: version_init -> {cur.fetchone()[0]}")
    status = "PENDING"
    for _ in range(40):
        time.sleep(15)
        cur.execute(f"CALL {APP}.CORE.GET_SERVICE_STATUS()")
        try:
            status = json.loads(cur.fetchone()[0])[0]["status"]
        except Exception:  # noqa: BLE001 - status JSON is empty until the service exists
            status = "PENDING"
        if status == "READY":
            break
    print(f"{target}: service {status}")
    cur.execute(f"CALL {APP}.CORE.SELFTEST()")
    print(f"{target}: selftest -> {cur.fetchone()[0]}")
    cur.execute(f"CALL {APP}.CORE.APP_URL()")
    print(f"{target}: app url -> https://{cur.fetchone()[0]}")
    d = describe(cur)
    print(f"{target}: now version {d.get('version')} patch {d.get('patch')} · {d.get('upgrade_state')}")
    cur.close()
    conn.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--warehouse", default="COMPUTE_WH")
    a = ap.parse_args()
    migrate(a.target, a.warehouse)
