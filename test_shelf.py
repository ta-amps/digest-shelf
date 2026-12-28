from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import IsolatedAsyncioTestCase
from digest import parse, SqliteBackend

class Shelf(IsolatedAsyncioTestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store=SqliteBackend(Path(tmp.name)/'index.db')
        self.item=dict(subject='Final proof',summary='Resupply 120 units',email_id='order:12',
                       received_at='2026-11-23T18:20:00-08:00',raw_email_excerpt='omit',sender='omit')

    async def test_revised_digest(self):
        await self.store.save_digest(parse(self.item))
        await self.store.save_digest(parse(dict(self.item,summary='Hold shipment')))
        self.assertEqual(len(await self.store.list_digests()),1)
        self.assertEqual(await self.store.search_digests('Resupply'),[])
        row,=await self.store.search_digests('shipment')
        self.assertEqual(row.email_id,'order:12')
        self.assertEqual((row.sender,row.raw_email_excerpt),('',''))

    def test_offset(self):
        self.assertEqual(parse(self.item).received_at.isoformat(),'2026-11-24T02:20:00')
        with self.assertRaises(ValueError):
            parse(dict(self.item, received_at='2026-11-23T18:20:00'))

    async def test_literal(self):
        await self.store.save_digest(parse(self.item))
        self.assertEqual(await self.store.search_digests('%'),[])
        self.assertEqual(await self.store.search_digests('_'),[])
