"""
Pruebas unitarias – TaskManager
================================
Asignatura : Construcción de Software (ASUC00947)
Objetivo   : Validar el comportamiento de Task y TaskRepository
             bajo distintos escenarios (éxito, frontera y error).
Herramienta: pytest 8.x
Cobertura  : >= 90 % de las líneas de app/models.py

Principios de diseño aplicados
-------------------------------
- Aislamiento : cada test usa una instancia fresca de TaskRepository.
- Nomenclatura: test_<unidad>_<escenario>_<resultado_esperado>
- AAA          : Arrange → Act → Assert en cada función.
"""

import pytest

from app.models import Task, TaskRepository


# ══════════════════════════════════════════════════════════════
# Fixtures
# ══════════════════════════════════════════════════════════════

@pytest.fixture
def repo():
    """Repositorio vacío; se recrea en cada test para garantizar aislamiento."""
    return TaskRepository()


@pytest.fixture
def repo_with_tasks(repo):
    """Repositorio pre-poblado con tres tareas de distinta prioridad."""
    repo.add("Redactar informe mensual", priority="alta")
    repo.add("Revisar correos",          priority="media")
    repo.add("Actualizar dependencias",  priority="baja")
    return repo


# ══════════════════════════════════════════════════════════════
# Pruebas – Clase Task
# ══════════════════════════════════════════════════════════════

class TestTask:
    """Experimento 1 – Validación de la entidad Task.

    Objetivo   : Confirmar que Task aplica correctamente sus invariantes
                 de dominio (título no vacío, prioridad válida).
    Principio  : Toda entidad debe proteger su propia integridad.
    Recursos   : pytest, módulo app.models
    """

    def test_creation_valid_fields_stores_correctly(self):
        """Una tarea creada con datos válidos almacena los campos esperados."""
        task = Task(1, "Entregar proyecto", "Descripción de prueba", "alta")

        assert task.id          == 1
        assert task.title       == "Entregar proyecto"
        assert task.description == "Descripción de prueba"
        assert task.priority    == "alta"
        assert task.completed   is False

    def test_creation_empty_title_raises_value_error(self):
        """Un título vacío debe levantar ValueError inmediatamente."""
        with pytest.raises(ValueError, match="título"):
            Task(2, "   ")          # sólo espacios → strip() → vacío

    def test_creation_invalid_priority_raises_value_error(self):
        """Una prioridad fuera del conjunto {alta, media, baja} es inválida."""
        with pytest.raises(ValueError, match="Prioridad"):
            Task(3, "Tarea válida", priority="urgente")

    def test_complete_changes_flag_to_true(self):
        """Llamar a complete() debe cambiar el estado completed a True."""
        task = Task(4, "Tarea a completar")
        task.complete()
        assert task.completed is True

    def test_to_dict_contains_required_keys(self):
        """to_dict() debe retornar un diccionario con todas las claves esperadas."""
        task   = Task(5, "Serializar tarea", priority="baja")
        result = task.to_dict()

        required_keys = {"id", "title", "description", "priority", "completed", "created_at"}
        assert required_keys.issubset(result.keys())

    def test_title_is_stripped_on_creation(self):
        """Los espacios al inicio/fin del título deben eliminarse automáticamente."""
        task = Task(6, "  Título con espacios  ")
        assert task.title == "Título con espacios"

    def test_default_priority_is_media(self):
        """Si no se especifica prioridad, el valor por defecto debe ser 'media'."""
        task = Task(7, "Tarea sin prioridad explícita")
        assert task.priority == "media"


# ══════════════════════════════════════════════════════════════
# Pruebas – Clase TaskRepository
# ══════════════════════════════════════════════════════════════

