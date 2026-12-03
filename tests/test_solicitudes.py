from datetime import UTC, datetime
from uuid import uuid4

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from src.application.dtos.solicitud_registro import (
    CrearCambioRutaDTO,
    ListarSolicitudesDTO,
    ResolverSolicitudDTO,
)
from src.application.usecases.solicitudes.crear_cambio_ruta import CrearCambioRutaUseCase
from src.application.usecases.solicitudes.listar import ListarSolicitudesUseCase
from src.application.usecases.solicitudes.resolver import ResolverSolicitudUseCase
from src.domain.entities.linea import Linea
from src.domain.entities.solicitud_registro import SolicitudRegistro
from src.domain.entities.usuario import Usuario
from src.domain.exceptions import AccesoDenegadoError, ConflictoError, ValidacionError
from src.domain.value_objects import EstadoSolicitud, Rol, TipoSolicitud
from src.infrastructure.security.jwt import generar_token
from src.infrastructure.security.pin_hasher import PinHasher


def _linea(repos, nombre="Línea C2"):
    return repos.lineas.save(
        Linea(
            id=None,
            nombre=nombre,
            origen="A",
            destino="B",
            corredor=None,
            color_hex="#FF0000",
            created_at=datetime.now(UTC),
        )
    )


def _user(
    repos,
    rol=Rol.JEFE_RUTA,
    dni="78925678",
    linea_id=None,
    nombre="Diego Salazar",
    telefono="987654321",
):
    uid = uuid4()
    user = Usuario(
        id=uid,
        nombre=nombre,
        dni=dni,
        telefono=telefono,
        email=None,
        foto_url=None,
        rol=rol,
        is_online=False,
        created_at=datetime.now(UTC),
        linea_id=linea_id,
    )
    repos.usuarios.seed(user, PinHasher.hash("1234"), linea_id=linea_id)
    return uid, user


def _solicitud(
    tipo,
    dni="73456789",
    nombre="Solicitante de prueba",
    telefono="987651234",
    estado=EstadoSolicitud.PENDIENTE,
    linea_id=None,
    usuario_id=None,
    email=None,
    pin_hash="hash",
):
    return SolicitudRegistro(
        id=None,
        tipo=tipo,
        dni=dni,
        nombre_completo=nombre,
        estado=estado,
        creado_en=datetime.now(UTC),
        telefono=telefono,
        email=email,
        usuario_id=usuario_id,
        pin_hash=pin_hash,
        linea_solicitada_id=linea_id,
    )


def test_listar_admin_filtra_chofer(repos):
    # seed a chofer solicitud and a jefe solicitud
    repos.solicitudes.save(
        SolicitudRegistro(
            id=None,
            tipo=TipoSolicitud.CHOFER,
            dni="11111111",
            nombre_completo="C",
            estado=EstadoSolicitud.PENDIENTE,
            creado_en=datetime.now(UTC),
            telefono="900000000",
        )
    )
    repos.solicitudes.save(
        SolicitudRegistro(
            id=None,
            tipo=TipoSolicitud.JEFE_RUTA,
            dni="22222222",
            nombre_completo="J",
            estado=EstadoSolicitud.PENDIENTE,
            creado_en=datetime.now(UTC),
            telefono="900000001",
        )
    )
    uc = ListarSolicitudesUseCase(repos.solicitudes)
    res = uc.ejecutar(ListarSolicitudesDTO(rol="ADMIN"))
    assert len(res) == 1  # excludes chofer? wait admin excludes CHOFER, so only jefe
    assert res[0].tipo == TipoSolicitud.JEFE_RUTA


def test_listar_rol_invalido(repos):
    uc = ListarSolicitudesUseCase(repos.solicitudes)
    with pytest.raises(ValidacionError):
        uc.ejecutar(ListarSolicitudesDTO(rol="CHOFER"))


def test_listar_jefe_requiere_linea(repos):
    uc = ListarSolicitudesUseCase(repos.solicitudes)
    with pytest.raises(ValidacionError):
        uc.ejecutar(ListarSolicitudesDTO(rol="JEFE_RUTA"))


def test_crear_cambio_ruta_ok(repos):
    uid, user = _user(repos)
    linea = _linea(repos)
    uc = CrearCambioRutaUseCase(repos.solicitudes, repos.usuarios, repos.lineas)
    s = uc.ejecutar(
        CrearCambioRutaDTO(tipo="CAMBIO_RUTA", usuario_id=uid, linea_solicitada_id=linea.id)
    )
    assert s.tipo == TipoSolicitud.CAMBIO_RUTA
    assert s.estado == EstadoSolicitud.PENDIENTE


