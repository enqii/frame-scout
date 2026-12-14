"""Image decoding of FrameScout: photos as upright RGB images, gallery thumbnails and previews.

Needs Pillow and, for AVIF, HEIC/HEIF and camera RAW photos, pillow-heif and rawpy,
but neither torch nor numpy: the engine decodes photos with it, and the evaluation tool
(framescout_eval.py pool) renders the thumbnails its labelling page lacks without loading
the engine, its torch import and the engine's cache variables; the app renders the large
preview of its review dialog with it. Importing it registers the HEIF decoder with Pillow
and sets Pillow's limits for large and truncated files, for every program that imports it.
"""
import io
import threading
from contextlib import contextmanager
from pathlib import Path

from PIL import Image, ImageFile, ImageOps

from framescout_core.names import RAW_EXT
from framescout_core.photos import available_decoders, missing_decoder, raw_preview_transpose, raw_preview_usable
from framescout_core.pipeline import DRAFT_REDUCING_GAP

# pillow-heif and rawpy are in requirements.txt; an older installation without them still
# runs and skips those photos with a note. The app checks the same way (available_decoders),
# so both agree.
DECODERS = available_decoders()
if DECODERS.heif:
    from pillow_heif import register_heif_opener
    register_heif_opener()
if DECODERS.raw:
    import rawpy


class _LenientUnlessStrict:
    """The value of ImageFile.LOAD_TRUNCATED_IMAGES: true, except in a thread inside _strict().

    Pillow (and pillow-heif) only ask for its truth value when they load an image, so a
    HEIF image can be loaded strictly while the other decoding threads keep loading
    truncated JPEGs as far as their data goes; tests/test_images.py pins how Pillow uses it.
    """

    def __init__(self):
        self._local = threading.local()

    def __bool__(self):
        return not getattr(self._local, 'strict', False)

    def __repr__(self):
        return f'{type(self).__name__}(now {bool(self)})'


_LOAD_TRUNCATED = _LenientUnlessStrict()


@contextmanager
def _strict():
    """Load images in this thread as Pillow does by default: a truncated or damaged one raises."""
    before = getattr(_LOAD_TRUNCATED._local, 'strict', False)
    _LOAD_TRUNCATED._local.strict = True
    try:
        yield
    finally:
        _LOAD_TRUNCATED._local.strict = before


Image.MAX_IMAGE_PIXELS = 160_000_000
ImageFile.LOAD_TRUNCATED_IMAGES = _LOAD_TRUNCATED
# formats whose truncated images decode without any of their pixels: always loaded
# strictly (_open); Pillow's own AVIF reader already rejects a truncated AVIF
_STRICT_FORMATS = ('HEIF', 'AVIF')
# EXIF tag of the image orientation
ORIENTATION = 0x0112
THUMBNAIL_SIZE = 380


def open_image(path, min_size=None):
    """Open path as an upright RGB image.

    With min_size, a JPEG is decoded at 1/2, 1/4 or 1/8 scale (Image.draft) as long as
    both edges stay at least min_size pixels long; other formats ignore it. A camera
    RAW file is read with open_raw. A JPEG whose data ends early or is damaged decodes
    with the missing part gray (LOAD_TRUNCATED_IMAGES); a truncated HEIC/HEIF raises,
    since it would decode all black.
    """
    suffix = Path(path).suffix.lower()
    # e.g. a HEIC reference image without pillow-heif: say why instead of a decoder error;
    # other extensions are left to Pillow (a reference image can be any format)
    reason = missing_decoder(suffix, DECODERS)
    if reason:
        raise OSError(reason)
    if suffix in RAW_EXT:
        return open_raw(path, min_size)
    return _open(path, min_size)


def _open(path, min_size=None):
    """Return path as an upright RGB image.

    A HEIF image (_STRICT_FORMATS) is always loaded strictly: pillow-heif decodes a
    truncated one all black where truncated images are allowed, which is no part of the photo.
    """
    with Image.open(path) as image:
        if min_size:
            image.draft(None, (min_size, min_size))
        if image.format in _STRICT_FORMATS:
            with _strict():
                image.load()
        return ImageOps.exif_transpose(image).convert('RGB')


def open_raw(path, min_size=None):
    """Open the camera RAW file path as an upright RGB image.

    The preview the camera embedded is used if it is large enough and can be read
    (raw_preview); otherwise the sensor data is decoded at half size with the camera's
    white balance, and LibRaw turns that image upright itself.
    """
    with rawpy.imread(str(path)) as raw:
        preview = raw_preview(raw, min_size)
        if preview is None:
            preview = Image.fromarray(raw.postprocess(half_size=True, use_camera_wb=True, output_bps=8))
    return preview.convert('RGB')


def raw_preview(raw, min_size=None):
    """Return the upright preview embedded in the rawpy file raw, or None if there is no usable one.

    A JPEG or bitmap preview is usable if its longer edge is long enough
    (raw_preview_usable); a JPEG preview is drafted with min_size like any JPEG. A preview
    that cannot be read (corrupt, truncated, unknown format) is not usable either, so the
    caller falls back to the sensor data instead of failing the photo.
    """
    try:
        thumb = raw.extract_thumb()
        if thumb.format == rawpy.ThumbFormat.JPEG:
            with Image.open(io.BytesIO(thumb.data)) as image:
                if not raw_preview_usable(*image.size):
                    return None
                if min_size:
                    image.draft(None, (min_size, min_size))
                turn = raw_preview_transpose(image.getexif().get(ORIENTATION), raw.sizes.flip)
                # both load the pixels before the file closes
                image = ImageOps.exif_transpose(image) if turn == 'exif' else image.convert('RGB')
        elif thumb.format == rawpy.ThumbFormat.BITMAP:
            image = Image.fromarray(thumb.data)
            if not raw_preview_usable(*image.size):
                return None
            turn = raw_preview_transpose(None, raw.sizes.flip)
        else:
            return None
        if turn not in (None, 'exif'):
            image = image.transpose(getattr(Image.Transpose, turn))
        return image
    except (rawpy.LibRawError, OSError, ValueError, SyntaxError):
        # LibRawError covers a missing or unsupported thumbnail; Pillow raises OSError
        # (UnidentifiedImageError), ValueError or SyntaxError for broken image data
        return None


def render_thumbnail(path, target):
    """Write the gallery thumbnail of the photo path to target (a .jpg name).

    Decoded at reduced scale like an unloaded image in Image.thumbnail. The
    evaluation tool renders the thumbnails its labelling page lacks with it.
    """
    im = open_image(path, DRAFT_REDUCING_GAP * THUMBNAIL_SIZE)
    im.thumbnail((THUMBNAIL_SIZE, THUMBNAIL_SIZE)); im.save(target, quality=82)


def render_preview(path, size):
    """Return the large preview of the photo path as JPEG bytes, its longer edge at most size pixels.

    For the app's review dialog: decoded at reduced scale like a thumbnail (render_thumbnail)
    and downscaled in memory, never enlarged and never written to a file.
    """
    im = open_image(path, size)
    im.thumbnail((size, size))
    buffer = io.BytesIO()
    im.save(buffer, format='JPEG', quality=85)
    return buffer.getvalue()
