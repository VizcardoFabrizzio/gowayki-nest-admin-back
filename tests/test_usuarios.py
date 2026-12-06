from datetime import UTC, datetime
from uuid import uuid4

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from src.application.dtos.usuario import ActualizarRolDTO, ActualizarSubrutaDTO
from src.application.usecases.usuarios.actualizar_rol import ActualizarRolUseCase
from src.application.usecases.usuarios.actualizar_subruta import ActualizarSubrutaUseCase
from src.application.usecases.usuarios.eliminar import EliminarUsuarioUseCase
from src.application.usecases.usuarios.listar import ListarUsuariosUseCase
from src.domain.entities.subruta import Subruta
from src.domain.entities.usuario import Usuario
from src.domain.exceptions import (
    AccesoDenegadoError,
    ConflictoError,
    NoEncontradoError,
    ValidacionError,
)
from src.domain.value_objects import Rol
from src.infrastructure.security.jwt import generar_token
from src.infrastructure.security.pin_hasher import PinHasher


def _seed(repos, rol=Rol.ADMIN, dni=None, linea_id=None, subruta_id=None):
    uid = uuid4()
    dni = dni or str(70000000 + uid.int % 9999999)
    user = Usuario(
        id=uid,
        nombre="Rosa Quispe",
        dni=dni,
        telefono="987654321",
        email=None,
        foto_url=None,
        rol=rol,
        is_online=False,
        created_at=datetime.now(UTC),
    )
    repos.usuarios.seed(
        user,
        PinHasher.hash("1234"),
        linea_id=linea_id,
        subruta_id=subruta_id,
    )
    return uid


def _seed_subruta(repos, subruta_id=42, linea_id=1, nombre="Ruta A"):
    subruta = Subruta(
        id=subruta_id,
        linea_id=linea_id,
        linea_codigo=f"L{linea_id}",
        linea_nombre=f"Linea {linea_id}",
        codigo=f"SB-{subruta_id}",
        nombre=nombre,
    )
    repos.subrutas.seed(subruta)
    return subruta


def _jefe(repos, dni="78925678", linea_id=None):
    uid = _seed(repos, rol=Rol.JEFE_RUTA, dni=dni, linea_id=linea_id)
    user = repos.usuarios.find_by_id(uid)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generar_token(user)}")
    return uid, client


def _jefe_client(repos, dni="78925678", linea_id=None):
    _, client = _jefe(repos, dni=dni, linea_id=linea_id)
    return client


def test_listar(repos):
    _seed(repos)
    uc = ListarUsuariosUseCase(repos.usuarios)
    assert len(uc.ejecutar()) == 1


def test_actualizar_rol_ok(repos):
    uid = _seed(repos, rol=Rol.JEFE_RUTA)
    uc = ActualizarRolUseCase(repos.usuarios)
    u = uc.ejecutar(uid, ActualizarRolDTO(rol="ADMIN"))
    assert u.rol == Rol.ADMIN


def test_actualizar_rol_ultimo_admin(repos):
    uid = _seed(repos, rol=Rol.ADMIN)
    uc = ActualizarRolUseCase(repos.usuarios)
    with pytest.raises(ConflictoError):
        uc.ejecutar(uid, ActualizarRolDTO(rol="JEFE_RUTA"))


def test_actualizar_rol_chofer_no_permitido(repos):
    uid = _seed(repos, rol=Rol.CHOFER)
    uc = ActualizarRolUseCase(repos.usuarios)
    with pytest.raises(ValidacionError):
        uc.ejecutar(uid, ActualizarRolDTO(rol="ADMIN"))


def test_actualizar_rol_no_existe(repos):
    uc = ActualizarRolUseCase(repos.usuarios)
    with pytest.raises(NoEncontradoError):
        uc.ejecutar(uuid4(), ActualizarRolDTO(rol="ADMIN"))


def test_eliminar_ok(repos):
    uid = _seed(repos, rol=Rol.JEFE_RUTA)
    uc = EliminarUsuarioUseCase(repos.usuarios)
    uc.ejecutar(uid)
    assert repos.usuarios.find_by_id(uid) is None


