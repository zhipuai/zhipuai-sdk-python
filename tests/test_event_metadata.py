import unittest

from zhipuai.utils.sse_client import Event, SSEClient


class EventMetadataTests(unittest.TestCase):
    def test_metadata_is_private_to_each_decoded_event(self):
        events = SSEClient([b"data: one\n\ndata: two\n\n"]).events()
        first = next(events)
        self.addCleanup(first.meta.clear)
        first.meta["annotation"] = "first only"
        self.assertEqual(next(events).meta, {})

    def test_metadata_is_not_shared_between_clients(self):
        first = next(SSEClient([b"data: one\n\n"]).events())
        self.addCleanup(first.meta.clear)
        first.meta["annotation"] = "local"
        self.assertEqual(next(SSEClient([b"data: other\n\n"]).events()).meta, {})

    def test_explicit_metadata_is_preserved(self):
        meta = {"usage": 3}
        self.assertIs(Event(meta=meta).meta, meta)
        event = next(SSEClient([b"meta: value\ndata: text\n\n"]).events())
        self.assertEqual(event.meta, "value")
