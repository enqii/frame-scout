"""The image decoding module framescout_images: torch-free, shared by the engine and the evaluation tool."""
import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / 'framescout_images.py'
# what the module may import: Pillow and the optional decoders, never torch or numpy directly
# (rawpy brings numpy along); CI has no Pillow, so the module is imported only where it is installed
ALLOWED = sys.stdlib_module_names | {'PIL', 'pillow_heif', 'rawpy', 'framescout_core'}


def test_the_image_module_imports_neither_torch_nor_numpy_itself():
    imported = set()
    for node in ast.walk(ast.parse(IMAGES.read_text(encoding='utf-8'))):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split('.')[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add((node.module or '').split('.')[0])
    assert imported - ALLOWED == set()


def test_the_engine_and_the_evaluation_tool_share_the_image_module():
    tree = ast.parse(IMAGES.read_text(encoding='utf-8'))
    assert {'open_image', 'render_thumbnail'} <= {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    engine = ast.parse((ROOT / 'framescout_engine.py').read_text(encoding='utf-8'))
    # the engine decodes with it instead of a copy of its own
    assert not {'open_image', 'open_raw', 'raw_preview', 'render_thumbnail'} & {
        node.name for node in engine.body if isinstance(node, ast.FunctionDef)}
    assert any(isinstance(node, ast.ImportFrom) and node.module == 'framescout_images' for node in engine.body)


def test_rendering_a_thumbnail_loads_neither_torch_nor_the_cache_variables(tmp_path):
    # needs Pillow, so it is skipped in CI
    pytest.importorskip('PIL')
    script = ('import os, sys\n'
              'from PIL import Image\n'
              'import framescout_images\n'
              f'Image.new("RGB", (1200, 800), "red").save({str(tmp_path / "photo.jpg")!r})\n'
              f'framescout_images.render_thumbnail({str(tmp_path / "photo.jpg")!r}, {str(tmp_path / "thumb.jpg")!r})\n'
              'print(Image.open(sys.argv[1]).size, "torch" in sys.modules, os.environ.get("TORCH_HOME"))\n')
    names = ('TORCH_HOME', 'HF_HOME', 'YOLO_CONFIG_DIR', 'XDG_CACHE_HOME')
    env = {k: v for k, v in os.environ.items() if k not in names}
    result = subprocess.run([sys.executable, '-c', script, str(tmp_path / 'thumb.jpg')], cwd=ROOT,
                            capture_output=True, text=True, timeout=120, env=env)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().splitlines()[-1] == '(380, 253) False None'


def test_the_review_preview_is_an_upright_downscaled_jpeg(tmp_path):
    # needs Pillow, so it is skipped in CI; a portrait photo stored sideways with an EXIF
    # orientation comes out upright, its longer edge at most the preview size; a small photo
    # is not enlarged
    pytest.importorskip('PIL')
    script = ('import io, sys\n'
              'from PIL import Image\n'
              'import framescout_images\n'
              'big, small = sys.argv[1], sys.argv[2]\n'
              'exif = Image.Exif(); exif[framescout_images.ORIENTATION] = 6\n'
              'Image.new("RGB", (4000, 3000), "red").save(big, exif=exif)\n'
              'Image.new("RGB", (300, 200), "blue").save(small)\n'
              'for path in (big, small):\n'
              '    data = framescout_images.render_preview(path, 1600)\n'
              '    with Image.open(io.BytesIO(data)) as image:\n'
              '        print(image.format, image.size)\n')
    assert run_with_pillow(script, tmp_path / 'big.jpg', tmp_path / 'small.png') == [
        'JPEG (1200, 1600)', 'JPEG (300, 200)']


def run_with_pillow(script, *args):
    """The output lines of script, run with Pillow and framescout_images in a fresh interpreter."""
    result = subprocess.run([sys.executable, '-c', script, *map(str, args)], cwd=ROOT, capture_output=True, text=True,
                            timeout=300)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip().splitlines()


# outcome(path, **options): the size open_image gives, or why it fails; noise(width, height): an image
OUTCOME = ('import os, random, sys\n'
           'from PIL import Image\n'
           'import framescout_images\n'
           'def outcome(path, **options):\n'
           '    try:\n'
           '        return framescout_images.open_image(path, **options).size\n'
           '    except Exception as exc:\n'
           '        return "failed: " + type(exc).__name__\n'
           'def noise(width, height):\n'
           '    return Image.frombytes("RGB", (width, height), random.Random(0).randbytes(width * height * 3))\n')


def test_a_truncated_jpeg_decodes_as_far_as_its_data_goes(tmp_path):
    # needs Pillow, so it is skipped in CI; the missing part decodes gray instead of failing
    pytest.importorskip('PIL')
    script = OUTCOME + (
        'photo, cut = sys.argv[1], sys.argv[2]\n'
        'noise(900, 600).save(photo, quality=90)\n'
        'data = open(photo, "rb").read()\n'
        'open(cut, "wb").write(data[:len(data) // 2])\n'
        'print(outcome(cut), outcome(cut, min_size=200))\n')
    assert run_with_pillow(script, tmp_path / 'photo.jpg', tmp_path / 'cut.jpg')[-1] == '(900, 600) (450, 300)'


def test_strict_loading_holds_only_in_its_own_thread():
    # the decoding threads load other photos leniently while one HEIF image loads strictly
    pytest.importorskip('PIL')
    script = ('import threading\n'
              'from PIL import ImageFile\n'
              'import framescout_images\n'
              'seen = []\n'
              'with framescout_images._strict():\n'
              '    seen.append(bool(ImageFile.LOAD_TRUNCATED_IMAGES))\n'
              '    other = threading.Thread(target=lambda: seen.append(bool(ImageFile.LOAD_TRUNCATED_IMAGES)))\n'
              '    other.start(); other.join()\n'
              'seen.append(bool(ImageFile.LOAD_TRUNCATED_IMAGES))\n'
              'print(seen)\n')
    assert run_with_pillow(script)[-1] == '[False, True, True]'


@pytest.mark.parametrize('kind, suffix, module', [('HEIF', 'heic', 'pillow_heif'), ('AVIF', 'avif', 'PIL')],
                         ids=['heic', 'avif'])
def test_a_truncated_heif_or_avif_photo_fails(tmp_path, kind, suffix, module):
    # pillow-heif decodes a truncated HEIC all black where truncated images are
    # allowed, so it is always decoded strictly: it fails instead of being analyzed as a
    # black image. Pillow's own AVIF reader already rejects a truncated AVIF.
    pytest.importorskip('PIL')
    pytest.importorskip(module)
    script = OUTCOME + (
        'photo, kind = sys.argv[1], sys.argv[2]\n'
        'try:\n'
        '    noise(320, 240).save(photo, kind, quality=80)\n'
        'except Exception as exc:\n'
        '    print("no encoder:", exc); sys.exit()\n'
        'data = open(photo, "rb").read()\n'
        'print(outcome(photo))\n'
        'outcomes = []\n'
        'for part in (0.5, 0.9):\n'
        '    open(photo, "wb").write(data[:int(len(data) * part)])\n'
        '    outcomes += [outcome(photo), outcome(photo, min_size=100)]\n'
        'print(sorted(set(map(str, outcomes))))\n')
    lines = run_with_pillow(script, tmp_path / f'photo.{suffix}', kind)
    if lines[-1].startswith('no encoder:'):
        pytest.skip(f'cannot write {kind} here ({lines[-1]})')
    whole, truncated = lines[-2:]
    assert whole == '(320, 240)'
    # cuts well inside the image data, and any error class (a library update may
    # change it): what matters is that each fails, never with a size (an image decoded from
    # part of the data)
    outcomes = ast.literal_eval(truncated)
    assert outcomes and all(text.startswith('failed: ') for text in outcomes), outcomes
