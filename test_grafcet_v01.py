from Grafcet_V01 import Etapa, MaquinaGrafcet, generar_dot


def test_estado_inicial():
    maquina = MaquinaGrafcet()
    assert maquina.estado_actual == Etapa.ESPERA_E025


def test_evento_invalido_en_inicio():
    maquina = MaquinaGrafcet()
    assert maquina.procesar_evento("avanzar") is False
    assert maquina.estado_actual == Etapa.ESPERA_E025


def test_secuencia_principal_hasta_010():
    maquina = MaquinaGrafcet()
    assert maquina.procesar_evento("e025") is True
    assert maquina.estado_actual == Etapa.ETAPA_000

    secuencia_esperada = [
        Etapa.ETAPA_001,
        Etapa.ETAPA_002,
        Etapa.ETAPA_003,
        Etapa.ETAPA_004,
        Etapa.ETAPA_005,
        Etapa.ETAPA_006,
        Etapa.ETAPA_007,
        Etapa.ETAPA_008,
        Etapa.ETAPA_009,
        Etapa.ETAPA_010,
    ]

    for etapa in secuencia_esperada:
        assert maquina.procesar_evento("avanzar") is True
        assert maquina.estado_actual == etapa


def test_retorno_por_e011():
    maquina = MaquinaGrafcet()
    assert maquina.procesar_evento("e025") is True
    for _ in range(10):
        assert maquina.procesar_evento("avanzar") is True

    assert maquina.estado_actual == Etapa.ETAPA_010
    assert maquina.procesar_evento("e011") is True
    assert maquina.estado_actual == Etapa.ESPERA_E025


def test_rama_e014_desde_008_a_009():
    maquina = MaquinaGrafcet()
    assert maquina.procesar_evento("e025") is True
    for _ in range(8):
        assert maquina.procesar_evento("avanzar") is True

    assert maquina.estado_actual == Etapa.ETAPA_008
    assert maquina.procesar_evento("e014") is True
    assert maquina.estado_actual == Etapa.ETAPA_009


def test_rama_sensor1_ok_desde_009_a_010():
    maquina = MaquinaGrafcet()
    assert maquina.procesar_evento("e025") is True
    for _ in range(9):
        assert maquina.procesar_evento("avanzar") is True

    assert maquina.estado_actual == Etapa.ETAPA_009
    assert maquina.procesar_evento("sensor1_ok") is True
    assert maquina.estado_actual == Etapa.ETAPA_010


def test_eventos_disponibles_en_008():
    maquina = MaquinaGrafcet()
    assert maquina.procesar_evento("e025") is True
    for _ in range(8):
        assert maquina.procesar_evento("avanzar") is True

    disponibles = set(maquina.eventos_disponibles())
    assert disponibles == {"avanzar", "e014"}


def test_generar_dot_contiene_nodos_y_transiciones(tmp_path):
    maquina = MaquinaGrafcet()
    ruta_dot = tmp_path / "diagrama_test.dot"

    generar_dot(maquina, ruta_dot)

    assert ruta_dot.exists()
    contenido = ruta_dot.read_text(encoding="utf-8")

    assert "digraph Grafcet {" in contenido
    assert "ETAPA_000" in contenido
    assert "ETAPA_010" in contenido
    assert 'ESPERA_E025 -> ETAPA_000 [label="e025"];' in contenido
    assert 'ETAPA_008 -> ETAPA_009 [label="e014"];' in contenido
    assert 'ETAPA_010 -> ESPERA_E025 [label="e011"];' in contenido
