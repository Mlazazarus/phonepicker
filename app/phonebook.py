from __future__ import annotations

import csv
import os
import re
import secrets
import tempfile
import threading
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class PhoneBook:
    """
    CSV-backed phonebook with:
      - Auto-added/incremented Called column
      - Auto-expansion of multi-number cells into one row per number (persisted back to CSV)
    """

    def __init__(
        self,
        csv_path: Path,
        number_column: str,
        called_column: str = "Called",
        display_fullname_col: str = "Full name",
        display_jobtitle_col: str = "Job title",
        display_subrole_col: str = "Sub Role",
        display_industry_col: str = "Industry",
        display_company_col: str = "Company Name",
        display_location_col: str = "Location",
        display_emails_col: str = "Emails",
        display_linkedin_col: str = "LinkedIn Url",
    ) -> None:
        self.csv_path = csv_path
        self.number_column = number_column
        self.called_column = called_column

        self.display_fullname_col = display_fullname_col
        self.display_jobtitle_col = display_jobtitle_col
        self.display_subrole_col = display_subrole_col
        self.display_industry_col = display_industry_col
        self.display_company_col = display_company_col
        self.display_location_col = display_location_col
        self.display_emails_col = display_emails_col
        self.display_linkedin_col = display_linkedin_col

        self._lock = threading.Lock()

        self._fieldnames: List[str] = []
        self._rows: List[Dict[str, str]] = []
        self._index: Dict[str, int] = {}

        self._num_key = ""
        self._called_key = ""
        self._name_key = ""
        self._title_key = ""
        self._subrole_key = ""
        self._industry_key = ""
        self._company_key = ""
        self._location_key = ""
        self._emails_key = ""
        self._linkedin_key = ""

        self._load_and_maybe_upgrade_csv()

    # ---------- parsing helpers ----------

    @staticmethod
    def normalize_phone(raw: str) -> str:
        """Keep leading '+', strip other non-digits."""
        if raw is None:
            return ""
        s = str(raw).strip().replace("\u200b", "")
        if not s:
            return ""
        if s.startswith("+"):
            digits = "".join(ch for ch in s[1:] if ch.isdigit())
            return "+" + digits if digits else ""
        return "".join(ch for ch in s if ch.isdigit())

    @staticmethod
    def _as_int(value: str) -> int:
        try:
            return int(str(value).strip())
        except Exception:
            return 0

    def _resolve_col(self, field_map: Dict[str, str], desired: str) -> str:
        return field_map.get(desired.strip().lower(), "")

    def _extract_phone_numbers(self, raw: str) -> List[str]:
        """
        Extract multiple phone numbers from a cell that may contain:
          - commas
          - newlines
          - spaces
          - mixed formatting
        Returns a list of NORMALIZED numbers (e.g. +19165550123 or 8585551212).
        """
        if raw is None:
            return []
        s = str(raw).strip()
        if not s:
            return []

        # Find "phone-like" sequences. This handles commas/newlines/spaces well.
        # Example: "+1 916-835-9192, +1 916-838-6537"
        pattern = r"\+?\d[\d\-\(\)\s\.]{6,}\d"
        candidates = re.findall(pattern, s)

        # Fallback: if regex finds nothing, split by common separators
        if not candidates:
            candidates = re.split(r"[,\n;/|]+", s)

        out: List[str] = []
        seen = set()
        for c in candidates:
            n = self.normalize_phone(c)
            # filter very short junk (extensions etc.)
            digits_only = "".join(ch for ch in n if ch.isdigit())
            if not n or len(digits_only) < 7:
                continue
            if n not in seen:
                out.append(n)
                seen.add(n)
        return out

    # ---------- CSV load/upgrade ----------

    def _load_and_maybe_upgrade_csv(self) -> None:
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV not found: {self.csv_path}")

        with self.csv_path.open("r", newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                raise ValueError("CSV has no header row.")
            self._fieldnames = list(reader.fieldnames)

            field_map = {name.strip().lower(): name for name in self._fieldnames}

            self._num_key = self._resolve_col(field_map, self.number_column)
            if not self._num_key:
                raise ValueError(
                    f"Column '{self.number_column}' not found. Available columns: {self._fieldnames}"
                )

            called_key = self._resolve_col(field_map, self.called_column)

            # Display keys (best-effort)
            self._name_key = self._resolve_col(field_map, self.display_fullname_col)
            self._title_key = self._resolve_col(field_map, self.display_jobtitle_col)
            self._subrole_key = self._resolve_col(field_map, self.display_subrole_col)
            self._industry_key = self._resolve_col(field_map, self.display_industry_col)
            self._company_key = self._resolve_col(field_map, self.display_company_col)
            self._location_key = self._resolve_col(field_map, self.display_location_col)
            self._emails_key = self._resolve_col(field_map, self.display_emails_col)
            self._linkedin_key = self._resolve_col(field_map, self.display_linkedin_col)

            rows: List[Dict[str, str]] = []
            for row in reader:
                rows.append({k: (row.get(k, "") or "") for k in self._fieldnames})

        upgraded = False

        # Ensure Called column exists
        if not called_key:
            called_key = self.called_column
            self._fieldnames.append(called_key)
            for r in rows:
                r[called_key] = "0"
            upgraded = True
        else:
            for r in rows:
                r[called_key] = str(self._as_int(r.get(called_key, "0")))

        self._called_key = called_key

        # EXPAND multi-number cells into separate rows
        expanded_rows: List[Dict[str, str]] = []
        did_expand = False

        for r in rows:
            raw_phone_cell = (r.get(self._num_key, "") or "").strip()
            numbers = self._extract_phone_numbers(raw_phone_cell)

            if len(numbers) <= 1:
                # Keep as-is, but if exactly one extracted number exists, normalize the cell to that
                if len(numbers) == 1:
                    if raw_phone_cell != numbers[0]:
                        r[self._num_key] = numbers[0]
                        did_expand = True
                expanded_rows.append(r)
                continue

            # Multiple numbers -> duplicate row for each number
            did_expand = True
            base_called = r.get(self._called_key, "0")  # keep original called count per new row
            for n in numbers:
                rr = dict(r)
                rr[self._num_key] = n
                rr[self._called_key] = base_called
                expanded_rows.append(rr)

        self._rows = expanded_rows

        # Build index: normalized phone -> row index
        idx_map: Dict[str, int] = {}
        for i, r in enumerate(self._rows):
            norm = self.normalize_phone(r.get(self._num_key, ""))
            if norm:
                idx_map[norm] = i
        self._index = idx_map

        # If we changed structure (added Called OR expanded), persist back to CSV once
        if upgraded or did_expand:
            self._atomic_write_csv()

    def _atomic_write_csv(self) -> None:
        target_dir = self.csv_path.parent
        target_dir.mkdir(parents=True, exist_ok=True)

        fd, tmp_path = tempfile.mkstemp(prefix=".tmp_", suffix=".csv", dir=str(target_dir))
        os.close(fd)
        tmp = Path(tmp_path)

        try:
            with tmp.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self._fieldnames, extrasaction="ignore")
                writer.writeheader()
                for r in self._rows:
                    out = {k: r.get(k, "") for k in self._fieldnames}
                    writer.writerow(out)
            tmp.replace(self.csv_path)
        finally:
            if tmp.exists():
                try:
                    tmp.unlink()
                except Exception:
                    pass

    # ---------- selection / counting ----------

    def counts(self) -> Tuple[int, int]:
        called_rows = 0
        uncalled_rows = 0
        for r in self._rows:
            if not self.normalize_phone(r.get(self._num_key, "")):
                continue
            c = self._as_int(r.get(self._called_key, "0"))
            if c > 0:
                called_rows += 1
            else:
                uncalled_rows += 1
        return called_rows, uncalled_rows

    def pick_next(self) -> Optional[dict]:
        candidates_zero: List[int] = []
        candidates_min: List[int] = []
        min_called: Optional[int] = None

        for i, r in enumerate(self._rows):
            norm = self.normalize_phone(r.get(self._num_key, ""))
            if not norm:
                continue
            c = self._as_int(r.get(self._called_key, "0"))
            if c == 0:
                candidates_zero.append(i)
            else:
                if min_called is None or c < min_called:
                    min_called = c
                    candidates_min = [i]
                elif c == min_called:
                    candidates_min.append(i)

        if candidates_zero:
            idx = secrets.choice(candidates_zero)
        elif candidates_min:
            idx = secrets.choice(candidates_min)
        else:
            return None

        r = self._rows[idx]
        raw_phone = (r.get(self._num_key, "") or "").strip()
        norm = self.normalize_phone(raw_phone)
        called_count = self._as_int(r.get(self._called_key, "0"))

        def g(key: str) -> str:
            return (r.get(key, "") or "").strip() if key else ""

        return {
            "number": norm,
            "phone_display": raw_phone,
            "tel_uri": f"tel:{norm}",
            "called_count": called_count,

            "full_name": g(self._name_key),
            "job_title": g(self._title_key),
            "sub_role": g(self._subrole_key),
            "industry": g(self._industry_key),

            # mini profile mapping from your header row
            "company_name": g(self._company_key),
            "location": g(self._location_key),
            "emails": g(self._emails_key),
            "linkedin_url": g(self._linkedin_key),
        }

    def mark_called(self, normalized_number: str) -> bool:
        n = self.normalize_phone(normalized_number)
        if not n:
            return False

        with self._lock:
            idx = self._index.get(n)
            if idx is None:
                return False

            cur = self._as_int(self._rows[idx].get(self._called_key, "0"))
            self._rows[idx][self._called_key] = str(cur + 1)
            self._atomic_write_csv()
            return True
