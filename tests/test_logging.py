import logging
import unittest
from services.logger import logger


class TestLogging(unittest.TestCase):
    def test_logger_is_configured(self):
        self.assertIsInstance(logger, logging.Logger)
        self.assertEqual(logger.name, "FinSight")
        self.assertTrue(logger.handlers or logging.getLogger().handlers)


if __name__ == "__main__":
    unittest.main()
