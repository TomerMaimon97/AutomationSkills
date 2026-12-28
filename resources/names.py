"""Names shared by the code, the configuration and the command line."""

from enum import StrEnum

ENCODING = "utf-8"
HIDDEN_VALUE = "***"
SECRET_WORDS = ("password", "secret", "token", "authorization", "cookie", "cvv", "card_number")
DATACLASS = "dataclass"
# Page objects, components and API clients are dataclasses with a folder of their own.
DATACLASS_HOMES = frozenset({"types", "pages", "components", "clients"})
CODE_FOLDERS = ("resources", "scripts", "src", "tests", "utilities")
PYTHON_FILES = "*.py"


class SiteName(StrEnum):
    """Sites under test."""

    TOOLSHOP = "toolshop"
    SAUCEDEMO = "saucedemo"


class EnvironmentName(StrEnum):
    """Environments, in the order they are shown."""

    STAGING = "staging"
    PREPROD = "preprod"
    PROD = "prod"


class SuiteName(StrEnum):
    """Suites that need special treatment in code."""

    LOAD = "load"


class Marker(StrEnum):
    """Pytest markers that the code reads."""

    PROD_SAFE = "prod_safe"
    REQUIRES_FEATURE = "requires_feature"


class Option(StrEnum):
    """Pytest options that the code adds or reads."""

    GROUP = "automation"
    SITE = "--site"
    ENVIRONMENT = "--env"
    WORKERS = "numprocesses"
    ALLURE_RESULTS = "allure_report_dir"
    WORKER_INPUT = "workerinput"


class Folder(StrEnum):
    """Folder names."""

    CONFIG = "config"
    SITES = "sites"
    RESOURCES = "resources"
    UNIT_TESTS = "unit"
    OUTSOURCED_SKILLS = ".claude/skills/outsource/skills"


class FileName(StrEnum):
    """File names."""

    ENVIRONMENT = "{name}.yaml"
    SUITES = "suites.yaml"
    OUTSOURCED_SKILLS = "outsourced_skills.yaml"
    ALLURE_ENVIRONMENT = "environment.properties"
    LICENSE = "LICENSE"


class ReportField(StrEnum):
    """Labels in the environment section of the Allure report."""

    SITE = "Site"
    ENVIRONMENT = "Environment"
    STATUS = "Status"
    UI = "UI"
    API = "API"
