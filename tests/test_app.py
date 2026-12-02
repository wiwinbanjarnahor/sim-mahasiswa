import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    return app.test_client()


def tambah(client, nim="2205001", nama="Budi", prodi="TRPL", angkatan="2022"):
    return client.post(
        "/tambah",
        data={"nim": nim, "nama": nama, "prodi": prodi, "angkatan": angkatan},
        follow_redirects=True,
    )


# ---------- READ ----------
def test_halaman_utama_kosong(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Belum ada data mahasiswa" in resp.data


# ---------- CREATE ----------
def test_tambah_mahasiswa_berhasil(client):
    resp = tambah(client)
    assert b"berhasil ditambahkan" in resp.data
    assert b"Budi" in resp.data


def test_tambah_nim_duplikat_ditolak(client):
    tambah(client)
    resp = tambah(client, nama="Andi")
    assert b"NIM sudah terdaftar" in resp.data


def test_tambah_field_kosong_ditolak(client):
    resp = tambah(client, nama="")
    assert b"Nama wajib diisi" in resp.data


def test_angkatan_harus_angka(client):
    resp = tambah(client, angkatan="dua ribu")
    assert b"Angkatan harus berupa angka" in resp.data


# ---------- UPDATE ----------
def test_edit_mahasiswa_berhasil(client):
    tambah(client)
    resp = client.post(
        "/edit/1",
        data={"nim": "2205001", "nama": "Budi Santoso",
              "prodi": "TRPL", "angkatan": "2022"},
        follow_redirects=True,
    )
    assert b"berhasil diperbarui" in resp.data
    assert b"Budi Santoso" in resp.data


def test_edit_data_tidak_ada(client):
    resp = client.get("/edit/99")
    assert resp.status_code == 404
