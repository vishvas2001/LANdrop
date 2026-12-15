from landrop.database import (
    delete_expired_files,
    get_file,
    init_db,
    insert_file,
    list_files,
)


def make_record():
    return {
        "file_id": "test-001",
        "original_name": "sample.txt",
        "stored_path": "uploads/test-001",
        "size_bytes": 100,
        "created_at": "2026-12-15T10:00:00+00:00",
        "expires_at": "2026-12-15T10:15:00+00:00",
    }


def test_insert_and_retrieve(tmp_path):
    db_path = str(tmp_path / "test.db")

    init_db(db_path)

    record = make_record()
    insert_file(record, db_path)

    result = get_file("test-001", db_path)

    assert result == record


def test_missing_file(tmp_path):
    db_path = str(tmp_path / "test.db")

    init_db(db_path)

    assert get_file("missing", db_path) is None


def test_list_files(tmp_path):
    db_path = str(tmp_path / "test.db")

    init_db(db_path)
    insert_file(make_record(), db_path)

    assert len(list_files(db_path)) == 1


def test_delete_expired_files(tmp_path):
    db_path = str(tmp_path / "test.db")

    init_db(db_path)
    insert_file(make_record(), db_path)

    expired = delete_expired_files(
        "2026-12-15T10:16:00+00:00",
        db_path,
    )

    assert len(expired) == 1
    assert get_file("test-001", db_path) is None


def test_preserve_unexpired_files(tmp_path):
    db_path = str(tmp_path / "test.db")

    init_db(db_path)
    insert_file(make_record(), db_path)

    expired = delete_expired_files(
        "2026-12-15T10:05:00+00:00",
        db_path,
    )

    assert expired == []
    assert get_file("test-001", db_path) is not None
