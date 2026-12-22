# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import re
from pathlib import Path

from spack_repo.builtin.build_systems.pak import PakPackage

from spack.package import *


class Rpowsimr(PakPackage):
    """Easily Install and Load powsimR"""

    license("GPL-2.0-or-later")
    has_code = True
    version(
        "git_d9e49ac_R4.6.1",
        url="https://codeload.github.com/bvieth/powsimR/tar.gz/d9e49ace330214513761e4be37396e4afed96e86",
        extension="tar.gz",
        sha256="52f423b80c29cc2e22d392364511290b1169c7dfe2cbc8ad000f65cb45ad1b17",
    )
    pak_local_root = "powsimR"
    r_repositories = {
        "CRAN": "https://cloud.r-project.org",
        "BioCsoft": "https://bioconductor.org/packages/3.23/bioc",
        "BioCann": "https://bioconductor.org/packages/3.23/data/annotation",
        "BioCexp": "https://bioconductor.org/packages/3.23/data/experiment",
    }
    # Rmagic is archived on CRAN. Pin its CRAN mirror commit for pak.
    r_github_dependencies = {
        "Rmagic": "cran/Rmagic@fbbf11a587d099c551357285cd167f335e365677",
        "BPSC": "nghiavtr/BPSC",
        "DECENT": "cz-ye/DECENT",
        "SAVER": "mohuangx/SAVER",
        "SCnorm": "rhondabacher/SCnorm",
        "zingeR": "statOmics/zingeR",
    }

    bioc_version = "3.23"
    depends_on("r@4.6.1", type=("build", "run"))
    depends_on("c", type="build")
    depends_on("cxx", type="build")

    def patch(self):
        # Resolve Bioconductor imports through the release repositories. Explicit
        # bioc:: remotes conflict with transitive imports of the same packages.
        description = Path("DESCRIPTION")
        description.write_text(
            re.sub(r"^Remotes:.*\n(?:[ \t]+.*\n)*", "", description.read_text(), flags=re.M)
        )
