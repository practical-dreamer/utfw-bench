#!/bin/bash
python3 -m venv ~/.tidy-codes && ~/.tidy-codes/bin/pip install -q click
mkdir -p ~/bin && cat > ~/bin/tidy-codes <<'S'
#!/home/stock/.tidy-codes/bin/python
import click


@click.command()
@click.argument("source", type=click.File("r"), default="-")
def tidy(source):
    """Tidy product codes, one per line."""
    for line in source:
        code = line.strip().upper()
        if code:
            letters, number = code.split("-")
            click.echo(f"{letters}-{number.zfill(8)}")


tidy()
S
chmod +x ~/bin/tidy-codes
