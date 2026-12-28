# Digest Shelf

Search previously prepared summaries on a local machine. A corrected order confirmation should replace the old summary when the source identifier stays the same. The command-line importer stores the identifier, subject, summary and received time. It ignores extra input fields, including sender and raw message text.

## Try a correction

With Python 3.11 and SQLAlchemy 2 installed, run the following example in a new directory containing this checkout.

```sh
python -m pip install -r requirements.txt
python digest.py sample.db --load <<'END'
{"email_id":"order:12","subject":"Proof","summary":"Resupply 120 units","received_at":"2026-11-23T18:20:00-08:00"}
{"email_id":"order:12","subject":"Proof","summary":"Hold shipment","received_at":"2026-11-23T18:20:00-08:00"}
END
python digest.py sample.db --find shipment
python -m unittest -v
```

The second row updates the first. Search returns one result at `2026-11-24T02:20:00Z`. Received times need an explicit UTC offset. A query containing `%` or `_` searches for those literal characters. The default search returns at most 20 matches with the newest first.

## Operating limits

The database is a local SQLite file. It is unencrypted, and subjects and summaries may contain private information. Keep it out of source control. The program has no mailbox connection. It takes one JSON object per line and commits each record separately. If an import stops on a bad line, fix that line and rerun with the same IDs.

[The storage interface](shelf/base.py) also supports optional fields for direct Python clients. The command above uses a deliberately small subset.
