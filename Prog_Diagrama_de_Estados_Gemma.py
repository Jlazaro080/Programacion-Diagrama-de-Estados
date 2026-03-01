from enum import Enum
from pathlib import Path
import shutil
import subprocess


class Estado(Enum):
	INICIO = "Inicio"
	PROCESANDO = "Procesando"
	PAUSADO = "Pausado"
	FINALIZADO = "Finalizado"


class MaquinaEstados:
	def __init__(self) -> None:
		self.estado_actual = Estado.INICIO
		self.transiciones = {
			(Estado.INICIO, "iniciar"): Estado.PROCESANDO,
			(Estado.PROCESANDO, "pausar"): Estado.PAUSADO,
			(Estado.PAUSADO, "reanudar"): Estado.PROCESANDO,
			(Estado.PROCESANDO, "finalizar"): Estado.FINALIZADO,
			(Estado.PAUSADO, "finalizar"): Estado.FINALIZADO,
			(Estado.FINALIZADO, "reiniciar"): Estado.INICIO,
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


def mostrar_diagrama() -> None:
	print("\nDiagrama de estados (básico):")
	print("INICIO --iniciar--> PROCESANDO")
	print("PROCESANDO --pausar--> PAUSADO")
	print("PAUSADO --reanudar--> PROCESANDO")
	print("PROCESANDO --finalizar--> FINALIZADO")
	print("PAUSADO --finalizar--> FINALIZADO")
	print("FINALIZADO --reiniciar--> INICIO")


def generar_dot(maquina: MaquinaEstados, ruta_dot: Path) -> None:
	lineas = ["digraph DiagramaEstados {", "\trankdir=LR;", "\tnode [shape=circle];"]

	for estado in Estado:
		lineas.append(f'\t{estado.name} [label="{estado.value}"];')

	for (estado_origen, evento), estado_destino in maquina.transiciones.items():
		lineas.append(
			f'\t{estado_origen.name} -> {estado_destino.name} [label="{evento}"];'
		)

	lineas.append("}")
	ruta_dot.write_text("\n".join(lineas), encoding="utf-8")


def generar_imagen_graphviz(ruta_dot: Path, ruta_png: Path) -> bool:
	dot_cmd = shutil.which("dot")
	if dot_cmd is None:
		return False

	resultado = subprocess.run(
		[dot_cmd, "-Tpng", str(ruta_dot), "-o", str(ruta_png)],
		capture_output=True,
		text=True,
	)
	return resultado.returncode == 0


def main() -> None:
	maquina = MaquinaEstados()
	print("Programa de diagrama de estados (versión inicial)")
	mostrar_diagrama()

	while True:
		print(f"\nEstado actual: {maquina.estado_actual.value}")
		disponibles = maquina.eventos_disponibles()
		print(f"Eventos posibles: {', '.join(disponibles) if disponibles else 'ninguno'}")
		print("Escribe un evento, 'grafico' o 'salir'.")

		entrada = input("> ").strip().lower()

		if entrada == "salir":
			print("Saliendo del programa.")
			break

		if entrada == "grafico":
			ruta_dot = Path("diagrama_estados.dot")
			ruta_png = Path("diagrama_estados.png")
			generar_dot(maquina, ruta_dot)
			print(f"Archivo DOT generado: {ruta_dot.resolve()}")

			if generar_imagen_graphviz(ruta_dot, ruta_png):
				print(f"Imagen generada: {ruta_png.resolve()}")
			else:
				print("No se pudo generar PNG automáticamente.")
				print("Instala Graphviz y asegúrate de tener 'dot' en el PATH.")
			continue

		if maquina.procesar_evento(entrada):
			print("Transición realizada correctamente.")
		else:
			print("Evento no válido para el estado actual.")


if __name__ == "__main__":
	main()
