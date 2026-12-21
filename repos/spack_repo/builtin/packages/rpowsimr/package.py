# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.r import RCollectivePackage

from spack.package import *


class Rpowsimr(RCollectivePackage):
    """Easily Install and Load powsimR"""

    license("MIT")
    has_code = False
    version("git_d9e49ac_R4.6.1")
    r_github_dependencies = {"powsimR": "bvieth/powsimR@d9e49ace330214513761e4be37396e4afed96e86"}
    bioc_version = "3.23"
    depends_on("r@4.6.1", when="@1.24.0_R4.6.1", type=("build", "run"))

    depends_on("c", type="build")
    depends_on("cxx", type="build")
