"""Helper for the presentation: simulate tampering, then restore.

Usage:
    python tamper_demo.py record  <certificate_id>   # change the student's name in the certificate table
    python tamper_demo.py block   <block_index>      # change a block's stored hash
"""
import sys
from database import get_connection

if len(sys.argv) != 3 or sys.argv[1] not in ("record", "block"):
    print(__doc__)
    sys.exit(1)

mode, target = sys.argv[1], sys.argv[2]
with get_connection() as conn:
    if mode == "record":
        cur = conn.execute(
            "UPDATE certificates SET student_name = 'TAMPERED NAME' WHERE certificate_id = ?", (target,))
    else:
        cur = conn.execute(
            "UPDATE blocks SET hash = 'deadbeef' WHERE block_index = ?", (int(target),))
print("Tampered." if cur.rowcount else "Nothing matched - check the ID / index.")
