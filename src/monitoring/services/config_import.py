import msgpack
import yaml
from yaml.events import AliasEvent

_MAX_YAML_NODES = 10_000
_MAX_YAML_NESTING = 100


class _SafeConfigLoader(yaml.SafeLoader):
    """Safe YAML loader with limits for attacker-controlled documents."""

    def __init__(self, stream) -> None:
        super().__init__(stream)
        self._node_count = 0
        self._nesting_depth = 0

    def compose_node(self, parent, index):
        if self.check_event(AliasEvent):
            raise yaml.YAMLError("YAML aliases are not allowed in imported configs")

        self._node_count += 1
        if self._node_count > _MAX_YAML_NODES:
            raise yaml.YAMLError("YAML document contains too many nodes")

        self._nesting_depth += 1
        if self._nesting_depth > _MAX_YAML_NESTING:
            self._nesting_depth -= 1
            raise yaml.YAMLError("YAML document is nested too deeply")
        try:
            return super().compose_node(parent, index)
        finally:
            self._nesting_depth -= 1


def import_alert_rules(yaml_text: str) -> dict:
    # YAML is supplied by the caller, so only construct standard YAML values.
    parsed = yaml.load(yaml_text, Loader=_SafeConfigLoader)
    return parsed if isinstance(parsed, dict) else {"rules": parsed}


def import_binary_alert_rules(payload: bytes) -> dict:
    parsed = msgpack.unpackb(payload, raw=False)
    return parsed if isinstance(parsed, dict) else {"rules": parsed}