class TestTaskRepository:
    """Experimento 2 – Validación del repositorio en memoria.

    Objetivo   : Verificar que las operaciones CRUD del repositorio
                 son atómicas, consistentes y retornan los resultados correctos.
    Principio  : El repositorio es la única fuente de verdad de las tareas.
    Recursos   : pytest, fixture repo, módulo app.models
    """

    # ── add ─────────────────────────────────────────────────
    def test_add_returns_task_with_incremental_id(self, repo):
        """add() debe asignar IDs incrementales a cada nueva tarea."""
        t1 = repo.add("Primera tarea")
        t2 = repo.add("Segunda tarea")

        assert t1.id == 1
        assert t2.id == 2

    def test_add_increases_count(self, repo):
        """count() debe reflejar el número de tareas agregadas."""
        assert repo.count() == 0
        repo.add("Tarea A")
        repo.add("Tarea B")
        assert repo.count() == 2

    # ── get_all ──────────────────────────────────────────────
    def test_get_all_returns_all_tasks(self, repo_with_tasks):
        """get_all() debe retornar exactamente las tareas insertadas."""
        tasks = repo_with_tasks.get_all()
        assert len(tasks) == 3

    def test_get_all_empty_repo_returns_empty_list(self, repo):
        """get_all() sobre un repositorio vacío retorna lista vacía."""
        assert repo.get_all() == []

    # ── get_by_id ────────────────────────────────────────────
    def test_get_by_id_existing_returns_task(self, repo):
        """get_by_id() con ID existente retorna la tarea correcta."""
        repo.add("Tarea buscada")
        task = repo.get_by_id(1)

        assert task is not None
        assert task.title == "Tarea buscada"

    def test_get_by_id_nonexistent_returns_none(self, repo):
        """get_by_id() con ID inexistente debe retornar None."""
        assert repo.get_by_id(999) is None

    # ── complete_task ────────────────────────────────────────
    def test_complete_task_existing_marks_as_done(self, repo):
        """complete_task() debe marcar la tarea como completada y retornar True."""
        repo.add("Tarea a completar")
        result = repo.complete_task(1)

        assert result is True
        assert repo.get_by_id(1).completed is True

    def test_complete_task_nonexistent_returns_false(self, repo):
        """complete_task() sobre ID inexistente debe retornar False."""
        assert repo.complete_task(404) is False

    def test_count_completed_reflects_state(self, repo):
        """count_completed() debe contar sólo las tareas marcadas como completadas."""
        repo.add("Tarea 1")
        repo.add("Tarea 2")
        repo.add("Tarea 3")
        repo.complete_task(1)
        repo.complete_task(3)

        assert repo.count_completed() == 2

    # ── delete ───────────────────────────────────────────────
    def test_delete_existing_removes_task(self, repo):
        """delete() debe eliminar la tarea y reducir el conteo en uno."""
        repo.add("Para eliminar")
        repo.delete(1)

        assert repo.count()       == 0
        assert repo.get_by_id(1) is None

    def test_delete_nonexistent_returns_false(self, repo):
        """delete() con ID inexistente retorna False sin alterar el estado."""
        assert repo.delete(123) is False

    # ── filter_by_priority ───────────────────────────────────
    def test_filter_by_priority_returns_matching_tasks(self, repo_with_tasks):
        """filter_by_priority('alta') debe retornar solo tareas de prioridad alta."""
        result = repo_with_tasks.filter_by_priority("alta")

        assert len(result) == 1
        assert all(t.priority == "alta" for t in result)

    def test_filter_by_priority_no_match_returns_empty(self, repo):
        """filter_by_priority con prioridad sin coincidencias retorna lista vacía."""
        repo.add("Tarea media", priority="media")
        assert repo.filter_by_priority("alta") == []

    # ── edge cases ───────────────────────────────────────────
    def test_add_invalid_title_raises_exception(self, repo):
        """add() con título vacío debe propagar el ValueError de Task."""
        with pytest.raises(ValueError):
            repo.add("")

    def test_add_invalid_priority_raises_exception(self, repo):
        """add() con prioridad inválida debe propagar el ValueError de Task."""
        with pytest.raises(ValueError):
            repo.add("Tarea válida", priority="inexistente")
