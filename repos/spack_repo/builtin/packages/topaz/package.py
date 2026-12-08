# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.uv import UvPackage

from spack.package import *


class Topaz(UvPackage):
    """topaz: Pipeline for particle picking in cryo-electron microscopy images using
    convolutional neural networks trained from positive and unlabeled examples. Also
    featuring micrograph and tomogram denoising with DNNs."""

    homepage = "https://topaz-em.readthedocs.io/"

    license("GPL-3.0-or-later")

    version("0.3.21")
    version("0.3.18")

    with default_args(type=("build", "run")):
        depends_on("python@3.8:3.13", when="@0.3.21:")
        depends_on("python@3.8:3.12", when="@:0.3.20")

    sanity_check_is_file = ["bin/topaz"]

    @property
    def python_dependencies(self):
        return {"topaz-em": str(self.version)}

    def setup_run_environment(self, env: EnvironmentModifications) -> None:
        python = self.spec["python"].package
        for path in dict.fromkeys((python.purelib, python.platlib)):
            env.prepend_path("PYTHONPATH", join_path(self.prefix, path))
