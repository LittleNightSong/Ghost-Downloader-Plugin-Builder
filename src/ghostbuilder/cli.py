import tomllib
import zipfile
from pathlib import Path

import inflection
import readchar
import rich.live
import toml
import typer
from rich.console import Group, Console
from rich.panel import Panel

app = typer.Typer()
console = Console()

yes_no_mapping = {
    True: 'yes',
    False: 'no'
}


def confirm(console, prompt, skip=False, abort=False, default=True):
    if skip:
        return True

    with rich.live.Live(
            fr"{prompt} [dim]\[y/n] > [/dim][bright_cyan]{yes_no_mapping[default]}[/bright_cyan]",
            auto_refresh=False, console=console
    ) as live:
        try:
            while True:
                key = readchar.readkey()

                if isinstance(key, str):
                    key = key.lower()

                if key == 'y':
                    live.update(fr"[bold]{prompt}[/bold] [dim]·[/dim] [bright_cyan]yes[/bright_cyan]")
                    return True

                elif key == 'n':
                    live.update(fr"[bold]{prompt}[/bold] [dim]·[/dim] [bright_cyan]no[/bright_cyan]")

                    if abort:
                        raise typer.Abort()

                    return False

                elif key == readchar.key.ENTER:
                    if abort and not default:
                        raise typer.Abort()

                    return default

                elif key == readchar.key.ESC:
                    raise typer.Abort()


        except KeyboardInterrupt:
            raise typer.Abort()


@app.command()
def new(
        name: str, *,
        path: Path | None = None,
        shortname: str | None = None,
        id: str = typer.Option(None, '-i', '--id'),
        yes: bool = typer.Option(False, '-y', '--yes')
):
    shortname = shortname or name

    package_name = inflection.underscore(name)

    if path is None:
        path = Path.cwd() / package_name

    from .template import builder

    builder.arguments = {
        'pack_name': name,
        'package_name': package_name,
        'pack_shortname': shortname,
        'pack_id': id
    }

    console.print(Panel(
        Group(
            f'Path[blue]:[/] [green]{path}[/]',
            f'Shortname[blue]:[/] [bold]{shortname}[/]',
            f'ID[blue]:[/] [bold]{id}[/]',
        ),
        highlight=True,
        border_style='yellow bold',
        expand=False
    ))

    confirm(console, 'Continue?', skip=yes, abort=True)

    builder.build(2)
    builder.make_project(path)


@app.command()
def build(
        version: str | None = typer.Argument(None),
):
    cwd = Path.cwd()

    project_settings = tomllib.loads((cwd / 'pyproject.toml').read_text())
    project_info = project_settings['project']
    tool_info = project_settings['tool']['ghostbuilder']

    name = project_info['name']
    version_ = project_info['version']

    tool_entry = tool_info['entry']
    tool_class = tool_info['class']
    tool_dependencies = tool_info['dependencies']
    tool_package_path = tool_info['package-path']

    if version is None:
        version = version_
    else:
        project_info['version'] = version
        with open(cwd / 'pyproject.toml', 'w') as f:
            toml.dump(project_settings, f)


    dist_dir = cwd / 'dist'
    dist_dir.mkdir(parents=True, exist_ok=True)
    dist_dir.joinpath('.gitignore').touch()

    plugin_package = dist_dir / f'{name}-{version}.zip'
    with zipfile.ZipFile(plugin_package, 'w') as z:
        package_dir = cwd / tool_package_path.removeprefix('/')
        for file in package_dir.rglob('*'):
            zip_path = file.relative_to(package_dir).__fspath__()
            z.write(file, zip_path)

        # 最后放进去一个 manifest
        z.writestr(
            f'manifest.toml',
            toml.dumps({
                'pack': {
                    'entry': tool_entry,
                    'class': tool_class,
                    'dependencies': tool_dependencies,
                }
            })
        )

    console.print(f"打包成功，已保存至 [green]{plugin_package.relative_to(cwd)}[/]", highlight=False)


def main():
    app()


if __name__ == '__main__':
    main()
