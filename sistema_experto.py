import collections
import collections.abc

# Parche de compatibilidad para Python 3.10+ requerido por la librería experta
if not hasattr(collections, 'Mapping'):
    collections.Mapping = collections.abc.Mapping
if not hasattr(collections, 'MutableMapping'):
    collections.MutableMapping = collections.abc.MutableMapping
if not hasattr(collections, 'Iterable'):
    collections.Iterable = collections.abc.Iterable

from experta import *


# ==============================================================================
# DEFINICIÓN DE HECHOS (FACTS)
# ==============================================================================
class SintomaAuto(Fact):
    """Representa los hechos observables reportados por el usuario sobre el vehículo."""
    pass


# ==============================================================================
# MOTOR DE INFERENCIA Y BASE DE CONOCIMIENTOS (22 REGLAS DE PRODUCCIÓN)
# ==============================================================================
class ExpertoAutomotriz(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.diagnosticos = []
        self.traza_reglas = []

    def registrar_inferencia(self, id_regla, descripcion_regla, diagnostico, accion):
        self.traza_reglas.append(f"[{id_regla}] Regla activada: {descripcion_regla}")
        self.diagnosticos.append({
            "regla": id_regla,
            "diagnostico": diagnostico,
            "accion": accion
        })

    # --- GRUPO 1: SISTEMA DE ARRANQUE Y BATERÍA (Reglas 1 a 5) ---

    @Rule(SintomaAuto(arranca='no'),
          SintomaAuto(sonido_arranque='ninguno'),
          SintomaAuto(luces_tablero='apagadas'))
    def regla_01_bateria_muerta(self):
        self.registrar_inferencia(
            "R01",
            "No arranca + Sin sonido + Tablero apagado",
            "Batería completamente descargada o bornes sulfatados/desconectados.",
            "Revisar ajuste y limpieza de bornes; pasar corriente o reemplazar batería."
        )

    @Rule(SintomaAuto(arranca='no'),
          SintomaAuto(sonido_arranque='clic_repetitivo'),
          SintomaAuto(luces_tablero='tenues'))
    def regla_02_bateria_baja(self):
        self.registrar_inferencia(
            "R02",
            "No arranca + Clic repetitivo + Luces tenues",
            "Batería con carga insuficiente (voltaje bajo) para mover el motor de arranque.",
            "Cargar la batería, verificar estado del alternador y medir voltaje (debe ser ~12.6V)."
        )

    @Rule(SintomaAuto(arranca='no'),
          SintomaAuto(sonido_arranque='un_solo_clic'),
          SintomaAuto(luces_tablero='normales'))
    def regla_03_motor_arranque(self):
        self.registrar_inferencia(
            "R03",
            "No arranca + Un solo clic fuerte + Luces normales",
            "Falla en el solenoide o escobillas del motor de arranque (burro de arranque).",
            "Golpear suavemente el motor de arranque como medida temporal y acudir al eléctrico."
        )

    @Rule(SintomaAuto(arranca='no'),
          SintomaAuto(sonido_arranque='gira_normal'),
          SintomaAuto(olor_gasolina='si'))
    def regla_04_motor_ahogado_o_chispa(self):
        self.registrar_inferencia(
            "R04",
            "No arranca + Motor gira normal + Olor a gasolina",
            "Falla en el sistema de encendido (bujías, bobinas) o motor ahogado.",
            "Revisar bujías, cables de alta tensión y bobina de encendido."
        )

    @Rule(SintomaAuto(arranca='no'),
          SintomaAuto(sonido_arranque='gira_normal'),
          SintomaAuto(olor_gasolina='no'),
          SintomaAuto(nivel_combustible='adecuado'))
    def regla_05_bomba_combustible(self):
        self.registrar_inferencia(
            "R05",
            "No arranca + Gira normal + Sin olor a gasolina + Hay combustible",
            "Falla en la bomba de combustible, relé de bomba o filtro de gasolina obstruido.",
            "Verificar fusible/relé de la bomba y medir presión en el riel de inyectores."
        )

    # --- GRUPO 2: SISTEMA DE REFRIGERACIÓN (Reglas 6 a 9) ---

    @Rule(SintomaAuto(temperatura='alta'),
          SintomaAuto(fuga_liquido='si'),
          SintomaAuto(color_liquido='verde_o_rosa'))
    def regla_06_fuga_refrigerante(self):
        self.registrar_inferencia(
            "R06",
            "Temperatura alta + Fuga de líquido color verde/rosa",
            "Fuga activa en el sistema de refrigeración (manguera rota, radiador o bomba de agua).",
            "Detener el vehículo inmediatamente, esperar a que enfríe y localizar la fuga."
        )

    @Rule(SintomaAuto(temperatura='alta'),
          SintomaAuto(fuga_liquido='no'),
          SintomaAuto(electroventilador='no_enciende'))
    def regla_07_electroventilador(self):
        self.registrar_inferencia(
            "R07",
            "Temperatura alta + Sin fuga + Electroventilador apagado",
            "Falla en el electroventilador, bulbo de temperatura o fusible del ventilador.",
            "Revisar fusibles, relé del ventilador y sensor de temperatura del refrigerante."
        )

    @Rule(SintomaAuto(temperatura='alta'),
          SintomaAuto(fuga_liquido='no'),
          SintomaAuto(electroventilador='enciende'),
          SintomaAuto(manguera_radiador_fria='si'))
    def regla_08_termostato_pegado(self):
        self.registrar_inferencia(
            "R08",
            "Temperatura alta + Ventilador funciona + Manguera inferior fría",
            "Termostato trabado en posición cerrada, impidiendo la circulación al radiador.",
            "Reemplazar el termostato y purgar el aire del sistema de refrigeración."
        )

    @Rule(SintomaAuto(temperatura='alta'),
          SintomaAuto(humo_escape='blanco_denso'),
          SintomaAuto(aceite_lechoso='si'))
    def regla_09_empaque_culata(self):
        self.registrar_inferencia(
            "R09",
            "Temperatura alta + Humo blanco denso + Aceite color café con leche",
            "Falla crítica: Empaque (junta) de culata quemado. Mezcla de agua y aceite.",
            "NO encender el motor. Remolcar el vehículo al taller mecánico de inmediato."
        )

    # --- GRUPO 3: SISTEMA DE FRENOS (Reglas 10 a 13) ---

    @Rule(SintomaAuto(ruido_frenar='chirrido_metalico'),
          SintomaAuto(pedal_freno='normal'))
    def regla_10_pastillas_desgastadas(self):
        self.registrar_inferencia(
            "R10",
            "Chirrido metálico al frenar + Pedal firme",
            "Desgaste severo de las pastillas o balatas de freno (activación de testigo acústico).",
            "Sustituir pastillas de freno y verificar estado de los discos."
        )

    @Rule(SintomaAuto(vibracion_volante='al_frenar'),
          SintomaAuto(pedal_freno='pulsa'))
    def regla_11_discos_alabeados(self):
        self.registrar_inferencia(
            "R11",
            "Vibración en volante al frenar + Pulsación en pedal",
            "Discos de freno alabeados (deformados) por sobrecalentamiento.",
            "Rectificar o reemplazar los discos de freno delanteros."
        )

    @Rule(SintomaAuto(pedal_freno='esponjoso_o_fondo'),
          SintomaAuto(fuga_liquido='si'),
          SintomaAuto(color_liquido='transparente_amarillento'))
    def regla_12_fuga_liquido_frenos(self):
        self.registrar_inferencia(
            "R12",
            "Pedal esponjoso/al fondo + Fuga de líquido aceitoso claro",
            "Fuga en el circuito hidráulico de frenos (latiguillos, cilindro maestro o cálipers).",
            "Peligro de pérdida total de frenado. Revisar nivel en depósito y reparar fuga."
        )

    @Rule(SintomaAuto(pedal_freno='esponjoso_o_fondo'),
          SintomaAuto(fuga_liquido='no'))
    def regla_13_aire_en_frenos(self):
        self.registrar_inferencia(
            "R13",
            "Pedal esponjoso/al fondo + Sin fugas visibles",
            "Presencia de aire en las líneas de freno o cilindro maestro con desgaste interno.",
            "Realizar purga completa del sistema hidráulico y renovar líquido de frenos."
        )

    # --- GRUPO 4: EMISIONES Y RENDIMIENTO DEL MOTOR (Reglas 14 a 17) ---

    @Rule(SintomaAuto(humo_escape='azul'),
          SintomaAuto(consumo_aceite='alto'))
    def regla_14_quema_aceite(self):
        self.registrar_inferencia(
            "R14",
            "Humo azulado por el escape + Consumo excesivo de aceite",
            "Paso de aceite a la cámara de combustión por desgaste de anillos o sellos de válvula.",
            "Realizar prueba de compresión de cilindros y revisar sellos de válvulas."
        )

    @Rule(SintomaAuto(humo_escape='negro'),
          SintomaAuto(consumo_combustible='alto'))
    def regla_15_mezcla_rica(self):
        self.registrar_inferencia(
            "R15",
            "Humo negro por el escape + Alto consumo de gasolina",
            "Mezcla aire-combustible demasiado rica (exceso de gasolina o falta de aire).",
            "Revisar filtro de aire obstruido, sensor de oxígeno (sonda lambda) o inyectores."
        )

    @Rule(SintomaAuto(perdida_potencia='si'),
          SintomaAuto(ralenti_inestable='si'),
          SintomaAuto(testigo_check_engine='encendido'))
    def regla_16_falla_encendido_o_sensores(self):
        self.registrar_inferencia(
            "R16",
            "Pérdida de potencia + Ralentí inestable + Check Engine encendido",
            "Fallo de encendido en un cilindro (misfire) o suciedad en cuerpo de aceleración/sensor MAF.",
            "Escanear códigos OBD-II, limpiar cuerpo de aceleración y revisar bujías/bobinas."
        )

    @Rule(SintomaAuto(perdida_potencia='si'),
          SintomaAuto(revoluciones_suben_sin_acelerar='si'),
          SintomaAuto(transmision='manual'))
    def regla_17_embrague_patinando(self):
        self.registrar_inferencia(
            "R17",
            "Pérdida de potencia + Suben RPM sin ganar velocidad + Caja manual",
            "Disco de embrague (clutch) desgastado o patinando.",
            "Reemplazar el kit de embrague (disco, plato opresor y collarín)."
        )

    # --- GRUPO 5: DIRECCIÓN, SUSPENSIÓN Y CARGA ELÉCTRICA (Reglas 18 a 22) ---

    @Rule(SintomaAuto(vibracion_volante='alta_velocidad'),
          SintomaAuto(desgaste_llantas='irregular'))
    def regla_18_alineacion_balanceo(self):
        self.registrar_inferencia(
            "R18",
            "Vibración en volante a >80 km/h + Desgaste irregular de neumáticos",
            "Desbalanceo de ruedas o desalineación de la geometría de dirección.",
            "Realizar servicio de alineación y balanceo, y revisar presión de neumáticos."
        )

    @Rule(SintomaAuto(ruido_suspension='golpeteo_baches'),
          SintomaAuto(rebote_excesivo='si'))
    def regla_19_amortiguadores_danados(self):
        self.registrar_inferencia(
            "R19",
            "Golpeteo en baches + Rebote excesivo de la carrocería",
            "Amortiguadores vencidos o con fuga de aceite, o bujes de suspensión dañados.",
            "Inspeccionar amortiguadores, rótulas y terminales de dirección."
        )

    @Rule(SintomaAuto(testigo_bateria_encendido='si'),
          SintomaAuto(arranca='si'),
          SintomaAuto(chillido_correa='si'))
    def regla_20_correa_alternador(self):
        self.registrar_inferencia(
            "R20",
            "Testigo de batería encendido en marcha + Chillido agudo en motor",
            "Correa de accesorios (alternador) floja, cristalizada o rota.",
            "Tensionar o reemplazar la correa de accesorios antes de que se agote la batería."
        )

    @Rule(SintomaAuto(testigo_bateria_encendido='si'),
          SintomaAuto(arranca='si'),
          SintomaAuto(chillido_correa='no'))
    def regla_21_falla_alternador(self):
        self.registrar_inferencia(
            "R21",
            "Testigo de batería encendido en marcha + Correa en buen estado",
            "Falla interna del alternador (regulador de voltaje o puente de diodos).",
            "Medir voltaje con motor encendido (debe marcar 13.8V - 14.4V); reparar alternador."
        )

    @Rule(SintomaAuto(arranca='no'),
          SintomaAuto(nivel_combustible='vacio'))
    def regla_22_sin_combustible(self):
        self.registrar_inferencia(
            "R22",
            "No arranca + Nivel de combustible vacío o en reserva crítica",
            "Falta de combustible en el tanque.",
            "Abastecer combustible y purgar el sistema si es motor diésel."
        )


# ==============================================================================
# INTERFAZ DE LÍNEA DE COMANDOS (CLI) ROBUSTA CON VALIDACIÓN
# ==============================================================================
def pedir_opcion(pregunta, opciones_validas):
    """Solicita una entrada al usuario y valida que esté dentro de las opciones permitidas."""
    while True:
        print(f"\n> {pregunta}")
        for clave, descripcion in opciones_validas.items():
            print(f"   [{clave}] {descripcion}")
        seleccion = input("Seleccione una opción: ").strip().lower()
        if seleccion in opciones_validas:
            return opciones_validas[seleccion]
        print("   [!] Entrada inválida. Por favor, elija una de las opciones mostradas.")


def capturar_hechos_usuario():
    """Guía al usuario mediante preguntas dinámicas según los síntomas principales."""
    hechos = {}
    print("\n--- PASO 1: EVALUACIÓN INICIAL ---")
    
    arranca = pedir_opcion("¿El vehículo logra encender el motor?", {
        "1": "si",
        "2": "no"
    })
    hechos["arranca"] = arranca

    if arranca == "no":
        hechos["nivel_combustible"] = pedir_opcion("¿Cómo está el nivel de combustible?", {
            "1": "adecuado",
            "2": "vacio"
        })
        if hechos["nivel_combustible"] == "adecuado":
            hechos["sonido_arranque"] = pedir_opcion("Al girar la llave o presionar encendido, ¿qué sonido escucha?", {
                "1": "ninguno",
                "2": "clic_repetitivo",
                "3": "un_solo_clic",
                "4": "gira_normal"
            })
            if hechos["sonido_arranque"] in ["ninguno", "clic_repetitivo", "un_solo_clic"]:
                hechos["luces_tablero"] = pedir_opcion("¿Cómo se ven las luces del tablero?", {
                    "1": "apagadas",
                    "2": "tenues",
                    "3": "normales"
                })
            elif hechos["sonido_arranque"] == "gira_normal":
                hechos["olor_gasolina"] = pedir_opcion("¿Percibe un fuerte olor a gasolina cruda?", {
                    "1": "si",
                    "2": "no"
                })
        return hechos

    # Si el vehículo SÍ arranca, evaluamos el área del problema
    area = pedir_opcion("El motor enciende. ¿Cuál es el problema principal que presenta?", {
        "1": "Sobrecalentamiento / Temperatura alta",
        "2": "Problemas al frenar",
        "3": "Humo en el escape o pérdida de potencia",
        "4": "Vibraciones, suspensión o testigos eléctricos"
    })

    if area.startswith("Sobrecalentamiento"):
        hechos["temperatura"] = "alta"
        hechos["fuga_liquido"] = pedir_opcion("¿Observa charcos o fugas de líquido debajo del auto?", {
            "1": "si",
            "2": "no"
        })
        if hechos["fuga_liquido"] == "si":
            hechos["color_liquido"] = pedir_opcion("¿De qué color es el líquido fugado?", {
                "1": "verde_o_rosa",
                "2": "otro"
            })
        else:
            hechos["electroventilador"] = pedir_opcion("Cuando sube la temperatura, ¿el ventilador del radiador enciende?", {
                "1": "enciende",
                "2": "no_enciende"
            })
            if hechos["electroventilador"] == "enciende":
                hechos["manguera_radiador_fria"] = pedir_opcion("¿Una de las mangueras gruesas del radiador permanece fría?", {
                    "1": "si",
                    "2": "no"
                })
            hechos["humo_escape"] = pedir_opcion("¿Sale humo por el escape?", {
                "1": "blanco_denso",
                "2": "normal"
            })
            if hechos["humo_escape"] == "blanco_denso":
                hechos["aceite_lechoso"] = pedir_opcion("Al revisar la varilla de aceite, ¿tiene apariencia café con leche?", {
                    "1": "si",
                    "2": "no"
                })

    elif area.startswith("Problemas al frenar"):
        hechos["ruido_frenar"] = pedir_opcion("¿Escucha algún ruido al presionar el freno?", {
            "1": "chirrido_metalico",
            "2": "ninguno"
        })
        hechos["pedal_freno"] = pedir_opcion("¿Cómo siente el pedal del freno?", {
            "1": "normal",
            "2": "pulsa",
            "3": "esponjoso_o_fondo"
        })
        if hechos["pedal_freno"] == "pulsa":
            hechos["vibracion_volante"] = pedir_opcion("¿Siente vibración en el volante?", {
                "1": "al_frenar",
                "2": "no"
            })
        elif hechos["pedal_freno"] == "esponjoso_o_fondo":
            hechos["fuga_liquido"] = pedir_opcion("¿Detecta fuga de líquido cerca de las ruedas o debajo del motor?", {
                "1": "si",
                "2": "no"
            })
            if hechos["fuga_liquido"] == "si":
                hechos["color_liquido"] = "transparente_amarillento"

    elif area.startswith("Humo"):
        hechos["humo_escape"] = pedir_opcion("¿De qué color es el humo que sale por el escape?", {
            "1": "azul",
            "2": "negro",
            "3": "ninguno"
        })
        if hechos["humo_escape"] == "azul":
            hechos["consumo_aceite"] = pedir_opcion("¿Ha notado que el motor consume aceite rápidamente?", {
                "1": "alto",
                "2": "normal"
            })
        elif hechos["humo_escape"] == "negro":
            hechos["consumo_combustible"] = pedir_opcion("¿Ha notado un aumento excesivo en el gasto de gasolina?", {
                "1": "alto",
                "2": "normal"
            })
        else:
            hechos["perdida_potencia"] = "si"
            hechos["transmision"] = pedir_opcion("¿Qué tipo de transmisión tiene el vehículo?", {
                "1": "manual",
                "2": "automatica"
            })
            hechos["revoluciones_suben_sin_acelerar"] = pedir_opcion("Al acelerar, ¿suben las revoluciones (RPM) pero el auto no gana velocidad?", {
                "1": "si",
                "2": "no"
            })
            if hechos["revoluciones_suben_sin_acelerar"] == "no":
                hechos["ralenti_inestable"] = pedir_opcion("¿El motor tiembla o es inestable estando detenido (ralentí)?", {
                    "1": "si",
                    "2": "no"
                })
                hechos["testigo_check_engine"] = pedir_opcion("¿Está encendido el testigo 'Check Engine' en el tablero?", {
                    "1": "encendido",
                    "2": "apagado"
                })

    elif area.startswith("Vibraciones"):
        sub_area = pedir_opcion("Especifique el síntoma observado:", {
            "1": "Testigo rojo de batería encendido con el motor en marcha",
            "2": "Vibración en el volante a alta velocidad",
            "3": "Golpeteos y rebotes al pasar por baches"
        })
        if sub_area.startswith("Testigo"):
            hechos["testigo_bateria_encendido"] = "si"
            hechos["chillido_correa"] = pedir_opcion("¿Escucha un chillido agudo proveniente de las correas del motor?", {
                "1": "si",
                "2": "no"
            })
        elif sub_area.startswith("Vibración"):
            hechos["vibracion_volante"] = "alta_velocidad"
            hechos["desgaste_llantas"] = pedir_opcion("¿Los neumáticos muestran desgaste desigual en los bordes?", {
                "1": "irregular",
                "2": "uniforme"
            })
        elif sub_area.startswith("Golpeteos"):
            hechos["ruido_suspension"] = "golpeteo_baches"
            hechos["rebote_excesivo"] = pedir_opcion("Al presionar la carrocería hacia abajo, ¿rebota más de dos veces?", {
                "1": "si",
                "2": "no"
            })

    return hechos


def ejecutar_sistema():
    print("=" * 68)
    print("   SISTEMA EXPERTO DE DIAGNÓSTICO AUTOMOTRIZ (UTB - IA 6to Semestre)")
    print("=" * 68)

    while True:
        hechos_capturados = capturar_hechos_usuario()

        # Inicialización del motor de inferencia
        motor = ExpertoAutomotriz()
        motor.reset()
        motor.declare(SintomaAuto(**hechos_capturados))
        motor.run()

        print("\n" + "=" * 68)
        print("RESULTADO DE LA INFERENCIA Y TRAZABILIDAD (TRACE)")
        print("=" * 68)
        print(f"Hechos declarados en memoria de trabajo:\n  {hechos_capturados}\n")

        if motor.diagnosticos:
            print("Rastro de reglas activadas:")
            for traza in motor.traza_reglas:
                print(f"  * {traza}")
            print("\nDiagnóstico y Recomendación Técnica:")
            for diag in motor.diagnosticos:
                print(f"  -> FALLA DETECTADA ({diag['regla']}): {diag['diagnostico']}")
                print(f"  -> ACCIÓN SUGERIDA: {diag['accion']}\n")
        else:
            print("  [!] No se encontró una coincidencia exacta en la base de conocimientos.")
            print("  -> ACCIÓN SUGERIDA: Se recomienda realizar un escaneo computarizado OBD-II.\n")

        continuar = pedir_opcion("¿Desea realizar otro diagnóstico?", {
            "1": "si",
            "2": "no"
        })
        if continuar == "no":
            print("\nFinalizando Sistema Experto. ¡Éxitos en la defensa!")
            break


if __name__ == "__main__":
    ejecutar_sistema()