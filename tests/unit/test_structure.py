"""Tests that the code keeps to the project's structure."""

import ast
import re
from collections import Counter
from pathlib import Path

from resources.messages import Check
from resources.names import (
    CODE_FOLDERS,
    DATACLASS,
    DATACLASS_HOMES,
    ENCODING,
    ERROR_SUFFIX,
    GUARDED_PAGE,
    MANAGER_PARTS,
    PACKAGE_FILE,
    PAGE_FILE,
    PAGE_MANAGER,
    PAGE_TABLE,
    PYTHON_FILES,
    SHARED_FILE_HOMES,
    SITE_PAGE,
    TABLES,
    TEST_FILE,
    TESTCASE_MARK,
    TESTS_FOLDER,
    VERIFICATION_MANAGER,
    VERIFICATIONS,
    Folder,
    SiteName,
)
from resources.test_data.toolshop.cart_page import BasketTable
from src.scripts.case_scanner import CaseScanner
from utilities.verifications.verify import Verify

ROOT = Path(__file__).resolve().parents[2]
CALLABLE = "Callable"
PARTIAL = "partial"
# These files give functions to a library that accepts nothing else, or stand in for it:
# Playwright's handlers of requests, and the tools of an MCP server.
LIBRARY_FILES = (
    Path("resources/types/fake_browser.py"),
    Path("utilities/integrations/mcp_utils/mcp_server.py"),
    Path("utilities/integrations/playwright_utils/playwright_network.py"),
)
# Lines 1 to 5 and 7 pass a function around, and the others do not.
PLANTED_FUNCTIONS = """\
names = sorted(names, key=lambda name: name.lower())
show = partial(print, 1)
show = functools.partial(print, 1)
def run(action: Callable[[], None]) -> None: ...
def run_later(*, action: "Callable[[], None] | None" = None) -> None: ...
class Task:
    action: Callable[[], None]
    name: str
def stop(name: str) -> None: ...
"""


def code_files() -> list[Path]:
    """Return every Python file of the project, relative to its root."""
    return [
        path.relative_to(ROOT)
        for folder in CODE_FOLDERS
        for path in (ROOT / folder).rglob(PYTHON_FILES)
    ]


def defines_dataclass(path: Path) -> bool:
    """Return whether a file defines at least one dataclass."""
    tree = ast.parse((ROOT / path).read_text(encoding=ENCODING))
    return any(
        DATACLASS in ast.unparse(decorator)
        for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef)
        for decorator in node.decorator_list
    )


def classes(path: Path) -> list[str]:
    """Return the classes of a file. Exceptions may stay with the class that raises them."""
    tree = ast.parse((ROOT / path).read_text(encoding=ENCODING))
    return [
        node.name
        for node in tree.body
        if isinstance(node, ast.ClassDef) and not node.name.endswith(ERROR_SUFFIX)
    ]


def imported_modules(path: Path) -> list[str]:
    """Return the modules that a file imports, or imports something from."""
    tree = ast.parse((ROOT / path).read_text(encoding=ENCODING))
    return [
        name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import | ast.ImportFrom)
        for name in (
            [node.module or ""]
            if isinstance(node, ast.ImportFrom)
            else [alias.name for alias in node.names]
        )
    ]


def imports_a_verifier(path: Path) -> bool:
    """Return whether a file imports from the verifications without their manager."""
    return any(
        name.startswith(VERIFICATIONS) and name != VERIFICATION_MANAGER
        for name in imported_modules(path)
    )


def imports_a_page(path: Path) -> bool:
    """Return whether a file imports a page without the manager of its site."""
    return any(
        re.fullmatch(SITE_PAGE, name) and name != GUARDED_PAGE for name in imported_modules(path)
    )


def belongs_to_a_page(table: Path) -> bool:
    """Return whether a table is named after a page whose test data lies beside it."""
    name = re.fullmatch(PAGE_TABLE, table.name)
    return name is not None and table.with_name(f"{name['page']}.py").is_file()


def passes_a_function(node: ast.AST) -> bool:
    """Return whether code makes a function to pass on, or declares a name that holds one."""
    match node:
        case ast.Lambda():
            return True
        case ast.Call(func=ast.Name(id=name) | ast.Attribute(attr=name)):
            return name == PARTIAL
        case ast.arg(annotation=ast.expr() as kind) | ast.AnnAssign(annotation=kind):
            return CALLABLE in ast.unparse(kind)
        case _:
            return False


def lines_that_pass_functions(source: str) -> list[int]:
    """Return the numbers of the lines that pass a function around."""
    return sorted(
        node.lineno
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.expr | ast.stmt | ast.arg) and passes_a_function(node)
    )


def test_dataclasses_live_in_their_own_folders() -> None:
    """Dataclasses are only in the folders that are meant for them."""
    with_dataclasses = [path for path in code_files() if defines_dataclass(path)]

    Verify.value(with_dataclasses).differs_from([])
    Verify.value(
        [path for path in with_dataclasses if DATACLASS_HOMES.isdisjoint(path.parts)]
    ).equals([])


def test_every_class_has_its_own_file() -> None:
    """A file holds at most one class, except where small types are grouped."""
    files = [path for path in code_files() if SHARED_FILE_HOMES.isdisjoint(path.parts)]

    Verify.value(files).differs_from([])
    Verify.value([path for path in files if len(classes(path)) > 1], Check.CROWDED_FILES).equals([])