def test_eliminar_ultimo_admin(repos):
    uid = _seed(repos, rol=Rol.ADMIN)
    uc = EliminarUsuarioUseCase(repos.usuarios)
    with pytest.raises(ConflictoError):
        uc.ejecutar(uid)


def test_eliminar_no_existe(repos):
    uc = EliminarUsuarioUseCase(repos.usuarios)
    with pytest.raises(NoEncontradoError):
        uc.ejecutar(uuid4())


def test_actualizar_subruta_ok(repos):
    _seed_subruta(repos, subruta_id=42, linea_id=1, nombre="Ruta A")
    uid = _seed(repos)
    actor = repos.usuarios.find_by_id(uid)
    uc = ActualizarSubrutaUseCase(repos.usuarios, repos.subrutas)
    usuario = uc.ejecutar(actor, uid, ActualizarSubrutaDTO(subruta_id=42))
    assert usuario.subruta_id == 42
    assert usuario.subruta_nombre == "Ruta A"
    assert usuario.linea_id == 1


def test_actualizar_subruta_usuario_no_existe(repos):
    _seed_subruta(repos, subruta_id=42, linea_id=1)
    actor_id = _seed(repos)
    actor = repos.usuarios.find_by_id(actor_id)
    uc = ActualizarSubrutaUseCase(repos.usuarios, repos.subrutas)
    with pytest.raises(NoEncontradoError):
        uc.ejecutar(actor, uuid4(), ActualizarSubrutaDTO(subruta_id=42))


def test_actualizar_subruta_inexistente(repos):
    uid = _seed(repos)
    actor = repos.usuarios.find_by_id(uid)
    uc = ActualizarSubrutaUseCase(repos.usuarios, repos.subrutas)
    with pytest.raises(NoEncontradoError):
        uc.ejecutar(actor, uid, ActualizarSubrutaDTO(subruta_id=99))


def test_actualizar_subruta_de_otra_linea(repos):
    _seed_subruta(repos, subruta_id=42, linea_id=1)
    actor_id = _seed(repos)
    objetivo = _seed(repos, rol=Rol.CHOFER, linea_id=2)
    actor = repos.usuarios.find_by_id(actor_id)
    uc = ActualizarSubrutaUseCase(repos.usuarios, repos.subrutas)
    with pytest.raises(ValidacionError):
        uc.ejecutar(actor, objetivo, ActualizarSubrutaDTO(subruta_id=42))


def test_actualizar_subruta_jefe_solo_a_su_cuenta(repos):
    _seed_subruta(repos, subruta_id=42, linea_id=1)
    jefe = _seed(repos, rol=Rol.JEFE_RUTA, linea_id=1)
    objetivo = _seed(repos, rol=Rol.CHOFER, linea_id=1)
    actor = repos.usuarios.find_by_id(jefe)
    uc = ActualizarSubrutaUseCase(repos.usuarios, repos.subrutas)
    with pytest.raises(AccesoDenegadoError):
        uc.ejecutar(actor, objetivo, ActualizarSubrutaDTO(subruta_id=42))


def test_actualizar_subruta_jefe_de_otra_linea(repos):
    _seed_subruta(repos, subruta_id=42, linea_id=1)
    jefe = _seed(repos, rol=Rol.JEFE_RUTA, linea_id=2)
    actor = repos.usuarios.find_by_id(jefe)
    uc = ActualizarSubrutaUseCase(repos.usuarios, repos.subrutas)
    with pytest.raises(AccesoDenegadoError):
        uc.ejecutar(actor, jefe, ActualizarSubrutaDTO(subruta_id=42))


def test_actualizar_subruta_jefe_ok(repos):
    _seed_subruta(repos, subruta_id=42, linea_id=1, nombre="Ruta A")
    jefe = _seed(repos, rol=Rol.JEFE_RUTA, linea_id=1)
    actor = repos.usuarios.find_by_id(jefe)
    uc = ActualizarSubrutaUseCase(repos.usuarios, repos.subrutas)
    usuario = uc.ejecutar(actor, jefe, ActualizarSubrutaDTO(subruta_id=42))
    assert usuario.subruta_id == 42
    assert usuario.subruta_nombre == "Ruta A"


# ---------- api ----------


def test_api_listar_usuarios(api):
    repos, client = api
    _seed(repos)
    resp = client.get("/api/usuarios")
    assert resp.status_code == status.HTTP_200_OK
    assert isinstance(resp.data, list)
    assert len(resp.data) == 2


