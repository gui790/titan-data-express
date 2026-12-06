"""Data Express: local CSV cleanup. Python 3.10+, standard library only."""
import argparse
import csv
import json
import re
from pathlib import Path

def clean(source, destination, delimiter=";", encoding="utf-8-sig"):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError("Use a different output file.")
    if source.stat().st_size > 5_000_000:
        raise ValueError("File exceeds 5 MB.")
    with source.open(encoding=encoding, newline="") as f:
        reader = csv.reader(f, delimiter=delimiter, strict=True)
        header = [v.strip() for v in next(reader, [])]
        if not header or not all(header) or len(set(header)) != len(header):
            raise ValueError("Invalid or duplicate headers.")
        seen, output = set(), []
        stats = dict(input=0, output=0, duplicates=0, blank=0, empty=0, neutralized=0)
        def safe(v):
            if v and v[0] in "=+-@\t\r\n＝＋－＠" and not re.fullmatch(r"[+-][0-9]+(?:[.,][0-9]+)?", v):
                stats["neutralized"] += 1
                return "'" + v
            return v
        for row in reader:
            stats["input"] += 1
            if stats["input"] > 10000:
                raise ValueError("Limit: 10000 rows.")
            row = tuple(v.strip() for v in row)
            if not any(row):
                stats["blank"] += 1
                continue
            if len(row) != len(header):
                raise ValueError(f"Invalid column count at record {stats['input']}.")
            if row in seen:
                stats["duplicates"] += 1
                continue
            seen.add(row)
            stats["empty"] += row.count("")
            output.append([safe(v) for v in row])
        stats["output"] = len(output)
        safe_header = [safe(v) for v in header]
    with destination.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=delimiter, quoting=csv.QUOTE_ALL)
        writer.writerow(safe_header)
        writer.writerows(output)
    return stats

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    p.add_argument("destination")
    p.add_argument("--delimiter", choices=[";", ",", "\t"], default=";")
    p.add_argument("--encoding", choices=["utf-8-sig", "cp1252"], default="utf-8-sig")
    a = p.parse_args()
    print(json.dumps(clean(a.source, a.destination, a.delimiter, a.encoding), ensure_ascii=False))
