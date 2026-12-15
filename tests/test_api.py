import io
import zipfile


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "Active"


def test_upload(client):
    response = client.post(
        "/upload",
        files={"file": ("sample.txt", b"Hello LANdrop", "text/plain")},
    )

    assert response.status_code == 201

    data = response.json()

    assert data["original_name"] == "sample.txt"
    assert data["size_bytes"] == 13
    assert "file_id" in data


def test_list_files(client):
    client.post(
        "/upload",
        files={"file": ("sample.txt", b"hello", "text/plain")},
    )

    response = client.get("/files")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["original_name"] == "sample.txt"


def test_download_integrity(client):
    original_content = b"LANdrop file integrity test"

    upload = client.post(
        "/upload",
        files={"file": ("sample.txt", original_content, "text/plain")},
    )

    file_id = upload.json()["file_id"]

    response = client.get(f"/files/{file_id}")

    assert response.status_code == 200
    assert response.content == original_content


def test_invalid_file_id(client):
    response = client.get("/files/nonexistent")

    assert response.status_code == 404


def test_empty_file_list(client):
    response = client.get("/files")

    assert response.status_code == 200
    assert response.json() == []


def test_download_all(client):
    client.post(
        "/upload",
        files={"file": ("first.txt", b"first", "text/plain")},
    )

    client.post(
        "/upload",
        files={"file": ("second.txt", b"second", "text/plain")},
    )

    response = client.get("/download-all")

    assert response.status_code == 200

    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        assert archive.read("first.txt") == b"first"
        assert archive.read("second.txt") == b"second"


def test_download_all_empty(client):
    response = client.get("/download-all")

    assert response.status_code == 404
