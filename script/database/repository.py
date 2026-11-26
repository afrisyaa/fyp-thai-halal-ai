"""MySQL persistence for the workflow. Each public method is ONE transaction (commit or full rollback).

Assumes the `mysql-connector-python` driver. Your original database/db_connection.py was not available,
so this is a separate layer written against database_fyp.sql + migrations/001_workflow_support.sql.
Status vocabulary stored in the DB is exactly: Halal / Non-Halal / Doubtful.
"""
from contextlib import contextmanager
from typing import Any, Dict, List, Optional

import mysql.connector
from mysql.connector import errors as mysql_errors


class RepositoryError(RuntimeError):
    pass


class Repository:
    def __init__(self, settings, connect=None):
        self._settings = settings
        self._connect = connect or self._default_connect

    def _default_connect(self):
        s = self._settings
        return mysql.connector.connect(
            host=s.mysql_host, port=s.mysql_port, user=s.mysql_user,
            password=s.mysql_password, database=s.mysql_database, autocommit=False,
        )

    @contextmanager
    def _tx(self):
        conn = self._connect()
        cur = conn.cursor(dictionary=True)
        try:
            yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()

    # ---------- users ----------
    def get_user_role(self, user_id: int) -> Optional[str]:
        with self._tx() as cur:
            cur.execute("SELECT role FROM users WHERE user_id=%s", (user_id,))
            row = cur.fetchone()
        return row["role"] if row else None

    # ---------- submission / duplicates ----------
    def create_or_get_product(self, distributor_id, product_name, image_path, image_sha256) -> Dict[str, Any]:
        """Idempotent on (distributor, image hash). Returns {product_id, created, workflow_status, thread_id}."""
        def _find(cur):
            cur.execute(
                "SELECT product_id, workflow_status, thread_id FROM products "
                "WHERE distributor_id=%s AND image_sha256=%s", (distributor_id, image_sha256))
            return cur.fetchone()

        with self._tx() as cur:
            row = _find(cur)
            if row:
                return {**row, "created": False}
            try:
                cur.execute(
                    "INSERT INTO products (distributor_id, product_name, image_path, image_sha256, workflow_status) "
                    "VALUES (%s,%s,%s,%s,'Submitted')",
                    (distributor_id, product_name, image_path, image_sha256))
            except mysql_errors.IntegrityError:      # two submissions raced; the unique key caught it
                row = _find(cur)
                if row:
                    return {**row, "created": False}
                raise
            pid = cur.lastrowid
            thread_id = f"product-{pid}-1"
            cur.execute("UPDATE products SET thread_id=%s WHERE product_id=%s", (thread_id, pid))
            return {"product_id": pid, "created": True, "workflow_status": "Submitted", "thread_id": thread_id}

    def start_new_attempt(self, product_id: int) -> str:
        """Re-run a Failed product with a fresh checkpoint thread."""
        with self._tx() as cur:
            cur.execute("UPDATE products SET attempt=attempt+1, error_message=NULL, workflow_status='Processing' "
                        "WHERE product_id=%s AND workflow_status='Failed'", (product_id,))
            if cur.rowcount == 0:
                raise RepositoryError("Only Failed products can be retried")
            cur.execute("SELECT attempt FROM products WHERE product_id=%s", (product_id,))
            thread_id = f"product-{product_id}-{cur.fetchone()['attempt']}"
            cur.execute("UPDATE products SET thread_id=%s WHERE product_id=%s", (thread_id, product_id))
            return thread_id

    def get_thread_id(self, product_id: int) -> Optional[str]:
        with self._tx() as cur:
            cur.execute("SELECT thread_id FROM products WHERE product_id=%s", (product_id,))
            row = cur.fetchone()
        return row["thread_id"] if row else None

    # ---------- workflow status ----------
    def set_workflow_status(self, product_id: int, status: str) -> None:
        with self._tx() as cur:
            cur.execute("UPDATE products SET workflow_status=%s WHERE product_id=%s", (status, product_id))

    def mark_failed(self, product_id: int, stage: str, message: str) -> None:
        with self._tx() as cur:
            cur.execute("UPDATE products SET workflow_status='Failed', error_message=%s WHERE product_id=%s",
                        (f"[{stage}] {message}"[:2000], product_id))

    # ---------- assessment ----------
    def save_assessment(self, product_id, raw_text, translated_text, ingredients_text,
                        results: List[Dict[str, Any]], overall_status: str) -> None:
        """Replace-then-insert in one transaction so a resumed/retried run never duplicates ingredient rows."""
        with self._tx() as cur:
            cur.execute("DELETE FROM ingredient_results WHERE product_id=%s", (product_id,))
            cur.executemany(
                "INSERT INTO ingredient_results (product_id, ingredient_name, predicted_status, confidence_score,"
                " evidence_source, llm_reason) VALUES (%s,%s,%s,%s,%s,%s)",
                [(product_id, r["ingredient"], r["status"], float(r["confidence"]), r.get("source"),
                  r.get("llm_reason")) for r in results])
            cur.execute(
                "UPDATE products SET raw_ocr_text=%s, translated_text=%s, ingredient_text=%s, overall_status=%s "
                "WHERE product_id=%s",
                (raw_text, translated_text, ingredients_text, overall_status, product_id))

    # ---------- human verification ----------
    def open_verification(self, product_id: int) -> None:
        """Ensure exactly one Pending row exists and mark the product Awaiting Verification. Idempotent."""
        with self._tx() as cur:
            cur.execute("SELECT verification_id FROM staff_verification "
                        "WHERE product_id=%s AND verification_result='Pending'", (product_id,))
            if not cur.fetchone():
                cur.execute("INSERT INTO staff_verification (product_id, verification_result) VALUES (%s,'Pending')",
                            (product_id,))
            cur.execute("UPDATE products SET workflow_status='Awaiting Verification' WHERE product_id=%s",
                        (product_id,))

    def record_verification(self, product_id, staff_id, decision, remarks) -> str:
        """Write the decision onto the Pending row. Returns the STORED decision (DB is the source of truth),
        so a repeated resume cannot flip an earlier decision."""
        if decision not in ("Approved", "Rejected"):
            raise ValueError(f"Invalid decision: {decision!r}")
        with self._tx() as cur:
            cur.execute(
                "UPDATE staff_verification SET staff_id=%s, verification_result=%s, remarks=%s, verified_date=NOW() "
                "WHERE product_id=%s AND verification_result='Pending'",
                (staff_id, decision, remarks, product_id))
            cur.execute("SELECT verification_result FROM staff_verification "
                        "WHERE product_id=%s AND verification_result<>'Pending' ORDER BY verification_id DESC LIMIT 1",
                        (product_id,))
            row = cur.fetchone()
            if not row:
                raise RepositoryError("No verification record found for product")
            stored = row["verification_result"]
            cur.execute("UPDATE products SET workflow_status=%s WHERE product_id=%s",
                        ("Processing" if stored == "Approved" else "Rejected By Staff", product_id))
            return stored

    def list_pending(self) -> List[Dict[str, Any]]:
        with self._tx() as cur:
            cur.execute(
                "SELECT p.product_id, p.product_name, p.overall_status, sv.requested_date "
                "FROM products p JOIN staff_verification sv ON sv.product_id=p.product_id "
                "WHERE sv.verification_result='Pending' ORDER BY sv.requested_date")
            return cur.fetchall()

    def get_doubtful_ingredients(self, product_id: int) -> List[Dict[str, Any]]:
        with self._tx() as cur:
            cur.execute("SELECT ingredient_name, confidence_score, evidence_source, llm_reason FROM ingredient_results "
                        "WHERE product_id=%s AND predicted_status='Doubtful'", (product_id,))
            return cur.fetchall()

    # ---------- final results ----------
    def save_analysis(self, product_id, category, market: Dict[str, Any],
                      recommendation_text: str, source: str, model_name: Optional[str]) -> None:
        """Category + market metrics + recommendation + 'Completed' in ONE transaction (all or nothing)."""
        with self._tx() as cur:
            cur.execute("DELETE FROM market_analysis WHERE product_id=%s", (product_id,))
            cur.execute("DELETE FROM recommendations WHERE product_id=%s", (product_id,))
            cur.execute(
                "INSERT INTO market_analysis (product_id, average_price, average_rating, trend_score, sentiment_score,"
                " demand_score, competition_score, marketability_score, marketability_status) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (product_id, market["average_price"], market["average_rating"], market["trend_score"],
                 market["sentiment_score"], market["demand_score"], market["competition_score"],
                 market["marketability_score"], market["marketability_status"]))
            cur.execute("INSERT INTO recommendations (product_id, recommendation_text, source, model_name) "
                        "VALUES (%s,%s,%s,%s)", (product_id, recommendation_text, source, model_name))
            cur.execute("UPDATE products SET category=%s, workflow_status='Completed' WHERE product_id=%s",
                        (category, product_id))

    # ---------- read model for the distributor / web app ----------
    def get_product_summary(self, product_id: int) -> Dict[str, Any]:
        with self._tx() as cur:
            cur.execute("SELECT product_id, product_name, overall_status, workflow_status, category, error_message "
                        "FROM products WHERE product_id=%s", (product_id,))
            product = cur.fetchone()
            if not product:
                raise RepositoryError(f"Product {product_id} not found")
            cur.execute("SELECT * FROM market_analysis WHERE product_id=%s", (product_id,))
            product["market_analysis"] = cur.fetchone()
            cur.execute("SELECT recommendation_text, source FROM recommendations WHERE product_id=%s", (product_id,))
            product["recommendation"] = cur.fetchone()
            cur.execute("SELECT staff_id, verification_result, remarks, verified_date FROM staff_verification "
                        "WHERE product_id=%s ORDER BY verification_id", (product_id,))
            product["verification_history"] = cur.fetchall()
            return product
