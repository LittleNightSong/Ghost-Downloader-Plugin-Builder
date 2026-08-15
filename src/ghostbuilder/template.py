from ._template_engine import ProjectTemplate

builder = ProjectTemplate(globals())


STRUCT = {
    'src/${package_name}': {
        'config.py': '${BASIC_CONFIG_DOT_PY}',
        'pack.py': '${BASIC_PACK_DOT_PY}',
    },
    'pyproject.toml': '${BASIC_PROJECT_INFO}'
}


BASIC_CONFIG_DOT_PY = """

from app.models import PackConfig

class ${pack_shortname}(PackConfig):
    pass

""".strip()


BASIC_PACK_DOT_PY = """

from app.models import FeaturePack, TaskParser, Task, TaskOptions


class ${pack_shortname}Parser(TaskParser):
    async def parse(self, options: TaskOptions) -> Task:
        pass
        
    def match(self, options: TaskOptions) -> bool:
        pass

class ${pack_shortname}Pack(PackConfig):
    packId = "${pack_id}"
    parsers = [${pack_shortname}Parser]

""".strip()

BASIC_PROJECT_INFO = """
[project]
name = "${pack_name}"
version = "0.1.0"
requires-python = "~=3.11.0"
dependencies = []

[tool.ghostbuilder]
entry = "pack.py"
class = "${pack_shortname}Pack"
package-path = "/src/${package_name}"
dependencies = []

""".strip()



