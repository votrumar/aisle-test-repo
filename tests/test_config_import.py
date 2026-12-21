import pytest
import yaml

from monitoring.services.config_import import import_alert_rules


def test_import_alert_rules_preserves_standard_yaml_values():
    assert import_alert_rules("rules:\n  - name: freezer-too-hot\n") == {
        "rules": [{"name": "freezer-too-hot"}]
    }
    assert import_alert_rules("- freezer-too-hot\n") == {"rules": ["freezer-too-hot"]}


def test_import_alert_rules_rejects_python_constructors():
    with pytest.raises(yaml.constructor.ConstructorError):
        import_alert_rules("!!python/name:os.system ''\n")


def test_import_alert_rules_rejects_aliases_and_excessive_nesting():
    with pytest.raises(yaml.YAMLError):
        import_alert_rules("a: &a [*a]\n")

    deeply_nested = "value: " + ("[" * 101) + "0" + ("]" * 101)
    with pytest.raises(yaml.YAMLError):
        import_alert_rules(deeply_nested)
