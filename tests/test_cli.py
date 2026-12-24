"""Small decisions of the command line that would be easy to get wrong unnoticed."""
from types import SimpleNamespace

from utfw import cli


def test_a_replay_uses_the_box_the_session_ran_in(tmp_path):
    compose = tmp_path / "compose.yaml"
    compose.write_text("services: {default: {image: 'localhost/utfw-x:old'}, net: {image: 'localhost/utfw-net:1'}}")
    sample = lambda config, **metadata: SimpleNamespace(metadata=metadata, sandbox=SimpleNamespace(config=str(config)))
    assert cli.box_of(sample(compose, image="localhost/utfw-x:new")) == "localhost/utfw-x:new"
    assert cli.box_of(sample(compose)) == "localhost/utfw-x:old", "older logs name only the compose file"
    assert cli.box_of(sample(tmp_path / "gone.yaml")) is None, "then the record says that it is not known"
    assert cli.box_of(SimpleNamespace(metadata={}, sandbox=None)) is None
