"""Save or search prepared summaries locally. No mailbox connection."""
import argparse
import asyncio
from datetime import datetime, timezone
from pathlib import Path
import json
import sys
from shelf import Digest, SqliteBackend


def parse(item):
    """Normalize time to UTC before storing the timezone-free SQLite timestamp."""
    moment = datetime.fromisoformat(item['received_at'])
    if moment.tzinfo is None:
        raise ValueError('received_at must specify a UTC offset')
    for key in ('email_id', 'subject', 'summary'):
        if not isinstance(item[key], str) or not item[key].strip():
            raise ValueError(f'Expected a non-empty {key}')
    return Digest(email_id=item['email_id'], sender='', subject=item['subject'],
                  received_at=moment.astimezone(timezone.utc).replace(tzinfo=None),
                  summary=item['summary'])


async def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('database',type=Path)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--load', action='store_true',help='read JSON lines from stdin')
    mode.add_argument('--find')
    args=p.parse_args()
    db=SqliteBackend(args.database)
    if args.load:
        for row in sys.stdin:
            if row.strip():
                await db.save_digest(parse(json.loads(row)))
    else:
        for row in await db.search_digests(args.find):
            print(json.dumps({'subject':row.subject,'received_at':row.received_at.isoformat()+'Z',
                              'summary':row.summary}))


if __name__ == '__main__':
    asyncio.run(main())
