from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
RENDERER_PATH = ROOT / "learn-from-session" / "scripts" / "render_workbook.py"


def load_renderer():
    spec = spec_from_file_location("render_workbook", RENDERER_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load renderer module")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RendererApiTests(unittest.TestCase):
    def test_renderer_exposes_the_supported_api(self) -> None:
        renderer = load_renderer()

        for name in ("load_workbook", "validate_workbook", "render_workbook", "write_workbook"):
            self.assertTrue(callable(getattr(renderer, name, None)), f"Missing callable: {name}")


if __name__ == "__main__":
    unittest.main()
