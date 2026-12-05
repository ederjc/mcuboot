# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from importlib import metadata

import pytest
from click.testing import CliRunner
from imgtool import imgtool_version
from imgtool.main import imgtool
from packaging.version import Version

# all available imgtool commands
COMMANDS = [
    "create",
    "dumpinfo",
    "getpriv",
    "getpub",
    "getpubhash",
    "keygen",
    "keyinfo",
    "sign",
    "verify",
    "version",
]


def test_new_command():
    """Check that no new commands had been added,
    so that tests would be updated in such case"""
    for cmd in imgtool.commands:
        assert cmd in COMMANDS


def test_help():
    """Simple test for the imgtool's help option,
    mostly just to see that it can be started"""
    runner = CliRunner()

    result_short = runner.invoke(imgtool, ["-h"])
    assert result_short.exit_code == 0

    result_long = runner.invoke(imgtool, ["--help"])
    assert result_long.exit_code == 0
    assert result_short.output == result_long.output

    # by default help should be also produced
    result_empty = runner.invoke(imgtool)

    # return value without arguments differs based on click version
    expected_exit_code = 2 if Version(metadata.version("click")) >= Version("8.2.0") else 0
    assert result_empty.exit_code == expected_exit_code
    assert result_empty.output == result_short.output


def test_version():
    """Check that some version info is produced"""
    runner = CliRunner()

    result = runner.invoke(imgtool, ["version"])
    assert result.exit_code == 0
    assert result.output == imgtool_version + "\n"

    result_help = runner.invoke(imgtool, ["version", "-h"])
    assert result_help.exit_code == 0
    assert result_help.output != result.output


def test_unknown():
    """Check that unknown command will be handled"""
    runner = CliRunner()

    result = runner.invoke(imgtool, ["unknown"])
    assert result.exit_code != 0


@pytest.mark.parametrize("command", COMMANDS)
def test_cmd_help(command):
    """Check that all commands have some help"""
    runner = CliRunner()

    result_short = runner.invoke(imgtool, [command, "-h"])
    assert result_short.exit_code == 0

    result_long = runner.invoke(imgtool, [command, "--help"])
    assert result_long.exit_code == 0

    assert result_short.output == result_long.output


@pytest.mark.parametrize("command1", COMMANDS)
@pytest.mark.parametrize("command2", COMMANDS)
def test_cmd_dif_help(command1, command2):
    """Check that all commands have some different help"""
    runner = CliRunner()

    result_general = runner.invoke(imgtool, "--help")
    assert result_general.exit_code == 0

    result_cmd1 = runner.invoke(imgtool, [command1, "--help"])
    assert result_cmd1.exit_code == 0
    assert result_cmd1.output != result_general.output

    if command1 != command2:
        result_cmd2 = runner.invoke(imgtool, [command2, "--help"])
        assert result_cmd2.exit_code == 0

        assert result_cmd1.output != result_cmd2.output


def _sign_512(tmp_path, *extra):
    infile = tmp_path / "app.bin"
    infile.write_bytes(bytes(range(256)) * 4)
    outfile = tmp_path / "signed.bin"
    result = CliRunner().invoke(
        imgtool,
        ["sign", "--version", "1.0.0", "--header-size", "0x200",
         "--pad-header", "--slot-size", "0x40000", "--align", "512",
         "--confirm", *extra, str(infile), str(outfile)],
    )
    return result, outfile


def test_sign_512_align_trailer(tmp_path):
    """--align 512 alone sets the 512-byte trailer magic and image_ok offset"""
    result, outfile = _sign_512(tmp_path)
    assert result.exit_code == 0, result.output
    data = outfile.read_bytes()
    magic = bytes([0x00, 0x02, 0x2d, 0xe1, 0x5d, 0x29, 0x41, 0x0b,
                   0x8d, 0x77, 0x67, 0x9c, 0x11, 0x0f, 0x1f, 0x8a])
    assert data[-16:] == magic
    assert data[-1024] == 0x01


def test_sign_rejects_max_align_below_align(tmp_path):
    """A --max-align smaller than --align would emit an unreadable trailer"""
    result, outfile = _sign_512(tmp_path, "--max-align", "8")
    assert result.exit_code != 0
    assert "--max-align" in result.output
    assert not outfile.exists()
