"""publish 재시도: 컨테이너를 아직 못 찾는 오류만 기다렸다가 다시 한다."""
import unittest
from unittest import mock

from publisher import threads
from publisher.threads import Threads, ThreadsError

NOT_FOUND = ThreadsError("POST 9/threads_publish 실패 (HTTP 400): {'code': 24, 'error_subcode': 4279009, 'error_user_title': 'Media Not Found'}")
OTHER = ThreadsError("POST 9/threads_publish 실패 (HTTP 400): {'code': 10}")


class PublishRetryTests(unittest.TestCase):
    def run_publish(self, effects):
        th = Threads("token", "9")
        with mock.patch.object(th, "_req", side_effect=effects) as req, mock.patch.object(threads.time, "sleep") as sleep:
            try:
                return th.publish("c1"), req.call_count, sleep.call_count
            except ThreadsError:
                return None, req.call_count, sleep.call_count

    def test_first_try(self):
        self.assertEqual(self.run_publish([{"id": "m1"}]), ("m1", 1, 0))

    def test_media_not_found_then_ok(self):
        self.assertEqual(self.run_publish([NOT_FOUND, NOT_FOUND, {"id": "m1"}]), ("m1", 3, 2))

    def test_media_not_found_gives_up(self):
        self.assertEqual(self.run_publish([NOT_FOUND] * 4), (None, 4, 3))

    def test_other_error_is_not_retried(self):
        self.assertEqual(self.run_publish([OTHER, {"id": "m1"}]), (None, 1, 0))


if __name__ == "__main__":
    unittest.main()
