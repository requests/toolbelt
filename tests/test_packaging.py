# -*- coding: utf-8 -*-
import io
import os
import re

try:
    import configparser
except ImportError:
    import ConfigParser as configparser


ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read_text(relative_path):
    path = os.path.join(ROOT_DIR, relative_path)
    with io.open(path, 'r', encoding='utf-8') as fd:
        return fd.read()


def test_pyproject_declares_setuptools_build_backend():
    content = _read_text('pyproject.toml')
    assert '[build-system]' in content
    assert re.search(
        r'build-backend\s*=\s*["\']setuptools\.build_meta["\']',
        content,
    )
    assert re.search(r'requires\s*=\s*\[[^\]]*["\']setuptools["\']', content)


def test_tox_packaging_envs_do_not_invoke_setup_py():
    parser = configparser.ConfigParser()
    parser.read(os.path.join(ROOT_DIR, 'tox.ini'))

    for section in ('testenv:readme', 'testenv:release'):
        commands = parser.get(section, 'commands')
        assert 'setup.py' not in commands
        assert 'build' in commands

    assert 'twine check' in parser.get('testenv:readme', 'commands')
    assert 'twine upload' in parser.get('testenv:release', 'commands')


def test_setup_py_does_not_invoke_setup_py_cli():
    content = _read_text('setup.py')
    assert 'python setup.py' not in content


def test_ci_workflow_does_not_invoke_setup_py():
    ci_path = os.path.join(ROOT_DIR, '.github', 'workflows', 'ci.yml')
    if not os.path.exists(ci_path):
        return
    content = _read_text(os.path.join('.github', 'workflows', 'ci.yml'))
    assert not re.search(r'python\s+setup\.py\b', content)
