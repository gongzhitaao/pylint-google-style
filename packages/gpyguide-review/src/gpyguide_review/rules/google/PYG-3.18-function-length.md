---
id: PYG-3.18-function-length
source: https://google.github.io/styleguide/pyguide.html#318-function-length
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: experimental
---
Statement: prefer small and focused functions; a function that does
several unrelated jobs, or runs past about 40 lines, should be split where
that does not harm the structure.

Question: can the function be described in one sentence without "and",
and is it short enough to read at once?

Bad:
    def handle(request, db, mailer):
        """Handles a signup request."""
        name = request["name"].strip()
        email = request["email"].strip().lower()
        if "@" not in email:
            raise ValueError(f"Not an email address: {email!r}")
        db.execute("INSERT INTO users VALUES (?, ?)", (name, email))
        db.commit()
        body = f"Hello {name}, welcome aboard."
        mailer.send(email, "Welcome", body)
        total = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if total % 1000 == 0:
            mailer.send("team@example.com", "Milestone", f"{total} users")
        return {"status": "ok", "users": total}

Good:
    def handle(request, db, mailer):
        """Handles a signup request."""
        user = parse_signup(request)
        save_user(db, user)
        send_welcome(mailer, user)
        return {"status": "ok"}
