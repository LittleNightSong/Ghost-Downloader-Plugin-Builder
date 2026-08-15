import dataclasses
import string
from pathlib import Path
from typing import Any



class ProjectTemplate:
    def __init__(self, namespace: dict[str, Any]):
        self.namespace = namespace
        self.arguments = {}
        self.struct = None

    def set_struct(self, struct):
        self.struct = struct

    def build(self, fill_epochs=1):
        self.struct = self.namespace['STRUCT']
        self.fill(fill_epochs)

    def _fill(self):
        mapping = self.namespace.copy()
        mapping.update(self.arguments)

        def fill(v):
            if isinstance(v, str):
                return string.Template(v).substitute(mapping)
            elif isinstance(v, dict):
                return {
                    string.Template(k).substitute(mapping): fill(v)
                    for k, v in v.items()
                }
            elif isinstance(v, list):
                return [fill(v) if not isinstance(v, str) else v for v in v]
            elif isinstance(v, set):
                return {fill(v) if not isinstance(v, str) else v for v in v}
            elif v is None:
                return None
            else:
                raise TypeError(f"Object {v} is not a dict/tuple/set/None/str")

        return fill(self.struct)

    def fill(self, epochs=1):
        for i in range(epochs):
            self.struct = self._fill()

    def make_project(self, path):
        path = Path(path)

        def make_from(obj, parent: Path):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    parent.mkdir(exist_ok=True, parents=True)
                    new_parent = parent / k
                    make_from(v, new_parent)

            elif isinstance(obj, (set, list)):
                [make_from(x, parent) for x in obj]

            elif isinstance(obj, str):
                parent.write_text(obj)

            elif isinstance(obj, tuple):
                make_from(obj[1], parent / obj[0])

            elif obj is None:
                parent.touch()

            else:
                raise TypeError(f"Object {obj} is not a dict/tuple/list/set/None/str")

        make_from(self.struct, path)