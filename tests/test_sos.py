from datetime import UTC, datetime
from uuid import uuid4

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from src.application.dtos.sos import CrearAlertaSOSDTO, ListarAlertasSOSDTO
from src.application.usecases.sos.actualizar_estado import ActualizarEstadoAlertaUseCase
from src.application.usecases.sos.crear import CrearAlertaSOSUseCase
from src.application.usecases.sos.listar import ListarAlertasSOSUseCase
from src.domain.entities.linea import Linea
from src.domain.entities.unidad import Unidad
from src.domain.entities.usuario import Usuario
from src.domain.exceptions import ConflictoError, NoEncontradoError, ValidacionError
from src.domain.value_objects import EstadoAlerta, EstadoUnidad, Rol
from src.infrastructure.security.jwt import generar_token
from src.infrastructure.security.pin_hasher import PinHasher


def _chofer(
    repos,
    nombre="Chofer Test",
    dni="12345678",
    telefono="987654321",
    rol=Rol.CHOFER,
    linea_id=None,
):
    usuario = Usuario(
        id=uuid4(),
        nombre=nombre,
        dni=dni,
        telefono=telefono,
        email=None,
        foto_url=None,
        rol=rol,
        is_online=False,
        created_at=datetime.now(UTC),
    )
    repos.usuarios.seed(usuario, PinHasher.hash("1234"), linea_id)
    return usuario


def _unidad(repos):
    linea = repos.lineas.save(
        Linea(
            id=None,
            nombre="L1",
            origen="A",
            destino="B",
            corredor=None,
            color_hex="#FF0000",
            created_at=datetime.now(UTC),
        )
    )
    return repos.unidades.save(
        Unidad(
            id=None,
            numero_padron="P1",
            placa="ABC-123",
            linea_id=linea.id,
            estado=EstadoUnidad.OPERATIVA,
            created_at=datetime.now(UTC),
        )
    )


def _crear(repos, chofer, **cambios):
    datos = {
        "chofer_id": chofer.id,
        "tipo": "EMERGENCIA_SOS",
        "origen_disparo": "APP_PANTALLA",
        "latitud": -12.04,
        "longitud": -77.03,
    }
    datos.update(cambios)
    return CrearAlertaSOSUseCase(repos.alertas, repos.usuarios, repos.unidades).ejecutar(
        CrearAlertaSOSDTO(**datos)
    )


def test_crear_alerta(repos):
    chofer = _chofer(repos)
    alerta = _crear(repos, chofer)

    assert alerta.id is not None
    assert alerta.estado is EstadoAlerta.ACTIVA
    assert alerta.chofer_nombre == "Chofer Test"
    assert alerta.expira_at is not None
    assert alerta.expira_at > alerta.created_at


def test_crear_alerta_con_unidad(repos):
    chofer = _chofer(repos)
    unidad = _unidad(repos)
    alerta = _crear(repos, chofer, unidad_id=unidad.id)

    assert alerta.unidad_id == unidad.id
    assert alerta.unidad_placa == "ABC-123"


def test_crear_alerta_normaliza_alias(repos):
    chofer = _chofer(repos)
    alerta = _crear(repos, chofer, tipo="SOS", origen_disparo="APP")

    assert alerta.tipo.value == "EMERGENCIA_SOS"
    assert alerta.origen_disparo.value == "APP_PANTALLA"


def test_crear_alerta_chofer_inexistente(repos):
    with pytest.raises(NoEncontradoError):
        _crear(repos, type("Chofer", (), {"id": uuid4()}))


def test_crear_alerta_usuario_no_chofer(repos):
    admin = _chofer(repos, rol=Rol.ADMIN)
    with pytest.raises(ValidacionError):
        _crear(repos, admin)


def test_crear_alerta_tipo_invalido(repos):
    chofer = _chofer(repos)
    with pytest.raises(ValidacionError):
        _crear(repos, chofer, tipo="OTRO")


def test_crear_alerta_origen_invalido(repos):
    chofer = _chofer(repos)
    with pytest.raises(ValidacionError):
        _crear(repos, chofer, origen_disparo="OTRO")


def test_crear_alerta_coordenadas_invalidas(repos):
    chofer = _chofer(repos)
    with pytest.raises(ValidacionError):
        _crear(repos, chofer, latitud=120)
    with pytest.raises(ValidacionError):
        _crear(repos, chofer, longitud=200)


def test_crear_alerta_unidad_inexistente(repos):
    chofer = _chofer(repos)
    with pytest.raises(NoEncontradoError):
        _crear(repos, chofer, unidad_id=999)


def test_listar_alertas(repos):
    chofer = _chofer(repos)
    _crear(repos, chofer)
    _crear(repos, chofer, tipo="ACCIDENTE")

    alertas = ListarAlertasSOSUseCase(repos.alertas).ejecutar(ListarAlertasSOSDTO())

    assert len(alertas) == 2


def test_listar_alertas_por_estado(repos):
    chofer = _chofer(repos)
    activa = _crear(repos, chofer)
    cerrada = _crear(repos, chofer, tipo="ACCIDENTE")
    repos.alertas.update_estado(cerrada.id, EstadoAlerta.CERRADA)

    alertas = ListarAlertasSOSUseCase(repos.alertas).ejecutar(ListarAlertasSOSDTO(estado="ACTIVA"))

    assert [alerta.id for alerta in alertas] == [activa.id]


