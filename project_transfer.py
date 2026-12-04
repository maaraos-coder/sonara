"""Project copies and individual requirement exports, without overwriting source data."""
from copy import deepcopy
from hashlib import sha256


def project_copy(project, name, existing_ids, make_id):
    """Return a new id and independent copy; keep room/requirement/solution ids."""
    name = name.strip()
    if not name:
        raise ValueError("Ingresa un nombre para la copia.")
    base = make_id(name)
    new_id = base
    suffix = 2
    while new_id in existing_ids or new_id == project["id"]:
        new_id = f"{base}_{suffix}"
        suffix += 1

    def relabel(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == "proyecto" and isinstance(child, str):
                    value[key] = name
                elif key in {"project_id", "proyecto_id", "id_proyecto"} and child == project["id"]:
                    value[key] = new_id
                else:
                    relabel(child)
        elif isinstance(value, list):
            for child in value:
                relabel(child)

    copied = deepcopy(project)
    copied.update(id=new_id, nombre=name)
    relabel(copied)
    return new_id, copied


def project_export_requirement(project, requirement_id, existing_ids, make_id):
    """Export one requirement and its solutions; keep all room data for its inputs."""
    selected = next((r for r in project.get("requerimientos", []) if r.get("id") == requirement_id), None)
    if selected is None:
        raise ValueError("No se encontró el elemento seleccionado.")
    label = selected.get("elemento") or requirement_id
    digest = sha256(requirement_id.encode("utf-8")).hexdigest()[:8]
    new_id, copied = project_copy(
        project, f"{project['nombre']} · {label}", existing_ids,
        lambda name: f"{make_id(name)[:40]}_{digest}",
    )
    requirement = next(r for r in copied["requerimientos"] if r.get("id") == requirement_id)
    copied["requerimientos"] = [requirement]
    copied["requerimiento_activo"] = deepcopy(requirement)
    copied["objetivo"] = {k: deepcopy(v) for k, v in requirement.items() if k != "soluciones"}
    copied["soluciones"] = []  # Legacy project-level solutions are not tied to this element.
    return {new_id: copied}
