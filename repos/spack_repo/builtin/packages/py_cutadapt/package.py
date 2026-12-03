# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.uv import UvPackage

from spack.package import *


class PyCutadapt(UvPackage):
    """Cutadapt finds and removes adapter sequences, primers, poly-A tails and
    other types of unwanted sequence from your high-throughput sequencing
    reads."""

    homepage = "https://cutadapt.readthedocs.io"
    pypi = "cutadapt/cutadapt-1.13.tar.gz"
    git = "https://github.com/marcelm/cutadapt.git"

    license("MIT")

    version("5.2")
    version("5.1")
    version("5.0")
    version("4.9")
    version("4.8")
    version("4.7")
    version("4.4")
    version("4.3")
    version("4.2")
    version("4.1")
    version("2.10")
    version("2.9")
    version("2.5")
    version("1.13")

    depends_on("c", type="build")
    depends_on("python@3.9:", when="@5:", type=("build", "run"))

    sanity_check_is_file = ["bin/cutadapt"]

    @property
    def python_dependencies(self):
        return {"cutadapt": str(self.version)}

    def setup_run_environment(self, env: EnvironmentModifications) -> None:
        python = self.spec["python"].package
        for path in dict.fromkeys((python.purelib, python.platlib)):
            env.prepend_path("PYTHONPATH", join_path(self.prefix, path))