def test_verifiers_are_used_only_through_their_manager() -> None:
    """Code outside the verifications imports only ``Verify``."""
    package = Path(*VERIFICATIONS.split("."))
    users = [path for path in code_files() if not path.is_relative_to(package)]

    Verify.value(users).differs_from([])
    Verify.value(
        [path for path in users if imports_a_verifier(path)], Check.DIRECT_VERIFIERS
    ).equals([])


def test_pages_are_used_only_through_the_manager_of_their_site() -> None:
    """Tests reach pages through the manager of the site, and do not import them."""
    # Fixtures set pages up, and unit tests may test a page itself.
    exempt = [Path(TESTS_FOLDER, folder) for folder in (Folder.FIXTURES, Folder.UNIT_TESTS)]
    users = [
        path
        for path in code_files()
        if path.is_relative_to(TESTS_FOLDER)
        and not any(path.is_relative_to(folder) for folder in exempt)
    ]

    Verify.value(users).differs_from([])
    Verify.value([path for path in users if imports_a_page(path)], Check.DIRECT_PAGES).equals([])


def test_tests_ask_for_the_manager_of_a_site_and_not_for_its_parts() -> None:
    """Tests take the manager of a site as their fixture, and never one of its parts."""
    exempt = [Path(TESTS_FOLDER, folder) for folder in (Folder.FIXTURES, Folder.UNIT_TESTS)]
    requests = [
        (path.as_posix(), function.name, argument.arg)
        for path in code_files()
        if path.is_relative_to(TESTS_FOLDER)
        and not any(path.is_relative_to(folder) for folder in exempt)
        for function in ast.walk(ast.parse((ROOT / path).read_text(encoding=ENCODING)))
        if isinstance(function, ast.FunctionDef)
        for argument in function.args.args
    ]

    Verify.value(requests).differs_from([])
    Verify.value(
        [request for request in requests if request[-1] in MANAGER_PARTS], Check.DIRECT_PARTS
    ).equals([])


def test_no_manager_offers_the_guarded_page() -> None:
    """No manager in ``src`` offers the checkout page, whose guard only its own fixture sets."""
    sources = [path for path in code_files() if path.is_relative_to(Folder.SOURCE)]

    Verify.value(sources).differs_from([])
    Verify.value(
        [path for path in sources if GUARDED_PAGE in imported_modules(path)], Check.GUARDED_PAGE
    ).equals([])


def test_every_file_of_a_site_is_named_after_a_page() -> None:
    """Every file in the folder of a site is named after a page, except the pages' manager."""
    of_sites = [
        path
        for path in code_files()
        if path.parent.name in set(SiteName) and path.name != PACKAGE_FILE
    ]

    Verify.value(of_sites).differs_from([])
    Verify.value(
        [
            path
            for path in of_sites
            if not re.fullmatch(PAGE_FILE, path.name)
            and not re.fullmatch(PAGE_MANAGER, path.as_posix())
        ]
    ).equals([])


def test_every_table_belongs_to_a_page() -> None:
    """Every table of test data is named after a page, and lies next to its other test data."""
    tables = list((ROOT / Folder.RESOURCES).rglob(TABLES))

    Verify.value(tables).differs_from([])
    Verify.value(
        [table for table in tables if not belongs_to_a_page(table)], Check.PAGE_TABLES
    ).equals([])


def test_every_testcase_of_a_basket_has_a_test() -> None:
    """Every test case that the table of baskets names has a test."""
    Verify.value(BasketTable().testcases() - set(CaseScanner().tests())).equals(set())


def test_tests_folder_holds_only_tests() -> None:
    """The tests folder holds only tests and their fixtures."""
    fixtures = Path(TESTS_FOLDER, Folder.FIXTURES)
    in_tests = [
        path
        for path in code_files()
        if path.is_relative_to(TESTS_FOLDER) and not path.is_relative_to(fixtures)
    ]

    Verify.value(in_tests).differs_from([])
    Verify.value(
        [path for path in in_tests if not re.fullmatch(TEST_FILE, path.name)],
        Check.MISPLACED_FILES,
    ).equals([])


def test_every_test_of_a_site_has_one_testcase_id() -> None:
    """Every test of a site has exactly one well-formed test case ID."""
    tests = CaseScanner().marks()

    Verify.value(tests).differs_from({})
    Verify.value(
        [
            (test, marks)
            for test, marks in tests.items()
            if len(marks) != 1 or not re.fullmatch(TESTCASE_MARK, marks[0])
        ],
        Check.ONE_TESTCASE,
    ).equals([])


def test_no_testcase_id_is_used_twice() -> None:
    """No two tests share a test case ID."""
    uses = Counter(mark for marks in CaseScanner().marks().values() for mark in marks)

    Verify.value(uses).differs_from(Counter())
    Verify.value(
        [mark for mark, count in uses.items() if count > 1], Check.REPEATED_TESTCASES
    ).equals([])


def test_functions_are_not_passed_around() -> None:
    """Our functions take values and objects, and never another function.

    Flow: find each kind in a planted text, to show that it is noticed, then none in our code.
    """
    Verify.value(lines_that_pass_functions(PLANTED_FUNCTIONS)).equals([1, 2, 3, 4, 5, 7])

    files = [path for path in code_files() if path not in LIBRARY_FILES]
    Verify.value(files).differs_from([])
    Verify.value(
        [
            f"{path.as_posix()}:{line}"
            for path in files
            for line in lines_that_pass_functions((ROOT / path).read_text(encoding=ENCODING))
        ],
        Check.PASSED_FUNCTIONS,
    ).equals([])
