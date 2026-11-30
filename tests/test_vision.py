import json
from types import SimpleNamespace

import pytest

from kavach.vision import ImageReader, ImageReadError, sniff_type

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 50
JPEG = b"\xff\xd8\xff\xe0" + b"0" * 50


def fake_reader(content=None, error=None, seen=None):
    def create(**kwargs):
        if seen is not None:
            seen.update(kwargs)
        if error:
            raise error
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return ImageReader(api_key="", model="vision-test", client=client)


def test_sniff_type_uses_bytes():
    assert sniff_type(PNG) == "image/png"
    assert sniff_type(JPEG) == "image/jpeg"
    assert sniff_type(b"RIFF1234WEBPxxxx") == "image/webp"
    assert sniff_type(b"<html>") is None


def test_reads_text_and_sends_data_uri():
    seen = {}
    reader = fake_reader(json.dumps({"text": "Your SBI KYC expired", "has_message": True}), seen=seen)
    assert reader.read(PNG) == "Your SBI KYC expired"
    image_part = seen["messages"][0]["content"][1]
    assert image_part["image_url"]["url"].startswith("data:image/png;base64,")
    assert seen["model"] == "vision-test"


@pytest.mark.parametrize("image", [b"", b"not an image", b"\x89PNG\r\n\x1a\n" + b"0" * (5 * 1024 * 1024)])
def test_rejects_bad_images(image):
    with pytest.raises(ImageReadError):
        fake_reader("{}").read(image)


NO_MESSAGE = ["not json", json.dumps({"text": ""}), json.dumps({"text": "x", "has_message": False})]


@pytest.mark.parametrize("content", NO_MESSAGE)
def test_no_message_found(content):
    with pytest.raises(ImageReadError):
        fake_reader(content).read(PNG)
