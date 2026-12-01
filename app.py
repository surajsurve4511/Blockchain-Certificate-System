"""Blockchain-Based Certificate Verification System (Flask)."""
import os
from flask import Flask, flash, redirect, render_template, request, url_for

import database as db
from blockchain import Block, certificate_fingerprint, is_chain_valid

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")

db.init_db()


@app.route("/")
def index():
    blocks = db.get_all_blocks()
    valid, message = is_chain_valid(blocks)
    return render_template(
        "index.html",
        certificates=db.get_all_certificates(),
        total_blocks=len(blocks),
        chain_valid=valid,
        chain_message=message,
    )


@app.route("/add", methods=["GET", "POST"])
def add_certificate():
    if request.method == "POST":
        cert = {
            "certificate_id": request.form.get("certificate_id", "").strip(),
            "student_name": request.form.get("student_name", "").strip(),
            "course": request.form.get("course", "").strip(),
            "issue_date": request.form.get("issue_date", "").strip(),
        }
        if not all(cert.values()):
            flash("All fields are required.", "danger")
            return render_template("add_certificate.html", form=cert)
        if db.certificate_exists(cert["certificate_id"]):
            flash(f"Certificate ID '{cert['certificate_id']}' already exists. Duplicate rejected.", "danger")
            return render_template("add_certificate.html", form=cert)

        fingerprint = certificate_fingerprint(**cert)
        last = db.get_last_block()
        block = Block(
            index=last.index + 1,
            data={"certificate_id": cert["certificate_id"], "certificate_hash": fingerprint},
            previous_hash=last.hash,
        )
        db.add_certificate_and_block(cert, block)
        flash(f"Certificate saved. Block #{block.index} created.", "success")
        return render_template("add_certificate.html", form={}, new_block=block)
    return render_template("add_certificate.html", form={})


@app.route("/verify", methods=["GET", "POST"])
def verify():
    result = None
    if request.method == "POST":
        cert_id = request.form.get("certificate_id", "").strip()
        submitted = {
            "student_name": request.form.get("student_name", "").strip(),
            "course": request.form.get("course", "").strip(),
            "issue_date": request.form.get("issue_date", "").strip(),
        }
        result = verify_certificate(cert_id, submitted)
    return render_template("verify.html", result=result)


def verify_certificate(cert_id, submitted):
    """Return a dict: {ok, message, cert, block}."""
    if not cert_id:
        return {"ok": False, "message": "Please enter a certificate ID."}

    cert = db.get_certificate(cert_id)
    block = db.get_block_for_certificate(cert_id)
    if cert is None or block is None:
        return {"ok": False, "message": "Certificate ID not found."}

    stored_hash = block.data.get("certificate_hash")

    # 1. Does the stored certificate record still match its fingerprint?
    current_hash = certificate_fingerprint(
        cert["certificate_id"], cert["student_name"], cert["course"], cert["issue_date"])
    if current_hash != stored_hash:
        return {"ok": False, "cert": cert, "block": block,
                "message": "Certificate record has been altered (hash mismatch)."}

    # 2. If the user typed details, do they match the original?
    if any(submitted.values()):
        submitted_hash = certificate_fingerprint(
            cert_id,
            submitted["student_name"] or cert["student_name"],
            submitted["course"] or cert["course"],
            submitted["issue_date"] or cert["issue_date"])
        if submitted_hash != stored_hash:
            return {"ok": False, "cert": cert, "block": block,
                    "message": "The submitted details do not match the original certificate."}

    # 3. Is the blockchain itself intact?
    valid, reason = is_chain_valid(db.get_all_blocks())
    if not valid:
        return {"ok": False, "cert": cert, "block": block,
                "message": f"Blockchain integrity problem: {reason}"}

    return {"ok": True, "cert": cert, "block": block,
            "message": "Certificate Verified"}


@app.route("/blockchain")
def show_blockchain():
    return render_template("blockchain.html", blocks=db.get_all_blocks())


@app.route("/validate-chain")
def validate_chain():
    valid, message = is_chain_valid(db.get_all_blocks())
    flash(message, "success" if valid else "danger")
    return redirect(url_for("show_blockchain"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
