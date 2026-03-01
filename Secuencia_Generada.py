from enum import Enum
from pathlib import Path
import os
import shutil
import subprocess
import time


class Etapa(Enum):
	ETAPA_000 = "Etapa 000 - Inicio"
	ETAPA_001 = "Etapa 001 - Verifica modo automatico"
	ETAPA_002 = "Etapa 002 - Prepara valvulas de circuito de prueba"
	ETAPA_003 = "Etapa 003 - Verifica condiciones iniciales"
	ETAPA_004 = "Etapa 004 - En espera de inicio de ciclo"
	ETAPA_005 = "Etapa 005 - Activa ciclo en marcha"
	ETAPA_006 = "Etapa 006 - Prepara posicion de valvulas iniciales"
	ETAPA_007 = "Etapa 007 - Tiempo retardo"
	ETAPA_008 = "Etapa 008 - Activa bomba"
	ETAPA_009 = "Etapa 009 - Retardo 1 segundo"
	ETAPA_010 = "Etapa 010 - Apaga bomba"
	ETAPA_011 = "Etapa 011 - Fin de ciclo"


class MaquinaEstadosSecuencia:
	def __init__(self, retardo_007: float = 0.5, retardo_009: float = 1.0) -> None:
		self.estado_actual = Etapa.ETAPA_000
		self.retardo_007 = retardo_007
		self.retardo_009 = retardo_009
		self.transiciones = {
			(Etapa.ETAPA_000, "avanzar"): Etapa.ETAPA_001,
			(Etapa.ETAPA_001, "avanzar"): Etapa.ETAPA_002,
			(Etapa.ETAPA_002, "avanzar"): Etapa.ETAPA_003,
			(Etapa.ETAPA_003, "avanzar"): Etapa.ETAPA_004,
			(Etapa.ETAPA_004, "iniciar_ciclo"): Etapa.ETAPA_005,
			(Etapa.ETAPA_004, "avanzar"): Etapa.ETAPA_005,
			(Etapa.ETAPA_005, "avanzar"): Etapa.ETAPA_006,
			(Etapa.ETAPA_006, "avanzar"): Etapa.ETAPA_007,
			(Etapa.ETAPA_007, "tiempo_ok"): Etapa.ETAPA_008,
			(Etapa.ETAPA_008, "avanzar"): Etapa.ETAPA_009,
			(Etapa.ETAPA_009, "tiempo_ok"): Etapa.ETAPA_010,
			(Etapa.ETAPA_010, "avanzar"): Etapa.ETAPA_011,
			(Etapa.ETAPA_011, "reiniciar"): Etapa.ETAPA_000,
		}

	def procesar_evento(self, evento: str) -> bool:
		clave = (self.estado_actual, evento)
		if clave not in self.transiciones:
			return False
		self.estado_actual = self.transiciones[clave]
		self.ejecutar_accion_etapa()
		return True

	def eventos_disponibles(self) -> list[str]:
		return [
			evento
			for (estado, evento), _ in self.transiciones.items()
			if estado == self.estado_actual
		]

	def ejecutar_accion_etapa(self) -> None:
		print(f"\n>> {self.estado_actual.value}")

		if self.estado_actual == Etapa.ETAPA_007:
			print(f"   Retardo de etapa 007: {self.retardo_007:.1f} s")
			time.sleep(self.retardo_007)
		elif self.estado_actual == Etapa.ETAPA_009:
			print(f"   Retardo de etapa 009: {self.retardo_009:.1f} s")
			time.sleep(self.retardo_009)

	def ejecutar_secuencia_automatica(self) -> None:
		print("\n=== INICIO DE SECUENCIA AUTOMATICA ===")
		print(f"Estado inicial: {self.estado_actual.value}")

		while self.estado_actual != Etapa.ETAPA_011:
			if self.estado_actual == Etapa.ETAPA_004:
				evento = "iniciar_ciclo"
			elif self.estado_actual in (Etapa.ETAPA_007, Etapa.ETAPA_009):
				evento = "tiempo_ok"
			else:
				evento = "avanzar"

			if not self.procesar_evento(evento):
				print(f"Error: no existe transicion para {self.estado_actual.name} con '{evento}'")
				return

		print("\n=== FIN DE SECUENCIA: ETAPA 011 ALCANZADA ===")


def generar_dot(maquina: MaquinaEstadosSecuencia, ruta_dot: Path) -> None:
	lineas = [
		"digraph SecuenciaGenerada {",
		"\trankdir=TB;",
		"\tnode [shape=box];",
	]

	for etapa in Etapa:
		lineas.append(f'\t{etapa.name} [label="{etapa.value}"];')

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


def mostrar_secuencia() -> None:
	pasos = [
		"Etapa 000 Inicio",
		"Etapa 001 Verifica modo automatico",
		"Etapa 002 Prepara valvulas de circuito de prueba",
		"Etapa 003 Verifica condiciones iniciales",
		"Etapa 004 En espera de inicio de ciclo",
		"Etapa 005 Activa ciclo en marcha",
		"Etapa 006 Prepara posicion de valvulas iniciales",
		"Etapa 007 Tiempo retardo",
		"Etapa 008 Activa bomba",
		"Etapa 009 Retardo 1 segundo",
		"Etapa 010 Apaga bomba",
		"Etapa 011 Fin de ciclo",
	]
	print("\nSecuencia configurada:")
	for paso in pasos:
		print(f"- {paso}")


def main() -> None:
	maquina = MaquinaEstadosSecuencia(retardo_007=0.5, retardo_009=1.0)
	mostrar_secuencia()

	while True:
		print("\nOpciones:")
		print("1) Ejecutar secuencia automatica")
		print("2) Ejecutar evento manual")
		print("3) Reiniciar a etapa 000")
		print("4) Generar diagrama DOT/PNG")
		print("5) Salir")

		opcion = input("> ").strip()

		if opcion == "1":
			maquina.ejecutar_secuencia_automatica()
		elif opcion == "2":
			print(f"Estado actual: {maquina.estado_actual.value}")
			disponibles = maquina.eventos_disponibles()
			print(f"Eventos disponibles: {', '.join(disponibles) if disponibles else 'ninguno'}")
			evento = input("Evento: ").strip().lower()
			if maquina.procesar_evento(evento):
				print("Transicion realizada.")
			else:
				print("Evento no valido para la etapa actual.")
		elif opcion == "3":
			maquina.estado_actual = Etapa.ETAPA_000
			print("Reiniciado a Etapa 000.")
		elif opcion == "4":
			ruta_dot = Path("secuencia_generada.dot")
			ruta_png = Path("secuencia_generada.png")
			generar_dot(maquina, ruta_dot)
			print(f"DOT generado en: {ruta_dot.resolve()}")
			if generar_imagen_graphviz(ruta_dot, ruta_png):
				print(f"PNG generado en: {ruta_png.resolve()}")
			else:
				print("No se pudo generar PNG automaticamente (falta Graphviz o PATH).")
		elif opcion == "5":
			print("Programa finalizado.")
			break
		else:
			print("Opcion no valida.")


if __name__ == "__main__":
	main()