def test_crear_cambio_ruta_usuario_no_jefe(repos):
    uid, user = _user(repos, rol=Rol.ADMIN)
    linea = _linea(repos)
    uc = CrearCambioRutaUseCase(repos.solicitudes, repos.usuarios, repos.lineas)
    with pytest.raises(ValidacionError):
        uc.ejecutar(
            CrearCambioRutaDTO(tipo="CAMBIO_RUTA", usuario_id=uid, linea_solicitada_id=linea.id)
        )


def test_crear_cambio_ruta_tipo_invalido(repos):
    uid, user = _user(repos)
    linea = _linea(repos)
    uc = CrearCambioRutaUseCase(repos.solicitudes, repos.usuarios, repos.lineas)
    with pytest.raises(ValidacionError):
        uc.ejecutar(CrearCambioRutaDTO(tipo="OTRO", usuario_id=uid, linea_solicitada_id=linea.id))


def test_resolver_rechazar(repos):
    s = repos.solicitudes.save(_solicitud(TipoSolicitud.JEFE_RUTA))
    _, admin = _user(repos, rol=Rol.ADMIN)
    uc = ResolverSolicitudUseCase(repos.solicitudes, repos.usuarios, repos.lineas)
    res = uc.ejecutar(s.id, ResolverSolicitudDTO(estado="RECHAZADA"), admin)
    assert res.estado == EstadoSolicitud.RECHAZADA


def test_resolver_ya_resuelta(repos):
    s = repos.solicitudes.save(_solicitud(TipoSolicitud.JEFE_RUTA, estado=EstadoSolicitud.APROBADA))
    _, admin = _user(repos, rol=Rol.ADMIN)
    uc = ResolverSolicitudUseCase(repos.solicitudes, repos.usuarios, repos.lineas)
    with pytest.raises(ConflictoError):
        uc.ejecutar(s.id, ResolverSolicitudDTO(estado="RECHAZADA"), admin)


def test_resolver_aprobar_jefe_ruta_crea_usuario(repos):
    linea = _linea(repos)
    s = repos.solicitudes.save(
        _solicitud(
            TipoSolicitud.JEFE_RUTA,
            dni="44444444",
            nombre="Jefe Nuevo",
            email="jefe@ejemplo.com",
            linea_id=linea.id,
        )
    )
    _, admin = _user(repos, rol=Rol.ADMIN)
    uc = ResolverSolicitudUseCase(repos.solicitudes, repos.usuarios, repos.lineas)
    res = uc.ejecutar(s.id, ResolverSolicitudDTO(estado="APROBADA"), admin)
    assert res.estado == EstadoSolicitud.APROBADA
    assert repos.usuarios.find_by_dni("44444444") is not None


def test_resolver_aprobar_sin_pin(repos):
    s = repos.solicitudes.save(_solicitud(TipoSolicitud.JEFE_RUTA, pin_hash=None))
    _, admin = _user(repos, rol=Rol.ADMIN)
    uc = ResolverSolicitudUseCase(repos.solicitudes, repos.usuarios, repos.lineas)
    with pytest.raises(ValidacionError):
        uc.ejecutar(s.id, ResolverSolicitudDTO(estado="APROBADA"), admin)


def test_resolver_cambio_ruta_aprueba(repos):
    linea_actual = _linea(repos, "Línea C2")
    linea_nueva = _linea(repos, "Línea C3")
    uid, jefe = _user(repos, linea_id=linea_actual.id)
    s = repos.solicitudes.save(
        _solicitud(
            TipoSolicitud.CAMBIO_RUTA,
            dni=jefe.dni,
            nombre=jefe.nombre,
            telefono=jefe.telefono,
            usuario_id=uid,
            linea_id=linea_nueva.id,
            pin_hash=None,
        )
    )
    _, admin = _user(
        repos,
        rol=Rol.ADMIN,
        dni="70123456",
        nombre="Lucia Mendoza",
        telefono="987650123",
    )
    uc = ResolverSolicitudUseCase(repos.solicitudes, repos.usuarios, repos.lineas)
    res = uc.ejecutar(s.id, ResolverSolicitudDTO(estado="APROBADA"), admin)
    assert res.estado == EstadoSolicitud.APROBADA


