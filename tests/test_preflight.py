import unittest
from unittest.mock import patch
from phielastic.preflight import decode_console,parse_gpu,parse_wsl,screen,collect
GPU="NVIDIA GeForce RTX 5070, 600.10, 12227, 11000, 0"
class PreflightTests(unittest.TestCase):
    def test_gpu_valid(self):
        self.assertEqual(parse_gpu(GPU)[0]["free_mib"],11000)
    def test_gpu_unavailable(self):
        with self.assertRaises(ValueError):parse_gpu("NVIDIA GeForce RTX 5070, 600.10, 12227, N/A, 0")
    def test_gpu_bad_range(self):
        with self.assertRaises(ValueError):parse_gpu("NVIDIA GeForce RTX 5070, 600.10, 12227, 13000, 0")
    def test_gpu_bad_identity(self):
        with self.assertRaises(ValueError):parse_gpu("bad/path, 600.10, 12227, 11000, 0")
    def test_utf16(self):
        self.assertEqual(decode_console("  NAME STATE VERSION\r\n* Ubuntu Running 2\r\n".encode("utf-16-le")),"  NAME STATE VERSION\r\n* Ubuntu Running 2\r\n")
    def test_oversize(self):
        with self.assertRaises(ValueError):decode_console(b"x"*65537)
    def test_wsl(self):
        self.assertEqual(parse_wsl("NAME STATE VERSION\n* Ubuntu Running 2\n  Debian Stopped 1"),[2,1])
    def test_wsl_empty(self):
        self.assertEqual(parse_wsl("NAME STATE VERSION"),[])
    def test_wsl_localized_or_malformed(self):
        with self.assertRaises(ValueError):parse_wsl("unexpected output")
    def test_holds(self):
        self.assertEqual(screen(parse_gpu(GPU),[2],9000,20000,{"matches_operator_digest":True},[]),[])
    def test_missing_model(self):
        self.assertIn("MODEL_IDENTITY_MISSING",screen(parse_gpu(GPU),[2],9000,20000,None,[]))
    def test_model_mismatch(self):
        self.assertIn("MODEL_DIGEST_NOT_MATCHED",screen(parse_gpu(GPU),[2],9000,20000,{"matches_operator_digest":False},[]))
    def test_multiple_gpus(self):
        self.assertIn("TARGET_GPU_NOT_SOLE_OBSERVED_DEVICE",screen(parse_gpu(GPU+"\n"+GPU),[2],9000,20000,None,[]))
    def test_query_error(self):
        self.assertIn("QUERY_ERROR",screen(None,None,None,None,None,["ERROR"]))
    def test_low_resources(self):
        h=screen(parse_gpu(GPU.replace("11000","1000")),[1],1000,1000,None,[])
        self.assertTrue({"GPU_HEADROOM_OR_ACTIVITY","WSL2_NOT_OBSERVED","RAM_RESERVE","DISK_SCREEN"}.issubset(h))
    @patch("phielastic.preflight.platform.system",return_value="Linux")
    @patch("phielastic.preflight.query",side_effect=AssertionError("should never query"))
    def test_non_windows_holds_without_queries(self,query,system):
        r=collect()
        self.assertEqual(r["status"],"HOLD")
        self.assertFalse(r["execution_allowed"])
        self.assertFalse(r["production_authorized"])
