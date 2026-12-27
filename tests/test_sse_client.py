import unittest
from codecs import BOM_UTF8

from zhipuai.utils.sse_client import SSEClient


class EventStreamTests(unittest.TestCase):
    def test_mixed_line_endings_at_every_chunk_boundary(self):
        raw = "data: 一\r\ndata: 二\n\r\ndata: three\r\ndata: four\r\rdata: tail".encode()
        for cut in range(len(raw) + 1):
            with self.subTest(cut=cut):
                stream = [raw[:cut], b"", raw[cut:]]
                self.assertEqual([e.data for e in SSEClient(stream).events()],
                                 ["一\n二", "three\nfour", "tail"])

    def test_split_crlf_is_one_line_break(self):
        raw = b"event: add\r\nid: 4\r\ndata: first\r\ndata: second\r\n\r\n"
        event, = SSEClient(bytes([b]) for b in raw).events()
        self.assertEqual((event.event, event.id, event.data), ("add", "4", "first\nsecond"))

    def test_byte_order_mark_only_at_stream_start(self):
        raw = BOM_UTF8 + b"data: first\n\ndata: " + BOM_UTF8 + b"second\n\n"
        self.assertEqual([e.data for e in SSEClient(bytes([b]) for b in raw).events()],
                         ["first", "\ufeffsecond"])