@pytest.mark.parametrize(
    "tipo, rol_actor, otra_linea",
    [
        (TipoSolicitud.CHOFER, Rol.JEFE_RUTA, True),
        (TipoSolicitud.CAMBIO_RUTA, Rol.JEFE_RUTA, False),
        (TipoSolicitud.JEFE_RUTA, Rol.JEFE_RUTA, False),
        (TipoSolicitud.CHOFER, Rol.CHOFER, False),
    ],
)
def test_resolver_sin_permiso(repos, tipo, rol_actor, otra_linea):
    linea_actor = _linea(repos, "Línea C2")
    linea_solicitud = _linea(repos, "Línea C3") if otra_linea else linea_actor
    usuario_id = None
    if tipo is TipoSolicitud.CAMBIO_RUTA:
        usuario_id, _ = _user(repos, linea_id=linea_actor.id)

    s = repos.solicitudes.save(_solicitud(tipo, linea_id=linea_solicitud.id, usuario_id=usuario_id))
    _, actor = _user(repos, rol=rol_actor, linea_id=linea_actor.id)
    uc = ResolverSolicitudUseCase(repos.solicitudes, repos.usuarios, repos.lineas)

    with pytest.raises(AccesoDenegadoError):
        uc.ejecutar(s.id, ResolverSolicitudDTO(estado="APROBADA"), actor)


def test_resolver_jefe_misma_linea_aprueba(repos):
    linea = _linea(repos, "Línea C2")
    s = repos.solicitudes.save(_solicitud(TipoSolicitud.CHOFER, dni="74567890", linea_id=linea.id))
    _, jefe = _user(repos, rol=Rol.JEFE_RUTA, linea_id=linea.id)
    uc = ResolverSolicitudUseCase(repos.solicitudes, repos.usuarios, repos.lineas)
    res = uc.ejecutar(s.id, ResolverSolicitudDTO(estado="APROBADA"), jefe)
    assert res.estado == EstadoSolicitud.APROBADA
    assert repos.usuarios.find_by_dni("74567890") is not None


# ---------- api ----------


def test_api_listar_solicitudes(api):
    repos, client = api
    repos.solicitudes.save(
        SolicitudRegistro(
            id=None,
            tipo=TipoSolicitud.JEFE_RUTA,
            dni="22222222",
            nombre_completo="J",
            estado=EstadoSolicitud.PENDIENTE,
            creado_en=datetime.now(UTC),
            telefono="900000001",
        )
    )
    resp = client.get("/api/solicitudes-registro?rol=ADMIN")
    assert resp.status_code == status.HTTP_200_OK
    assert isinstance(resp.data, list)


def test_api_crear_cambio_ruta(api):
    repos, client = api
    uid, user = _user(repos)
    linea = _linea(repos)

    token = generar_token(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    resp = client.post(
        "/api/solicitudes-registro",
        {
            "tipo": "CAMBIO_RUTA",
            "lineaSolicitadaId": linea.id,
        },
        format="json",
    )
    assert resp.status_code == status.HTTP_201_CREATED


def test_api_resolver_solicitud(api):
    repos, client = api
    linea = _linea(repos)
    s = repos.solicitudes.save(
        _solicitud(
            TipoSolicitud.JEFE_RUTA,
            dni="44444444",
            nombre="Jefe Nuevo",
            email="jefe@ejemplo.com",
            linea_id=linea.id,
        )
    )
    resp = client.patch(f"/api/solicitudes-registro/{s.id}", {"estado": "APROBADA"}, format="json")
    assert resp.status_code == status.HTTP_200_OK


@pytest.mark.parametrize(
    "tipo, otra_linea",
    [
        (TipoSolicitud.CHOFER, True),
        (TipoSolicitud.CAMBIO_RUTA, False),
    ],
)
def test_api_resolver_solicitud_jefe_denegado(api, tipo, otra_linea):
    repos, _ = api
    linea_jefe = _linea(repos, "Línea C2")
    linea_solicitud = _linea(repos, "Línea C3") if otra_linea else linea_jefe
    usuario_id = None
    if tipo is TipoSolicitud.CAMBIO_RUTA:
        usuario_id, _ = _user(repos, linea_id=linea_jefe.id)

    s = repos.solicitudes.save(_solicitud(tipo, linea_id=linea_solicitud.id, usuario_id=usuario_id))
    _, jefe = _user(repos, rol=Rol.JEFE_RUTA, linea_id=linea_jefe.id)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generar_token(jefe)}")
    resp = client.patch(f"/api/solicitudes-registro/{s.id}", {"estado": "APROBADA"}, format="json")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


def test_api_resolver_solicitud_sin_token(api):
    client = APIClient()
    resp = client.patch("/api/solicitudes-registro/1", {"estado": "APROBADA"}, format="json")
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED
