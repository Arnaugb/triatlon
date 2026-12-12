"""
Función parse_weekly_plan(raw_text: str, week_start_date: date) -> list[dict] 
    que llama al LLM con response_schema=WeeklyPlanParsed y un prompt estricto en español/catalán con reglas claras: 
        separar sesiones múltiples del mismo día en objetos distintos (ej. Força + Run el viernes), 
        ignorar días de Descans, y 
        mapear week_start_date + day_offset a scheduled_datereal.
"""
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

from docx import Document
from dotenv import load_dotenv
from openai import OpenAI

from app.schemas.plan_import import WeeklyPlanParsed

api_key = load_dotenv()
client = OpenAI()

SYSTEM_PROMPT = """
Eres un extractor estricto de planes de entrenamiento semanal (español y catalán).
Reglas obligatorias:
1. Si un mismo día tiene múltiples sesiones (ej. "Força + Run"), sepáralas en objetos distintos con el mismo day_offset.
2. Ignora por completo los días de descanso ("Descans", "Descanso", "Rest"). No los incluyas en la salida.
3. Asigna day_offset de 0 (lunes/dilluns) a 6 (domingo/diumenge).
4. En planned_description, copia el texto de la sesión de forma literal. No resumas, no corrijas ni traduzcas.
5. En planned_duration_min, suma los bloques si la duración viene desglosada en minutos explícitos. Si solo se indica distancia (ej. 2000m) o no hay tiempo, devuelve null; nunca estimes ni inventes.
""".strip()

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extrae texto limpio de párrafos y tablas a partir de bytes."""
    document = Document(BytesIO(file_bytes))
    parts: list[str] = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            parts.append(text)

    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text_strip()]
            if cells: 
                parts.append(" | ".join(cells))

    return "\n".join(parts)


def parse_weekly_plan(raw_text: str, week_start_date: date, client: OpenAI | None = None, model: str = "gpt-4o-mini") -> list[dict]:
    """Parsea texto plano de un plan semanal y calcula scheduled_date real."""
    if not raw_text.strip():
        return []

    openai_client = client or OpenAI()

    response = openai_client.responses.parse(
        model=model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": raw_text},
        ],
        text_format=WeeklyPlanParsed,
        )

    parsed = response.output_parsed
    if parsed is None:
        raise ValueError("El LLM no devolvió una estructura válida.")

    workouts: list[dict] = []
    for workout in parsed.workouts:
        workout_dict = workout.model_dump()
        day_offset = workout_dict.pop("day_offset")
        workout_dict["scheduled_date"] = week_start_date + timedelta(days=day_offset)
        workouts.append(workout_dict)

    return workouts



if __name__ == "__main__":

    file_bytes = Path("data/sample_fits/Entrenaments Arnau setmana 1.docx").read_bytes()
    texto = extract_text_from_docx(file_bytes)
    print("--- TEXTO EXTRAÍDO ---")
    print(texto)

    # Ajusta la fecha al lunes real de esa semana
    plan = parse_weekly_plan(texto, week_start_date=date(2026, 12, 7))
    print("\n--- PLAN PARSEADO ---")
    print(plan)