def test_api_actualizar_rol(api):
    repos, client = api
    uid = _seed(repos, rol=Rol.JEFE_RUTA)
    resp = client.patch(f"/api/usuarios/{uid}", {"rol": "ADMIN"}, format="json")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["rol"] == "ADMIN"


def test_api_eliminar_usuario(api):
    repos, client = api
    uid = _seed(repos, rol=Rol.JEFE_RUTA)
    resp = client.delete(f"/api/usuarios/{uid}")
    assert resp.status_code == status.HTTP_204_NO_CONTENT


def test_api_actualizar_subruta(api):
    repos, client = api
    _seed_subruta(repos, subruta_id=42, linea_id=1, nombre="Ruta A")
    uid = _seed(repos, rol=Rol.JEFE_RUTA, linea_id=1)
    resp = client.patch(f"/api/usuarios/{uid}/subruta", {"subrutaId": 42}, format="json")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["id"] == str(uid)
    assert resp.data["subrutaId"] == 42
    assert resp.data["nombreSubruta"] == "Ruta A"


def test_api_actualizar_subruta_no_existe(api):
    repos, client = api
    resp = client.patch(f"/api/usuarios/{uuid4()}/subruta", {"subrutaId": 42}, format="json")
    assert resp.status_code == status.HTTP_404_NOT_FOUND


def test_api_actualizar_subruta_inexistente(api):
    repos, client = api
    uid = _seed(repos, rol=Rol.JEFE_RUTA, linea_id=1)
    resp = client.patch(f"/api/usuarios/{uid}/subruta", {"subrutaId": 99}, format="json")
    assert resp.status_code == status.HTTP_404_NOT_FOUND


def test_api_actualizar_subruta_jefe_ok(api):
    repos, _ = api
    _seed_subruta(repos, subruta_id=42, linea_id=1, nombre="Ruta A")
    uid, client = _jefe(repos, linea_id=1)
    resp = client.patch(f"/api/usuarios/{uid}/subruta", {"subrutaId": 42}, format="json")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["subrutaId"] == 42


@pytest.mark.parametrize("caso", ["otra_cuenta", "otra_linea", "sin_linea"])
def test_api_actualizar_subruta_jefe_denegado(api, caso):
    repos, _ = api
    _seed_subruta(repos, subruta_id=42, linea_id=1)
    if caso == "otra_cuenta":
        _, client = _jefe(repos, linea_id=1)
        objetivo = _seed(repos, rol=Rol.CHOFER, linea_id=1)
    elif caso == "otra_linea":
        objetivo, client = _jefe(repos, linea_id=2)
    else:
        objetivo, client = _jefe(repos, linea_id=None)
    resp = client.patch(f"/api/usuarios/{objetivo}/subruta", {"subrutaId": 42}, format="json")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


def test_api_listar_usuarios_incluye_subruta(api):
    repos, client = api
    _seed_subruta(repos, subruta_id=42, linea_id=1, nombre="Ruta A")
    uid = _seed(repos, rol=Rol.JEFE_RUTA, linea_id=1, subruta_id=42)
    resp = client.get("/api/usuarios")
    usuario = next(item for item in resp.data if item["id"] == str(uid))
    assert usuario["subrutaId"] == 42
    assert usuario["nombreSubruta"] == "Ruta A"


def test_api_listar_usuarios_jefe_denegado(api):
    repos, _ = api
    client = _jefe_client(repos)
    resp = client.get("/api/usuarios")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


def test_api_actualizar_rol_jefe_denegado(api):
    repos, _ = api
    client = _jefe_client(repos)
    objetivo = _seed(repos, rol=Rol.CHOFER, dni="71234568")
    resp = client.patch(f"/api/usuarios/{objetivo}", {"rol": "ADMIN"}, format="json")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


def test_api_eliminar_usuario_jefe_denegado(api):
    repos, _ = api
    client = _jefe_client(repos)
    objetivo = _seed(repos, rol=Rol.CHOFER, dni="71234569")
    resp = client.delete(f"/api/usuarios/{objetivo}")
    assert resp.status_code == status.HTTP_403_FORBIDDEN