def test_listar_alertas_estado_invalido(repos):
    with pytest.raises(ValidacionError):
        ListarAlertasSOSUseCase(repos.alertas).ejecutar(ListarAlertasSOSDTO(estado="OTRO"))


def test_actualizar_estado(repos):
    chofer = _chofer(repos)
    alerta = _crear(repos, chofer)

    actualizada = ActualizarEstadoAlertaUseCase(repos.alertas).ejecutar(alerta.id, "ATENDIDA")

    assert actualizada.estado is EstadoAlerta.ATENDIDA


def test_actualizar_estado_invalido(repos):
    chofer = _chofer(repos)
    alerta = _crear(repos, chofer)
    caso = ActualizarEstadoAlertaUseCase(repos.alertas)

    with pytest.raises(ValidacionError):
        caso.ejecutar(alerta.id, "ACTIVA")
    with pytest.raises(ValidacionError):
        caso.ejecutar(alerta.id, "OTRO")


def test_actualizar_estado_alerta_inexistente(repos):
    with pytest.raises(NoEncontradoError):
        ActualizarEstadoAlertaUseCase(repos.alertas).ejecutar(uuid4(), "ATENDIDA")


def test_actualizar_estado_alerta_cerrada(repos):
    chofer = _chofer(repos)
    alerta = _crear(repos, chofer)
    repos.alertas.update_estado(alerta.id, EstadoAlerta.CERRADA)

    with pytest.raises(ConflictoError):
        ActualizarEstadoAlertaUseCase(repos.alertas).ejecutar(alerta.id, "ATENDIDA")


def test_api_crear_alerta(api):
    repos, client = api
    chofer = _chofer(repos)

    respuesta = client.post(
        "/api/sos",
        {
            "choferId": str(chofer.id),
            "tipo": "EMERGENCIA_SOS",
            "origenDisparo": "APP_PANTALLA",
            "latitud": -12.04,
            "longitud": -77.03,
        },
        format="json",
    )

    assert respuesta.status_code == status.HTTP_201_CREATED
    assert respuesta.json()["estado"] == "ACTIVA"
    assert respuesta.json()["choferId"] == str(chofer.id)


def test_api_crear_alerta_sin_token(api):
    repos, _ = api
    chofer = _chofer(repos)
    client = APIClient()

    respuesta = client.post(
        "/api/sos",
        {
            "choferId": str(chofer.id),
            "tipo": "EMERGENCIA_SOS",
            "origenDisparo": "APP_PANTALLA",
            "latitud": -12.04,
            "longitud": -77.03,
        },
        format="json",
    )

    assert respuesta.status_code == status.HTTP_401_UNAUTHORIZED


def test_api_crear_alerta_rol_no_permitido(api):
    repos, _ = api
    chofer = _chofer(repos)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {generar_token(chofer)}")

    respuesta = client.post(
        "/api/sos",
        {
            "choferId": str(chofer.id),
            "tipo": "EMERGENCIA_SOS",
            "origenDisparo": "APP_PANTALLA",
            "latitud": -12.04,
            "longitud": -77.03,
        },
        format="json",
    )

    assert respuesta.status_code == status.HTTP_403_FORBIDDEN


def test_api_crear_alerta_tipo_invalido(api):
    repos, client = api
    chofer = _chofer(repos)

    respuesta = client.post(
        "/api/sos",
        {
            "choferId": str(chofer.id),
            "tipo": "OTRO",
            "origenDisparo": "APP_PANTALLA",
            "latitud": -12.04,
            "longitud": -77.03,
        },
        format="json",
    )

    assert respuesta.status_code == status.HTTP_400_BAD_REQUEST


def test_api_listar_alertas(api):
    repos, client = api
    chofer = _chofer(repos)
    _crear(repos, chofer)

    respuesta = client.get("/api/sos")

    assert respuesta.status_code == status.HTTP_200_OK
    assert len(respuesta.json()) == 1


def test_api_listar_activas(api):
    repos, client = api
    chofer = _chofer(repos)
    activa = _crear(repos, chofer)
    cerrada = _crear(repos, chofer, tipo="ACCIDENTE")
    repos.alertas.update_estado(cerrada.id, EstadoAlerta.CERRADA)

    respuesta = client.get("/api/sos/activas")

    assert respuesta.status_code == status.HTTP_200_OK
    assert [alerta["id"] for alerta in respuesta.json()] == [str(activa.id)]


def test_api_actualizar_estado(api):
    repos, client = api
    chofer = _chofer(repos)
    alerta = _crear(repos, chofer)

    respuesta = client.patch(f"/api/sos/{alerta.id}", {"estado": "ATENDIDA"}, format="json")

    assert respuesta.status_code == status.HTTP_200_OK
    assert respuesta.json()["estado"] == "ATENDIDA"


def test_api_actualizar_estado_inexistente(api):
    _, client = api

    respuesta = client.patch(f"/api/sos/{uuid4()}", {"estado": "ATENDIDA"}, format="json")

    assert respuesta.status_code == status.HTTP_404_NOT_FOUND
