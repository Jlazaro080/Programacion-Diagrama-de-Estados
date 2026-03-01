from enum import Enum
from pathlib import Path
import os
import shutil
import subprocess


class Etapa(Enum):
	ESPERA_E025 = "Espera conector E025"
	ETAPA_000 = "Etapa 000 - Inicio"
	ETAPA_001 = "Etapa 001 - Verifica modo automatico"
	ETAPA_002 = "Etapa 002 - Prepara valvulas de circuito de prueba"
	ETAPA_003 = "Etapa 003 - Verifica condiciones iniciales"
	ETAPA_004 = "Etapa 004 - En espera de inicio de ciclo"
	ETAPA_005 = "Etapa 005 - Activa ciclo en marcha"
	ETAPA_006 = "Etapa 006 - Prepara posicion de valvulas iniciales"
	ETAPA_007 = "Etapa 007 - Tiempo retardo"
	ETAPA_008 = "Etapa 008 - Activa bomba"
	ETAPA_009 = "Etapa 009 - Espera posicion en sensor 1"
	ETAPA_010 = "Etapa 010 - Prepara posicion de valvulas despues de sensor 1"


class MaquinaGrafcet:
	def __init__(self) -> None:
		self.estado_actual = Etapa.ESPERA_E025
		self.transiciones = {
			(Etapa.ESPERA_E025, "e025"): Etapa.ETAPA_000,
			(Etapa.ETAPA_000, "avanzar"): Etapa.ETAPA_001,
			(Etapa.ETAPA_001, "avanzar"): Etapa.ETAPA_002,
			(Etapa.ETAPA_002, "avanzar"): Etapa.ETAPA_003,
			(Etapa.ETAPA_003, "avanzar"): Etapa.ETAPA_004,
			(Etapa.ETAPA_004, "avanzar"): Etapa.ETAPA_005,
			(Etapa.ETAPA_005, "avanzar"): Etapa.ETAPA_006,
			(Etapa.ETAPA_006, "avanzar"): Etapa.ETAPA_007,
			(Etapa.ETAPA_007, "avanzar"): Etapa.ETAPA_008,
			(Etapa.ETAPA_008, "avanzar"): Etapa.ETAPA_009,
			(Etapa.ETAPA_008, "e014"): Etapa.ETAPA_009,
			(Etapa.ETAPA_009, "avanzar"): Etapa.ETAPA_010,
			(Etapa.ETAPA_009, "sensor1_ok"): Etapa.ETAPA_010,
			(Etapa.ETAPA_010, "e011"): Etapa.ESPERA_E025,
		}

	def procesar_evento(self, evento: str) -> bool:
		clave = (self.estado_actual, evento)
		if clave in self.transiciones:
			self.estado_actual = self.transiciones[clave]
			return True
		return False

	def eventos_disponibles(self) -> list[str]:
		return [
			evento
			for (estado, evento), _ in self.transiciones.items()
			if estado == self.estado_actual
		]


def verificar_secuencia() -> list[str]:
	return [
		"E025 -> Etapa 000",
		"Etapa 000 -> Etapa 001",
		"Etapa 001 -> Etapa 002",
		"Etapa 002 -> Etapa 003",
		"Etapa 003 -> Etapa 004",
		"Etapa 004 -> Etapa 005",
		"Etapa 005 -> Etapa 006",
		"Etapa 006 -> Etapa 007",
		"Etapa 007 -> Etapa 008",
		"Etapa 008 -> Etapa 009 (tambien por E014)",
		"Etapa 009 -> Etapa 010",
		"Etapa 010 -> E011",
	]


def generar_dot(maquina: MaquinaGrafcet, ruta_dot: Path) -> None:
	lineas = ["digraph Grafcet {", "\trankdir=LR;", "\tnode [shape=box];"]

	for estado in Etapa:
		lineas.append(f'\t{estado.name} [label="{estado.value}"];')

	for (origen, evento), destino in maquina.transiciones.items():
		lineas.append(f'\t{origen.name} -> {destino.name} [label="{evento}"];')

	lineas.append("}")
	ruta_dot.write_text("\n".join(lineas), encoding="utf-8")


def generar_imagen_graphviz(ruta_dot: Path, ruta_png: Path) -> bool:
	dot_cmd = shutil.which("dot")

	if dot_cmd is None:
		dot_env = os.environ.get("GRAPHVIZ_DOT")
		candidatos = [
			Path(dot_env) if dot_env else None,
			Path("C:/Program Files/Graphviz/bin/dot.exe"),
			Path("C:/Program Files (x86)/Graphviz/bin/dot.exe"),
		]
		for candidato in candidatos:
			if candidato and candidato.is_file() and candidato.name.lower() == "dot.exe":
				dot_cmd = str(candidato)
				break

	if dot_cmd is None:
		return False

	resultado = subprocess.run(
		[dot_cmd, "-Tpng", str(ruta_dot), "-o", str(ruta_png)],
		capture_output=True,
		text=True,
	)
	return resultado.returncode == 0


def main() -> None:
	maquina = MaquinaGrafcet()
	print("Maquina de estados GRAFCET")
	print("\nSecuencia verificada:")
	for paso in verificar_secuencia():
		print(f"- {paso}")

	while True:
		print(f"\nEstado actual: {maquina.estado_actual.value}")
		eventos = maquina.eventos_disponibles()
		print(f"Eventos posibles: {', '.join(eventos) if eventos else 'ninguno'}")
		print("Ingresa un evento, 'grafico' o 'salir'.")

		entrada = input("> ").strip().lower()

		if entrada == "salir":
			print("Fin.")
			break

		if entrada == "grafico":
			ruta_dot = Path("diagrama_estados.dot")
			ruta_png = Path("diagrama_estados.png")
			generar_dot(maquina, ruta_dot)
			print(f"DOT generado en: {ruta_dot.resolve()}")
			if generar_imagen_graphviz(ruta_dot, ruta_png):
				print(f"PNG generado en: {ruta_png.resolve()}")
			else:
				print("No se pudo generar PNG automaticamente (falta Graphviz).")
			continue

		if maquina.procesar_evento(entrada):
			print("Transicion correcta.")
		else:
			print("Evento no valido para la etapa actual.")


if __name__ == "__main__":
	main()
